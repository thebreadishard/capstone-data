"""Hypothesis for the 'primitive set differs' listings of gate_v16: RDKit's tie-break picks a different canonical order when graph-equivalent
atoms are not geometrically equivalent. Per failing molecule and listing: does the canonical order land on the same atoms, and how many
geomeTRIC primitives (as atom tuples in stored numbering) differ?"""
import json
import sys
from pathlib import Path

import numpy as np

PLAN = Path(r"C:\Users\thebr\Documents\CapstonePlan\plans\05_delta-probed-ir-pipeline")
sys.path.insert(0, str(PLAN / "modules" / "05_support_predictor" / "m05"))
import internal_coords as IC  # noqa: E402
from geometric.internal import PrimitiveInternalCoordinates  # noqa: E402
from geometric.molecule import Molecule  # noqa: E402

BOHR2ANG = 0.529177210903
gate = json.loads((PLAN / "probes/results_m1/invariance_gate_2026-12-10/gate_v16.json").read_text(encoding="utf-8"))
CORPUS = PLAN / "modules" / "05_support_predictor" / "corpus" / "molecules"


def prim_keys(symbols, coords, order):
    """geomeTRIC primitives built on the atoms in `order`, as (class, atom tuple in input numbering) — orientation-free."""
    s = [symbols[k].capitalize() for k in order]
    M = Molecule(); M.elem = s; M.xyzs = [np.asarray(coords)[order] * BOHR2ANG]
    ic = PrimitiveInternalCoordinates(M, build=True, connect=True, addcart=False)
    keys = set()
    for p in ic.Internals:
        atoms = [getattr(p, x) for x in ("a", "b", "c", "d") if hasattr(p, x)]
        atoms = [int(order[a]) for a in atoms]
        name = type(p).__name__
        if name in ("Distance",):
            atoms = sorted(atoms)
        elif name in ("Angle", "LinearAngle", "Dihedral"):
            atoms = min(atoms, atoms[::-1])
        keys.add((name, tuple(atoms), getattr(p, "axis", None)))
    return keys


for m in gate["molecules"]:
    if m["name"] not in ("diphenyl ether", "diphenylacetylene", "9-methylanthracene", "benzene", "biphenyl"):
        continue
    g = json.loads((CORPUS / m["id"] / "geometry.json").read_text(encoding="utf-8"))
    sym, x = list(g["symbols"]), np.asarray(g["coords_bohr"], float)
    o_ref = IC.canonical_order(sym, x)
    ref = prim_keys(sym, x, o_ref)
    for p in m["presentations"]:
        if p["kind"] not in ("listing", "tie"):
            continue
        perm = np.asarray(p["perm"])                      # presented atom i is stored atom perm[i]
        o_cur = IC.canonical_order([sym[k] for k in perm], x[perm])
        same_order = bool(np.array_equal(perm[o_cur], o_ref))
        cur = prim_keys([sym[k] for k in perm], x[perm], o_cur)
        cur = {(n, tuple(int(perm[a]) for a in t) if n != "Distance" else tuple(sorted(int(perm[a]) for a in t)), ax) for n, t, ax in cur}
        cur = {(n, t if n == "Distance" else min(t, t[::-1]), ax) for n, t, ax in cur}
        gi = p["inputs"]
        print(f'{m["name"][:20]:20s} {p["kind"]:7s} unmatched={gi["primitives_unmatched"]} same_canonical_order={same_order!s:5s} '
              f'prims_only_ref={len(ref - cur)} only_cur={len(cur - ref)} {sorted(ref - cur)[:2]} band={p["bands"]["measurement"]["seed_max_cm"]:.3f}')
