"""Where do benzene's 0.038 and diphenylacetylene's 0.157 come from under the symmetrized order? Per presentation: the input verdict
(same / image / differs, with the failing inputs) next to the band shift. An image with moved bands would mean the network does not
follow a symmetry of its own inputs; a difference means the primitive set or a pair's orientation is not an image."""
import json
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "2")
import importlib.util  # noqa: E402
_spec = importlib.util.spec_from_file_location("sym_proto", Path(__file__).with_name("sym_proto.py"))
import numpy as np  # noqa: E402
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)

G, IC = S.G, S.IC
head = G.Head(bool(S.model.parity_odd), bool(S.model.sign_carrier))
IC.spatial_order = S.symmetric_order
for mol_id in ("A_8448043181",):
    src = S.CORPUS / mol_id
    g = json.loads((src / "geometry.json").read_text(encoding="utf-8"))
    sym, x, masses = list(g["symbols"]), np.asarray(g["coords_bohr"], float), np.asarray(g["masses_amu"], float)
    with np.load(src / G.P.RI.LOW_HESSIAN) as z:
        H = np.asarray(z["H_projected"], float)
    images = G.symmetry_images(sym, x)
    ref_t = G.head_inputs(src, S.spatial, head)
    ref_b = S.dh_bands(src, H, masses)
    for pres in G.presentations(sym, x, G.PresentationCounts(2, 6, 4), np.random.default_rng(0)):
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "p"
            G.write_presented(src, d, pres)
            verdict, gaps, _img = G.judged_inputs(ref_t, G.head_inputs(d, S.spatial, head), pres, images)
            shift = float(np.abs(S.dh_bands(d, H, masses, pres) - ref_b).max())
        bad = G.failing_inputs(gaps) if verdict == "differs" else []
        print(f"{G.MOLECULES[mol_id][:18]:18s} {pres.kind:8s} {verdict:7s} band {shift:.3f} {bad} reversed {gaps.get('pairs_reversed')}", flush=True)
