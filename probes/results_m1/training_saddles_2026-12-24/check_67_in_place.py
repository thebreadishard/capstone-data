"""Are the layer-L molecules where the split's training reads them? Counts folders, labels, manifest rows and split rows.

Usage (from plans/05_delta-probed-ir-pipeline): python probes/results_m1/training_saddles_2026-12-24/check_67_in_place.py
"""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

CORPUS = Path("modules/05_support_predictor/corpus")
SPLIT = CORPUS / "split_2026-12-20"
LABELS = ("geometry.json", "hessian_b3lyp_analytic.npz", "hessian_wb97x_analytic.npz")

with (CORPUS / "manifest.csv").open(encoding="utf-8", newline="") as handle:
    manifest = {row["id"] for row in csv.DictReader(handle) if row["id"].startswith("L_")}
print(f"manifest rows of layer L: {len(manifest)}")
for name in ("molecules", "molecules_symmetrized"):
    folders = {p.name for p in (CORPUS / name).glob("L_*") if p.is_dir()}
    complete = {mid for mid in folders if all((CORPUS / name / mid / label).is_file() for label in LABELS)}
    print(f"{name}: {len(folders)} layer-L folders, {len(complete)} with geometry and both analytic Hessians, "
          f"{len(manifest - complete)} manifest ids without them")
sets: Counter[str] = Counter()
phosphorus: Counter[str] = Counter()
for tsv in sorted(SPLIT.glob("*.tsv")):
    with tsv.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["id"] in manifest:
                sets[row["set"]] += 1
                phosphorus[row["set"]] += "p" in row["smiles"].lower()      # aromatic phosphorus is a lowercase p
print("layer-L molecules per set of the split:", dict(sets))
print("of which with phosphorus:", dict(phosphorus))
