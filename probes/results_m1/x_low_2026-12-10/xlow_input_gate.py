"""TASKS 382 step 3: the invariance gate's input checks (no network output) on the presentations of gate_v16.json, under v1.6's tensor
settings (`canonical`) and the same settings with `canonical_spatial`. Code from the worktree x-low-canonical, molecules read from the
main checkout's corpus (read only), one v1.6 checkpoint for its tensor settings and head. Writes a JSON beside this script."""
import json
import os
import sys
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
if canonical.primitives.angle_choice != "canonical":
    raise SystemExit(f"v1.6's checkpoint builds with {canonical.primitives}, not canonical")
spatial = replace(canonical, primitives=replace(canonical.primitives, angle_choice="canonical_spatial"))
head = G.Head(bool(model.parity_odd), bool(model.sign_carrier))


def tensors(d: Path, cfg) -> dict:
    t = G.P.RI.input_tensors_of(d, cfg)
    x_low = G.head_low_inputs(t, head.parity_odd, head.sign_carrier)
    return {**G.numpy_of(t), "x_low": x_low.numpy().astype(float), "carried": head.carried_rows(t), "sign_carrier": head.sign_carrier}


out = {"checkpoint": str(CKPT), "settings": {"canonical": repr(canonical.primitives), "spatial": repr(spatial.primitives)}, "molecules": []}
import tempfile  # noqa: E402

for m in gate["molecules"]:
    src = CORPUS / m["id"]
    t0 = time.time()
    refs = {name: tensors(src, cfg) for name, cfg in (("canonical", canonical), ("spatial", spatial))}
    rows = []
    for p in m["presentations"]:
        if p["kind"] not in ("listing", "tie"):
            continue
        pres = G.Presentation(p["kind"], np.asarray(p["perm"]), np.eye(3))
        row = {"kind": p["kind"], "band_v16_cm": p["bands"]["measurement"]["seed_max_cm"]}
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "presented"
            G.write_presented(src, d, pres)
            for name, cfg in (("canonical", canonical), ("spatial", spatial)):
                cur = tensors(d, cfg)
                gaps = {**G.atom_gaps(refs[name], cur, pres), **G.primitive_gaps(refs[name], cur, pres)}
                as_set = G.relative_gap(np.sort(refs[name]["x_low"], axis=0), np.sort(cur["x_low"], axis=0)) if len(cur["x_low"]) == len(refs[name]["x_low"]) else float("inf")
                row[name] = {"failing": G.failing_inputs(gaps), "x_low": gaps["x_low"], "x_low_as_set": as_set, "F_int_gauge": gaps["F_int_gauge"],
                             "unmatched": gaps["primitives_unmatched"], "reversed": gaps["pairs_reversed"]}
        rows.append(row)
    out["molecules"].append({"id": m["id"], "name": m["name"], "presentations": rows})
    fails = {n: sum(bool(r[n]["failing"]) for r in rows) for n in ("canonical", "spatial")}
    worst = {n: max(r[n]["x_low"] for r in rows) for n in ("canonical", "spatial")}
    as_set = {n: max(r[n]["x_low_as_set"] for r in rows) for n in ("canonical", "spatial")}
    print(f'{m["name"][:24]:24s} {len(rows):2d} presentations | failing canonical {fails["canonical"]:2d}, spatial {fails["spatial"]:2d} | '
          f'x_low canonical {worst["canonical"]:.1e} (as set {as_set["canonical"]:.1e}), spatial {worst["spatial"]:.1e} (as set {as_set["spatial"]:.1e}) | {time.time() - t0:.0f} s', flush=True)

target = Path(__file__).with_name("xlow_input_gate.json")
tmp = target.with_suffix(".json.tmp")
tmp.write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
os.replace(tmp, target)
print("wrote", target)
