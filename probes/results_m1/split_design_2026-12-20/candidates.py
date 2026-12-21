"""Candidate molecules for the gaps of the new split, with their DFT price (20 Dec 2026). A proposal: nothing is queued.

Three groups, every choice by a salted hash so that nobody picks a molecule:
  O and S rings   new oxygen and sulfur ring systems from the manifest's pending parents, each with mono-substituted children;
  small systems   children for the ring systems that have one to four molecules, up to four per system;
  large           pending rows of 25 to 30 heavy atoms, rigid ones, spread over the kinds of ring atoms.
A molecule for which RDKit makes no start geometry is passed over.
A drawn parent or large molecule has no saturated ring (at most one sp3 atom per ring, as fluorene has).
The children come from the corpus's own generator (build_manifest.substituted) with its substituents less F, Cl and CF3.
The price is the lane model of probes/results_m1/anchor_ideal_2026-11-29/dft_price/dft_price.txt, an extrapolation above
30 atoms.

    python candidates.py        (from plans/05_delta-probed-ir-pipeline)
"""

from __future__ import annotations

import csv
import hashlib
import math
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import AllChem, rdMolDescriptors

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import ring_census as rc  # noqa: E402  this folder is put on the path first (python -I leaves it out)

sys.path.insert(0, str(rc.lr.MODULE / "corpus"))
import build_manifest as bm  # noqa: E402  the corpus's own generator of substituted children

SALT = "split-design-2026-12-20"
SUBSTITUENTS = {name: smiles for name, smiles in bm.SUBS.items() if name not in ("F", "Cl", "CF3")}
NEW_SYSTEMS = {"ring O": 10, "ring S": 8}
CHILDREN_PER_NEW_SYSTEM = 4
PARENT_MAX_HEAVY = 21
SMALL_SYSTEM_TARGET = 4
SMALL_PARENT_MAX_HEAVY = 24
LARGE_HEAVY = (25, 30)
LARGE_MAX_ROTATABLE = 2
LARGE_PER_KIND = {"carbon rings": 20, "ring N": 12, "ring O": 4, "ring S": 4}
LANE_PREFACTOR, LANE_EXPONENT, TIMED_MAX_ATOMS = math.exp(-1.90), 3.54, 30
SERVER_LANES, SERVER_EUR_PER_HOUR, LAPTOP_LANES, LAPTOP_SLOWER = 4, 0.855, 2, 2.5


def order(text: str) -> str:
    """The salted hash that orders every choice."""
    return hashlib.sha1((SALT + text).encode()).hexdigest()


def is_parent(mol: Chem.Mol) -> bool:
    """Whether every heavy atom of the molecule sits in a ring."""
    return all(atom.IsInRing() for atom in mol.GetAtoms())


def rings_unsaturated(mol: Chem.Mol) -> bool:
    """Whether no ring holds more than one sp3 atom: fluorene's CH2 passes, a piperazine or a cyclopropyl ring does not."""
    sp3 = Chem.rdchem.HybridizationType.SP3
    return all(sum(1 for i in ring if mol.GetAtomWithIdx(i).GetHybridization() == sp3) <= 1
               for ring in mol.GetRingInfo().AtomRings())


def embeds(smiles: str) -> bool:
    """Whether RDKit makes a start geometry, by the calls of the corpus's run_corpus.start_geometry."""
    mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
    if AllChem.EmbedMolecule(mol, randomSeed=0) != 0:
        AllChem.EmbedMolecule(mol, randomSeed=0, useRandomCoords=True)
    return mol.GetNumConformers() == 1


def first_embedding(rows: list, count: int, smiles_of) -> list:
    """The first `count` of the ordered rows that have a start geometry."""
    kept = []
    for row in rows:
        if len(kept) == count:
            break
        if embeds(smiles_of(row)):
            kept.append(row)
    return kept


def children(parent: str, taken: set[str], count: int) -> list[tuple[str, str]]:
    """Up to `count` mono-substituted children of a parent, in hash order, that no list holds yet."""
    found = {}
    for name, substituent in SUBSTITUENTS.items():
        for smiles in bm.substituted(parent, substituent):
            canonical = bm.canon(smiles)
            if canonical and canonical not in taken:
                found.setdefault(canonical, name)
    chosen = first_embedding(sorted(found, key=order), count, str)
    taken.update(chosen)
    return [(smiles, found[smiles]) for smiles in chosen]


def lane_hours(smiles: str) -> tuple[int, float]:
    """A molecule's atom count with hydrogens and its price in lane-hours by the lane model."""
    atoms = Chem.AddHs(Chem.MolFromSmiles(smiles)).GetNumAtoms()
    return atoms, LANE_PREFACTOR * atoms**LANE_EXPONENT / 3600.0


def read_tsv(name: str) -> list[dict]:
    with (HERE / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def all_known_smiles() -> set[str]:
    """Canonical SMILES of every manifest row, so that no candidate repeats one."""
    with rc.lr.MANIFEST.open(encoding="utf-8", newline="") as handle:
        return {c for c in (bm.canon(row["smiles"]) for row in csv.DictReader(handle) if row["smiles"]) if c}


def new_ring_systems(pending: list[dict], taken: set[str]) -> list[dict]:
    """New O and S ring systems: hash-chosen pending parents, each with its children."""
    out = []
    for kind, count in NEW_SYSTEMS.items():
        parents = [r for r in pending if r["kind"] == kind and r["have_in_key"] == "0" and r["layer"] != "C"
                   and int(r["heavy"]) <= PARENT_MAX_HEAVY and is_parent(Chem.MolFromSmiles(r["smiles"]))
                   and rings_unsaturated(Chem.MolFromSmiles(r["smiles"]))]
        by_key = {}
        for row in sorted(parents, key=lambda r: order(r["smiles"])):
            by_key.setdefault(row["key"], row)
        for row in first_embedding(sorted(by_key.values(), key=lambda r: order(r["key"])), count, lambda r: r["smiles"]):
            out.append({"group": "O and S rings", "role": "parent", "kind": kind, "key": row["key"], "id": row["id"],
                        "name": row["name"], "smiles": row["smiles"]})
            out += [{"group": "O and S rings", "role": "child", "kind": kind, "key": row["key"], "id": "", "name": f"+{sub}",
                     "smiles": smiles} for smiles, sub in children(row["smiles"], taken, CHILDREN_PER_NEW_SYSTEM)]
    return out


def small_systems(census: list[dict], smiles_of: dict[str, str], taken: set[str]) -> list[dict]:
    """Children that bring every ring system of one to four molecules up to the target, where it has a parent."""
    out = []
    for row in census:
        have = int(row["n"])
        if have >= SMALL_SYSTEM_TARGET:
            continue
        parents = [smiles_of[i] for i in row["ids"].split() if i in smiles_of and is_parent(Chem.MolFromSmiles(smiles_of[i]))]
        parents = [p for p in parents if Chem.MolFromSmiles(p).GetNumHeavyAtoms() <= SMALL_PARENT_MAX_HEAVY]
        if not parents:
            continue
        parent = sorted(parents, key=order)[0]
        out += [{"group": "small systems", "role": "child", "kind": row["kind"], "key": row["key"], "id": "", "name": f"{row['core']}+{sub}",
                 "smiles": smiles} for smiles, sub in children(parent, taken, SMALL_SYSTEM_TARGET - have)]
    return out


def large(pending: list[dict]) -> list[dict]:
    """Rigid pending rows of 25 to 30 heavy atoms, hash-chosen per kind of ring atoms."""
    out = []
    for kind, count in LARGE_PER_KIND.items():
        rows = [r for r in pending if r["kind"] == kind and r["layer"] != "C" and LARGE_HEAVY[0] <= int(r["heavy"]) <= LARGE_HEAVY[1]
                and rdMolDescriptors.CalcNumRotatableBonds(Chem.MolFromSmiles(r["smiles"])) <= LARGE_MAX_ROTATABLE
                and rings_unsaturated(Chem.MolFromSmiles(r["smiles"]))]
        out += [{"group": "large", "role": "pending row", "kind": kind, "key": r["key"], "id": r["id"], "name": r["name"],
                 "smiles": r["smiles"]}
                for r in first_embedding(sorted(rows, key=lambda r: order(r["smiles"])), count, lambda r: r["smiles"])]
    return out


def report(rows: list[dict]) -> list[str]:
    lines = [f"{len(rows)} candidates; salt '{SALT}'"]
    total = 0.0
    for group in ("O and S rings", "small systems", "large"):
        part = [r for r in rows if r["group"] == group]
        hours = sum(r["lane_hours"] for r in part)
        total += hours
        atoms = sorted(r["atoms"] for r in part)
        beyond = sum(1 for a in atoms if a > TIMED_MAX_ATOMS)
        lines.append(f"{group:14s} {len(part):4d} molecules in {len({r['key'] for r in part}):3d} ring systems; kinds "
                     f"{dict(Counter(r['kind'] for r in part))}; atoms {atoms[0]}-{atoms[-1]} (median {atoms[len(atoms) // 2]}), "
                     f"{beyond} above the largest timed ({TIMED_MAX_ATOMS}); {hours:,.0f} lane-hours = "
                     f"{hours / SERVER_LANES / 24:.1f} server-days, EUR {hours / SERVER_LANES * SERVER_EUR_PER_HOUR:,.0f}; "
                     f"laptop {hours * LAPTOP_SLOWER / LAPTOP_LANES / 24:.1f} days")
    lines.append(f"all: {total:,.0f} lane-hours = {total / SERVER_LANES / 24:.1f} days on one CCX53 (four lanes), EUR "
                 f"{total / SERVER_LANES * SERVER_EUR_PER_HOUR:,.0f}; on the laptop {total * LAPTOP_SLOWER / LAPTOP_LANES / 24:.1f} days")
    return lines


def main() -> None:
    pending = read_tsv("pending_census.tsv")
    census = read_tsv("ring_census.tsv")
    with rc.lr.MANIFEST.open(encoding="utf-8", newline="") as handle:
        smiles_of = {row["id"]: row["smiles"] for row in csv.DictReader(handle)}
    taken = all_known_smiles()
    rows = new_ring_systems(pending, taken) + small_systems(census, smiles_of, taken) + large(pending)
    for row in rows:
        row["atoms"], row["lane_hours"] = lane_hours(row["smiles"])
    per_key: dict[str, int] = defaultdict(int)
    for row in rows:
        per_key[row["key"]] += 1
    lines = report(rows)
    table = ["group\trole\tkind\tatoms\tlane_hours\tid\tname\tsmiles\tkey"]
    table += ["\t".join([r["group"], r["role"], r["kind"], str(r["atoms"]), f"{r['lane_hours']:.2f}", r["id"], r["name"], r["smiles"],
                         r["key"]]) for r in rows]
    for name, text in (("candidates.txt", "\n".join(lines) + "\n"), ("candidates.tsv", "\n".join(table) + "\n")):
        temp = HERE / (name + ".tmp")
        temp.write_text(text, encoding="utf-8", newline="\n")
        os.replace(temp, HERE / name)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
