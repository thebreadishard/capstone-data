"""The candidates of the new split as two servers' batches of optimisation jobs (TASKS 448, 20 Dec 2026).

The 270 molecules of ../split_design_2026-12-20/candidates.tsv are dealt over the hosts by price, the dearest molecule to the
host with the least work so far. Per host the pending manifest rows go through build_pending_jobs.py and the new children
through probes/list_new_molecules_jobs.py (layer L), and quota_batch.py merges the two, largest first. A host's batch that
exists is refused by those tools.

    python build_batches.py <out folder>        (from plans/05_delta-probed-ir-pipeline)
"""

from __future__ import annotations

import csv
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
PLAN = HERE.parents[2]
CANDIDATES = HERE.parent / "split_design_2026-12-20" / "candidates.tsv"
PENDING_BUILDER = HERE.parent / "list_pending_dft_build_2026-12-20" / "build_pending_jobs.py"
MERGER = HERE.parent / "list_pending_dft_build_2026-12-20" / "quota_batch.py"
NEW_BUILDER = PLAN / "probes" / "list_new_molecules_jobs.py"
HOSTS = ("split1", "split2")
SERVER_ROOT = "/root/split/molecules"
THREADS, MEMORY_GB = 8, 16
HEADER = "# candidates for the new split (TASKS 448, 20 Dec 2026), largest first"


def dealt() -> dict[str, list[dict]]:
    """The candidates per host, the dearest first to the host with the least lane-hours."""
    with CANDIDATES.open(encoding="utf-8", newline="") as handle:
        rows = sorted(csv.DictReader(handle, delimiter="\t"), key=lambda r: (-float(r["lane_hours"]), r["smiles"]))
    hosts: dict[str, list[dict]] = {host: [] for host in HOSTS}
    load = dict.fromkeys(HOSTS, 0.0)
    for row in rows:
        host = min(HOSTS, key=lambda h: (load[h], h))
        hosts[host].append(row)
        load[host] += float(row["lane_hours"])
    return hosts


def write(path: Path, text: str) -> None:
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(text, encoding="utf-8", newline="\n")
    os.replace(temp, path)


def run(*args: str | Path) -> None:
    done = subprocess.run([sys.executable, "-X", "utf8", *map(str, args)], cwd=PLAN, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise SystemExit(f"{args[0]} failed:\n{done.stdout[-2000:]}\n{done.stderr[-2000:]}")
    print(done.stdout.strip().splitlines()[-1])


def build(host: str, rows: list[dict], out: Path) -> None:
    """One host's batch at <out>/<host>: the pending rows, the new children, merged."""
    pending = [r for r in rows if r["id"]]
    new = [r for r in rows if not r["id"]]
    ids_file, list_file = out / f"{host}_pending_ids.txt", out / f"{host}_new.tsv"
    write(ids_file, "".join(f"{r['id']}\n" for r in sorted(pending, key=lambda r: (-int(r["atoms"]), r["id"]))))
    write(list_file, "name\tsmiles\tclass\tatoms\n" + "".join(
        f"{host} child {n:03d} {r['name']}\t{r['smiles']}\t{r['kind']}\t{r['atoms']}\n" for n, r in enumerate(new, 1)))
    run(PENDING_BUILDER, ids_file, host, SERVER_ROOT, out / f"{host}_pending")
    run(NEW_BUILDER, "--list", list_file, "--host", host, "--server-root", SERVER_ROOT, "--threads", str(THREADS),
        "--memory-gb", str(MEMORY_GB), "--out", out / f"{host}_new")
    batch = out / f"{host}_pending" / host
    run(MERGER, "merge", batch, out / f"{host}_new" / host)
    ids = [line for line in (batch / "ids.txt").read_text(encoding="utf-8").splitlines() if line and not line.startswith("#")]
    if len(ids) != len(rows):
        raise SystemExit(f"{host}: {len(ids)} jobs for {len(rows)} candidates")
    write(batch / "ids.txt", HEADER + "\n" + "\n".join(ids) + "\n")
    os.replace(batch, out / host)


def main() -> None:
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    for host, rows in dealt().items():
        if (out / host).exists():
            raise SystemExit(f"{out / host} exists")
        hours = sum(float(r["lane_hours"]) for r in rows)
        print(f"{host}: {len(rows)} molecules, {hours:,.0f} lane-hours = {hours / 4 / 24:.1f} days on four lanes, "
              f"atoms {min(int(r['atoms']) for r in rows)}-{max(int(r['atoms']) for r in rows)}")
        build(host, rows, out)


if __name__ == "__main__":
    main()
