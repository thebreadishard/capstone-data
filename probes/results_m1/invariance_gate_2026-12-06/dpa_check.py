"""Why diphenylacetylene's band gaps reach 1e13 cm-1: the stored folder's own ΔH and bands, and one rotation's, with B's conditioning."""
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

WT = Path(r"C:\Users\thebr\Documents\CapstonePlan-wt-invgate\plans\05_delta-probed-ir-pipeline")
sys.path.insert(0, str(WT / "probes"))
import invariance_gate as G  # noqa: E402

P = G.P
src = P.CORPUS / "A_014f8519af"
nets = G.Networks((P.NK.RELEASE,))
g = json.loads((src / "geometry.json").read_text(encoding="utf-8"))
masses = np.asarray(g["masses_amu"], float)
with np.load(src / P.RI.LOW_HESSIAN) as z:
    H = np.asarray(z["H_projected"], float)


def report(label: str, d: Path, pres: G.Presentation | None) -> None:
    t = nets.tensors(d)
    s = np.linalg.svd(t["B"], compute_uv=False)
    dH = nets.corrections(d)[P.NK.RELEASE]
    mean = np.mean(dH, axis=0) if pres is None else np.mean([G.back_to_stored(x, pres) for x in dH], axis=0)
    b = G.bands(H, masses, mean)
    print(f"{label}: K={t['B'].shape[0]} sv min {s.min():.2e} 7th-smallest {np.sort(s)[min(6, len(s)-1)]:.2e} |Bp| max {np.abs(t['Bp']).max():.2e}"
          f" |dH| max {np.abs(mean).max():.2e} bands min/max {b.min():.1f}/{b.max():.1f}")


report("stored", src, None)
rng = np.random.default_rng(0)
for k in range(3):
    pres = G.Presentation("rotation", np.arange(len(masses)), G.random_rotation(rng))
    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp) / "p"
        G.write_presented(src, d, pres)
        report(f"rotation {k}", d, pres)
