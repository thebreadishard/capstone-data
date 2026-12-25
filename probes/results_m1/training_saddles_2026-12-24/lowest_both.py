"""The lowest modes of a molecule folder's analytic Hessians at both functionals. Usage: python lowest_both.py <folder> [...]"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from aromir import vibrations
from aromir.molecule import Geometry

for folder in map(Path, sys.argv[1:]):
    stored = json.loads((folder / "geometry.json").read_text(encoding="utf-8"))
    geometry = Geometry(tuple(stored["symbols"]), np.array(stored["coords_bohr"], float))
    for functional in ("b3lyp", "wb97x"):
        path = folder / f"hessian_{functional}_analytic.npz"
        if not path.is_file():
            print(f"{folder.parent.name}/{folder.name} {functional}: no analytic Hessian")
            continue
        with np.load(path) as arrays:
            hessian = np.array(arrays["H_raw"], float)
        modes = vibrations.vibrational_modes(hessian, geometry)
        lowest = np.round(np.sort(modes.wavenumbers)[:4], 1).tolist()
        print(f"{folder.parent.name}/{folder.name} {functional}: imaginary {modes.n_imaginary}, lowest {lowest}")
