"""TASKS 455: molecules per functional group in every set of the frozen split, from the SMILES of all listed molecules.

The band count (count_kinds.py) reads only molecules that have labels today; this one reads the whole list, so it says how
thin a band's molecules will be once every label is in.

Usage: python count_groups.py <split tsv>
"""
from __future__ import annotations

import csv
import sys
from collections import Counter

from rdkit import Chem

GROUPS = {
    "triple bond": "[#6]#[#6,#7]",
    "sp C-H": "[CX2H1]#C",
    "C=O": "[CX3]=[OX1]",
    "N-H or O-H": "[#7,#8;!H0]",
    "S-H or P-H": "[#16,#15;!H0]",
    "sp3 C-H": "[CX4;!H0]",
    "phosphorus": "[#15]",
    "sulfur": "[#16]",
}


def main() -> None:
    with open(sys.argv[1], encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    patterns = {name: Chem.MolFromSmarts(smarts) for name, smarts in GROUPS.items()}
    sets = sorted({row["set"] for row in rows})
    total, counts = Counter(), {name: Counter() for name in GROUPS}
    heavy = {s: [] for s in sets}
    for row in rows:
        mol = Chem.MolFromSmiles(row["smiles"])
        if mol is None:
            raise SystemExit(f"{row['id']}: SMILES not read: {row['smiles']}")
        total[row["set"]] += 1
        heavy[row["set"]].append(mol.GetNumHeavyAtoms())
        for name, pattern in patterns.items():
            if mol.HasSubstructMatch(pattern):
                counts[name][row["set"]] += 1
    print("| group | " + " | ".join(f"{s} ({total[s]})" for s in sets) + " |")
    print("|---|" + "---|" * len(sets))
    for name in GROUPS:
        print(f"| {name} | " + " | ".join(str(counts[name][s]) for s in sets) + " |")
    print("| heavy atoms, min-max | " + " | ".join(f"{min(heavy[s])}-{max(heavy[s])}" for s in sets) + " |")


if __name__ == "__main__":
    main()
