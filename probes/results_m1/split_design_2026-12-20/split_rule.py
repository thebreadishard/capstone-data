"""The definitive split by rule (TASKS 448, 20 Dec 2026): training, validation and three test sets from the molecules' SMILES.

Nobody picks a molecule. In order:
  size test         every molecule of SIZE_FROM heavy atoms or more;
  new-ring test     of the rest: per kind of ring atoms the fused ring systems that at most LARGEST_DRAWN molecules hold are
                    ordered by a salted hash; the first TEST_SHARE of them are drawn, and every molecule that holds a drawn
                    system is in this test;
  validation        the next VALIDATION_SHARE of that order, the same way;
  known-ring test   of the molecules left, the first KNOWN_SHARE in the hash order of their canonical SMILES;
  training          the others.
The molecules are the neutral ones without fluorine or chlorine that are computed or in a running batch. A molecule that ends
without usable labels drops out of its set; nothing replaces it.

    python split_rule.py                  the counts (from plans/05_delta-probed-ir-pipeline)
    python split_rule.py <out folder>     the counts, and the five id files there
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from rdkit import Chem

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import ring_census as rc  # noqa: E402  this folder is put on the path first (python -I leaves it out)

SALT = "definitive-split-2026-12-20"
SIZE_FROM = 25
LARGEST_DRAWN = 30
TEST_SHARE, VALIDATION_SHARE, KNOWN_SHARE = 0.30, 0.20, 0.10
BATCHES = (Path("probes/results_m1/list_new_dft_2026-12-19/laptop/molecules"),
           Path("probes/results_m1/list_quota_dft_2026-12-20/dft354/molecules"),
           Path("probes/results_m1/split_dft_2026-12-20/split1/molecules"),
           Path("probes/results_m1/split_dft_2026-12-20/split2/molecules"))
SETS = ("test_size", "test_new_ring", "validation", "test_known_ring", "training")


def order(text: str) -> str:
    return hashlib.sha1((SALT + text).encode()).hexdigest()


def system_kind(system: str) -> str:
    """A ring system's kind: its ring heteroatoms, or carbon."""
    hetero = sorted(set(re.findall(r"[A-Z][a-z]?", system)) - {"C"})
    return "ring " + "".join(hetero) if hetero else "carbon rings"


def universe() -> dict[str, dict]:
    """Every molecule in scope by id: its SMILES, state, heavy atoms and fused ring systems."""
    members, _ = rc.collect()
    found = {row["id"]: {"smiles": row["smiles"], "state": row["state"]} for rows in members.values() for row in rows}
    for batch in BATCHES:
        for folder in sorted(p for p in batch.iterdir() if p.is_dir()):
            if folder.name in found or (rc.SYMMETRIZED / folder.name).is_dir():
                continue
            job = json.loads((folder / "job.json").read_text(encoding="utf-8"))
            found[folder.name] = {"smiles": job["source"]["smiles"], "state": "coming"}
    for mol_id, entry in found.items():
        mol = Chem.MolFromSmiles(entry["smiles"])
        if mol is None or any(atom.GetSymbol() in ("F", "Cl") for atom in mol.GetAtoms()):
            raise SystemExit(f"{mol_id}: out of scope or unreadable: {entry['smiles']}")
        entry["canonical"] = Chem.MolToSmiles(mol)
        entry["heavy"] = mol.GetNumHeavyAtoms()
        entry["systems"] = sorted({Chem.MolToSmiles(system) for system in rc.lr.ring_systems(mol)})
    return found


def drawn_systems(rest: dict[str, dict]) -> tuple[set[str], set[str]]:
    """The ring systems drawn for the new-ring test and for validation, per kind in hash order."""
    holders: Counter = Counter(system for entry in rest.values() for system in entry["systems"])
    by_kind: dict[str, list[str]] = defaultdict(list)
    for system, count in holders.items():
        if count <= LARGEST_DRAWN:
            by_kind[system_kind(system)].append(system)
    test, validation = set(), set()
    for systems in by_kind.values():
        ordered = sorted(systems, key=order)
        for rank, system in enumerate(ordered):
            share = (rank + 0.5) / len(ordered)
            if share < TEST_SHARE:
                test.add(system)
            elif share < TEST_SHARE + VALIDATION_SHARE:
                validation.add(system)
    return test, validation


def assign(found: dict[str, dict]) -> None:
    """Give every molecule its set, in the rule's order."""
    rest = {i: e for i, e in found.items() if e["heavy"] < SIZE_FROM}
    test, validation = drawn_systems(rest)
    for entry in found.values():
        if entry["heavy"] >= SIZE_FROM:
            entry["set"] = "test_size"
        elif test.intersection(entry["systems"]):
            entry["set"] = "test_new_ring"
        elif validation.intersection(entry["systems"]):
            entry["set"] = "validation"
        else:
            entry["set"] = "pool"
    pool = sorted((i for i, e in found.items() if e["set"] == "pool"), key=lambda i: order(found[i]["canonical"]))
    known = round(KNOWN_SHARE * len(pool))
    for rank, mol_id in enumerate(pool):
        found[mol_id]["set"] = "test_known_ring" if rank < known else "training"


def counts(found: dict[str, dict]) -> list[str]:
    lines = [f"{len(found)} molecules; salt '{SALT}'; size test from {SIZE_FROM} heavy atoms; systems of at most {LARGEST_DRAWN} "
             f"molecules drawn: {TEST_SHARE:.0%} test, {VALIDATION_SHARE:.0%} validation; known-ring test {KNOWN_SHARE:.0%} of the rest"]
    kinds = sorted({system_kind(s) for e in found.values() for s in e["systems"]})
    lines.append(f"{'set':16s} {'molecules':>9s} {'now':>5s} {'coming':>6s} {'ring systems':>12s} {'heavy atoms':>12s}  "
                 + "  ".join(f"{k:>12s}" for k in kinds) + "   (molecules/systems per kind of ring atoms)")
    for name in SETS:
        rows = [e for e in found.values() if e["set"] == name]
        heavy = sorted(e["heavy"] for e in rows)
        per_kind = []
        for kind in kinds:
            mols = [e for e in rows if any(system_kind(s) == kind for s in e["systems"])]
            per_kind.append(f"{len(mols):>7d}/{len({s for e in mols for s in e['systems'] if system_kind(s) == kind}):<4d}")
        lines.append(f"{name:16s} {len(rows):9d} {sum(1 for e in rows if e['state'] == 'usable'):5d} "
                     f"{sum(1 for e in rows if e['state'] == 'coming'):6d} {len({s for e in rows for s in e['systems']}):12d} "
                     f"{heavy[0]:>5d}-{heavy[-1]:<6d}  " + "  ".join(per_kind))
    train = {s for e in found.values() if e["set"] == "training" for s in e["systems"]}
    for name in ("test_new_ring", "validation", "test_size"):
        rows = [e for e in found.values() if e["set"] == name]
        unseen = sum(1 for e in rows if not train.issuperset(e["systems"]))
        lines.append(f"{name}: {unseen} of {len(rows)} molecules hold a ring system that no training molecule holds")
    return lines


def main() -> None:
    found = universe()
    assign(found)
    lines = counts(found)
    print("\n".join(lines))
    if len(sys.argv) > 1:
        out = Path(sys.argv[1])
        out.mkdir(parents=True, exist_ok=True)
        for name in SETS:
            ids = sorted(i for i, e in found.items() if e["set"] == name)
            temp = out / f"split_{name}_2026-12-20.txt.tmp"
            temp.write_text("\n".join(ids) + "\n", encoding="utf-8", newline="\n")
            os.replace(temp, out / f"split_{name}_2026-12-20.txt")
        table = ["id\tset\tstate\theavy\tsystems\tsmiles"] + [
            "\t".join([i, e["set"], e["state"], str(e["heavy"]), " + ".join(e["systems"]), e["canonical"]]) for i, e in sorted(found.items())]
        temp = out / "split_2026-12-20.tsv.tmp"
        temp.write_text("\n".join(table) + "\n", encoding="utf-8", newline="\n")
        os.replace(temp, out / "split_2026-12-20.tsv")


if __name__ == "__main__":
    main()
