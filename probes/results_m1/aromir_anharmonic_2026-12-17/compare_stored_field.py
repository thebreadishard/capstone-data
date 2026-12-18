"""Run aromir's anharmonic step on module 08's stored GFN2-xTB Hessians and compare with module 08.

TASKS 429. aromir's ``anharmonic.step.run`` is run whole on a module 08 result folder, with the
two tool calls (the xtb minimum and the dxtb Hessians) answered from that folder's stored
records instead of being computed. Every requested geometry is checked against the stored one,
so the displacements aromir would have asked for are compared too. A stored record is found by
its geometry, not by its name: module 08 displaced along ``qff_from_hessians.harmonic``'s modes,
whose signs the eigensolver chose, while aromir fixes them (largest component positive), so
module 08's ``mode08_p`` can be aromir's ``mode08_m``; a mode's sign leaves VPT2 unchanged.
Then every mode's and every
band's step is compared with module 08's ``anharmonic.json``, and every printed position with
module 08's ``pipeline.json``.

The bars are reported apart: module 08's runs of 19 Nov carry the artefact before amendment 2
(CH-stretch 6.21 cm⁻¹), aromir carries amendment 2 (9.15 cm⁻¹). Nothing else may differ.

Usage (aromir importable, e.g. PYTHONPATH=<aromir checkout>/src):
    python compare_stored_field.py <m08 result folder> <output folder>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from aromir.anharmonic import field, model, qff, step
from aromir.molecule import Geometry

GEOMETRY_TOL_BOHR = 1e-6
NUMBER_TOL = 1e-6
ROUNDED_TOL = 0.051
# A band's overlap with its B3LYP mode: the corrected bands come from aromir's own harmonic
# analysis (vibrations.vibrational_modes), module 08's from mode_intensities; the two project
# the rigid motions differently, which moves an overlap by about 1e-5 (benzene: 7e-6), far
# below the match's thresholds (0.5 one-to-one, 0.8 for a set).
OVERLAP_TOL = 1e-4


def stored_records(folder: Path) -> dict[str, qff.HessianRecord]:
    """Return module 08's stored dxtb Hessians by displacement name."""
    out = {}
    for path in sorted(folder.glob("anharmonic/xtb/*/X/hess/*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        out[path.stem] = qff.HessianRecord(
            path.stem,
            np.asarray(raw["molecule"]["geometry"], float),
            np.asarray(raw["return_result"], float).reshape(len(raw["molecule"]["geometry"]), -1),
        )
    if qff.REFERENCE_NAME not in out:
        sys.exit(f"no stored reference Hessian under {folder}")
    return out


def answer_from(
    stored: dict[str, qff.HessianRecord], worst: list[float], renamed: list[str]
) -> None:
    """Make aromir's field calls read the stored records, checking every geometry asked for."""

    def minimum(_tools, _symbols, _start, _folder, _log):
        return stored[qff.REFERENCE_NAME].geometry.reshape(-1, 3)

    def hessians(_tools, _symbols, geometries, _folder, _processes):
        out = []
        for name in sorted(geometries):
            wanted = np.ravel(geometries[name])
            gaps = {k: float(np.abs(wanted - r.geometry).max()) for k, r in stored.items()}
            closest = min(gaps, key=gaps.__getitem__)
            worst.append(gaps[closest])
            if gaps[closest] > GEOMETRY_TOL_BOHR:
                sys.exit(f"{name}: no stored geometry within {gaps[closest]:.2e} bohr")
            if closest != name:
                renamed.append(f"{name} <- {closest}")
            record = stored[closest]
            out.append(qff.HessianRecord(name, record.geometry, record.hessian))
        return out

    field.minimum = minimum
    field.hessians = hessians


def molecule_of(folder: Path) -> step.Molecule:
    """Return the step's molecule read from a module 08 result folder."""
    g = json.loads((folder / "geometry.json").read_text(encoding="utf-8"))
    geometry = Geometry(
        tuple(s.capitalize() for s in g["symbols"]), np.asarray(g["coords_bohr"], float).reshape(-1, 3)
    )
    with np.load(folder / "hessian_b3lyp_analytic.npz") as z:
        low = np.asarray(z["H_projected"], float)
    with np.load(folder / "correction.npz") as z:
        dh = np.asarray(z["dH"], float)
    smiles = json.loads((folder / "pipeline.json").read_text(encoding="utf-8"))["input"]["smiles"]
    return step.Molecule(smiles, geometry, low, low + dh)


def compare(ours: list[dict], theirs: list[dict], keys: tuple[str, ...], what: str) -> list[str]:
    """Return every difference between two lists of step records over ``keys``."""
    found = []
    if len(ours) != len(theirs):
        return [f"{what}: {len(ours)} here, {len(theirs)} in module 08"]
    for i, (a, b) in enumerate(zip(ours, theirs, strict=True)):
        for k in keys:
            x, y = a[k], b[k]
            if isinstance(x, float) and isinstance(y, float):
                tol = {"omega_cm": ROUNDED_TOL, "overlap": OVERLAP_TOL}.get(k, NUMBER_TOL)
                if what == "modes":
                    tol = NUMBER_TOL
                if abs(x - y) > tol:
                    found.append(f"{what} {i} {k}: {x!r} here, {y!r} in module 08")
            elif x != y:
                found.append(f"{what} {i} {k}: {x!r} here, {y!r} in module 08")
    return found


def bar_differences(ours: list[dict], theirs: list[dict]) -> dict[str, list]:
    """Return, per family, the bars printed here and in module 08 where they differ."""
    out: dict[str, set] = {}
    for a, b in zip(ours, theirs, strict=True):
        if a["bar_cm"] != b["bar_cm"]:
            out.setdefault(a["family"], set()).add((b["bar_cm"], a["bar_cm"]))
    return {k: sorted(v, key=str) for k, v in out.items()}


def printed_positions(ours: list[dict], folder: Path) -> list[str]:
    """Return every printed ν that differs from module 08's sticks."""
    sticks = json.loads((folder / "pipeline.json").read_text(encoding="utf-8"))["spectra"]["network"]["sticks"]
    found = []
    for i, (band, stick) in enumerate(zip(ours, sticks, strict=True)):
        here = step.band_entry(stick["omega_cm"], model.BandStep(**{k: band[k] for k in BAND_KEYS}))
        nu = here["position_cm"] if band["reason"] is None else None
        if nu != stick["nu_cm"]:
            found.append(f"band {i}: ν {nu!r} here, {stick['nu_cm']!r} in module 08")
    return found


MODE_KEYS = ("mode", "omega_cm", "family", "h", "o", "xtb_overlap", "delta_anh_cm", "reason",
             "error_not_measured", "window")
BAND_KEYS = ("mode", "overlap", "delta_anh_cm", "reason", "bar_cm", "error_not_measured", "set_wise")


def main(source: Path, out: Path) -> int:
    out.mkdir(parents=True, exist_ok=True)
    worst: list[float] = []
    renamed: list[str] = []
    answer_from(stored_records(source), worst, renamed)
    tools = field.Tools(Path("stored"), Path("stored"), "module 08's stored run", "module 08's stored run")
    prepared = step.Prepared(tools, model.load(), (1, 1))
    with (out / "anharmonic_step.log").open("w", encoding="utf-8") as log:
        outcome = step.run(prepared, molecule_of(source), out, log)
    ours = json.loads((out / step.RECORD_FILE).read_text(encoding="utf-8"))
    theirs = json.loads((source / "anharmonic.json").read_text(encoding="utf-8"))
    found = compare(ours["modes"], theirs["modes"], MODE_KEYS, "modes")
    found += compare(ours["bands"], theirs["bands"], ("omega_cm", *[k for k in BAND_KEYS if k != "bar_cm"]),
                     "bands")
    found += printed_positions(ours["bands"], source)
    report = {
        "source": str(source),
        "status": outcome.summary["status"],
        "requested_geometries": len(worst),
        "worst_geometry_gap_bohr": max(worst),
        "served_under_the_other_sign": renamed,
        "stepped_here": ours["summary"]["bands"],
        "stepped_in_module_08": theirs["summary"]["bands"],
        "differences": found,
        "bar_changes_module_08_to_here": {
            "modes": bar_differences(ours["modes"], theirs["modes"]),
            "bands": bar_differences(
                [{**b, "family": ours["modes"][b["mode"]]["family"] if b["mode"] is not None else None}
                 for b in ours["bands"]],
                [{**b, "family": theirs["modes"][b["mode"]]["family"] if b["mode"] is not None else None}
                 for b in theirs["bands"]],
            ),
        },
    }
    (out / "comparison.json").write_text(json.dumps(report, indent=1, default=str), encoding="utf-8")
    print(json.dumps(report, indent=1, default=str))
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]), Path(sys.argv[2])))
