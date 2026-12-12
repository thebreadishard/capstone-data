"""molecular_symmetry on the eleven gate molecules: the stored APT's and Hessian's asymmetry under the maps (small = the conventions are
right), the symmetrized arrays' asymmetry (zero to rounding), the geometry's move, the seconds per folder."""
import json
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

WT = Path(r"C:\Users\thebr\Documents\CapstonePlan-wt-sym\plans\05_delta-probed-ir-pipeline")
sys.path.insert(0, str(WT / "modules" / "05_support_predictor" / "m05"))
import molecular_symmetry as MS  # noqa: E402

CORPUS = WT / "modules" / "05_support_predictor" / "corpus" / "molecules"
ids = sys.argv[1:] or ["A_8448043181", "A_014f8519af", "A_1b3d0c6f0d"]


def asym(A, maps, f):
    return max(float(np.linalg.norm(f(A, [m]) - A) / np.linalg.norm(A)) for m in maps)


for i in ids:
    src = CORPUS / i
    t0 = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        dst = Path(tmp) / i
        rec = MS.symmetrized_folder(src, dst)
        g = json.loads((dst / "geometry.json").read_text(encoding="utf-8"))
        _y, maps = MS.symmetrized_geometry(g["symbols"], np.asarray(g["coords_bohr"]))
        line = f"{i} maps {rec['maps']:3d} planar {rec['planar']} moved {rec['moved_bohr']:.1e} not carried {rec['not_carried']}"
        for f in ("hessian_b3lyp_analytic.npz", "dipole_b3lyp_cphf.npz"):
            if not (src / f).exists():
                continue
            key = "H_projected" if f.startswith("hessian") else "apt"
            fn = MS.symmetrized_hessian if key == "H_projected" else MS.symmetrized_polar
            with np.load(src / f) as a, np.load(dst / f) as b:
                line += f" | {key} stored {asym(np.asarray(a[key], float), maps, fn):.1e} symmetrized {asym(np.asarray(b[key], float), maps, fn):.1e}"
    print(line, f"| {time.time() - t0:.1f} s", flush=True)
