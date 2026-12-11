"""How symmetric are the stored data? Per gate molecule: the largest distance asymmetry of the stored geometry under its symmetries
(bohr) and the low-level Hessian's relative asymmetry ||P H Pᵀ - H|| / ||H|| under the same maps (P the 3n×3n map of (s, R))."""
import json
import sys
from pathlib import Path

import numpy as np

MAIN = Path(r"C:\Users\thebr\Documents\CapstonePlan\plans\05_delta-probed-ir-pipeline")
sys.path.insert(0, str(MAIN / "probes"))
import invariance_gate as G  # noqa: E402

CORPUS = MAIN / "modules" / "05_support_predictor" / "corpus" / "molecules"
for mol_id, name in G.MOLECULES.items():
    g = json.loads((CORPUS / mol_id / "geometry.json").read_text(encoding="utf-8"))
    sym, x = list(g["symbols"]), np.asarray(g["coords_bohr"], float)
    with np.load(CORPUS / mol_id / G.P.RI.LOW_HESSIAN) as z:
        H = np.asarray(z["H_projected"], float)
    n = len(x)
    D = np.linalg.norm(x[:, None] - x[None], axis=-1)
    geo, hes = 0.0, 0.0
    for s, R in G.symmetry_images(sym, x):
        geo = max(geo, float(np.abs(D - D[np.ix_(s, s)]).max()))
        idx = (3 * s[:, None] + np.arange(3)[None, :]).ravel()
        big = np.kron(np.eye(n), R)
        Hs = big.T @ H[np.ix_(idx, idx)] @ big       # H in the image's labels, turned back
        hes = max(hes, float(np.linalg.norm(Hs - H) / np.linalg.norm(H)))
    print(f"{name[:24]:24s} geometry asymmetry {geo:.1e} bohr | Hessian asymmetry {hes:.1e}")
