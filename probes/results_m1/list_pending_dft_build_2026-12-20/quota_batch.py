"""The second server batch (TASKS 306, 20 Dec 2026): the list's molecules of 20 Dec that neither DFT run holds.

    python quota_batch.py owed <out tsv>                 the list's 'not in corpus' rows that the list of 29 Nov did not owe
    python quota_batch.py merge <batch> <other batch>    move the other batch's jobs into the first, ids largest first
"""
import csv
import json
import shutil
import sys
from pathlib import Path

PLAN = Path(r"C:\Users\thebr\Documents\CapstonePlan\plans\05_delta-probed-ir-pipeline")
NEW_LIST = PLAN / "probes/results_m1/anchor_ideal_2026-12-20/ideal_list.tsv"
OLD_OWED = PLAN / "probes/results_m1/anchor_ideal_2026-11-29/dft_owed/dft_owed_new.tsv"


def read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def owed(out: Path) -> None:
    held = {row["name"] for row in read(OLD_OWED)}
    rows = [r for r in read(NEW_LIST) if r["state"] == "not in corpus" and r["name"] not in held]
    lines = ["name\tsmiles\tclass\tatoms"] + [f"{r['name']}\t{r['smiles']}\t{r['class']}\t{r['atoms']}" for r in rows]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(rows)} molecules owed: atoms {min(int(r['atoms']) for r in rows)}-{max(int(r['atoms']) for r in rows)}")


def job_ids(batch: Path) -> list[str]:
    return [line.strip() for line in (batch / "ids.txt").read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")]


def merge(batch: Path, other: Path) -> None:
    for mol_id in job_ids(other):
        if (batch / "molecules" / mol_id).exists():
            continue   # copied by an earlier, interrupted merge
        shutil.copytree(other / "molecules" / mol_id, batch / "molecules" / mol_id)
    ids = sorted((p.name for p in (batch / "molecules").iterdir()),
                 key=lambda i: (-len(json.loads((batch / "molecules" / i / "job.json").read_text(encoding="utf-8"))["xyz_angstrom"]), i))
    text = "# the list of 20 Dec 2026: molecules neither DFT run holds (TASKS 306), largest first\n" + "\n".join(ids) + "\n"
    temp = batch / "ids.txt.partial"
    temp.write_text(text, encoding="utf-8", newline="\n")
    temp.replace(batch / "ids.txt")
    print(f"{len(ids)} jobs in {batch}")


if sys.argv[1] == "owed":
    owed(Path(sys.argv[2]))
elif sys.argv[1] == "merge":
    merge(Path(sys.argv[2]), Path(sys.argv[3]))
else:
    raise SystemExit(__doc__)
