"""The angle between the two ring planes of diphenylacetylene in a job's start geometry and in its optimised one.

Usage: python ring_twist.py <molecule folder>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

BOHR = 0.529177210903
RINGS = (range(2, 8), range(8, 14))  # the job's atom order: two acetylene carbons, then the two rings


def twist(coords: np.ndarray) -> float:
    """The angle in degrees between the best planes through the two rings."""
    normals = []
    for ring in RINGS:
        atoms = coords[list(ring)]
        normals.append(np.linalg.svd(atoms - atoms.mean(axis=0))[2][2])
    return float(np.degrees(np.arccos(min(1.0, abs(float(normals[0] @ normals[1]))))))


folder = Path(sys.argv[1])
job = json.loads((folder / "job.json").read_text(encoding="utf-8"))
start = np.array([row[1:] for row in job["xyz_angstrom"]], float)
stored = json.loads((folder / "geometry.json").read_text(encoding="utf-8"))
if stored["symbols"][:14] != ["C"] * 14:
    raise SystemExit("the atom order is not the job's: fourteen carbons first")
print(f"start {twist(start):.1f} degrees, optimised {twist(np.array(stored['coords_bohr'], float) * BOHR):.1f} degrees")
