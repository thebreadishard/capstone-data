"""Per set of the frozen split: the molecules that carry each functional group behind a stretch band.

Counted from the SMILES, so it covers molecules whose labels are still being computed. A band whose
group fewer than 30 molecules of a test set carry cannot reach the registered minimum there.

Usage: python count_group_molecules.py <split tsv> [<labelled molecules folder>]
"""
from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

from rdkit import Chem

MINIMUM = 30
GROUPS = {
    "CO-stretch": "[CX3]=[OX1]",
    "triple-bond-stretch": "[#6]#[#6,#7]",
    "NH-OH-stretch": "[#1][#7,#8]",
    "SH-PH-stretch": "[#1][#15,#16]",
    "CH-sp-stretch": "[#1][CX2]",
    "CH-sp3-stretch": "[#1][CX4]",
    "CH-sp2-stretch": "[#1][#6X3]",
}
PATTERNS = {name: Chem.MolFromSmarts(smarts) for name, smarts in GROUPS.items()}


def main() -> None:
    split = Path(sys.argv[1])
    labelled = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    sizes: Counter[str] = Counter()
    carriers: dict[str, Counter[str]] = defaultdict(Counter)
    with_labels: dict[str, Counter[str]] = defaultdict(Counter)
    with split.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            molecule = Chem.AddHs(Chem.MolFromSmiles(row["smiles"]))
            sizes[row["set"]] += 1
            has_labels = labelled is not None and (labelled / row["id"] / "hessian_wb97x_analytic.npz").is_file()
            for name, pattern in PATTERNS.items():
                if molecule.HasSubstructMatch(pattern):
                    carriers[name][row["set"]] += 1
                    with_labels[name][row["set"]] += has_labels
    sets = sorted(sizes)
    print("group".ljust(22) + "".join(s.rjust(18) for s in sets))
    print("molecules".ljust(22) + "".join(str(sizes[s]).rjust(18) for s in sets))
    for name in GROUPS:
        cells = []
        for s in sets:
            n = carriers[name][s]
            mark = " <" if s.startswith("test") and n < MINIMUM else ""
            cells.append(f"{n} ({with_labels[name][s]}){mark}".rjust(18))
        print(name.ljust(22) + "".join(cells))
    print(f"\n(n) = with labels on disk; < = under {MINIMUM} molecules in a test set")


if __name__ == "__main__":
    main()
