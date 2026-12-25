"""TASKS 475: how many methyl, ethyl and dimethyl derivatives of the training parents are free, per parent size."""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

import choose_sp3_known_ring as C
from rdkit import Chem


def grown(parent: str, group: str) -> list[str]:
    """The parent with `group` (a SMILES fragment that starts at its attaching carbon) on each ring C-H."""
    mol = Chem.MolFromSmiles(parent)
    piece = Chem.MolFromSmiles(group)
    found = set()
    for atom in mol.GetAtoms():
        if atom.GetSymbol() != "C" or atom.GetTotalNumHs() == 0:
            continue
        both = Chem.RWMol(Chem.CombineMols(mol, piece))
        both.AddBond(atom.GetIdx(), mol.GetNumAtoms(), Chem.BondType.SINGLE)
        try:
            Chem.SanitizeMol(both)
        except Chem.rdchem.MolSanitizeException:
            continue
        found.add(Chem.MolToSmiles(both))
    return sorted(found)


def main() -> None:
    split, manifest = Path(sys.argv[1]), Path(sys.argv[2])
    C.MAX_PARENT_HEAVY = 14
    rows = C.read_split(split)
    with manifest.open(encoding="utf-8", newline="") as handle:
        taken = {C.canon(r["smiles"]) for r in csv.DictReader(handle) if r["smiles"]}
    taken |= {C.canon(r["smiles"]) for r in rows}
    training = [r for r in rows if r["set"] == "training"]
    parents = Counter(p for p in (C.parent_of(r["smiles"]) for r in training) if p)
    print(f"{len(parents)} parents")
    for parent, n in sorted(parents.items(), key=lambda item: (-item[1], item[0]))[:40]:
        heavy = Chem.MolFromSmiles(parent).GetNumAtoms()
        methyl = grown(parent, "C")
        ethyl = grown(parent, "CC")
        dimethyl = sorted({d for m in methyl for d in grown(m, "C")})
        free = [sum(c not in taken for c in group) for group in (methyl, ethyl, dimethyl)]
        print(f"{parent:<28} {heavy:>2} heavy, {n:>3} training; free methyl {free[0]}/{len(methyl)}, "
              f"ethyl {free[1]}/{len(ethyl)}, dimethyl {free[2]}/{len(dimethyl)}")


if __name__ == "__main__":
    main()
