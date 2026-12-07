"""TASKS 349 probe: how well the molecule fixes each linear bend's reference direction, over the corpus.

For every LinearAngle centre a-b-c of the carried construction (geomeTRIC, input order), the candidate
rule: e0 is the principal axis of the off-axis atoms' perpendicular second moment about b (weights
1/r^2), its sign set by the first atom, in listing order, whose projection on e0 reaches a share of
the largest. Written per centre: the relative gap between the two in-plane eigenvalues (the axis is
ill-defined as it closes), the chosen atom's share and the best share below the cut (the sign rule's
margin), and the weighted third moment relative to its scale (the earlier sign rule). Geometry only.
"""

import csv
import json
import sys
from pathlib import Path

import numpy as np
from geometric.internal import LinearAngle, PrimitiveInternalCoordinates
from geometric.molecule import Molecule

BOHR2ANG = 0.529177210903
SIGN_SHARE = 0.1


def centre_row(xyz: np.ndarray, a: int, b: int, c: int) -> dict[str, float]:
    """Return the reference rule's margins at one linear centre."""
    ev = xyz[c] - xyz[a]
    ev /= np.linalg.norm(ev)
    r = np.delete(xyz, b, axis=0) - xyz[b]
    p = r - np.outer(r @ ev, ev)
    w = 1.0 / np.einsum("ij,ij->i", r, r)
    T = (w[:, None] * p).T @ p
    lam, vecs = np.linalg.eigh(T)
    e0 = vecs[:, -1]
    proj = p @ e0
    share = np.abs(proj) / np.abs(proj).max()
    chosen = int(np.flatnonzero(share >= SIGN_SHARE)[0])
    below = share[share < SIGN_SHARE]
    third = float((w * proj**3).sum())
    scale = float((w * np.abs(proj) ** 3).sum())
    return {
        "gap": float((lam[2] - lam[1]) / lam[2]),
        "plane_share": float(lam[1] / lam[2]),
        "axis_share": float(lam[0] / lam[2]),
        "chosen_share": float(share[chosen]),
        "best_below": float(below.max()) if below.size else 0.0,
        "third_rel": third / scale,
    }


def main() -> None:
    """Scan the corpus molecules the earlier count found with linear centres."""
    corpus, count_csv, out = (Path(x) for x in sys.argv[1:4])
    with count_csv.open(encoding="utf-8") as f:
        ids = [row["id"] for row in csv.DictReader(f) if int(row["n_linear_centres"]) > 0]
    rows = []
    for k, mol_id in enumerate(ids, 1):
        g = json.loads((corpus / "molecules" / mol_id / "geometry.json").read_text(encoding="utf-8"))
        xyz = np.asarray(g["coords_bohr"], float)
        m = Molecule()
        m.elem = [s.capitalize() for s in g["symbols"]]
        m.xyzs = [xyz * BOHR2ANG]
        ic = PrimitiveInternalCoordinates(m, build=True, connect=True, addcart=False)
        seen = set()
        for prim in ic.Internals:
            if isinstance(prim, LinearAngle) and (prim.a, prim.b, prim.c) not in seen:
                seen.add((prim.a, prim.b, prim.c))
                rows.append({"id": mol_id, "a": prim.a, "b": prim.b, "c": prim.c} | centre_row(xyz, prim.a, prim.b, prim.c))
        if k % 25 == 0:
            print(f"scan: {k} of {len(ids)} read", flush=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    gaps = np.array([r["gap"] for r in rows])
    margin = np.array([r["best_below"] for r in rows])
    third = np.abs([r["third_rel"] for r in rows])
    print(f"scan done: {len(ids)} molecules, {len(rows)} centres; gap min {gaps.min():.2e}, "
          f"< 1e-3: {(gaps < 1e-3).sum()}; best share below the sign cut max {margin.max():.3f}; "
          f"|third moment| rel < 1e-6: {(third < 1e-6).sum()}", flush=True)


if __name__ == "__main__":
    main()
