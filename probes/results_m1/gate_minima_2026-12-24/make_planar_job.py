"""TASKS 428: diphenylacetylene's restart from a planar start geometry, and the run spec that launches it.

The two restarts so far began with the rings 76 degrees apart and ended there (lowest B3LYP mode -20.6 cm-1 with tight criteria):
the ring torsion is flat to 1e-9 Eh between the steps, so the optimiser does not turn the rings. Here the second ring of the tight
run's optimised geometry is turned about the molecule's long axis until the rings are coplanar, the form the molecule has.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np

PLAN = Path(__file__).resolve().parents[3]
MOLECULE = "A_014f8519af"
BATCH = "gate_minima_2026-12-24"
BOHR = 0.529177210903
FIRST_RING = list(range(2, 8))
SECOND_RING = list(range(8, 14))
SECOND_RING_HYDROGENS = list(range(19, 24))
COPLANAR_WITHIN_DEGREES = 0.5


def write_json(path: Path, record: dict) -> None:
    """Write through a temp file moved over the target."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    with open(temp, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(record, handle, indent=1)
        handle.write("\n")
    os.replace(temp, path)


def normal(coords: np.ndarray, ring: list[int]) -> np.ndarray:
    """The unit normal of the best plane through a ring."""
    atoms = coords[ring]
    return np.linalg.svd(atoms - atoms.mean(axis=0))[2][2]


def twist(coords: np.ndarray) -> float:
    """The angle in degrees between the two ring planes."""
    return float(np.degrees(np.arccos(min(1.0, abs(float(normal(coords, FIRST_RING) @ normal(coords, SECOND_RING)))))))


def turned(coords: np.ndarray, angle: float) -> np.ndarray:
    """The geometry with the second ring and its hydrogens turned by an angle about the axis through the two ring centres."""
    origin = coords[FIRST_RING].mean(axis=0)
    axis = coords[SECOND_RING].mean(axis=0) - origin
    axis /= np.linalg.norm(axis)
    moved = coords.copy()
    for atom in SECOND_RING + SECOND_RING_HYDROGENS:
        r = coords[atom] - origin
        moved[atom] = origin + r * np.cos(angle) + np.cross(axis, r) * np.sin(angle) + axis * (axis @ r) * (1 - np.cos(angle))
    return moved


def planar_job() -> dict:
    """The tight job with a coplanar start geometry and its own output folder."""
    folder = PLAN / "probes" / "results_m1" / BATCH / "tight" / "molecules" / MOLECULE
    job = json.loads((folder / "job.json").read_text(encoding="utf-8"))
    stored = json.loads((folder / "geometry.json").read_text(encoding="utf-8"))
    symbols = [row[0] for row in job["xyz_angstrom"]]
    if stored["symbols"] != symbols:
        raise SystemExit("the optimised geometry's atom order is not the job's")
    coords = np.array(stored["coords_bohr"], float) * BOHR
    angle = np.radians(twist(coords))
    best = min((turned(coords, sign * angle) for sign in (1.0, -1.0)), key=twist)
    if twist(best) > COPLANAR_WITHIN_DEGREES:
        raise SystemExit(f"the rings are still {twist(best):.1f} degrees apart after the turn")
    job["xyz_angstrom"] = [[symbol, *map(float, row)] for symbol, row in zip(symbols, best, strict=True)]
    job["out_dir"] = job["out_dir"].replace(BATCH + "/tight", BATCH + "/planar")
    job["source"]["restart_from"] = {
        "batch_folder": str(folder).replace("\\", "/"),
        "functional": "b3lyp",
        "imaginary_cm": -20.6,
        "rings_turned_from_degrees": round(float(np.degrees(angle)), 1),
        "rings_turned_to_degrees": round(twist(best), 2),
    }
    return job


def planar_spec() -> dict:
    """The tight run's spec for the planar batch folder and its tag."""
    source = PLAN / "probes" / "runspecs" / "gate_minima_tight_laptop.json"
    text = source.read_text(encoding="utf-8").replace("GTIGHT", "GPLAN").replace("$B/tight", "$B/planar")
    spec = json.loads(text)
    spec["name"] = "gate_minima_planar_laptop"
    spec["purpose"] = (
        "TASKS 428 (the user, 24 Dec 2026: 'Stop nu, en verdraai nu'): diphenylacetylene A_014f8519af through the DFT step from a "
        "planar start. Both restarts began with the rings 76 degrees apart and ended there (lowest B3LYP mode -20.6 cm-1 with "
        "gau_tight): the ring torsion is flat to 1e-9 Eh between optimisation steps. Start: the tight run's optimised geometry "
        "with the second ring turned about the long axis until the rings are coplanar (make_planar_job.py); opt_options "
        "g_convergence gau_tight and geom_maxiter 150; then the analytic B3LYP and wB97X Hessians (analytic_hessians.py), by "
        "labels_batch_ccx53.sh. The result stays in its batch folder; the corpus folder is not touched. In WSL, capped by "
        "probes/wsl_capped.sh."
    )
    spec["progress"]["heartbeat_glob"] = "planar/molecules/*/*"
    spec["estimate"] = {"hours": 4.5, "basis": "the tight run of this molecule: optimisation 2 min, the B3LYP Hessian and dipole "
                                               "derivatives 1.9 h; wB97X taken as the same or somewhat more"}
    return spec


def main() -> None:
    batch = PLAN / "probes" / "results_m1" / BATCH / "planar"
    job_path = batch / "molecules" / MOLECULE / "job.json"
    if job_path.exists():
        raise SystemExit(f"{job_path} exists: this batch was already staged")
    job = planar_job()
    write_json(job_path, job)
    (batch / "ids.txt").write_text("# diphenylacetylene from a planar start (TASKS 428)\n" + MOLECULE + "\n", encoding="utf-8", newline="\n")
    write_json(PLAN / "probes" / "runspecs" / "gate_minima_planar_laptop.json", planar_spec())
    print(f"staged {job_path} and the run spec gate_minima_planar_laptop; rings {job['source']['restart_from']}")


if __name__ == "__main__":
    main()
