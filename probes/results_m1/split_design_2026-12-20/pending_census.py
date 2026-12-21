"""What the manifest already holds as candidates nobody computes yet (20 Dec 2026; for the new split's gaps).

Neutral rows without fluorine or chlorine that are neither in the corpus nor in a running batch, under the ring key of
ring_census.py, against the keys of the 1,300 molecules that are computed or coming. Nothing is chosen here.

    python pending_census.py        (from plans/05_delta-probed-ir-pipeline)
"""

from __future__ import annotations

import csv
import os
import sys
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path

from rdkit import Chem

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import ring_census as rc  # noqa: E402  this folder is put on the path first (python -I leaves it out)

SIZE_EDGES = (0, 17, 21, 25, 31, 41, 10**6)


def have_keys() -> dict[str, int]:
    """Molecules per ring key among the computed and coming molecules."""
    with (HERE / "ring_census.tsv").open(encoding="utf-8", newline="") as handle:
        return {row["key"]: int(row["n"]) for row in csv.DictReader(handle, delimiter="\t")}


def pending_rows() -> list[dict]:
    """Every in-scope manifest row that is not computed and not in a running batch."""
    coming = {p.name for batch in rc.COMING for p in batch.iterdir() if p.is_dir()}
    rows = []
    with rc.lr.MANIFEST.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["layer"] == rc.CATION_LAYER or rc.state_of(row["id"], coming) is not None:
                continue
            mol = Chem.MolFromSmiles(row["smiles"])
            if mol is None or any(atom.GetSymbol() in ("F", "Cl") for atom in mol.GetAtoms()):
                continue
            rows.append({"id": row["id"], "layer": row["layer"], "name": row["name"], "smiles": row["smiles"],
                         "key": rc.ring_key(mol), "kind": rc.kind_of(mol), "heavy": mol.GetNumHeavyAtoms(),
                         "elements": "".join(sorted({a.GetSymbol() for a in mol.GetAtoms()}))})
    return rows


def main() -> None:
    have = have_keys()
    rows = pending_rows()
    by_key: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_key[row["key"]].append(row)
    lines = [f"pending in scope: {len(rows)} molecules in {len(by_key)} ring keys; layers {dict(Counter(r['layer'] for r in rows))}",
             f"elements present: {dict(Counter(r['elements'] for r in rows).most_common(12))}"]
    for kind in sorted({r["kind"] for r in rows}):
        keys = {k for k, v in by_key.items() if v[0]["kind"] == kind}
        new = [k for k in keys if k not in have]
        small = [k for k in keys if 0 < have.get(k, 0) <= 4]
        lines.append(f"{kind:12s} {len(keys):5d} keys {sum(len(by_key[k]) for k in keys):6d} molecules | new ring systems "
                     f"{len(new):5d} keys {sum(len(by_key[k]) for k in new):6d} molecules | children for systems that have 1-4: "
                     f"{len(small):3d} keys {sum(len(by_key[k]) for k in small):5d} molecules")
    sizes = Counter()
    for row in rows:
        for low, high in pairwise(SIZE_EDGES):
            if low <= row["heavy"] < high:
                sizes[f"{low}-{high - 1}" if high < 10**6 else f"{low}+"] += 1
    lines.append(f"heavy atoms: {dict(sizes)}")
    table = ["id\tlayer\tname\tkind\theavy\thave_in_key\tkey\tsmiles"]
    table += ["\t".join([r["id"], r["layer"], r["name"], r["kind"], str(r["heavy"]), str(have.get(r["key"], 0)), r["key"], r["smiles"]])
              for r in rows]
    for name, text in (("pending_census.txt", "\n".join(lines) + "\n"), ("pending_census.tsv", "\n".join(table) + "\n")):
        temp = HERE / (name + ".tmp")
        temp.write_text(text, encoding="utf-8", newline="\n")
        os.replace(temp, HERE / name)
    print("\n".join(lines))


if __name__ == "__main__":
    main()
