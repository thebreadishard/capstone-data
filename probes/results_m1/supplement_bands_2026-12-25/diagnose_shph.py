"""TASKS 475: why the S-H/P-H rule finds what it finds; counts per parent, nothing written.

Usage: python diagnose_shph.py <split tsv> <manifest csv>
"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

from choose_shph_known_ring import GROUPS, derivatives, single_ring_parent
from choose_sp3_known_ring import canon, parent_of, read_split, ring_systems


def main() -> None:
    rows = read_split(Path(sys.argv[1]))
    with Path(sys.argv[2]).open(encoding="utf-8", newline="") as handle:
        held = {canon(r["smiles"]) for r in csv.DictReader(handle) if r["smiles"]}
    training = [r for r in rows if r["set"] == "training"]
    known = {s for r in training for s in ring_systems(r["smiles"])}
    taken = held | {canon(r["smiles"]) for r in rows}
    every = Counter(p for p in (parent_of(r["smiles"]) for r in training) if p)
    single = Counter(p for p in (single_ring_parent(r["smiles"]) for r in training) if p)
    print(f"{len(every)} parents, {len(single)} of them a single ring")
    for parent, n in sorted(single.items(), key=lambda item: (-item[1], item[0]))[:12]:
        for label, group in GROUPS:
            made = derivatives(parent, group)
            free = [c for c in made if c not in taken]
            inside = [c for c in free if set(ring_systems(c)) <= known]
            print(f"{parent:<14} {n:>4}  {label:<9} made {len(made)} free {len(free)} known-ring {len(inside)}  {made[:2]}")


if __name__ == "__main__":
    main()
