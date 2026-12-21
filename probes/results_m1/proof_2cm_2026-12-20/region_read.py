"""The proof registration's read (TASKS 448): aromir's evaluation of a set of networks, cell by cell.

    python region_read.py <aromir src folder> <test-set folders> <release folder> <out.json>

aromir's `evaluate` is run first: it refuses a molecule outside the scope and release networks, and gives the whole-range
numbers of a record. Then every molecule is read once more as `evaluation.molecule_errors` reads it, keeping the ωB97X
position of each band's partner, and the cells of region_cells.py are filled. The two reads must agree on the whole range to
the record's decimals, or nothing is written.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

import numpy as np
import region_cells as rc


def molecule_bands(reference: Any, release: Any) -> rc.MoleculeBands:
    """One molecule's bands as aromir's evaluation pairs them, with each partner's ωB97X position."""
    from aromir import evaluation, families, spectrum, vibrations

    geometry, low_hessian, reference_hessian = evaluation.as_printed(reference, release)
    low = vibrations.vibrational_modes(low_hessian, geometry)
    target = vibrations.vibrational_modes(reference_hessian, geometry)
    corrections = release.corrections(reference.geometry, reference.hessian)
    corrected = vibrations.vibrational_modes(low_hessian + corrections.mean, geometry)
    to_target = spectrum.partners(corrected, target)
    family = families.classify(geometry, low)
    partner_cm = np.asarray(target.wavenumbers[to_target], dtype=float)
    return rc.MoleculeBands(reference.name, np.asarray(corrected.wavenumbers, dtype=float) - partner_cm, partner_cm,
                            tuple(family[index] for index in spectrum.partners(corrected, low)))


def agree(set_name: str, ours: dict[str, Any], record: dict[str, Any]) -> None:
    """Refuse a read whose whole-range numbers are not those of aromir's own evaluation."""
    for family, theirs in record["band_error_seed_mean"].items():
        mine = ours["beside"]["whole range"][family]
        same = all(mine.get(key) == theirs.get(key) for key in ("rms_cm", "n_modes", "n_molecules", "interval_cm"))
        if not same:
            raise SystemExit(f"set {set_name}, {family}: this read gives {mine}, aromir's evaluate {theirs}")


def write_json(path: Path, record: dict[str, Any]) -> None:
    if path.exists():
        raise SystemExit(f"{path} exists: a read is never overwritten")
    temp = path.with_suffix(".json.tmp")
    temp.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    os.replace(temp, path)


def print_set(name: str, block: dict[str, Any]) -> None:
    print(f"test set {name}: {block['n_molecules']} molecules, inside {rc.RANGE_CM[0]:.0f}-{rc.RANGE_CM[1]:.0f} cm-1")
    for family, one in block["judged"].items():
        print(f"  {family:11s} rms {one['rms_cm']:.2f}  interval {one['interval_cm']}  {one['n_modes']} bands of "
              f"{one['n_molecules']} molecules")
    other = block["beside"]["other inside the range"]
    print(f"  beside: other inside the range {other['rms_cm']} over {other['n_modes']} bands; share of bands within "
          f"{rc.LINE_CM:.2f} inside the range {block['beside']['share of bands within the line, inside the range']}")


def main() -> None:
    src, holdouts, release_folder, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
    sys.path.insert(0, src)
    from aromir import evaluation
    from aromir import release as release_module

    if out.exists():
        raise SystemExit(f"{out} exists: a read is never overwritten")
    release = release_module.load(release_folder)
    record = evaluation.evaluate(release, holdouts)
    sets: dict[str, Any] = {}
    for folder in sorted(p for p in holdouts.iterdir() if p.is_dir()):
        molecules = [molecule_bands(evaluation.read(path), release) for path in sorted(folder.glob("*.npz"))]
        sets[folder.name] = rc.read_set(molecules, evaluation.interval)
        agree(folder.name, sets[folder.name], record[folder.name])
        print_set(folder.name, sets[folder.name])
    word, cells = rc.verdict(sets)
    print(f"{word}" + (": " + "; ".join(cells) if cells else ""))
    write_json(out, {"release": str(release_folder), "network_version": release.network_version, "against": "ωB97X/6-31G*, harmonic",
                     "range_cm": list(rc.RANGE_CM), "line_cm": rc.LINE_CM, "verdict": word, "deciding_cells": cells, "sets": sets,
                     "aromir_evaluate": record})


if __name__ == "__main__":
    main()
