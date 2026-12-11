"""TASKS 388, the decisive test: the molecule symmetrized as a whole — geometry and low-level Hessian averaged over its symmetries — and
the order taken from it. v1.6 seed 0's band shifts under the gate's presentations and under other decimals (each writing symmetrized
the same way, as the product would), for every gate molecule."""
import importlib.util
import json
import tempfile
import time
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("sym_proto", Path(__file__).with_name("sym_proto.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)
G, IC = S.G, S.IC
IC.spatial_order = S.symmetric_order


def symmetrized_molecule(sym, x, H):
    """(geometry, Hessian) averaged over the symmetries found on x; the maps refitted on the symmetrized geometry."""
    y, _gap, _n = S.symmetrized(sym, x)
    n = len(y)
    terms = []
    for s in G.distance_symmetries(sym, y):
        U, _sv, Vt = np.linalg.svd(y.T @ y[s])
        R = (U @ Vt).T
        idx = (3 * s[:, None] + np.arange(3)[None, :]).ravel()
        big = np.kron(np.eye(n), R)
        terms.append(big.T @ H[np.ix_(idx, idx)] @ big)
    return y, np.mean(terms, axis=0)


def folder(d, g, y, H):
    d.mkdir(parents=True)
    (d / "geometry.json").write_text(json.dumps(dict(g, coords_bohr=y.tolist())), encoding="utf-8")
    np.savez(d / G.P.RI.LOW_HESSIAN, H_projected=H)


rng = np.random.default_rng(11)
for mol_id, name in G.MOLECULES.items():
    t0 = time.time()
    src = S.CORPUS / mol_id
    g = json.loads((src / "geometry.json").read_text(encoding="utf-8"))
    sym, x, masses = list(g["symbols"]), np.asarray(g["coords_bohr"], float), np.asarray(g["masses_amu"], float)
    with np.load(src / G.P.RI.LOW_HESSIAN) as z:
        H = np.asarray(z["H_projected"], float)
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "sym"
        ys, Hs = symmetrized_molecule(sym, x, H)
        folder(base, g, ys, Hs)
        ref = S.dh_bands(base, Hs, masses)
        worst_p = worst_w = 0.0
        for k, pres in enumerate(G.presentations(sym, ys, G.PresentationCounts(2, 6, 4), np.random.default_rng(0))):
            d = Path(tmp) / f"p{k}"
            G.write_presented(base, d, pres)
            worst_p = max(worst_p, float(np.abs(S.dh_bands(d, Hs, masses, pres) - ref).max()))
        for k, (_l, y) in enumerate(S.writings(x, rng)):
            yw, Hw = symmetrized_molecule(sym, y, H)
            d = Path(tmp) / f"w{k}"
            folder(d, g, yw, Hw)
            worst_w = max(worst_w, float(np.abs(S.dh_bands(d, Hw, masses) - ref).max()))
    print(f"{name[:24]:24s} presentations {worst_p:.3f} | decimals {worst_w:.3f} cm-1 | {time.time() - t0:.0f} s", flush=True)
