"""TASKS 349: module 05's and aromir's linear reference are one rule — the same e0 and the same Wilson B on every linear molecule.

For each corpus molecule with a linear centre (from a pin file): every LinearAngle centre's e0 from `internal_coords.linear_reference`
against `aromir.network.primitives.linear_reference`, and module 05's B (`e7_t2_sqm.internals`) against aromir's (`primitives.build`)
under the `molecule` reference, carried and canonical. Run with aromir's src and module 05's m05 on the path.

Usage: cross_check.py M05_DIR CORPUS_DIR PIN.json
"""

import json
import sys
from pathlib import Path

import numpy as np

SETTINGS = {"carried": {}, "canonical_cos": {"angle_choice": "canonical", "dihedral_encoding": "cos"}}


def main() -> int:
    """Print the largest differences; exit 1 past rounding."""
    m05, corpus, pin = (Path(p) for p in sys.argv[1:4])
    sys.path.insert(0, str(m05.resolve()))
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # probes/, for aromir_common
    import e7_t2_sqm as T2
    import internal_coords as IC
    from aromir.molecule import Geometry
    from aromir.network import primitives
    from aromir_common import aromir_symbol
    from geometric.internal import LinearAngle

    record = json.loads(pin.read_text(encoding="utf-8"))["molecules"]
    ids = sorted(i for i, r in record.items() if r["carried"].get("has_linear") == "True")
    worst_e0, worst_b, centres = 0.0, 0.0, 0
    for k, mol_id in enumerate(ids, 1):
        g = json.loads((corpus / "molecules" / mol_id / "geometry.json").read_text(encoding="utf-8"))
        coords = np.asarray(g["coords_bohr"], float)
        geometry = Geometry([aromir_symbol(s) for s in g["symbols"]], coords)
        built = primitives.build(geometry, primitives.PrimitiveSettings(linear_reference="molecule"))
        for p in built.internals:
            if isinstance(p, LinearAngle):
                centres += 1
                ours = IC.linear_reference(built.built_on.coords_bohr, p.a, p.b, p.c)
                worst_e0 = max(worst_e0, float(np.abs(ours - p.e0).max()))
        for kw in SETTINGS.values():
            B_m05 = T2.internals(g["symbols"], coords, IC.PrimitiveSettings(**kw, linear_reference="molecule"))[0]
            B_aromir = primitives.build(geometry, primitives.PrimitiveSettings(**kw, linear_reference="molecule")).wilson_b
            if B_m05.shape != B_aromir.shape:
                print(f"{mol_id}: B shapes differ {B_m05.shape} {B_aromir.shape}", flush=True)
                return 1
            worst_b = max(worst_b, float(np.abs(B_m05 - B_aromir).max()))
        if k % 25 == 0:
            print(f"cross: {k} of {len(ids)} read", flush=True)
    passed = worst_e0 <= 1e-12 and worst_b <= 1e-10
    print(f"cross done: {len(ids)} molecules, {centres} linear bends; largest e0 difference {worst_e0:.1e}, "
          f"largest B difference {worst_b:.1e}: {'PASS' if passed else 'FAIL'}", flush=True)
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
