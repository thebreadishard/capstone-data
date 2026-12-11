"""Review finding of 10 Dec: canonical_spatial breaks exact ties by noise-level distances. How far do v1.6's seed-0 bands move when the
same molecule is written with other decimals? Writings: the stored geometry rounded to 6, 5 and 4 decimals in Å (as an xyz file holds
it) and three random displacements of 1e-5 bohr; the Hessian stays the stored one (the bands of the low level barely move). Inputs built
`canonical` (v1.6) and `canonical_spatial` (v1.7); the largest band change against the stored writing under each, and the change of the
low level's own bands (what the writing itself does, without the network)."""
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

BOHR2ANG = G.P.RI.T2.BOHR2ANG
CORPUS = MAIN / "modules" / "05_support_predictor" / "corpus" / "molecules"
CKPT = MAIN / "modules" / "05_support_predictor" / "out" / "v16" / "E7_rungC_v16_c07_model_n1196_seed0.pt"
model, record = G.P.RT.load_hybrid_model(CKPT)
canonical = G.P.RT.tensor_config(record)
spatial = replace(canonical, primitives=replace(canonical.primitives, angle_choice="canonical_spatial"))
SETTINGS = (("canonical", canonical), ("spatial", spatial))
rng = np.random.default_rng(11)


def writings(x: np.ndarray) -> list[tuple[str, np.ndarray]]:
    out = [(f"{k} decimals", np.round(x * BOHR2ANG, k) / BOHR2ANG) for k in (6, 5, 4)]
    return out + [(f"noise 1e-5 #{i}", x + rng.normal(scale=1e-5, size=x.shape)) for i in range(3)]


rows = []
for mol_id, name in G.MOLECULES.items():
    t0 = time.time()
    src = CORPUS / mol_id
    g = json.loads((src / "geometry.json").read_text(encoding="utf-8"))
    x, masses = np.asarray(g["coords_bohr"], float), np.asarray(g["masses_amu"], float)
    with np.load(src / G.P.RI.LOW_HESSIAN) as z:
        H = np.asarray(z["H_projected"], float)
    zero = np.zeros_like(H)
    ref = {n: G.bands(H, masses, G.P.RI.delta_H(model, G.P.RI.input_tensors_of(src, cfg)).numpy().astype(float)) for n, cfg in SETTINGS}
    worst = {n: 0.0 for n, _ in SETTINGS}
    for _label, y in writings(x):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "w"
            d.mkdir()
            (d / "geometry.json").write_text(json.dumps(dict(g, coords_bohr=y.tolist())), encoding="utf-8")
            np.savez(d / G.P.RI.LOW_HESSIAN, H_projected=H)
            for n, cfg in SETTINGS:
                b = G.bands(H, masses, G.P.RI.delta_H(model, G.P.RI.input_tensors_of(d, cfg)).numpy().astype(float))
                worst[n] = max(worst[n], float(np.max(np.abs(b - ref[n]))))
    rows.append({"id": mol_id, "name": name, "worst_cm": worst})
    print(f"{name[:24]:24s} canonical {worst['canonical']:.3f}, spatial {worst['spatial']:.3f} cm-1 | {time.time() - t0:.0f} s", flush=True)
    del zero

target = MAIN / "probes" / "results_m1" / "x_low_2026-12-10" / "noise_band_gate.json"
tmp_path = target.with_suffix(".json.tmp")
tmp_path.write_text(json.dumps(rows, indent=1), encoding="utf-8")
os.replace(tmp_path, target)
print("wrote", target)
