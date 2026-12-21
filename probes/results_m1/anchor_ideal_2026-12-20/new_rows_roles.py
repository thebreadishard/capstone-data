"""The roles of list_roles.py for the manifest rows the proof's second arm would add (TASKS 448): every neutral row
without fluorine or chlorine that is computed or being computed (the two server batches, the corpus folders) and that
v1.8's symmetrized corpus does not hold. Writes the ids the second arm must not train on.

    python new_rows_roles.py        (from plans/05_delta-probed-ir-pipeline)
"""

from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

from rdkit import Chem

sys.path.insert(0, str(Path(__file__).parent))
import list_roles as lr

SYMMETRIZED = lr.MODULE / "corpus" / "molecules_symmetrized"
CATION_LAYER = "P3c"
BATCHES = (Path("probes/results_m1/list_pending_dft_2026-12-20/dft354/molecules"),
           Path("probes/results_m1/list_quota_dft_2026-12-20/dft354/molecules"), lr.MODULE / "corpus" / "molecules")
OUT = lr.HERE / "new_rows_roles.tsv"


def main() -> None:
    skeletons = {name: lr.ring_systems(lr.molecule(s))[0] for name, s in lr.TEST_RINGS.items()}
    tests = lr.test_structures()
    with lr.MANIFEST.open(encoding="utf-8", newline="") as handle:
        computed = {p.name for batch in BATCHES for p in batch.iterdir() if p.is_dir()}
        rows = [r for r in csv.DictReader(handle)
                if r["id"] in computed and r["layer"] != CATION_LAYER and not (SYMMETRIZED / r["id"]).is_dir()]
    lines = ["id\tlayer\tname\tstatus\trole\tring\tsmiles"]
    counts: Counter = Counter()
    for row in rows:
        mol = lr.molecule(row["smiles"])
        if any(atom.GetSymbol() in ("F", "Cl") for atom in mol.GetAtoms()):
            counts["holds F or Cl (out)"] += 1
            continue
        role, ring = lr.ring_role(mol, skeletons)
        role = tests.get(Chem.MolToSmiles(mol), role)
        counts[role] += 1
        if role != "train":
            print(f"{role:20s} {row['id']:16s} {row['layer']:4s} {row['status']:8s} {row['name']}  {row['smiles']}")
        lines.append("\t".join([row["id"], row["layer"], row["name"], row["status"], role, ring, row["smiles"]]))
    lr.write_text(OUT, "\n".join(lines) + "\n")
    print(f"{len(rows)} manifest rows computed or being computed outside v1.8's corpus (cation layer left out): {dict(counts)}")


if __name__ == "__main__":
    main()
