"""TASKS 388 prototype: order the atoms on the geometry symmetrized over its approximate symmetries (distances kept to 1e-2 bohr), so
noise cannot break a tie and a listing can only pick another symmetric atom. v1.6's seed-0 network's band shifts under the gate's
presentations and under other decimals, inputs built canonical_spatial as it is and with the order taken from the symmetrized geometry."""
import json
import os
import sys
import tempfile
import time
from dataclasses import replace
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "2")
MAIN = Path(r"C:\Users\thebr\Documents\CapstonePlan\plans\05_delta-probed-ir-pipeline")
sys.path.insert(0, str(MAIN / "probes"))
import numpy as np  # noqa: E402
import torch  # noqa: E402

torch.set_num_threads(2)
import invariance_gate as G  # noqa: E402

IC = G.P.RI.T2.IC if hasattr(G.P.RI.T2, "IC") else __import__("internal_coords")
BOHR2ANG = G.P.RI.T2.BOHR2ANG
CORPUS = MAIN / "modules" / "05_support_predictor" / "corpus" / "molecules"
CKPT = MAIN / "modules" / "05_support_predictor" / "out" / "v16" / "E7_rungC_v16_c07_model_n1196_seed0.pt"
model, record = G.P.RT.load_hybrid_model(CKPT)
spatial = replace(G.P.RT.tensor_config(record), primitives=replace(G.P.RT.tensor_config(record).primitives, angle_choice="canonical_spatial"))
ORIGINAL = IC.spatial_order


def symmetrized(symbols, x, sweeps=200):
    """The geometry averaged over its symmetries, the maps refitted on the result each sweep; returns it and the last asymmetry."""
    y = np.asarray(x, float) - np.mean(x, axis=0)
    perms = [s for s in G.distance_symmetries(list(symbols), y)]
    for _ in range(sweeps):
        terms = []
        for s in perms:
            U, _sv, Vt = np.linalg.svd(y.T @ y[s])
            R = (U @ Vt).T
            terms.append(y[s] @ R)
        new = np.mean(terms, axis=0)
        gap = float(np.abs(new - y).max())
        y = new
        if gap < 1e-13:
            break
    return y, gap, len(perms)


def symmetric_order(symbols, coords_bohr):
    y, _gap, _n = symmetrized(symbols, coords_bohr)
    return ORIGINAL(symbols, y)


def writings(x, rng):
    out = [(f"{k} dec", np.round(x * BOHR2ANG, k) / BOHR2ANG) for k in (6, 5, 4)]
    return out + [(f"noise #{i}", x + rng.normal(scale=1e-5, size=x.shape)) for i in range(3)]


def dh_bands(d, H, masses, pres=None):
    dH = G.P.RI.delta_H(model, G.P.RI.input_tensors_of(d, spatial)).numpy().astype(float)
    return G.bands(H, masses, dH if pres is None else G.back_to_stored(dH, pres))


rng = np.random.default_rng(11)
for mol_id, name in (G.MOLECULES.items() if __name__ == "__main__" else []):
    t0 = time.time()
    src = CORPUS / mol_id
    g = json.loads((src / "geometry.json").read_text(encoding="utf-8"))
    sym, x, masses = list(g["symbols"]), np.asarray(g["coords_bohr"], float), np.asarray(g["masses_amu"], float)
    with np.load(src / G.P.RI.LOW_HESSIAN) as z:
        H = np.asarray(z["H_projected"], float)
    _y, gap, nsym = symmetrized(sym, x)
    pres_list = G.presentations(sym, x, G.PresentationCounts(2, 6, 4), np.random.default_rng(0))
    wr = writings(x, rng)
    res = {}
    for label, order_fn in (("spatial", ORIGINAL), ("symmetric", symmetric_order)):
        IC.spatial_order = order_fn
        ref = dh_bands(src, H, masses)
        worst_p = worst_w = 0.0
        for pres in pres_list:
            with tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp) / "p"
                G.write_presented(src, d, pres)
                worst_p = max(worst_p, float(np.abs(dh_bands(d, H, masses, pres) - ref).max()))
        for _l, y in wr:
            with tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp) / "w"
                d.mkdir()
                (d / "geometry.json").write_text(json.dumps(dict(g, coords_bohr=y.tolist())), encoding="utf-8")
                np.savez(d / G.P.RI.LOW_HESSIAN, H_projected=H)
                worst_w = max(worst_w, float(np.abs(dh_bands(d, H, masses) - ref).max()))
        res[label] = (worst_p, worst_w)
    IC.spatial_order = ORIGINAL
    print(f"{name[:22]:22s} sym {nsym:2d} asym {gap:.0e} | spatial: presentations {res['spatial'][0]:.3f} decimals {res['spatial'][1]:.3f} | "
          f"symmetric: presentations {res['symmetric'][0]:.3f} decimals {res['symmetric'][1]:.3f} | {time.time() - t0:.0f} s", flush=True)
