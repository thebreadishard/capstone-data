"""TASKS 218/428: aromir's soft-mode repair, with every imaginary mode measured, on the two gate molecules whose stored analytic
B3LYP Hessian has an imaginary mode beyond 20 cm-1. Stored corpus geometry and Hessian in, the lowest modes before and after out.

    PYTHONPATH=<aromir>/src python measure_gate_pair.py <corpus molecules folder> <out.json> [threads]
"""
import io
import json
import sys
import time
from pathlib import Path

import numpy as np
from aromir import repair, vibrations
from aromir.dft import Resources
from aromir.molecule import Geometry

GATE_PAIR = {"A_014f8519af": "diphenylacetylene", "A_78896cfe24": "9-methylanthracene"}


def measured(folder: Path, threads: int) -> dict:
    """One molecule's record: the six lowest modes before and after, and what the repair says it did."""
    stored = json.loads((folder / "geometry.json").read_text(encoding="utf-8"))
    geometry = Geometry(tuple(s.capitalize() for s in stored["symbols"]), np.asarray(stored["coords_bohr"], dtype=float))
    with np.load(folder / "hessian_b3lyp_analytic.npz") as arrays:
        hessian = np.asarray(arrays["H_raw"], dtype=float)
    before = vibrations.vibrational_modes(hessian, geometry).wavenumbers
    start = time.time()
    repaired, record = repair.repair(geometry, hessian, Resources(threads=threads), io.StringIO())
    after = vibrations.vibrational_modes(repaired, geometry).wavenumbers
    return {"n_atoms": len(stored["symbols"]), "lowest_before_cm": [round(float(x), 2) for x in before[:6]],
            "lowest_after_cm": [round(float(x), 2) for x in after[:6]],
            "n_directions": None if record is None else record.n_directions,
            "largest_change_cm": None if record is None else round(record.largest_change_cm, 2),
            "seconds": round(time.time() - start, 1)}


def main() -> int:
    molecules, out = Path(sys.argv[1]), Path(sys.argv[2])
    threads = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    results = {}
    for mol_id, name in GATE_PAIR.items():
        results[mol_id] = {"name": name} | measured(molecules / mol_id, threads)
        print(mol_id, json.dumps(results[mol_id]), flush=True)
        tmp = out.with_suffix(".tmp")
        tmp.write_text(json.dumps(results, indent=1), encoding="utf-8")
        tmp.replace(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
