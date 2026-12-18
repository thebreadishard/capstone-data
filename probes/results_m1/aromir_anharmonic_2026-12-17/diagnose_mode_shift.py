"""Why one B3LYP mode's step differs between aromir's real run and module 08's: the two xtb fields.

TASKS 429. For a B3LYP mode, print each run's GFN2-xTB partner (by overlap) with its harmonic
position, its deperturbed and GVPT2 fundamental, whether a resonance touches it, and the
partner's shift — the model's input — plus how far apart the two xtb minima are (pair
distances, so the orientation does not count).

Usage (aromir importable):
    python diagnose_mode_shift.py <aromir result folder> <m08 result folder> <mode> [<mode> ...]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from aromir.anharmonic import model, qff, vpt2
from compare_stored_field import molecule_of, stored_records


def aromir_records(folder: Path) -> list[qff.HessianRecord]:
    """Return aromir's saved dxtb Hessians."""
    out = []
    for path in sorted((folder / "anharmonic" / "hessians").glob("*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        x = np.asarray(raw["geometry"], float)
        out.append(qff.HessianRecord(path.stem, x, np.asarray(raw["hessian"], float).reshape(x.size, -1)))
    return out


def aromir_molecule(folder: Path) -> tuple[tuple[str, ...], np.ndarray, np.ndarray]:
    """Return aromir's molecule as the step read it: symbols, coordinates, B3LYP Hessian."""
    g = json.loads((folder / "geometry.json").read_text(encoding="utf-8"))
    with np.load(folder / "lowlevel.npz") as z:
        names = z.files
        low = np.asarray(z["hessian"], float)
    symbols = tuple(g["symbols"])
    coords = np.asarray(g["coords_bohr"], float).reshape(-1, 3)
    print("lowlevel.npz holds", names)
    return symbols, coords, low


def describe(name: str, symbols: tuple[str, ...], coords: np.ndarray, low: np.ndarray,
             records: list[qff.HessianRecord], modes: list[int]) -> np.ndarray:
    field = qff.from_records(records, symbols)
    label = vpt2.gvpt2(field, symbols)
    b3lyp = qff.harmonic(low, symbols, coords)
    match = model.match_sets(b3lyp.omega_cm, b3lyp.q, field.unaligned_q)
    omega = field.force_field.omega_cm
    touched = {k: r for r in label.resonances for k in (r[0], *r[1])}
    for m in modes:
        p = int(match.partner[m])
        shift = match.carry(label.nu_gvpt2 - omega)[m]
        print(f"{name} mode {m} ω_B3LYP {b3lyp.omega_cm[m]:.2f}: xtb partner {p} "
              f"(overlap {match.overlap[m]:.3f}, set {bool(match.set_wise[m])}) ω {omega[p]:.2f} "
              f"ν_DVPT2 {label.nu_dvpt2[p]:.2f} ν_GVPT2 {label.nu_gvpt2[p]:.2f} shift {shift:.2f} "
              f"resonance {touched.get(p)} marked {bool(label.marked[p])}")
    print(f"{name} resonances {label.resonances}")
    return field.reference.geometry.reshape(-1, 3)


def pair_distances(x: np.ndarray) -> np.ndarray:
    i, j = np.triu_indices(len(x), 1)
    return np.linalg.norm(x[i] - x[j], axis=1)


def main(ours: Path, theirs: Path, modes: list[int]) -> None:
    symbols, coords, low = aromir_molecule(ours)
    here = describe("aromir", symbols, coords, low, aromir_records(ours), modes)
    m08 = molecule_of(theirs)
    there = describe("m08", m08.geometry.symbols, m08.geometry.coords_bohr, m08.low_hessian,
                     list(stored_records(theirs).values()), modes)
    print("xtb minima: largest pair-distance difference",
          f"{np.abs(pair_distances(here) - pair_distances(there)).max():.2e} bohr")
    print("B3LYP minima: largest pair-distance difference",
          f"{np.abs(pair_distances(coords) - pair_distances(m08.geometry.coords_bohr)).max():.2e} bohr")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), [int(m) for m in sys.argv[3:]])
