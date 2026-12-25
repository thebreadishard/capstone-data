"""TASKS 428: diphenylacetylene's restart job again, with psi4's tight optimisation criteria, and the run spec that launches it.

The restart of 23 Dec stopped at its third step: the forces were below psi4's default criteria while the molecule still stood on
the flat part of the ring torsion (lowest B3LYP mode -20.1 cm-1). Same displaced start geometry, `opt_options` as the worker reads
them (psi4_worker.py, the retry pass of 20 Sep 2026).
"""
from __future__ import annotations

import json
import os
from pathlib import Path

PLAN = Path(__file__).resolve().parents[3]
MOLECULE = "A_014f8519af"
OLD_BATCH = "gate_minima_2026-12-23"
NEW_BATCH = "gate_minima_2026-12-24"
OPT_OPTIONS = {"g_convergence": "gau_tight", "geom_maxiter": 150}


def write_json(path: Path, record: dict) -> None:
    """Write through a temp file moved over the target."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    with open(temp, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(record, handle, indent=1)
        handle.write("\n")
    os.replace(temp, path)


def tight_job() -> dict:
    """The job of 23 Dec with the tight criteria and its own output folder."""
    source = PLAN / "probes" / "results_m1" / OLD_BATCH / "plus" / "molecules" / MOLECULE / "job.json"
    job = json.loads(source.read_text(encoding="utf-8"))
    if OLD_BATCH + "/plus" not in job["out_dir"]:
        raise SystemExit(f"{source}: out_dir {job['out_dir']} is not the batch folder of 23 Dec")
    job["out_dir"] = job["out_dir"].replace(OLD_BATCH + "/plus", NEW_BATCH + "/tight")
    job["opt_options"] = OPT_OPTIONS
    return job


def tight_spec() -> dict:
    """The run spec of 23 Dec for the one molecule, its batch folder and its tag."""
    source = PLAN / "probes" / "runspecs" / "gate_minima_laptop.json"
    text = source.read_text(encoding="utf-8").replace(OLD_BATCH, NEW_BATCH).replace("GMIN", "GTIGHT").replace("$B/plus", "$B/tight")
    spec = json.loads(text)
    spec["name"] = "gate_minima_tight_laptop"
    spec["purpose"] = (
        "TASKS 428 (the user, 24 Dec 2026: 'Start nu'): diphenylacetylene A_014f8519af through the DFT step once more. The restart "
        "of 23 Dec (gate_minima_laptop) stopped at its third optimisation step with the lowest B3LYP mode still at -20.1 cm-1: the "
        "forces were below psi4's default criteria on the flat ring torsion. Same displaced start geometry, now with opt_options "
        "g_convergence gau_tight and geom_maxiter 150 (psi4_worker.py reads them); then the analytic B3LYP and wB97X Hessians "
        "(analytic_hessians.py), by labels_batch_ccx53.sh. The result stays in its batch folder; the corpus folder is not touched. "
        "In WSL, capped by probes/wsl_capped.sh."
    )
    spec["progress"]["heartbeat_glob"] = "tight/molecules/*/*"
    spec["estimate"] = {"hours": 5.0, "basis": "the labels of this molecule took 3.5 h on 23 Dec; the optimisation took 13 s a step "
                                               "then, and tight criteria on a flat torsion may need some tens of steps"}
    return spec


def main() -> None:
    batch = PLAN / "probes" / "results_m1" / NEW_BATCH / "tight"
    job_path = batch / "molecules" / MOLECULE / "job.json"
    if job_path.exists():
        raise SystemExit(f"{job_path} exists: this batch was already staged")
    write_json(job_path, tight_job())
    (batch / "ids.txt").write_text("# diphenylacetylene again with tight optimisation criteria (TASKS 428)\n" + MOLECULE + "\n", encoding="utf-8", newline="\n")
    write_json(PLAN / "probes" / "runspecs" / "gate_minima_tight_laptop.json", tight_spec())
    print(f"staged {job_path} and the run spec gate_minima_tight_laptop")


if __name__ == "__main__":
    main()
