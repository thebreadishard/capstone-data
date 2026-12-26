"""TASKS 218 (a): the test molecules whose labels have a mode below BELOW_CM, as an ids file for low_mode_patch.sh.

A molecule is listed when it is a row of the given test sets of the split, its two analytic label Hessians are in
the corpus, and low_mode_patch.label_directions gives at least one direction below BELOW_CM (either functional).
Smallest first (heavy atoms, then id), so a run that is stopped has done the most molecules it could. A test
molecule without labels yet is counted and left out: it is selected again when its labels are in the corpus.

Usage (from plans/05_delta-probed-ir-pipeline):
    python probes/results_m1/low_mode_test_labels_2026-12-25/select_test_ids.py <split tsv> <corpus molecules dir> <ids out> <set> [<set> ...]
"""
from __future__ import annotations

import csv
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import low_mode_patch

BELOW_CM = 100.0
LABEL_FILES = ("hessian_b3lyp_analytic.npz", "hessian_wb97x_analytic.npz")


def main() -> None:
    split, molecules, out = (Path(a) for a in sys.argv[1:4])
    sets = set(sys.argv[4:])
    if not sets:
        raise SystemExit("name at least one set, e.g. test_known_ring test_new_ring")
    with split.open(encoding="utf-8", newline="") as handle:
        rows = [r for r in csv.DictReader(handle, delimiter="\t") if r["set"] in sets]
    if {r["set"] for r in rows} != sets:
        raise SystemExit(f"not every set of {sorted(sets)} has rows in {split.name}")
    labelled = [r for r in rows if all((molecules / r["id"] / name).exists() for name in LABEL_FILES)]
    chosen, directions = [], 0
    for row in sorted(labelled, key=lambda r: (int(r["heavy"]), r["id"])):
        n = low_mode_patch.label_directions(molecules / row["id"], BELOW_CM).shape[1]
        if n:
            chosen.append(row["id"])
            directions += n
    header = (f"# TASKS 218 (a): test molecules ({', '.join(sorted(sets))}) with a label mode below {BELOW_CM:.0f} cm-1; "
              f"{len(chosen)} of {len(labelled)} labelled ({len(rows) - len(labelled)} of {len(rows)} without labels yet), "
              f"{directions} directions")
    partial = out.with_name(out.name + ".partial")
    partial.write_text("\n".join([header, *chosen]) + "\n", encoding="ascii", newline="\n")
    os.replace(partial, out)
    print(header[2:])


if __name__ == "__main__":
    main()
