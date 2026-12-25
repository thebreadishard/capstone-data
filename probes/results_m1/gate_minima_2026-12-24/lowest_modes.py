"""The lowest modes of a corpus folder's analytic B3LYP Hessian. Usage: python lowest_modes.py <molecule folder>"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from aromir import vibrations
from aromir.molecule import Geometry

folder = Path(sys.argv[1])
stored = json.loads((folder / "geometry.json").read_text(encoding="utf-8"))
geometry = Geometry(tuple(stored["symbols"]), np.array(stored["coords_bohr"], float))
with np.load(folder / "hessian_b3lyp_analytic.npz") as arrays:
    hessian = np.array(arrays["H_raw"], float)
modes = vibrations.vibrational_modes(hessian, geometry)
print("lowest five modes (cm-1):", np.round(np.sort(modes.wavenumbers)[:5], 1).tolist())
