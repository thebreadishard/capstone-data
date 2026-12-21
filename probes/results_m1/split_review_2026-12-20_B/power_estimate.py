"""Reviewer B: what the registered rule (rms <= 2.00 and the bootstrap interval's end <= 2.00) can show.

Reads the six judged cells of v1.8's check read, backs the per-molecule spread out of each interval,
then simulates the molecule-level percentile bootstrap for other molecule counts and true rms values.
Nothing is trained and no network is loaded.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
READ = HERE.parent / "proof_2cm_2026-12-20" / "v18_region_read.json"
LINE = 2.00
DRAWS = 1000
TRIALS = 2000
COUNTS = (5, 8, 15, 30, 60, 100, 200)
TRUE_RMS = (1.2, 1.5, 1.7)


def spread_of_cells() -> dict[str, float]:
    """Per cell: c = relative standard error of the rms times sqrt(molecules), from the interval's width."""
    record = json.loads(READ.read_text(encoding="utf-8"))
    out: dict[str, float] = {}
    for name, held in record["sets"].items():
        for kind, cell in held["judged"].items():
            low, high = cell["interval_cm"]
            rel_se = (high - low) / 3.92 / cell["rms_cm"]
            c = rel_se * np.sqrt(cell["n_molecules"])
            out[f"{name} {kind}"] = float(c)
            print(f"{name} {kind:10s} rms {cell['rms_cm']:.2f}  molecules {cell['n_molecules']:2d}  bands {cell['n_modes']:3d}  "
                  f"interval {low:.2f}-{high:.2f}  rel. SE {rel_se:.2f}  c {c:.2f}  headroom to 2.00 in SE: "
                  f"{(LINE - cell['rms_cm']) / ((high - low) / 3.92):.1f}")
    return out


def simulate(c: float, n: int, true_rms: float, rng: np.random.Generator) -> tuple[float, float]:
    """(share of trials whose interval ends at or below the line, share whose interval end covers the true rms).

    A molecule's mean square error is lognormal with coefficient of variation 2c (so the rms of n molecules has relative
    standard error c / sqrt(n)); every molecule has the same number of bands.
    """
    cv = 2.0 * c
    sigma2 = np.log1p(cv**2)
    mean_squares = true_rms**2 * rng.lognormal(-sigma2 / 2.0, np.sqrt(sigma2), size=(TRIALS, n))
    picks = rng.integers(0, n, size=(DRAWS, n))
    ends = np.empty(TRIALS)
    for k in range(TRIALS):
        ends[k] = np.percentile(np.sqrt(mean_squares[k][picks].mean(axis=1)), 97.5)
    return float(np.mean(ends <= LINE)), float(np.mean(ends >= true_rms))


def main() -> None:
    spreads = spread_of_cells()
    rng = np.random.default_rng(20261220)
    levels = {"low (ring-ip, CH-oop)": 0.4, "middle (b CH-stretch)": 0.6, "high (a CH-stretch)": float(max(spreads.values()))}
    for label, c in levels.items():
        print(f"\nspread {label}: c = {c:.2f}")
        print("  molecules | " + " | ".join(f"true {r}: P(end<=2.00), cover" for r in TRUE_RMS))
        for n in COUNTS:
            cells = [simulate(c, n, r, rng) for r in TRUE_RMS]
            print(f"  {n:9d} | " + " | ".join(f"{p:20.2f}, {cov:5.2f}" for p, cov in cells))
    print("\nnominal cover of the interval's upper end: 0.975")


if __name__ == "__main__":
    main()
