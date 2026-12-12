"""TASKS 389: the gate's molecules — number of maps and largest move per tolerance (does 3e-3 find the same group as 1e-2?)."""
import json
import sys
from pathlib import Path

import numpy as np

PLAN = Path(sys.argv[1])
sys.path.insert(0, str(PLAN / "modules" / "05_support_predictor" / "m05"))
import molecular_symmetry as MS  # noqa: E402

for d in sorted(p for p in (PLAN / "tests" / "data" / "order_invariance_corpus").rglob("geometry.json")):
    g = json.loads(d.read_text(encoding="utf-8"))
    x = np.asarray(g["coords_bohr"], float)
    out = []
    for tol in (1e-3, 2e-3, 3e-3, 1e-2):
        y, maps = MS.symmetrized_geometry(list(g["symbols"]), x, tol)
        out.append(f"{tol:g}: {len(maps):2d} maps, moved {np.abs(y - x).max():.1e}")
    print(f"{d.parent.name[:24]:24s}", " | ".join(out))
