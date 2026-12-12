"""How far did symmetrization move the corpus's atoms? The distribution of the largest move per folder, and the largest cases with their
map count, planarity and the stored Hessian's relative change."""
import json
import os
import sys
from pathlib import Path

import numpy as np

root = Path(sys.argv[1])
rows = []
for e in os.scandir(root):
    g = json.loads((Path(e.path) / "geometry.json").read_text(encoding="utf-8"))
    rec = g["symmetrized"]
    rows.append((rec["moved_bohr"], e.name, rec["maps"], rec["planar"], len(g["symbols"])))
moves = np.array([r[0] for r in rows])
for edge in (1e-5, 1e-4, 1e-3, 3e-3, 5e-3):
    print(f"moved > {edge:.0e} bohr: {(moves > edge).sum()} of {len(moves)}")
src = root.parent / "molecules"
for moved, name, maps, planar, n in sorted(rows, reverse=True)[:8]:
    f = next((f for f in ("hessian_b3lyp_analytic.npz", "hessian_b3lyp.npz") if (src / name / f).exists()), None)
    if f is None:
        print(name, "no Hessian"); continue
    with np.load(root / name / f) as a, np.load(src / name / f) as b:
        dh = float(np.linalg.norm(a["H_projected"] - b["H_projected"]) / np.linalg.norm(b["H_projected"]))
    print(f"{name} moved {moved:.1e} maps {maps} planar {planar} atoms {n} H change {dh:.1e}")
