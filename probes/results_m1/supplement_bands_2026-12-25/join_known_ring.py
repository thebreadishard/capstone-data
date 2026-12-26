"""TASKS 475: the supplement's molecules join the known-ring test set of the split (Amendment 4).

Adds each molecule of the given lists to the split's table (set test_known_ring, state coming) and to the
known-ring id file, both kept in id order. Refused before anything is written when an id is in the table
already, when a molecule has a ring system no training molecule has, or when a batch's ids.txt does not
hold exactly the list's ids. Each file goes to a temp file that is moved over the original.

Usage: python join_known_ring.py <split folder> <list tsv>=<batch folder> [<list tsv>=<batch folder> ...]
"""
from __future__ import annotations

import csv
import hashlib
import os
import sys
from pathlib import Path

from choose_sp3_known_ring import SEPARATOR, canon, read_split, ring_systems
from rdkit import Chem

SET = "test_known_ring"
TABLE = "split_2026-12-20.tsv"
IDS = "split_test_known_ring_2026-12-20.txt"
FIELDS = ("id", "set", "state", "heavy", "systems", "smiles")


def molecule_id(smiles: str) -> str:
    """The job builder's id of a list molecule: layer L and the hash of the canonical SMILES."""
    return "L_" + hashlib.sha1(canon(smiles).encode()).hexdigest()[:10]


def new_rows(pairs: list[str], known: set[str]) -> list[dict]:
    """The table rows of every list molecule, checked against its batch and the training ring systems."""
    rows = []
    for pair in pairs:
        listing, batch = (Path(p) for p in pair.split("=", 1))
        with listing.open(encoding="utf-8", newline="") as handle:
            smiles = [r["smiles"] for r in csv.DictReader(handle, delimiter="\t")]
        ids = [molecule_id(s) for s in smiles]
        in_batch = [line.strip() for line in (batch / "ids.txt").read_text(encoding="utf-8").splitlines()
                    if line.strip() and not line.startswith("#")]
        if sorted(ids) != sorted(in_batch):
            raise SystemExit(f"{listing.name}: its ids are not the ids of {batch}/ids.txt")
        for mol_id, text in zip(ids, smiles, strict=True):
            systems = ring_systems(text)
            if not set(systems) <= known:
                raise SystemExit(f"{mol_id} {text}: a ring system no training molecule has")
            rows.append({"id": mol_id, "set": SET, "state": "coming", "systems": SEPARATOR.join(systems), "smiles": text,
                         "heavy": str(Chem.MolFromSmiles(text).GetNumHeavyAtoms())})
    return rows


def replace_text(path: Path, text: str) -> None:
    """The text over the file's name, through a temp file, with the file's own line endings (LF)."""
    partial = path.with_name(path.name + ".partial")
    with partial.open("w", encoding="ascii", newline="\n") as handle:
        handle.write(text)
    os.replace(partial, path)


def main() -> None:
    folder = Path(sys.argv[1])
    held = read_split(folder / TABLE)
    known = {s for r in held if r["set"] == "training" for s in ring_systems(r["smiles"])}
    added = new_rows(sys.argv[2:], known)
    twice = {r["id"] for r in held} & {r["id"] for r in added}
    if twice or len({r["id"] for r in added}) != len(added):
        raise SystemExit(f"ids in the table already, or twice in the lists: {sorted(twice)}")
    table = sorted(held + added, key=lambda r: r["id"])
    lines = ["\t".join(FIELDS)] + ["\t".join(r[f] for f in FIELDS) for r in table]
    old_ids = [line.strip() for line in (folder / IDS).read_text(encoding="ascii").splitlines() if line.strip()]
    if sorted(old_ids) != sorted(r["id"] for r in held if r["set"] == SET):
        raise SystemExit(f"{IDS} does not hold the table's {SET} ids")
    new_ids = sorted(old_ids + [r["id"] for r in added])
    replace_text(folder / TABLE, "\n".join(lines) + "\n")
    replace_text(folder / IDS, "\n".join(new_ids) + "\n")
    print(f"{len(added)} added: {SET} {len(old_ids)} -> {len(new_ids)}, table {len(held)} -> {len(table)}")


if __name__ == "__main__":
    main()
