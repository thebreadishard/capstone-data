"""TASKS 426: is every set of symmetry permutations aromir finds on a corpus molecule closed under composition?

Runs aromir.symmetry.distance_symmetries (the release's tolerance) on every corpus geometry, centred as symmetrized_geometry
centres it, and lists the molecules whose set is not a group: a composition s[t] that is not in the set.
    python closure_check.py <corpus molecules folder> <out.json>
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
from aromir import symmetry


def not_closed(perms: list[np.ndarray]) -> list[tuple[int, int]]:
    keys = {p.tobytes() for p in perms}
    return [(i, j) for i, s in enumerate(perms) for j, t in enumerate(perms) if s[t].tobytes() not in keys]


def main() -> int:
    folder, out = Path(sys.argv[1]), Path(sys.argv[2])
    t0 = time.time()
    counts = {"molecules": 0, "with_symmetry": 0, "not_closed": 0, "errors": 0}
    bad, errors = [], []
    for geo in sorted(folder.glob("*/geometry.json")):
        g = json.loads(geo.read_text(encoding="utf-8"))
        symbols = tuple(s.capitalize() for s in g["symbols"])
        x = np.asarray(g["coords_bohr"], float).reshape(-1, 3)
        y = x - x.mean(axis=0)
        counts["molecules"] += 1
        try:
            perms = symmetry.distance_symmetries(symbols, y, symmetry.SYMMETRIZE_TOL_BOHR)
        except symmetry.SymmetryError as e:
            counts["errors"] += 1
            errors.append({"id": geo.parent.name, "error": str(e)})
            continue
        if len(perms) > 1:
            counts["with_symmetry"] += 1
        missing = not_closed(perms)
        if missing:
            counts["not_closed"] += 1
            bad.append({"id": geo.parent.name, "n_perms": len(perms), "missing_products": len(missing)})
    record = {"tol_bohr": symmetry.SYMMETRIZE_TOL_BOHR, **counts, "seconds": round(time.time() - t0), "not_closed_molecules": bad,
              "errors": errors[:20]}
    tmp = out.with_name(out.name + ".tmp")
    tmp.write_text(json.dumps(record, indent=1), encoding="utf-8")
    tmp.replace(out)
    print(json.dumps({k: v for k, v in record.items() if k not in ("not_closed_molecules", "errors")}))
    print("not closed:", bad[:10])
    return 0


if __name__ == "__main__":
    sys.exit(main())
