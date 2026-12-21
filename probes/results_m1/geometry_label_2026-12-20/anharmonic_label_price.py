"""TASKS 447, 20 Dec 2026: what anharmonic labels for the DFT training molecules would cost, from logged times.

An anharmonic label is a semi-diagonal quartic force field: 2M + 1 analytic Hessians (M = 3N − 6 modes; one at the minimum and
two displaced per mode). Evidence: the S2b runs of November (B3LYP/6-31G*, grid 75/302, pyscf; three Hetzner CPX62 servers,
three molecules at a time with five threads each; `probes/results_m1/s2b*_server_*/s2b/<id>/G/hess/*.json`, each with its wall_s).
The ± saving (S1, 13 Oct: a mode that is not totally symmetric needs one displacement, not two) is counted for a planar molecule's
out-of-plane modes only, N − 3 of them: a lower bound of the saving, and an upper bound for a molecule that is not planar.

    python anharmonic_label_price.py
"""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PLAN = HERE.parents[2]
SERVERS = sorted((PLAN / "probes/results_m1").glob("s2b*_server_*/s2b"))
MANIFEST = PLAN / "modules/05_support_predictor/corpus/manifest.csv"
POOL_LAYERS = ("A", "A2", "B", "P3")
LANES, EUR_PER_HOUR = 3, 0.208             # a CPX62 as S2b ran it; console price of 3 Oct 2026
LAPTOP_LANES = 2                           # two lanes beside nothing else, as the list's DFT runs now


def timed() -> list[tuple[str, int, int, float]]:
    """(id, atoms, Hessians, median seconds of one Hessian) per molecule."""
    rows = []
    for server in SERVERS:
        for folder in sorted(p for p in server.iterdir() if (p / "G" / "hess").is_dir()):
            atoms = len(json.loads((folder / "G" / "ref.json").read_text(encoding="utf-8"))["molecule"]["symbols"])
            seconds = [json.loads(p.read_text(encoding="utf-8"))["provenance"].get("wall_s") for p in (folder / "G" / "hess").glob("*.json")]
            seconds = [s for s in seconds if s]
            if len(seconds) == 2 * (3 * atoms - 6) + 1:
                rows.append((folder.name, atoms, len(seconds), float(np.median(seconds))))
    return rows


def hessians(atoms: int, planar_saving: bool) -> int:
    return 2 * (3 * atoms - 6) + 1 - (atoms - 3 if planar_saving else 0)


def main() -> None:
    rows = timed()
    atoms = np.array([r[1] for r in rows], float)
    seconds = np.array([r[3] for r in rows])
    slope, intercept = np.polyfit(np.log(atoms), np.log(seconds), 1)
    spread = np.exp(np.abs(np.log(seconds) - (intercept + slope * np.log(atoms))))
    print(f"{len(rows)} complete force fields, {int(atoms.min())}-{int(atoms.max())} atoms, "
          f"{sum(r[2] for r in rows)} Hessians of {seconds.min():.0f}-{seconds.max():.0f} s (five threads, CPX62)")
    print(f"one Hessian: {math.exp(intercept):.4f} * atoms^{slope:.2f} s; molecules off the fit by a factor "
          f"{np.median(spread):.2f} (median), {spread.max():.2f} (largest)")
    with MANIFEST.open(encoding="utf-8", newline="") as handle:
        pool = [int(r["n_atoms"]) for r in csv.DictReader(handle)
                if r["layer"] in POOL_LAYERS and r["status"] == "done" and r["smiles"] and "F" not in r["smiles"] and "Cl" not in r["smiles"]]
    beyond = sum(a > atoms.max() for a in pool)
    print(f"pool A,A2,B,P3 without F or Cl: {len(pool)} molecules, {min(pool)}-{max(pool)} atoms, median {int(np.median(pool))}; "
          f"{beyond} larger than the largest timed molecule (the fit is extrapolated there)")
    for name, saving in (("every displacement", False), ("with the ± saving of a planar molecule", True)):
        count = sum(hessians(a, saving) for a in pool)
        lane_hours = sum(hessians(a, saving) * math.exp(intercept) * a ** slope for a in pool) / 3600
        share_beyond = sum(hessians(a, saving) * a ** slope for a in pool if a > atoms.max()) / sum(hessians(a, saving) * a ** slope for a in pool)
        print(f"{name}: {count:,} Hessians, {lane_hours:,.0f} lane-hours = {lane_hours / LANES / 24:,.0f} server-days "
              f"(about {lane_hours / LANES * EUR_PER_HOUR:,.0f} EUR), or {lane_hours / LAPTOP_LANES / 24 / 365:.1f} years on the "
              f"laptop at two such lanes; {share_beyond:.0%} of it in the extrapolated molecules")
    print("one level only (B3LYP/6-31G*, grid 75/302). The harmonic label of one molecule is one Hessian per level.")


sys.exit(main())
