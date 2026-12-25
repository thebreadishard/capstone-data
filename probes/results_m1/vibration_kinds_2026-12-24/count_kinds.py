"""TASKS 455: count the B3LYP modes of the frozen split's molecules per kind and band of a two-level trial rule.

A trial, not the product's rule: it reads the stored analytic B3LYP Hessian of every split molecule that has one, names each
mode by the atoms that move (which hydrogens, which bond stretches most, motion off the local ring plane) and by its window,
and counts modes and molecules per set. Beside it the four families of aromir's present rule, for the cross table.

Usage: python count_kinds.py <corpus molecules folder> <split tsv> <out stem>
"""
from __future__ import annotations

import csv
import json
import os
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np

CM_PER_ROOT_EIGENVALUE = 5140.4871          # sqrt(Eh / (amu bohr^2)) in cm^-1
BOHR_PER_ANGSTROM = 1.8897261246
COVALENT_ANGSTROM = {"H": 0.31, "C": 0.76, "N": 0.71, "O": 0.66, "P": 1.07, "S": 1.05, "F": 0.57, "Cl": 1.02}
BOND_SLACK = 1.3
HYDROGEN_MODE_SHARE = 0.5                   # a mode is a hydrogen mode above this share of its mass-weighted amplitude
OUT_OF_PLANE_SHARE = 0.3                    # amplitude of ring hydrogens along their local ring normal
PLANAR_WITHIN_BOHR = 0.5                    # aromir's rule, for the present families

KINDS = {
    "H stretch": ("sp2 C-H stretch (3.3 um)", "sp3 C-H stretch (3.4 um)", "sp C-H stretch", "N-H / O-H stretch",
                  "S-H / P-H stretch"),
    "bond stretch and in-plane bend": ("triple bond stretch (4.4-4.8 um)", "C=O stretch (5.6-6.0 um)",
                                       "C-C stretch (6.2 um)", "C-C stretch with C-H in-plane bend (7.7, 8.6 um)",
                                       "sp3 C-H deformation"),
    "C-H out-of-plane": ("C-H out-of-plane (11-14 um)",),
    "skeleton": ("ring deformation 670-950", "skeleton bend 500-670 (15-20 um)", "far-infrared skeleton (below 500)",
                 "hydrogen torsion or rotor (below 500)"),
    "other": ("other",),
}
KIND_OF_BAND = {band: kind for kind, bands in KINDS.items() for band in bands}


@dataclass(frozen=True)
class Molecule:
    """What the rule reads of one molecule: the atoms, their bonds and the vibrational modes."""

    symbols: list[str]
    coords: np.ndarray            # bohr, (N, 3)
    masses: np.ndarray            # amu, (N,)
    neighbours: list[list[int]]
    wavenumbers: np.ndarray       # cm^-1, (M,)
    vectors: np.ndarray           # mass-weighted, normalised, (N, 3, M)


def bonded(symbols: list[str], coords: np.ndarray) -> list[list[int]]:
    """The neighbours of every atom, by covalent radii."""
    radii = np.array([COVALENT_ANGSTROM[s] for s in symbols]) * BOHR_PER_ANGSTROM
    distance = np.linalg.norm(coords[:, None, :] - coords[None, :, :], axis=-1)
    close = distance < BOND_SLACK * (radii[:, None] + radii[None, :])
    np.fill_diagonal(close, False)
    return [list(np.flatnonzero(row)) for row in close]


def load(folder: Path) -> Molecule:
    """Read a corpus folder and diagonalise its projected analytic B3LYP Hessian."""
    geometry = json.loads((folder / "geometry.json").read_text(encoding="utf-8"))
    symbols = list(geometry["symbols"])
    coords = np.array(geometry["coords_bohr"], float)
    masses = np.array(geometry["masses_amu"], float)
    with np.load(folder / "hessian_b3lyp_analytic.npz") as stored:
        hessian = np.array(stored["H_projected"], float)
    root = np.repeat(np.sqrt(masses), 3)
    values, vectors = np.linalg.eigh(hessian / np.outer(root, root))
    centred = coords - masses @ coords / masses.sum()
    inertia = np.linalg.eigvalsh(sum(m * (r @ r * np.eye(3) - np.outer(r, r)) for r, m in zip(centred, masses, strict=True)))
    n_external = 5 if inertia[0] < 1e-6 * inertia[-1] else 6
    keep = np.sort(np.argsort(np.abs(values))[n_external:])
    wavenumbers = np.sign(values[keep]) * np.sqrt(np.abs(values[keep])) * CM_PER_ROOT_EIGENVALUE
    return Molecule(symbols, coords, masses, bonded(symbols, coords), wavenumbers, vectors[:, keep].reshape(len(symbols), 3, -1))


def hydrogen_classes(mol: Molecule) -> dict[int, str]:
    """Every hydrogen's class by the heavy atom it sits on: sp3, sp2 or sp carbon, N or O, S or P."""
    classes = {}
    heavy = [i for i, s in enumerate(mol.symbols) if s != "H"]
    for i, symbol in enumerate(mol.symbols):
        if symbol != "H":
            continue
        parent = min(heavy, key=lambda j: float(np.linalg.norm(mol.coords[i] - mol.coords[j])))
        element, degree = mol.symbols[parent], len(mol.neighbours[parent])
        if element == "C":
            classes[i] = {4: "sp3", 3: "sp2"}.get(degree, "sp")
        else:
            classes[i] = "NO" if element in ("N", "O") else "SP"
    return classes


def ring_normals(mol: Molecule, classes: dict[int, str]) -> dict[int, np.ndarray]:
    """For every hydrogen on an sp2 carbon: the normal of the plane through that carbon's two other neighbours."""
    normals = {}
    for i, cls in classes.items():
        if cls != "sp2":
            continue
        carbon = next(j for j in mol.neighbours[i] if mol.symbols[j] != "H") if mol.neighbours[i] else None
        if carbon is None:
            continue
        others = [j for j in mol.neighbours[carbon] if j != i]
        if len(others) < 2:
            continue
        normal = np.cross(mol.coords[others[0]] - mol.coords[carbon], mol.coords[others[1]] - mol.coords[carbon])
        if np.linalg.norm(normal) > 1e-8:
            normals[i] = normal / np.linalg.norm(normal)
    return normals


def bond_kinds(mol: Molecule) -> dict[tuple[int, int], str]:
    """The heavy-atom bonds: a C=O with a terminal oxygen, a triple bond between two-coordinate C and C or N, or plain."""
    kinds = {}
    for i, near in enumerate(mol.neighbours):
        for j in near:
            if j <= i or "H" in (mol.symbols[i], mol.symbols[j]):
                continue
            pair = {mol.symbols[i], mol.symbols[j]}
            degrees = (len(mol.neighbours[i]), len(mol.neighbours[j]))
            if pair == {"C", "O"} and 1 in (degrees[0] if mol.symbols[i] == "O" else degrees[1],):
                kinds[(i, j)] = "C=O"
            elif pair <= {"C", "N"} and max(degrees) <= 2:
                kinds[(i, j)] = "triple"
            else:
                kinds[(i, j)] = "plain"
    return kinds


def strongest_bond(mol: Molecule, bonds: dict[tuple[int, int], str], mode: np.ndarray) -> str:
    """The kind of the heavy-atom bond whose length changes most in this mode."""
    step = mode / np.sqrt(mol.masses)[:, None]
    best, best_kind = 0.0, "none"
    for (i, j), kind in bonds.items():
        axis = mol.coords[j] - mol.coords[i]
        stretch = abs(float((step[j] - step[i]) @ axis / np.linalg.norm(axis)))
        if stretch > best:
            best, best_kind = stretch, kind
    return best_kind


STRETCH_BANDS = {"sp2": "sp2 C-H stretch (3.3 um)", "sp3": "sp3 C-H stretch (3.4 um)", "sp": "sp C-H stretch",
                 "NO": "N-H / O-H stretch", "SP": "S-H / P-H stretch"}


def stretch_band(position: float, shares: dict[str, float], bond: str) -> str | None:
    """A hydrogen stretch by the hydrogens that move most, or a triple-bond or C=O stretch by the bond that stretches most."""
    if position > 2000 and sum(shares.values()) > HYDROGEN_MODE_SHARE:
        return STRETCH_BANDS[max(shares, key=shares.get)]
    if 1900 < position <= 2500 and bond == "triple":
        return "triple bond stretch (4.4-4.8 um)"
    if 1550 < position < 1950 and bond == "C=O":
        return "C=O stretch (5.6-6.0 um)"
    return None


def in_plane_band(position: float, shares: dict[str, float], out_of_plane: float) -> str | None:
    """Between 600 and 1950 cm-1: the C-H out-of-plane bends first, then the in-plane bands by window."""
    if 600 < position < 1050 and out_of_plane > OUT_OF_PLANE_SHARE:
        return "C-H out-of-plane (11-14 um)"
    if not 950 <= position < 1950:
        return None
    if shares["sp3"] > HYDROGEN_MODE_SHARE:
        return "sp3 C-H deformation"
    return "C-C stretch (6.2 um)" if position >= 1500 else "C-C stretch with C-H in-plane bend (7.7, 8.6 um)"


def skeleton_band(position: float, shares: dict[str, float]) -> str | None:
    """Below 950 cm-1: ring deformations, skeleton bends and the far infrared, with hydrogen torsions apart."""
    if 670 <= position < 950:
        return "ring deformation 670-950"
    if 500 <= position < 670:
        return "skeleton bend 500-670 (15-20 um)"
    if 0 < position < 500:
        torsion = shares["sp3"] + shares["NO"] + shares["SP"] > HYDROGEN_MODE_SHARE
        return "hydrogen torsion or rotor (below 500)" if torsion else "far-infrared skeleton (below 500)"
    return None


def band_of(position: float, shares: dict[str, float], out_of_plane: float, bond: str) -> str:
    """The band of one mode: the first rule that applies."""
    return (stretch_band(position, shares, bond) or in_plane_band(position, shares, out_of_plane)
            or skeleton_band(position, shares) or "other")


def present_families(mol: Molecule) -> list[str]:
    """aromir's present four families (families.py), for the cross table."""
    centred = mol.coords - mol.masses @ mol.coords / mol.masses.sum()
    inertia = sum(m * (r @ r * np.eye(3) - np.outer(r, r)) for r, m in zip(centred, mol.masses, strict=True))
    moments, axes = np.linalg.eigh(inertia)
    normal = axes[:, np.argmax(moments)]
    planar = float(np.abs(centred @ normal).max()) < PLANAR_WITHIN_BOHR
    amplitude = (mol.vectors ** 2).sum(axis=1)
    hydrogen = amplitude[np.array(mol.symbols) == "H"].sum(axis=0)
    oop = ((mol.vectors * normal[None, :, None]).sum(axis=1) ** 2).sum(axis=0) if planar else np.zeros(len(mol.wavenumbers))
    families = []
    for position, h, o in zip(mol.wavenumbers, hydrogen, oop, strict=True):
        if position > 2800 and h > 0.5:
            families.append("CH-stretch")
        elif 600 < position < 1050 and o > 0.6 and h > 0.3:
            families.append("CH-oop")
        elif 950 < position < 1750 and o < 0.3:
            families.append("ring-ip")
        else:
            families.append("other")
    return families


def bands(mol: Molecule) -> list[str]:
    """The band of every mode of a molecule; an imaginary mode is named 'imaginary'."""
    classes = hydrogen_classes(mol)
    normals = ring_normals(mol, classes)
    bonds = bond_kinds(mol)
    named = []
    for k, position in enumerate(mol.wavenumbers):
        mode = mol.vectors[:, :, k]
        shares = dict.fromkeys(("sp3", "sp2", "sp", "NO", "SP"), 0.0)
        for i, cls in classes.items():
            shares[cls] += float(mode[i] @ mode[i])
        out_of_plane = sum(float(mode[i] @ normal) ** 2 for i, normal in normals.items())
        named.append("imaginary" if position <= 0 else band_of(float(position), shares, out_of_plane, strongest_bond(mol, bonds, mode)))
    return named


def write_json(path: Path, record: dict) -> None:
    """Write through a temp file moved over the target."""
    temp = path.with_suffix(path.suffix + ".tmp")
    with open(temp, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(record, handle, indent=1)
        handle.write("\n")
    os.replace(temp, path)


def table(sets: list[str], modes: dict, molecules: dict, listed: Counter, read: Counter) -> list[str]:
    """The markdown table: per band the modes and, in brackets, the molecules that have one, per set."""
    lines = ["| kind | band | " + " | ".join(f"{s} ({read[s]} of {listed[s]})" for s in sets) + " |", "|---|---|" + "---|" * len(sets)]
    for kind, kind_bands in KINDS.items():
        for band in kind_bands:
            cells = [f"{modes[s][band]} ({len(molecules[s][band])})" for s in sets]
            lines.append(f"| {kind} | {band} | " + " | ".join(cells) + " |")
    lines.append("| — | imaginary | " + " | ".join(f"{modes[s]['imaginary']} ({len(molecules[s]['imaginary'])})" for s in sets) + " |")
    return lines


def main() -> None:
    corpus, split_tsv, stem = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    with open(split_tsv, encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    sets = sorted({row["set"] for row in rows})
    listed, read = Counter(), Counter()
    modes = {s: Counter() for s in sets}
    molecules = {s: defaultdict(set) for s in sets}
    cross = defaultdict(Counter)
    for row in rows:
        name, folder = row["set"], corpus / row["id"]
        listed[name] += 1
        if not (folder / "hessian_b3lyp_analytic.npz").exists() or not (folder / "geometry.json").exists():
            continue
        read[name] += 1
        mol = load(folder)
        for band, family in zip(bands(mol), present_families(mol), strict=True):
            modes[name][band] += 1
            molecules[name][band].add(row["id"])
            cross[family][band] += 1
    lines = ["# Modes per kind and band, per set of the frozen split (trial rule, analytic B3LYP)", "",
             "Cells: modes (molecules with at least one). Column heads: molecules read of listed.", ""]
    lines += table(sets, modes, molecules, listed, read)
    lines += ["", "## The present four families against the trial bands (all sets together, modes)", "",
              "| band | " + " | ".join(cross) + " |", "|---|" + "---|" * len(cross)]
    for band in [*KIND_OF_BAND, "imaginary"]:
        lines.append(f"| {band} | " + " | ".join(str(cross[family][band]) for family in cross) + " |")
    stem.with_suffix(".md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    write_json(stem.with_suffix(".json"), {
        "listed": listed, "read": read, "modes": modes,
        "molecules": {s: {band: len(ids) for band, ids in per.items()} for s, per in molecules.items()},
        "present_family_by_band": cross})
    print("\n".join(lines))


if __name__ == "__main__":
    main()
