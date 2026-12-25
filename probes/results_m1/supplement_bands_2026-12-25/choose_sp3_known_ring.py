"""TASKS 475: the supplementary known-ring molecules that carry a C(sp3)-H, chosen by a rule.

The rule. A parent is a training molecule's ring skeleton when that skeleton is one fused ring system with
no atom outside a ring (so no exocyclic C=O), of C, N, O and S only, and at most MAX_PARENT_HEAVY heavy
atoms. Parents go by the number of training molecules that have them, most first (ties: canonical SMILES).
A parent's candidates are its single C-ethyl derivatives, one per distinct ring C-H, in canonical SMILES
(the methyl ones are corpus rows already for every parent of this size: diagnose_free_candidates.py)
order. A candidate counts when no manifest row and no molecule of the split has its canonical SMILES and
its ring systems are all training ring systems. Each parent gives its first candidate that counts; the
first WANTED parents that give one make the list.

The ring-system key written here must reproduce the split table's column for every row, or nothing is written.

Usage: python choose_sp3_known_ring.py <split tsv> <manifest csv> <out tsv>
"""
from __future__ import annotations

import csv
import os
import sys
from collections import Counter
from pathlib import Path

from rdkit import Chem
from rdkit.Chem.Scaffolds import MurckoScaffold

WANTED = 8
MAX_PARENT_HEAVY = 10
ALLOWED = {"C", "N", "O", "S"}
SEPARATOR = " + "
ETHYL = "CC"
COLUMNS = ("name", "smiles", "class", "atoms")


def canon(smiles: str) -> str:
    """RDKit's canonical SMILES."""
    return Chem.MolToSmiles(Chem.MolFromSmiles(smiles))


def ring_systems(smiles: str) -> tuple[str, ...]:
    """The molecule's distinct fused ring systems as saturated skeletons, sorted."""
    mol = Chem.MolFromSmiles(smiles)
    ring_bonds = [b.GetIdx() for b in mol.GetBonds() if b.IsInRing()]
    if not ring_bonds:
        return ()
    keys = []
    for piece in Chem.GetMolFrags(Chem.PathToSubmol(mol, ring_bonds), asMols=True, sanitizeFrags=False):
        skeleton = Chem.RWMol()
        for atom in piece.GetAtoms():
            skeleton.AddAtom(Chem.Atom(atom.GetAtomicNum()))
        for bond in piece.GetBonds():
            skeleton.AddBond(bond.GetBeginAtomIdx(), bond.GetEndAtomIdx(), Chem.BondType.SINGLE)
        keys.append(Chem.MolToSmiles(Chem.MolFromSmiles(Chem.MolToSmiles(skeleton))))
    return tuple(sorted(set(keys)))


def parent_of(smiles: str) -> str | None:
    """The molecule's ring skeleton when it qualifies as a parent, else None."""
    scaffold = MurckoScaffold.GetScaffoldForMol(Chem.MolFromSmiles(smiles))
    if scaffold.GetNumAtoms() == 0 or scaffold.GetNumAtoms() > MAX_PARENT_HEAVY:
        return None
    if any(not a.IsInRing() or a.GetSymbol() not in ALLOWED or a.GetFormalCharge() for a in scaffold.GetAtoms()):
        return None
    text = Chem.MolToSmiles(scaffold)
    return text if len(ring_systems(text)) == 1 else None


def ethyl_derivatives(parent: str) -> list[str]:
    """The parent's single C-ethyl derivatives, one per distinct ring C-H, in canonical SMILES order."""
    mol = Chem.MolFromSmiles(parent)
    found = set()
    for atom in mol.GetAtoms():
        if atom.GetSymbol() != "C" or atom.GetTotalNumHs() == 0:
            continue
        grown = Chem.RWMol(Chem.CombineMols(mol, Chem.MolFromSmiles(ETHYL)))
        grown.AddBond(atom.GetIdx(), mol.GetNumAtoms(), Chem.BondType.SINGLE)
        try:
            Chem.SanitizeMol(grown)
        except Chem.rdchem.MolSanitizeException:
            continue
        found.add(Chem.MolToSmiles(grown))
    return sorted(found)


def read_split(path: Path) -> list[dict]:
    """The split table's rows; refused when this script's ring-system key differs from the table's anywhere."""
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    wrong = [r["id"] for r in rows if SEPARATOR.join(ring_systems(r["smiles"])) != SEPARATOR.join(sorted(r["systems"].split(SEPARATOR)))]
    if wrong:
        raise SystemExit(f"{len(wrong)} of {len(rows)} rows get another ring-system key here than in the table: {wrong[:5]}")
    return rows


def choose(rows: list[dict], held: set[str]) -> list[dict]:
    """The list by the rule in the module's text."""
    training = [r for r in rows if r["set"] == "training"]
    known = {s for r in training for s in ring_systems(r["smiles"])}
    parents = Counter(p for p in (parent_of(r["smiles"]) for r in training) if p)
    taken = held | {canon(r["smiles"]) for r in rows}
    chosen = []
    for parent, n_training in sorted(parents.items(), key=lambda item: (-item[1], item[0])):
        for candidate in ethyl_derivatives(parent):
            if candidate not in taken and set(ring_systems(candidate)) <= known:
                n_atoms = Chem.AddHs(Chem.MolFromSmiles(candidate)).GetNumAtoms()
                chosen.append({"name": f"supplement-sp3-known-{len(chosen) + 1}", "smiles": candidate,
                               "class": f"supplement known ring, C(sp3)-H; parent {parent} in {n_training} training molecules",
                               "atoms": str(n_atoms)})
                break
        if len(chosen) == WANTED:
            return chosen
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
