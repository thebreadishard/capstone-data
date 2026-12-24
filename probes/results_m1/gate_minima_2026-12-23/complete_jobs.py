"""TASKS 428: the two restart jobs written from old corpus folders get what the batch runner's jobs carry — "hessians": false
(the worker optimises only; the analytic labels follow), this run's threads and memory, and the manifest's name and SMILES as source.

    python complete_jobs.py <batch folder> <manifest.csv>
"""
import csv
import json
import os
import sys
from pathlib import Path

THREADS, MEMORY_GB = 8, 6


def main() -> int:
    batch, manifest = Path(sys.argv[1]), Path(sys.argv[2])
    with manifest.open(newline="", encoding="utf-8") as f:
        rows = {r["id"]: r for r in csv.DictReader(f)}
    for folder in sorted((batch / "molecules").iterdir()):
        path = folder / "job.json"
        job = json.loads(path.read_text(encoding="utf-8"))
        row = rows[job["id"]]
        job["hessians"] = False
        job["deck"] = dict(job["deck"], threads=THREADS, memory_gb=MEMORY_GB)
        job["source"] = {"name": row["name"], "smiles": row["smiles"]} | job["source"]
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(job, indent=1), encoding="utf-8")
        os.replace(tmp, path)
        print(job["id"], row["name"], row["smiles"], "hessians", job["hessians"], "restart from", job["source"]["restart_from"]["imaginary_cm"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
