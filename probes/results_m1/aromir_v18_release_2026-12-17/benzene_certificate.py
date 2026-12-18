"""aromir's benzene certificate on module 08's stored computation, compared band by band with module 08's (TASKS 380, part D).

    python benzene_certificate.py <module 08's benzene folder> <out folder>

Module 08's run `probes/runspecs/benzene_v18_release_2026-12-16.json` kept the molecule as it computed it in `as_computed/`
(geometry.json, hessian_b3lyp_analytic.npz with pyscf's raw analytic Hessian, dipole_b3lyp_cphf.npz with the polar tensor). This
script takes that low level, puts the molecule in aromir's canonical order, and runs aromir's own path from the low level on:
`pipeline.corrected` (the molecule averaged over its symmetries as v1.8's recipe says, the networks' correction) and
`certificate.build` (bands, licence, own spread), with the release bundled in the aromir source on PYTHONPATH. No quantum chemistry
is run. It writes aromir's certificate.json and certificate.md and a comparison of every band: the corrected harmonic position of the
seeds' mean unrounded (aromir: its averaged molecule's low.hessian + the mean ΔH; module 08: its stored geometry.json with
H_projected + correction.npz's dH, as m08/pipeline.py builds them), the printed positions, family, licence, seed range and own
spread. Module 08's anharmonic step (off by default, not in aromir) is not compared. Exits 1 when an unrounded position differs by
more than TOL_CM, or a printed position, family, licence, seed range or own spread differs.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from dataclasses import asdict
from pathlib import Path

import numpy as np
from aromir import admission, certificate, geometry, lowlevel, pipeline, release, response, vibrations
from aromir.constants import ANGSTROM_PER_BOHR
from aromir.molecule import Geometry
from aromir.own_spread import coordinate_index

TOL_CM = 1e-3
"""Unrounded positions; the two codes' ΔH agree to 3e-7 relative (aromir's network pins), which moves a band by about 1e-5."""
SMILES = "c1ccccc1"


def write_json(path: Path, record: object) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def stored_low_level(folder: Path) -> tuple[Geometry, lowlevel.LowLevel]:
    """Return module 08's computed molecule and low level, in aromir's canonical order."""
    stored = json.loads((folder / "as_computed" / "geometry.json").read_text(encoding="utf-8"))
    molecule = Geometry(tuple(stored["symbols"]), np.asarray(stored["coords_bohr"], float))
    with np.load(folder / "as_computed" / "hessian_b3lyp_analytic.npz") as z:
        hessian, energy = np.asarray(z["H_raw"], float), float(z["energy"])
    with np.load(folder / "as_computed" / "dipole_b3lyp_cphf.npz") as z:
        apt = np.asarray(z["apt"], float)
        residual = float(z["cphf_residual_after"])
        sum_rule = float(z["sum_rule_max"])
    lines = [str(molecule.n_atoms), "module 08's computed benzene"]
    lines += [f"{s} {x:.12f} {y:.12f} {z:.12f}" for s, (x, y, z) in zip(molecule.symbols, molecule.coords_bohr * ANGSTROM_PER_BOHR, strict=True)]
    with tempfile.TemporaryDirectory() as scratch:
        xyz = Path(scratch) / "stored_benzene.xyz"
        xyz.write_text("\n".join(lines) + "\n", encoding="utf-8")
        order = tuple(geometry.canonical_order(admission.read(xyz).molecule))
    index = coordinate_index(order)
    ordered = Geometry(tuple(molecule.symbols[k] for k in order), molecule.coords_bohr[list(order)])
    low = lowlevel.LowLevel(
        energy=energy,
        hessian=hessian[np.ix_(index, index)],
        polar_tensor=apt[:, index],
        refinement=response.Refinement(residual, residual, 0, 0),
        sum_rule_violation=sum_rule,
        seconds=0.0,
    )
    return ordered, low


def m08_positions(folder: Path) -> np.ndarray:
    """Return module 08's unrounded corrected positions: its stored molecule's H_projected + the mean dH it stored."""
    stored = json.loads((folder / "geometry.json").read_text(encoding="utf-8"))
    molecule = Geometry(tuple(stored["symbols"]), np.asarray(stored["coords_bohr"], float))
    with np.load(folder / "hessian_b3lyp_analytic.npz") as z:
        hessian = np.asarray(z["H_projected"], float)
    with np.load(folder / "correction.npz") as z:
        delta = np.asarray(z["dH"], float)
    return np.sort(vibrations.vibrational_modes(hessian + delta, molecule).wavenumbers)


def compared(ours: dict, theirs: dict, unrounded: tuple[np.ndarray, np.ndarray]) -> dict:
    """Return the band-by-band comparison, bands sorted by position on both sides."""
    a = sorted(ours["bands"], key=lambda band: band["wavenumber_cm"])
    b = sorted(theirs["bands"], key=lambda band: band["network_cm"])
    mine, module = unrounded
    if not len(a) == len(b) == len(mine) == len(module):
        raise SystemExit(f"aromir has {len(a)} bands ({len(mine)} unrounded), module 08 {len(b)} ({len(module)})")
    rows = [{
        "aromir_unrounded_cm": float(u), "m08_unrounded_cm": float(v), "unrounded_diff_cm": float(abs(u - v)),
        "printed_cm": [x["wavenumber_cm"], y["network_cm"]],
        "family": [x["family"], y["family"]], "licensed": [x["licensed"], y["licensed"]],
        "seed_range_cm": [[round(w, 1) for w in x["seed_range_cm"]], y["seed_range_cm"]],
        "own_spread_cm": [x["own_spread_cm"], y["own_spread_cm"]],
    } for x, y, u, v in zip(a, b, mine, module, strict=True)]
    worst = max(row["unrounded_diff_cm"] for row in rows)
    differ = {name: sum(row[name][0] != row[name][1] for row in rows)
              for name in ("printed_cm", "family", "licensed", "seed_range_cm", "own_spread_cm")}
    return {"tolerance_cm": TOL_CM, "largest_unrounded_difference_cm": worst, "n_bands": len(rows), "differ": differ,
            "m08_licensed_families": theirs["licence"]["licensed_families"],
            "passed": worst <= TOL_CM and not any(differ.values()), "bands": rows}


def main() -> None:
    folder, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    loaded = release.load(release.bundled())
    if loaded.network_version != "1.8":
        raise SystemExit(f"the bundled release is v{loaded.network_version}, not v1.8")
    minimum, low = stored_low_level(folder)
    admitted = admission.admit(admission.read(SMILES))
    molecule, low, symmetrization, corrections = pipeline.corrected(minimum, low, loaded)
    record = certificate.build(admitted, molecule, low, corrections, loaded)
    record["symmetrized"] = None if symmetrization is None else asdict(symmetrization)
    write_json(out / "certificate.json", record)
    (out / "certificate.md").write_text(certificate.to_markdown(record), encoding="utf-8")
    theirs = json.loads((folder / "certificate.json").read_text(encoding="utf-8"))
    mine = np.sort(vibrations.vibrational_modes(low.hessian + corrections.mean, molecule).wavenumbers)
    result = compared(record, theirs, (mine, m08_positions(folder)))
    write_json(out / "comparison.json", result)
    print(f"aromir v{loaded.network_version} vs module 08 on benzene: {result['n_bands']} bands, largest unrounded position "
          f"difference {result['largest_unrounded_difference_cm']:.2e} cm-1 (tolerance {TOL_CM}); bands that differ: "
          f"{result['differ']}; symmetrized {record['symmetrized']}", flush=True)
    for row in result["bands"]:
        print(f"  {row['aromir_unrounded_cm']:10.4f} {row['m08_unrounded_cm']:10.4f} {row['unrounded_diff_cm']:.1e} "
              f"{row['printed_cm']} {row['family']} {row['licensed']} seeds {row['seed_range_cm']} spread {row['own_spread_cm']}",
              flush=True)
    print("PASS" if result["passed"] else "FAIL", flush=True)
    sys.exit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
