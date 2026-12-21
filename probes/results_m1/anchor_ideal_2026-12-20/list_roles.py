"""The test molecules named beside the list of 600 (TASKS 306, 448).

Every row of ideal_list.tsv gets a role for the DFT training of the proof's second arm:
  test a / test b      the molecule is a test molecule (by id, or the same structure under another id);
  relative of test b   one of its fused ring systems is the all-carbon skeleton of fluorene or fluoranthene, the two rings
                       test set b is built on, with substituents or exocyclic groups — not trained on (registration);
  contains the ring    a larger fused all-carbon system that holds one of the two skeletons — trained on, listed to be seen;
  train                everything else.
A ring with a heteroatom in it is another ring and counts as 'train'.

    python list_roles.py        (from plans/05_delta-probed-ir-pipeline)
"""

from __future__ import annotations

import csv
import os
from collections import Counter
from pathlib import Path

from rdkit import Chem

HERE = Path("probes/results_m1/anchor_ideal_2026-12-20")
LIST = HERE / "ideal_list.tsv"
MODULE = Path("modules/05_support_predictor")
MANIFEST = MODULE / "corpus" / "manifest.csv"
SET_A = MODULE / "out" / "holdout_a_clean_2026-10-30.txt"
SET_B = MODULE / "corpus" / "holdout_b_no_fluorine_chlorine_2026-12-20.txt"
TEST_RINGS = {"fluorene": "c1ccc2c(c1)Cc1ccccc12", "fluoranthene": "c1ccc2c(c1)-c1cccc3cccc-2c13"}


def ids_of(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [s.strip() for s in lines if s.strip() and not s.startswith("#")]


def molecule(smiles: str) -> Chem.Mol:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise SystemExit(f"unreadable SMILES: {smiles}")
    return mol


def ring_systems(mol: Chem.Mol) -> list[Chem.Mol]:
    """The fused ring systems of a molecule as plain graphs: ring atoms, ring bonds, every bond single."""
    plain = Chem.RWMol()
    index: dict[int, int] = {}
    for atom in mol.GetAtoms():
        if atom.IsInRing():
            index[atom.GetIdx()] = plain.AddAtom(Chem.Atom(atom.GetAtomicNum()))
    for bond in mol.GetBonds():
        if bond.IsInRing():
            plain.AddBond(index[bond.GetBeginAtomIdx()], index[bond.GetEndAtomIdx()], Chem.BondType.SINGLE)
    whole = plain.GetMol()
    for atom in whole.GetAtoms():
        atom.SetNoImplicit(True)
    return list(Chem.GetMolFrags(whole, asMols=True, sanitizeFrags=False))


def ring_role(mol: Chem.Mol, skeletons: dict[str, Chem.Mol]) -> tuple[str, str]:
    """Whether a molecule is a relative of a test ring, holds one inside a larger system, or neither."""
    found = ("train", "")
    for system in ring_systems(mol):
        if any(atom.GetAtomicNum() != 6 for atom in system.GetAtoms()):
            continue
        for name, skeleton in skeletons.items():
            if not system.HasSubstructMatch(skeleton):
                continue
            if system.GetNumAtoms() == skeleton.GetNumAtoms() and system.GetNumBonds() == skeleton.GetNumBonds():
                return "relative of test b", name
            found = ("contains the ring", name)
    return found


def test_structures() -> dict[str, str]:
    """Canonical SMILES of every test molecule -> the set it belongs to."""
    with MANIFEST.open(encoding="utf-8", newline="") as handle:
        smiles = {row["id"]: row["smiles"] for row in csv.DictReader(handle)}
    out: dict[str, str] = {}
    for set_name, path in (("test a", SET_A), ("test b", SET_B)):
        for mol_id in ids_of(path):
            if mol_id not in smiles:
                raise SystemExit(f"{mol_id} of {path.name} is not in the manifest")
            out[Chem.MolToSmiles(molecule(smiles[mol_id]))] = set_name
    return out


def write_text(path: Path, text: str) -> None:
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(text, encoding="utf-8", newline="\n")
    os.replace(temp, path)


def main() -> None:
    skeletons = {name: ring_systems(molecule(s))[0] for name, s in TEST_RINGS.items()}
    tests = test_structures()
    test_ids = {i: "test a" for i in ids_of(SET_A)} | {i: "test b" for i in ids_of(SET_B)}
    with LIST.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    lines = ["id\tname\tclass\tstate\trole\tring\tsmiles"]
    counts: Counter = Counter()
    shown: dict[str, list[str]] = {}
    for row in rows:
        mol = molecule(row["smiles"])
        role, ring = ring_role(mol, skeletons)
        by_test = test_ids.get(row["id"]) or tests.get(Chem.MolToSmiles(mol))
        if by_test:
            role = by_test
        counts[role] += 1
        if role != "train":
            shown.setdefault(role, []).append(f"{row['name'] or row['smiles']} ({row['id']}, {row['state']}{', ' + ring if ring else ''})")
        lines.append("\t".join([row["id"], row["name"], row["class"], row["state"], role, ring, row["smiles"]]))
    write_text(HERE / "list_roles.tsv", "\n".join(lines) + "\n")
    report = [f"# The list of {len(rows)} and the test molecules (written by list_roles.py)", ""]
    report += [f"- {role}: {counts[role]}" for role in ("test a", "test b", "relative of test b", "contains the ring", "train")]
    for role, names in shown.items():
        report += ["", f"## {role} ({len(names)})", ""] + [f"- {n}" for n in names]
    write_text(HERE / "list_roles.md", "\n".join(report) + "\n")
    print("\n".join(report))


if __name__ == "__main__":
    main()
