"""The two run specs of the new split's DFT (TASKS 448), derived from the spec of the second list batch.

    python make_runspecs.py <hours split1> <hours split2>     (from plans/05_delta-probed-ir-pipeline)
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

PLAN = Path(__file__).parents[3]
SPECS = PLAN / "probes" / "runspecs"
TEMPLATE = SPECS / "list_quota_dft354.json"
DEST = "/root/split"


def spec(host: str, hours: int) -> dict:
    tag = "SP" + host[-1]
    made = json.loads(TEMPLATE.read_text(encoding="utf-8"))
    made.update(
        name=f"split_dft_{host}",
        purpose=("TASKS 448 (the user, 20 Dec 2026: all three groups; two servers, the account's limit): the DFT of this host's half of the 270 "
                 "candidates for the new split's gaps - new oxygen and sulfur ring systems with children, children for the ring "
                 "systems of one to four molecules, rigid molecules of 25 to 30 heavy atoms - psi4 1.11 deck v1 optimisation, "
                 "then analytic B3LYP/ωB97X labels (pyscf 2.15.1). Batch probes/results_m1/split_dft_2026-12-20/" + host +
                 ", built by probes/results_m1/split_dft_build_2026-12-20/build_batches.py from "
                 "probes/results_m1/split_design_2026-12-20/candidates.tsv. No new library call: the same runner, workers and "
                 "label call as list_pending_dft354."),
        host=host, workdir=DEST,
        command=(f"CODE={DEST}/modules/05_support_predictor/corpus LANES=4 THREADS=8 CAP_MB=24576 LABEL_ARGS='--max-memory 16000' "
                 f"bash probes/labels_batch_ccx53.sh {DEST} {tag} {DEST}/ids.txt '^#'"),
        sources=[{"local": "probes/labels_batch_ccx53.sh", "remote": f"{DEST}/probes/labels_batch_ccx53.sh"}],
        marker_regex=f"^=== \\({tag}\\) .*(STOPPED|failed)|Traceback|KILLED",
        end_regex=f"^=== \\({tag}\\) all done: 0 failures",
    )
    made["estimate"] = {"hours": hours, "basis": (
        "the price model of probes/results_m1/anchor_ideal_2026-11-29/dft_price/dft_price.txt (seconds = e^-1.90 · atoms^3.54 "
        "per lane) on this host's molecules, four lanes; an extrapolation above its 30 atoms (a 49-atom molecule about 40 "
        "lane-hours); the molecules' own logs are the heartbeat between label lines")}
    return made


def main() -> None:
    for host, hours in zip(("split1", "split2"), sys.argv[1:3], strict=True):
        path = SPECS / f"split_dft_{host}.json"
        temp = path.with_name(path.name + ".tmp")
        temp.write_text(json.dumps(spec(host, int(hours)), indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        os.replace(temp, path)
        print(path.name)


if __name__ == "__main__":
    main()
