"""TASKS 472: aromir's band rule on the analytic B3LYP modes of every split molecule that has labels.

Per set the modes per band; per functional group the molecules whose count of that group equals the count of its
stretch band; and how many modes between 600 and 1050 cm-1 have an out-of-plane share between 0.3 and 0.7.

Usage (WSL, aromir's environment): python check_bands_on_split.py <corpus molecules folder> <split tsv> <out json>
"""
from __future__ import annotations

import csv
import json
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from aromir import bands, vibrations
from aromir.molecule import Geometry
from rdkit import Chem

GROUPS = {
    "CO-stretch": "[CX3]=[OX1]",
    "triple-bond-stretch": "[#6]#[#6,#7]",
    "NH-OH-stretch": "[#1][#7,#8]",
    "SH-PH-stretch": "[#1][#15,#16]",
    "CH-sp-stretch": "[#1][CX2]",
    "CH-sp3-stretch": "[#1][CX4]",
    "CH-sp2-stretch": "[#1][#6X3]",
}


def expected_counts(smiles: str) -> dict[str, int]:
    """The number of each group in a molecule: one stretch is expected per group."""
    mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
    return {band: len(mol.GetSubstructMatches(Chem.MolFromSmarts(smarts))) for band, smarts in GROUPS.items()}


def read(folder: Path) -> tuple[Geometry, vibrations.Modes]:
    """A corpus folder's geometry and the modes of its analytic B3LYP Hessian."""
    stored = json.loads((folder / "geometry.json").read_text(encoding="utf-8"))
    geometry = Geometry(tuple(stored["symbols"]), np.array(stored["coords_bohr"], float))
    with np.load(folder / "hessian_b3lyp_analytic.npz") as arrays:
        hessian = np.array(arrays["H_raw"], float)
    return geometry, vibrations.vibrational_modes(hessian, geometry)


def main() -> None:
    corpus, split_tsv, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    with open(split_tsv, encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    per_set: dict[str, Counter] = {}
    agree, molecules_with = Counter(), Counter()
    misses: dict[str, list] = {band: [] for band in GROUPS}
    window, between, refused, n_read = 0, 0, [], Counter()
    for row in rows:
        folder = corpus / row["id"]
        if not (folder / "hessian_b3lyp_analytic.npz").exists():
            continue
        geometry, modes = read(folder)
        try:
            assigned = bands.classify(geometry, modes)
        except ValueError as error:
            refused.append((row["id"], str(error)))
            continue
        n_read[row["set"]] += 1
        per_set.setdefault(row["set"], Counter()).update(assigned)
        share = bands.out_of_plane(geometry, modes)
        in_window = (modes.wavenumbers >= 600) & (modes.wavenumbers < 1050)
        window += int(in_window.sum())
        between += int((in_window & (share > 0.3) & (share < 0.7)).sum())
        found = Counter(assigned)
        for band, expected in expected_counts(row["smiles"]).items():
            if expected:
                molecules_with[band] += 1
                agree[band] += found[band] == expected
                if found[band] != expected and len(misses[band]) < 6:
                    misses[band].append((row["id"], row["smiles"], expected, found[band]))
    sets = sorted(per_set)
    print("| kind | band | " + " | ".join(f"{s} ({n_read[s]})" for s in sets) + " |")
    print("|---|---|" + "---|" * len(sets))
    for kind, kind_bands in bands.KINDS.items():
        for band in kind_bands:
            print(f"| {kind} | {band} | " + " | ".join(str(per_set[s][band]) for s in sets) + " |")
    print()
    for band in GROUPS:
        print(f"{band}: {agree[band]} of {molecules_with[band]} molecules have one stretch per group; misses {misses[band]}")
    print(f"modes in 600-1050: {window}; out-of-plane share between 0.3 and 0.7: {between}")
    print(f"refused: {len(refused)} {refused[:5]}")
    record = {"read": n_read, "modes": per_set, "agree": agree, "molecules_with": molecules_with, "misses": misses,
              "window_modes": window, "between_0.3_and_0.7": between, "refused": refused}
    temp = out.with_suffix(".tmp")
    with open(temp, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(record, handle, indent=1)
    os.replace(temp, out)


if __name__ == "__main__":
    main()
