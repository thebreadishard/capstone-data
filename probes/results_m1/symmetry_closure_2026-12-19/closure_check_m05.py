"""TASKS 426, the trainer's side: is every set of permutations m05/molecular_symmetry.py finds on a corpus molecule closed under
composition? At the averaging tolerance (SYMMETRIZE_TOL_BOHR) and at the gate's image tolerance (IMAGE_TOL_BOHR).
    python closure_check_m05.py <plan folder> <out.json>
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

PLAN = Path(sys.argv[1])
sys.path.insert(0, str(PLAN / "modules" / "05_support_predictor" / "m05"))
import molecular_symmetry as MS  # noqa: E402


def not_closed(perms: list[np.ndarray]) -> int:
    keys = {p.tobytes() for p in perms}
    return sum(s[t].tobytes() not in keys for s in perms for t in perms)


def main() -> int:
    out = Path(sys.argv[2])
    t0 = time.time()
    record = {}
    for name, tol in (("symmetrize", MS.SYMMETRIZE_TOL_BOHR), ("image", MS.IMAGE_TOL_BOHR)):
        counts = {"tol_bohr": tol, "molecules": 0, "with_symmetry": 0, "not_closed": 0, "errors": 0, "not_closed_molecules": []}
        for geo in sorted((PLAN / "modules/05_support_predictor/corpus/molecules").glob("*/geometry.json")):
            g = json.loads(geo.read_text(encoding="utf-8"))
            x = np.asarray(g["coords_bohr"], float).reshape(-1, 3)
            counts["molecules"] += 1
            try:
                perms = MS.distance_symmetries(g["symbols"], x - x.mean(axis=0), tol)
            except Exception as e:  # noqa: BLE001  a scan: every failure is counted and named, none stops it
                counts["errors"] += 1
                counts.setdefault("error_examples", []).append(f"{geo.parent.name}: {type(e).__name__}: {e}"[:200])
                continue
            counts["with_symmetry"] += len(perms) > 1
            if missing := not_closed(perms):
                counts["not_closed"] += 1
                counts["not_closed_molecules"].append({"id": geo.parent.name, "n_perms": len(perms), "missing_products": missing})
        record[name] = counts
    record["seconds"] = round(time.time() - t0)
    tmp = out.with_name(out.name + ".tmp")
    tmp.write_text(json.dumps(record, indent=1), encoding="utf-8")
    tmp.replace(out)
    for name in ("symmetrize", "image"):
        r = record[name]
        print(name, {k: r[k] for k in ("tol_bohr", "molecules", "with_symmetry", "not_closed", "errors")}, r["not_closed_molecules"][:5])
    return 0


if __name__ == "__main__":
    sys.exit(main())
