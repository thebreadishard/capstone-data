"""Write aromir's test fixture of the anharmonic model on benzene, from module 08's stored run.

TASKS 429. The fixture holds what the model reads — benzene's geometry, its B3LYP Hessian, the
v1.4 networks' correction, and the GFN2-xTB field's GVPT2 shifts, marks and modes as aromir
computes them from module 08's stored dxtb Hessians (compare_stored_field.py shows these give
module 08's steps to 1e-6) — and what module 08 recorded of every mode's and band's step.
The test (aromir's tests/test_anharmonic_model.py) runs the model on the first and compares
with the second, so the model is held to module 08 without the 61 Hessians.

Usage (aromir importable):
    python make_benzene_fixture.py <m08 benzene result folder> <aromir tests/data folder>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from aromir.anharmonic import qff, vpt2
from compare_stored_field import molecule_of, stored_records


def main(source: Path, out: Path) -> None:
    molecule = molecule_of(source)
    field = qff.from_records(list(stored_records(source).values()), molecule.geometry.symbols)
    label = vpt2.gvpt2(field, molecule.geometry.symbols)
    np.savez_compressed(
        out / "anharmonic_benzene.npz",
        symbols=np.array(molecule.geometry.symbols),
        coords_bohr=molecule.geometry.coords_bohr,
        low_hessian=molecule.low_hessian,
        correction=molecule.corrected_hessian - molecule.low_hessian,
        xtb_delta_cm=label.nu_gvpt2 - field.force_field.omega_cm,
        xtb_marked=label.marked,
        xtb_q=field.unaligned_q,
    )
    recorded = json.loads((source / "anharmonic.json").read_text(encoding="utf-8"))
    expected = {
        "source": "module 08's anharmonic.json of pipeline_benzene_anharmonic_v3_2026-11-19 "
        "(networks v1.4, artefact x2star_v3 before amendment 2)",
        "smiles": "c1ccccc1",
        "modes": recorded["modes"],
        "bands": recorded["bands"],
    }
    (out / "anharmonic_benzene_module08.json").write_text(
        json.dumps(expected, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
