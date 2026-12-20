"""TASKS 426, review finding 1: how far does the symmetry average move each corpus molecule (largest atom displacement, bohr)?
Read with the trainer's m05/molecular_symmetry.py at SYMMETRIZE_TOL_BOHR, to see whether a bound `moved <= tol` would refuse any.
    python moved_scan.py <plan folder> <m05 folder> <out.json>
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

PLAN, M05, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
sys.path.insert(0, str(M05))
import molecular_symmetry as MS  # noqa: E402


def main() -> int:
    t0 = time.time()
    rows = []
    for geo in sorted((PLAN / "modules/05_support_predictor/corpus/molecules").glob("*/geometry.json")):
        g = json.loads(geo.read_text(encoding="utf-8"))
        x = np.asarray(g["coords_bohr"], float).reshape(-1, 3)
        averaged, maps = MS.symmetrized_geometry(g["symbols"], x)
        rows.append((geo.parent.name, len(maps), float(np.abs(averaged - x).max())))
    moved = np.array([r[2] for r in rows])
    with_maps = [r for r in rows if r[1] > 2]  # more than a planar molecule's identity and its mirror
    record = {
        "tol_bohr": MS.SYMMETRIZE_TOL_BOHR, "molecules": len(rows), "with_more_than_two_maps": len(with_maps),
        "moved_max_bohr": float(moved.max()), "moved_p99_bohr": float(np.quantile(moved, 0.99)),
        "over_tol": [r for r in rows if r[2] > MS.SYMMETRIZE_TOL_BOHR],
        "over_half_tol": len([r for r in rows if r[2] > MS.SYMMETRIZE_TOL_BOHR / 2]),
        "largest_five": sorted(rows, key=lambda r: -r[2])[:5], "seconds": round(time.time() - t0),
    }
    tmp = OUT.with_name(OUT.name + ".tmp")
    tmp.write_text(json.dumps(record, indent=1), encoding="utf-8")
    tmp.replace(OUT)
    print(json.dumps({k: v for k, v in record.items() if k != "over_tol"}), "over tol:", len(record["over_tol"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
