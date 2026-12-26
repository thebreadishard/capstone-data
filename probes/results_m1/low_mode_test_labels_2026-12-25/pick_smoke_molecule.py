"""TASKS 218 (a): the molecule for the two-machine check of the measurement — the smallest training molecule of the split
whose labels are in the corpus and have exactly one direction below the threshold (a training molecule: no test label is
touched by a check). Prints its id, atoms and the lowest label frequencies.

Usage (from plans/05_delta-probed-ir-pipeline): python probes/results_m1/low_mode_test_labels_2026-12-25/pick_smoke_molecule.py <split tsv>
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import low_mode_patch  # noqa: E402  the probes folder is put on the path first

CORPUS = HERE.parents[2] / "modules" / "05_support_predictor" / "corpus" / "molecules"
BELOW_CM = 100.0

with Path(sys.argv[1]).open(encoding="utf-8", newline="") as handle:
    rows = sorted((r for r in csv.DictReader(handle, delimiter="\t") if r["set"] == "training"), key=lambda r: (int(r["heavy"]), r["id"]))
for row in rows:
    folder = CORPUS / row["id"]
    if (folder / "hessian_wb97x_analytic.npz").is_file() and low_mode_patch.label_directions(folder, BELOW_CM).shape[1] == 1:
        lowest = {tag: float(np.sort(np.load(folder / f"hessian_{tag}_analytic.npz")["freq_cm"][6:])[0]) for tag in low_mode_patch.LABEL_TAGS}
        print(row["id"], row["heavy"], "heavy atoms", row["smiles"], {k: round(v, 2) for k, v in lowest.items()})
        break
