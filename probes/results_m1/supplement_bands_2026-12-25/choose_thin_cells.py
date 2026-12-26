"""TASKS 475: the supplementary test molecules for the three cells still under 30 molecules, chosen by a rule.

The parts (PARTS): known ring with an sp C-H, new ring with an sp C-H, new ring with an S-H or a P-H.

The rule. A parent is the ring skeleton of a molecule of the part's own set (training molecules for the
known ring, new-ring test molecules for the new ring) when that skeleton is one fused ring system with no
atom outside a ring, of C, N, O and S, of at most the part's number of heavy atoms. Parents go by the
number of molecules of that set that have them, most first (ties: canonical SMILES). A parent's candidates
for a group are its single derivatives with the group on a ring C-H, one per distinct ring C-H, in
canonical SMILES order. A candidate counts when no manifest row, no molecule of the split and no molecule
chosen before has its canonical SMILES, it has fewer than SIZE_FROM heavy atoms, and
  known ring: its ring systems are all training ring systems;
  new ring:   its ring systems are all ring systems of new-ring test molecules and none is a ring system
              of a training or validation molecule.
Each parent gives, per kind of group of the part, its first candidate of the first alternative that has
one. The parents are gone over in rounds until the part is full.

The margin (MARGIN, with --margin, run after the parts above are rows of the split). Every supplemented cell
then stands at exactly 30 molecules, so one molecule that drops out leaves it NOT TESTED. The same rule goes
on and gives MARGIN_EACH molecules more per cell, the five cells of Amendments 3 to 5; they are written per
set, margin_known_ring.tsv and margin_new_ring.tsv.

Usage: python choose_thin_cells.py <split tsv> <manifest csv> <out folder> [--show] [--margin]
       (--show prints the lists and writes nothing; without it <part>.tsv is written per part, never over a file)
"""
from __future__ import annotations

import csv
import os
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from choose_shph_known_ring import derivatives
from choose_sp3_known_ring import ALLOWED, COLUMNS, canon, read_split, ring_systems
from rdkit import Chem
from rdkit.Chem.Scaffolds import MurckoScaffold

SIZE_FROM = 25
ETHYNYL = ((("ethynyl", "C#C"), ("propargyl", "CC#C")),)
SH_PH = ((("thiol", "S"), ("mercaptomethyl", "CS")), (("phosphine", "P"), ("phosphinomethyl", "CP")))


@dataclass(frozen=True)
class Part:
    """One cell's supplement: its name, its set, the groups it adds and how many molecules it needs."""

    name: str
    source_set: str
    groups: tuple
    wanted: int
    max_parent_heavy: int


MARGIN_EACH = 3
ETHYL = ((("ethyl", "CC"),),)
MARGIN = (
    Part("margin_sp3_known_ring", "training", ETHYL, MARGIN_EACH, 6),
    Part("margin_shph_known_ring", "training", SH_PH, MARGIN_EACH, 6),
    Part("margin_sp_known_ring", "training", ETHYNYL, MARGIN_EACH, 10),  # the single rings give one more only
    Part("margin_sp_new_ring", "test_new_ring", ETHYNYL, MARGIN_EACH, 10),
    Part("margin_shph_new_ring", "test_new_ring", SH_PH, MARGIN_EACH, 10),
)
MARGIN_FILES = {"training": "margin_known_ring.tsv", "test_new_ring": "margin_new_ring.tsv"}
PARTS = (
    Part("sp_known_ring", "training", ETHYNYL, 14, 6),
    Part("sp_new_ring", "test_new_ring", ETHYNYL, 15, 10),
    Part("shph_new_ring", "test_new_ring", SH_PH, 8, 10),
)


def parent_of(smiles: str, max_heavy: int) -> str | None:
    """The molecule's ring skeleton when it qualifies as a parent, else None."""
    scaffold = MurckoScaffold.GetScaffoldForMol(Chem.MolFromSmiles(smiles))
    if scaffold.GetNumAtoms() == 0 or scaffold.GetNumAtoms() > max_heavy:
        return None
    if any(not a.IsInRing() or a.GetSymbol() not in ALLOWED or a.GetFormalCharge() for a in scaffold.GetAtoms()):
        return None
    text = Chem.MolToSmiles(scaffold)
    return text if len(ring_systems(text)) == 1 else None


def counts(candidate: str, part: Part, systems: dict[str, set[str]]) -> bool:
    """Whether the candidate's size and ring systems fit the part's set."""
    if Chem.MolFromSmiles(candidate).GetNumHeavyAtoms() >= SIZE_FROM:
        return False
    own = set(ring_systems(candidate))
    if part.source_set == "training":
        return own <= systems["training"]
    return own <= systems["test_new_ring"] and not own & (systems["training"] | systems["validation"])


def choose(part: Part, rows: list[dict], taken: set[str]) -> list[dict]:
    """The part's list by the rule in the module's text; the chosen SMILES are added to taken."""
    systems = {name: {s for r in rows if r["set"] == name for s in ring_systems(r["smiles"])}
               for name in ("training", "validation", "test_new_ring")}
    source = [r for r in rows if r["set"] == part.source_set]
    parents = Counter(p for p in (parent_of(r["smiles"], part.max_parent_heavy) for r in source) if p)
    ordered = sorted(parents.items(), key=lambda item: (-item[1], item[0]))
    chosen: list[dict] = []
    while True:
        before = len(chosen)
        for parent, n_source in ordered:
            for alternatives in part.groups:
                found = next(((label, c) for label, group in alternatives for c in derivatives(parent, group)
                              if c not in taken and counts(c, part, systems)), None)
                if found is None:
                    continue
                taken.add(found[1])
                chosen.append({"name": f"supplement-{part.name.replace('_', '-')}-{len(chosen) + 1}", "smiles": found[1],
                               "class": f"supplement {part.name}, {found[0]}; parent {parent} in {n_source} "
                                        f"{part.source_set} molecules",
                               "atoms": str(Chem.AddHs(Chem.MolFromSmiles(found[1])).GetNumAtoms())})
                if len(chosen) == part.wanted:
                    return chosen
        if len(chosen) == before:
            raise SystemExit(f"{part.name}: the rule gives {len(chosen)} molecules, {part.wanted} wanted")


def write(path: Path, chosen: list[dict]) -> None:
    """The list as a tab-separated file, through a temp file; an existing list is not rewritten."""
    if path.exists():
        raise SystemExit(f"{path} exists: a chosen list is not rewritten")
    partial = path.with_name(path.name + ".partial")
    with partial.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, COLUMNS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(chosen)
    os.replace(partial, path)


def main() -> None:
    split, manifest, out = (Path(a) for a in sys.argv[1:4])
    show = "--show" in sys.argv
    with manifest.open(encoding="utf-8", newline="") as handle:
        taken = {canon(r["smiles"]) for r in csv.DictReader(handle) if r["smiles"]}
    rows = read_split(split)
    taken |= {canon(r["smiles"]) for r in rows}
    margin = "--margin" in sys.argv
    per_set: dict[str, list[dict]] = {}
    for part in MARGIN if margin else PARTS:
        chosen = choose(part, rows, taken)
        print(f"== {part.name}: {len(chosen)}")
        for row in chosen:
            print(f"{row['smiles']:<28} {row['atoms']:>3} atoms  {row['class']}")
        if margin:
            per_set.setdefault(part.source_set, []).extend(chosen)
        elif not show:
            write(out / f"{part.name}.tsv", chosen)
    if margin and not show:
        for source_set, chosen in per_set.items():
            write(out / MARGIN_FILES[source_set], chosen)


if __name__ == "__main__":
    main()
