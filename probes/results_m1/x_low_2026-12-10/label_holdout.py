"""TASKS 389: how far symmetrizing moves the hold-outs' labels as a whole — the RMS over all modes of a hold-out of the change of
(wB97X - B3LYP) harmonic wavenumber, per tolerance. By the triangle inequality a model's RMS error on that hold-out cannot differ by
more than this between the two label sets, if its prediction stays the same.

    python label_holdout.py <plan with the symmetry code> <corpus/molecules> <an eval record naming the hold-outs>"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
PLAN, CORPUS, EVAL = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
sys.argv[1:] = [str(PLAN), str(CORPUS), "unused.json"]
import label_tol as LT  # noqa: E402  (its main() is guarded below)

MS = LT.MS
record = json.loads(EVAL.read_text(encoding="utf-8"))
for h in ("a", "b"):
    ids = list(record[h]["per_molecule"])
    for tol in LT.TOLS:
        changes, per_mol = [], {}
        for i in ids:
            d = CORPUS / i
            g = json.loads((d / "geometry.json").read_text(encoding="utf-8"))
            m = np.asarray(g["masses_amu"], float)
            H, _ = LT.stored(d)
            _y, maps = MS.symmetrized_geometry(list(g["symbols"]), np.asarray(g["coords_bohr"], float), tol)
            w0 = {t: LT.wavenumbers(H[t], m) for t in LT.LEVELS}
            w1 = {t: LT.wavenumbers(MS.symmetrized_hessian(H[t], maps), m) for t in LT.LEVELS}
            c = (w1["wb97x"] - w1["b3lyp"]) - (w0["wb97x"] - w0["b3lyp"])
            changes.append(c)
            per_mol[i] = float(np.sqrt((c ** 2).mean()))
        allc = np.concatenate(changes)
        worst = max(per_mol, key=per_mol.get)
        print(f"hold-out ({h}), {len(ids)} molecules, tol {tol:g}: label change RMS {np.sqrt((allc ** 2).mean()):.3f} cm-1, largest mode "
              f"{np.abs(allc).max():.2f}, worst molecule {worst} RMS {per_mol[worst]:.3f}; v1.6 seed 0 error RMS {record[h]['corrected_freq_rms']:.3f}")
