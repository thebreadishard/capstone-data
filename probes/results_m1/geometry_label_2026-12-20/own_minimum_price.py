"""TASKS 453, 20 Dec 2026: what ωB97X labels at their own minimum would cost for the neutral training pool and the test sets.

Evidence: the 18 geometry-term runs (31 Oct; laptop, their logged seconds per evaluation: one Hessian at x0, a gradient per Newton
step, one Hessian at the minimum) and the corpus's price model for a whole DFT job on a server lane (dft_price.txt of 29 Nov:
seconds = e^-1.90 · atoms^3.54, optimisation and both Hessians, 705 timed molecules up to 30 atoms).
The new work per molecule is the gradients and ONE Hessian (the Hessian at x0 is today's label and exists).

    python own_minimum_price.py
"""
import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PLAN = HERE.parents[2]
RUNS = PLAN / "probes/results_m1/geometry_term_2026-10-31/runs"
MANIFEST = PLAN / "modules/05_support_predictor/corpus/manifest.csv"
POOL_LAYERS = ("A", "A2", "B", "P3")
LANES, SERVER_EUR_PER_HOUR = 4, 0.855      # a CCX53 with four eight-thread lanes (dft_price.txt, 29 Nov 2026)


def model_seconds(atoms: int) -> float:
    return math.exp(-1.90) * atoms ** 3.54


def measured() -> list[tuple[int, float, float, int]]:
    """(atoms, seconds of one Hessian, seconds of one gradient, Newton steps) per run."""
    rows = []
    for path in sorted(RUNS.glob("*/geometry_term_run.npz")):
        with np.load(path, allow_pickle=False) as r:
            seconds, steps = r["evaluation_seconds"], int(r["newton_steps"])
            refreshes = int(r["hessian_refreshes"]) if "hessian_refreshes" in r.files else 0
            atoms = len(r["symbols"])
        if refreshes:
            continue        # a refreshed run's evaluations are not one Hessian, the gradients, one Hessian
        if len(seconds) != steps + 2:
            raise SystemExit(f"{path.parent.name}: {len(seconds)} evaluations for {steps} steps")
        rows.append((atoms, float((seconds[0] + seconds[-1]) / 2), float(np.mean(seconds[1:-1])), steps))
    return rows


def main() -> None:
    rows = measured()
    atoms = np.array([r[0] for r in rows], float)
    hessian, gradient = np.array([r[1] for r in rows]), np.array([r[2] for r in rows])
    slope_h = np.polyfit(np.log(atoms), np.log(hessian), 1)[0]
    ratio = gradient / hessian
    new_work = hessian + 4 * gradient
    against_model = new_work / np.array([model_seconds(int(a)) for a in atoms])
    print(f"{len(rows)} runs without a refresh, {int(atoms.min())}-{int(atoms.max())} atoms (laptop)")
    print(f"one ωB97X Hessian: {hessian.min():.0f}-{hessian.max():.0f} s, power {slope_h:.2f} in the atoms")
    print(f"one gradient / one Hessian: median {np.median(ratio):.3f} ({ratio.min():.3f}-{ratio.max():.3f})")
    print(f"new work (one Hessian + four gradients) / the model's whole job: median {np.median(against_model):.2f} "
          f"({against_model.min():.2f}-{against_model.max():.2f})")
    factor = float(np.median(against_model))
    with MANIFEST.open(encoding="utf-8", newline="") as handle:
        manifest = list(csv.DictReader(handle))
    pool = [r for r in manifest if r["layer"] in POOL_LAYERS and r["status"] == "done" and r["smiles"]]
    plain = [r for r in pool if "F" not in r["smiles"] and "Cl" not in r["smiles"]]
    for name, chosen in (("pool A,A2,B,P3", pool), ("the same without F or Cl", plain)):
        sizes = [int(r["n_atoms"]) for r in chosen]
        lane_hours = factor * sum(model_seconds(a) for a in sizes) / 3600
        print(f"{name}: {len(chosen)} molecules, {min(sizes)}-{max(sizes)} atoms, median {int(np.median(sizes))}: "
              f"{lane_hours:.0f} lane-hours, {lane_hours / LANES:.0f} h on one server ({lane_hours / LANES / 24:.1f} days), "
              f"about {lane_hours / LANES * SERVER_EUR_PER_HOUR:.0f} EUR")


sys.exit(main())
