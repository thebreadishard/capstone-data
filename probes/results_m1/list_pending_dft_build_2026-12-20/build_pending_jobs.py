"""The job files of the list's 354 pending corpus molecules for one server (TASKS 343, 20 Dec 2026).

`probes/corpus_opt_jobs.py`'s command keeps to the old anchor plan's domain (ring atoms C or N only) and refuses 96 of the
list's molecules (oxygen, sulfur in a ring). This builds the same jobs with its own functions (`opt_job` through
`write_batches`) from the manifest rows themselves, in the id file's order (largest first, the label runner's order).

    python build_pending_jobs.py <ids file> <host> <server root> <out folder>
"""
import csv
import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path

PLAN = Path(r"C:\Users\thebr\Documents\CapstonePlan\plans\05_delta-probed-ir-pipeline")
sys.path.insert(0, str(PLAN / "probes"))
import anchor_plan as A  # noqa: E402
import corpus_opt_jobs as J  # noqa: E402
from rdkit import Chem  # noqa: E402


@dataclass(frozen=True)
class Item:
    mol_id: str
    n_atoms: int


def main() -> None:
    ids_file, host, server_root, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4])
    if not server_root.startswith("/"):
        raise SystemExit(f"server root {server_root!r} is not absolute")
    if out.exists():
        raise SystemExit(f"{out} exists")
    ids = J.read_ids(ids_file)
    with A.MANIFEST.open(encoding="utf-8", newline="") as handle:
        rows = {r["id"]: r for r in csv.DictReader(handle)}
    missing = [i for i in ids if i not in rows]
    done = [i for i in ids if i in rows and rows[i]["status"] == "done"]
    halogen = [i for i in ids if i in rows and any(x in rows[i]["smiles"] for x in ("F", "Cl", "Br", "I"))]
    if missing or done or halogen:
        raise SystemExit(f"not in the manifest: {missing}; already done: {done}; with a halogen: {halogen}")
    items = [Item(i, Chem.AddHs(Chem.MolFromSmiles(rows[i]["smiles"])).GetNumAtoms()) for i in ids]
    deck = dict(json.loads(J.DECK.read_text(encoding="utf-8")), threads=8, memory_gb=16)
    staging = out.with_name(out.name + ".partial")
    J.write_batches(staging, {host: items}, rows, deck, server_root, ids_file.name)
    os.replace(staging, out)
    sizes = [item.n_atoms for item in items]
    print(f"{len(items)} jobs for {host}; atoms {min(sizes)}-{max(sizes)}; first {items[0].mol_id}, last {items[-1].mol_id}")


main()
