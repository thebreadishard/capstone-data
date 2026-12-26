"""TASKS 475: the supplementary known-ring molecules that carry an S-H or a P-H, chosen by a rule.

The rule. A parent is a parent of choose_sp3_known_ring.py (a training molecule's ring skeleton: one fused
ring system, no atom outside a ring, of C, N, O and S, at most ten heavy atoms) that is a single ring.
Parents go by the number of training molecules that have them, most first (ties: canonical SMILES). A
parent's candidates for a group are its single derivatives with that group on a ring C-H, one per distinct
ring C-H, in canonical SMILES order. A candidate counts when no manifest row and no molecule of the split
has its canonical SMILES and its ring systems are all training ring systems. Each parent gives one S-H
molecule and one P-H molecule, in that order: its first thiol (-SH) that counts, or else its first
mercaptomethyl (-CH2SH); its first phosphine (-PH2) that counts, or else its first phosphinomethyl
(-CH2PH2). The homologue is there because every thiol of these parents is a corpus row already
(diagnose_shph.py), as is phenylphosphine. One round over the parents gives 13; the parents are gone over
again, each giving its next molecules that count, until the list is full at WANTED molecules.

Usage: python choose_shph_known_ring.py <split tsv> <manifest csv> <out tsv>
"""
from __future__ import annotations

import csv
import os
import sys
from collections import Counter
from pathlib import Path

from choose_sp3_known_ring import COLUMNS, canon, parent_of, read_split, ring_systems
from rdkit import Chem

WANTED = 15
GROUPS = (
    (("thiol", "S"), ("mercaptomethyl", "CS")),
    (("phosphine", "P"), ("phosphinomethyl", "CP")),
)


def single_ring_parent(smiles: str) -> str | None:
    """The molecule's ring skeleton when it is a parent and a single ring, else None."""
    parent = parent_of(smiles)
    if parent is None:
        return None
    mol = Chem.MolFromSmiles(parent)  # kept in a name: the ring info dies with an unnamed molecule
    return parent if mol.GetRingInfo().NumRings() == 1 else None


def derivatives(parent: str, group: str) -> list[str]:
    """The parent's single derivatives with the group on a ring C-H, in canonical SMILES order."""
    mol = Chem.MolFromSmiles(parent)
    found = set()
    for atom in mol.GetAtoms():
        if atom.GetSymbol() != "C" or atom.GetTotalNumHs() == 0:
            continue
        grown = Chem.RWMol(Chem.CombineMols(mol, Chem.MolFromSmiles(group)))
        grown.AddBond(atom.GetIdx(), mol.GetNumAtoms(), Chem.BondType.SINGLE)
        try:
            Chem.SanitizeMol(grown)
        except Chem.rdchem.MolSanitizeException:
            continue
        found.add(Chem.MolToSmiles(grown))
    return sorted(found)


def first_free(parent: str, alternatives: tuple, taken: set[str], known: set[str]) -> tuple[str, str] | None:
    """The first alternative's first derivative that counts, with the alternative's name; None without one."""
    for label, group in alternatives:
        for candidate in derivatives(parent, group):
            if candidate not in taken and set(ring_systems(candidate)) <= known:
                return label, candidate
    return None


def choose(rows: list[dict], held: set[str]) -> list[dict]:
    """The list by the rule in the module's text."""
    training = [r for r in rows if r["set"] == "training"]
    known = {s for r in training for s in ring_systems(r["smiles"])}
    parents = Counter(p for p in (single_ring_parent(r["smiles"]) for r in training) if p)
    taken = held | {canon(r["smiles"]) for r in rows}
    ordered = sorted(parents.items(), key=lambda item: (-item[1], item[0]))
    chosen: list[dict] = []
    while True:
        before = len(chosen)
        for parent, n_training in ordered:
            for alternatives in GROUPS:
                found = first_free(parent, alternatives, taken, known)
                if found is None:
                    continue
                label, smiles = found
                taken.add(smiles)
                n_atoms = Chem.AddHs(Chem.MolFromSmiles(smiles)).GetNumAtoms()
                chosen.append({"name": f"supplement-shph-known-{len(chosen) + 1}", "smiles": smiles,
                               "class": f"supplement known ring, {label}; parent {parent} in {n_training} training molecules",
                               "atoms": str(n_atoms)})
                if len(chosen) == WANTED:
                    return chosen
        if len(chosen) == before:
            raise SystemExit(f"the rule gives {len(chosen)} molecules, {WANTED} wanted")


def main() -> None:
    split, manifest, out = (Path(a) for a in sys.argv[1:4])
    if out.exists():
        raise SystemExit(f"{out} exists: a chosen list is not rewritten")
    with manifest.open(encoding="utf-8", newline="") as handle:
        held = {canon(r["smiles"]) for r in csv.DictReader(handle) if r["smiles"]}
    chosen = choose(read_split(split), held)
    partial = out.with_name(out.name + ".partial")
    with partial.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(chosen)
    os.replace(partial, out)
    for row in chosen:
        print(f"{row['smiles']:<24} {row['atoms']:>3} atoms  {row['class']}")


if __name__ == "__main__":
    main()
