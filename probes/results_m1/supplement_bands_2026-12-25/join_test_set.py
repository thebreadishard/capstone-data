"""TASKS 475: supplementary molecules join a test set of the split (Amendment 5), known ring or new ring.

Adds each molecule of the given lists to the split's table (state coming) and to the set's id file, both kept
in id order. Refused before anything is written when an id is in the table already, when a molecule's ring
systems do not fit the set by choose_thin_cells.counts (known ring: all training ring systems; new ring: all
ring systems of new-ring test molecules and none of a training or validation molecule), or when a batch's
ids.txt does not hold exactly the list's ids. Each file goes to a temp file that is moved over the original.

Usage: python join_test_set.py <split folder> <known_ring|new_ring> <list tsv>=<batch folder> [...]
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

from choose_sp3_known_ring import SEPARATOR, read_split, ring_systems
from choose_thin_cells import Part, counts
from join_known_ring import FIELDS, TABLE, molecule_id, replace_text
from rdkit import Chem

SETS = {"known_ring": ("test_known_ring", "training"), "new_ring": ("test_new_ring", "test_new_ring")}


def listed(pairs: list[str]) -> list[tuple[str, str]]:
    """Every list molecule as (id, SMILES), each list checked against its batch's ids.txt."""
    found = []
    for pair in pairs:
        listing, batch = (Path(p) for p in pair.split("=", 1))
        with listing.open(encoding="utf-8", newline="") as handle:
            smiles = [r["smiles"] for r in csv.DictReader(handle, delimiter="\t")]
        ids = [molecule_id(s) for s in smiles]
        in_batch = [line.strip() for line in (batch / "ids.txt").read_text(encoding="utf-8").splitlines()
                    if line.strip() and not line.startswith("#")]
        if sorted(ids) != sorted(in_batch):
            raise SystemExit(f"{listing.name}: its ids are not the ids of {batch}/ids.txt")
        found += list(zip(ids, smiles, strict=True))
    return found


def main() -> None:
    folder, which = Path(sys.argv[1]), sys.argv[2]
    if which not in SETS:
        raise SystemExit(f"{which!r} is not one of {sorted(SETS)}")
    set_name, source = SETS[which]
    id_file = folder / f"split_{set_name}_2026-12-20.txt"
    held = read_split(folder / TABLE)
    systems = {name: {s for r in held if r["set"] == name for s in ring_systems(r["smiles"])}
               for name in ("training", "validation", "test_new_ring")}
    part = Part(which, source, (), 0, 0)
    added = []
    for mol_id, text in listed(sys.argv[3:]):
        if not counts(text, part, systems):
            raise SystemExit(f"{mol_id} {text}: its size or ring systems do not fit {set_name}")
        added.append({"id": mol_id, "set": set_name, "state": "coming", "smiles": text,
                      "systems": SEPARATOR.join(ring_systems(text)), "heavy": str(Chem.MolFromSmiles(text).GetNumHeavyAtoms())})
    twice = {r["id"] for r in held} & {r["id"] for r in added}
    if twice or len({r["id"] for r in added}) != len(added):
        raise SystemExit(f"ids in the table already, or twice in the lists: {sorted(twice)}")
    table = sorted(held + added, key=lambda r: r["id"])
    old_ids = [line.strip() for line in id_file.read_text(encoding="ascii").splitlines() if line.strip()]
    if sorted(old_ids) != sorted(r["id"] for r in held if r["set"] == set_name):
        raise SystemExit(f"{id_file.name} does not hold the table's {set_name} ids")
    new_ids = sorted(old_ids + [r["id"] for r in added])
    replace_text(folder / TABLE, "\n".join(["\t".join(FIELDS)] + ["\t".join(r[f] for f in FIELDS) for r in table]) + "\n")
    replace_text(id_file, "\n".join(new_ids) + "\n")
    print(f"{len(added)} added: {set_name} {len(old_ids)} -> {len(new_ids)}, table {len(held)} -> {len(table)}")


if __name__ == "__main__":
    main()
