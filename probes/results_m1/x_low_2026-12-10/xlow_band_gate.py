"""TASKS 382: v1.6's seed-0 network on the gate's listings and ties, its inputs built `canonical` (v1.6) and `canonical_spatial`; the
largest band shift against the stored writing under each. An invariance test only — the network was trained on canonical inputs."""
import json
import os
import sys
import tempfile
import time
from dataclasses import replace
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "2")
WT = Path(r"C:\Users\thebr\Documents\CapstonePlan-wt-xlow\plans\05_delta-probed-ir-pipeline")
MAIN = Path(r"C:\Users\thebr\Documents\CapstonePlan\plans\05_delta-probed-ir-pipeline")
sys.path.insert(0, str(WT / "probes"))
import numpy as np  # noqa: E402
import torch  # noqa: E402

torch.set_num_threads(2)
import invariance_gate as G  # noqa: E402

if Path(G.__file__).resolve().parents[1] != WT:
    raise SystemExit(f"the gate was imported from {G.__file__}, not the worktree")
CORPUS = MAIN / "modules" / "05_support_predictor" / "corpus" / "molecules"
CKPT = MAIN / "modules" / "05_support_predictor" / "out" / "v16" / "E7_rungC_v16_c07_model_n1196_seed0.pt"
gate = json.loads((MAIN / "probes/results_m1/invariance_gate_2026-12-10/gate_v16.json").read_text(encoding="utf-8"))
model, record = G.P.RT.load_hybrid_model(CKPT)
canonical = G.P.RT.tensor_config(record)
spatial = replace(canonical, primitives=replace(canonical.primitives, angle_choice="canonical_spatial"))
SETTINGS = (("canonical", canonical), ("spatial", spatial))


def delta_h(d: Path, cfg) -> np.ndarray:
    return G.P.RI.delta_H(model, G.P.RI.input_tensors_of(d, cfg)).numpy().astype(float)


out = []
for m in gate["molecules"]:
    t0 = time.time()
    src = CORPUS / m["id"]
    g = json.loads((src / "geometry.json").read_text(encoding="utf-8"))
    masses = np.asarray(g["masses_amu"], float)
    with np.load(src / G.P.RI.LOW_HESSIAN) as z:
        H_low = np.asarray(z["H_projected"], float)
    ref = {name: G.bands(H_low, masses, delta_h(src, cfg)) for name, cfg in SETTINGS}
    worst = {name: 0.0 for name, _ in SETTINGS}
    gate_seed0 = 0.0
    for p in m["presentations"]:
        if p["kind"] not in ("listing", "tie"):
            continue
        pres = G.Presentation(p["kind"], np.asarray(p["perm"]), np.eye(3))
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "presented"
            G.write_presented(src, d, pres)
            for name, cfg in SETTINGS:
                b = G.bands(H_low, masses, G.back_to_stored(delta_h(d, cfg), pres))
                worst[name] = max(worst[name], float(np.max(np.abs(b - ref[name]))))
        gate_seed0 = max(gate_seed0, p["bands"]["measurement"]["seed_max_cm"])
    out.append({"id": m["id"], "name": m["name"], "worst_cm": worst, "gate_v16_seed_max_cm": gate_seed0})
    print(f'{m["name"][:24]:24s} seed 0: canonical {worst["canonical"]:.3f}, spatial {worst["spatial"]:.3f} cm-1 '
          f'(gate, any seed: {gate_seed0:.3f}) | {time.time() - t0:.0f} s', flush=True)

target = Path(__file__).with_name("xlow_band_gate.json")
tmp = target.with_suffix(".json.tmp")
tmp.write_text(json.dumps(out, indent=1), encoding="utf-8")
os.replace(tmp, target)
