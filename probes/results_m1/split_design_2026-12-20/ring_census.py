"""Ring systems over every neutral molecule in scope, computed or being computed (20 Dec 2026; for a new split).

A molecule's key is the set of its fused ring systems, each as a plain graph with its elements (bond orders left out), so
biphenyl is 'two benzene rings' and a methyl- and a hydroxy-naphthalene share one key. In scope: no fluorine or chlorine, not
the cation layer. Usable today: a folder in the symmetrized corpus with analytic labels and no imaginary B3LYP mode; the rows
of the running batches are counted as 'coming'. Nothing is chosen here.

    python ring_census.py        (from plans/05_delta-probed-ir-pipeline)
"""

from __future__ import annotations

import csv
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

from rdkit import Chem

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "anchor_ideal_2026-12-20"))
import list_roles as lr  # noqa: E402  the folder beside this one is put on the path first

SYMMETRIZED = lr.MODULE / "corpus" / "molecules_symmetrized"
COMING = (Path("probes/results_m1/list_pending_dft_2026-12-20/dft354/molecules"),
          Path("probes/results_m1/list_quota_dft_2026-12-20/dft354/molecules"), lr.MODULE / "corpus" / "molecules")
CATION_LAYER = "P3c"
ANALYTIC_LABEL = "hessian_wb97x_analytic.npz"
SIZE_BINS = ((1, 1), (2, 4), (5, 11), (12, 30), (31, 10**6))


def state_of(mol_id: str, coming: set[str]) -> str | None:
    """'usable', 'coming', or the reason a computed molecule cannot be used; None for a row nobody computes."""
    folder = SYMMETRIZED / mol_id
    if folder.is_dir():
        if not (folder / ANALYTIC_LABEL).is_file():
            return "no analytic labels"
        result = json.loads((folder / "result.json").read_text(encoding="utf-8"))
        return "usable" if result["n_imaginary_b3lyp"] == 0 else "imaginary low-level mode"
    return "coming" if mol_id in coming else None


def ring_key(mol: Chem.Mol) -> str:
    """The molecule's fused ring systems as one sorted key."""
    return " + ".join(sorted(Chem.MolToSmiles(system) for system in lr.ring_systems(mol)))


def kind_of(mol: Chem.Mol) -> str:
    """The kind of ring atoms: hydrocarbon rings, or the ring heteroatoms present."""
    hetero = sorted({atom.GetSymbol() for atom in mol.GetAtoms() if atom.IsInRing() and atom.GetSymbol() != "C"})
    return "ring " + "".join(hetero) if hetero else "carbon rings"


def collect() -> tuple[dict[str, list[dict]], Counter]:
    """Every molecule in scope under its ring key, and the count of molecules per state."""
    coming = {p.name for batch in COMING for p in batch.iterdir() if p.is_dir()}
    members: dict[str, list[dict]] = defaultdict(list)
    states: Counter = Counter()
    with lr.MANIFEST.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["layer"] == CATION_LAYER:
                continue
            state = state_of(row["id"], coming)
            if state is None:
                continue
            mol = lr.molecule(row["smiles"])
            if any(atom.GetSymbol() in ("F", "Cl") for atom in mol.GetAtoms()):
                states["holds F or Cl (out of scope)"] += 1
                continue
            states[state] += 1
            if state in ("usable", "coming"):
                members[ring_key(mol)].append({"id": row["id"], "layer": row["layer"], "name": row["name"], "state": state,
                                               "kind": kind_of(mol), "heavy": mol.GetNumHeavyAtoms(),
                                               "rings": mol.GetRingInfo().NumRings(), "smiles": row["smiles"]})
    return members, states


def summary(members: dict[str, list[dict]], states: Counter) -> list[str]:
    """The census as lines of text."""
    lines = [f"molecules by state: {dict(states)}"]
    total = sum(len(v) for v in members.values())
    lines.append(f"in the count: {total} molecules (usable + coming) in {len(members)} ring-system keys")
    for low, high in SIZE_BINS:
        keys = [k for k, v in members.items() if low <= len(v) <= high]
        label = f"{low}" if low == high else (f"{low}-{high}" if high < 10**6 else f"{low} or more")
        lines.append(f"  keys with {label:10s} molecules: {len(keys):4d} keys, {sum(len(members[k]) for k in keys):5d} molecules")
    kinds: dict[str, list[str]] = defaultdict(list)
    for key, rows in members.items():
        kinds[rows[0]["kind"]].append(key)
    lines.append("by kind of ring atoms: keys, molecules, keys with 5-30 molecules (and their molecules)")
    for kind, keys in sorted(kinds.items(), key=lambda item: -sum(len(members[k]) for k in item[1])):
        mid = [k for k in keys if 5 <= len(members[k]) <= 30]
        lines.append(f"  {kind:14s} {len(keys):4d} keys {sum(len(members[k]) for k in keys):5d} molecules; "
                     f"{len(mid):3d} keys of 5-30 with {sum(len(members[k]) for k in mid):4d} molecules")
    lines.append("by number of rings: " + str(dict(sorted(Counter(r["rings"] for v in members.values() for r in v).items()))))
    heavy = sorted(r["heavy"] for v in members.values() for r in v)
    lines.append(f"heavy atoms: min {heavy[0]}, median {heavy[len(heavy) // 2]}, 90th percentile {heavy[int(0.9 * len(heavy))]}, max {heavy[-1]}")
    lines.append("the 25 largest keys: molecules (usable/coming), kind, commonest core name, key")
    for key, rows in sorted(members.items(), key=lambda item: -len(item[1]))[:25]:
        core = Counter(r["name"].split("+")[0] for r in rows).most_common(1)[0][0]
        usable = sum(1 for r in rows if r["state"] == "usable")
        lines.append(f"  {len(rows):4d} ({usable}/{len(rows) - usable})  {rows[0]['kind']:13s} {core:28s} {key}")
    return lines


def main() -> None:
    members, states = collect()
    lines = summary(members, states)
    table = ["key\tn\tusable\tcoming\tkind\tcore\tids"]
    for key, rows in sorted(members.items(), key=lambda item: -len(item[1])):
        core = Counter(r["name"].split("+")[0] for r in rows).most_common(1)[0][0]
        usable = sum(1 for r in rows if r["state"] == "usable")
        table.append("\t".join([key, str(len(rows)), str(usable), str(len(rows) - usable), rows[0]["kind"], core,
                                " ".join(r["id"] for r in rows)]))
    for name, text in (("ring_census.txt", "\n".join(lines) + "\n"), ("ring_census.tsv", "\n".join(table) + "\n")):
        temp = HERE / (name + ".tmp")
        temp.write_text(text, encoding="utf-8", newline="\n")
        os.replace(temp, HERE / name)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
