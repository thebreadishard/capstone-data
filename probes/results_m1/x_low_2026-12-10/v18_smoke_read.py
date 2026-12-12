"""The smoke model on the real inference path (TASKS 388): its record's switch, and its bands for the eleven gate molecules under the
gate's presentations and under other decimals — each writing read as the product reads it (`rungC_infer.molecule_as_read`)."""
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

WT = Path(r"C:\Users\thebr\Documents\CapstonePlan-wt-sym\plans\05_delta-probed-ir-pipeline")
sys.path[:0] = [str(WT / "probes"), str(WT / "modules" / "05_support_predictor" / "m05")]
import input_invariance as II  # noqa: E402

G = II.G
RI, RT = G.P.RI, G.P.RT
MODEL = Path(__file__).parent / "v18_smoke" / "E7_rungC_v18_smoke_model_n5_seed0.pt"
model, record = RT.load_hybrid_model(MODEL)
cfg = RT.tensor_config(record)
print("record symmetrize:", record.get("symmetrize"), "| tensor settings:", cfg.symmetrize, cfg.primitives.angle_choice)


def bands_of(folder: Path, back=None) -> np.ndarray:
    """The corrected bands of a folder as the model reads it."""
    with RI.molecule_as_read(folder, cfg.symmetrize) as d:
        g = json.loads((d / "geometry.json").read_text(encoding="utf-8"))
        with np.load(d / RI.LOW_HESSIAN) as z:
            H = np.asarray(z["H_projected"], float)
        dH = RI.delta_H(model, RI.input_tensors_of(d, cfg)).numpy().astype(float)
    return G.bands(H, np.asarray(g["masses_amu"], float), dH)


rng = np.random.default_rng(0)
for src in II.order_corpus():
    g = json.loads((src / "geometry.json").read_text(encoding="utf-8"))
    ref = bands_of(src)
    worst_p = worst_w = 0.0
    with tempfile.TemporaryDirectory() as tmp:
        for k, pres in enumerate(G.presentations(list(g["symbols"]), np.asarray(g["coords_bohr"], float), II.COUNTS, rng)):
            d = Path(tmp) / f"p{k}"
            G.write_presented(src, d, pres)
            worst_p = max(worst_p, float(np.abs(bands_of(d) - ref).max()))
        for k, x in enumerate(II.other_writings(src, rng)):
            d = Path(tmp) / f"w{k}"
            d.mkdir()
            (d / "geometry.json").write_text(json.dumps(dict(g, coords_bohr=x.tolist())), encoding="utf-8")
            with np.load(src / RI.LOW_HESSIAN) as z:
                np.savez(d / RI.LOW_HESSIAN, H_projected=z["H_projected"])
            worst_w = max(worst_w, float(np.abs(bands_of(d) - ref).max()))
    print(f"{G.MOLECULES.get(src.name, src.name)[:24]:24s} presentations {worst_p:.4f} | decimals {worst_w:.4f} cm-1", flush=True)
