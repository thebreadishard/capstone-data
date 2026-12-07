"""TASKS 349 step 2: can a sign-covariant head reach the labels? A carrier per pair that turns sign with the rows.

Every primitive's B row has a sign by convention (the mirror turns the odd ones, a linear bend's reference turns both its bends,
an out-of-plane coordinate's atom order its own). The label ΔF_pq = (B⁺ᵀ ΔH B⁺)_pq turns with σ_p σ_q; a head that reads only
sign-free inputs can follow that only as ΔF_pq = Σ_c carrier_c,pq · h_c(sign-free inputs), with carriers that turn the same way.
Two candidates: the low level's own F_low,pq, and the Wilson G_pq = (B M⁻¹ Bᵀ)_pq of the geometry. Per off-diagonal pair of
pattern f: the label's share of the squared label sum in pairs where a carrier is small (relative to its RMS), and how large a
multiplier |ΔF/F_low| the head would need. Labels as the trainer reads them (the analytic pair where a folder has one, else the
finite-difference pair). Read-only on the corpus.

Usage: carrier_scan.py M05_DIR CORPUS_DIR OUT.tsv
"""

import csv
import json
import sys
from pathlib import Path

import numpy as np

THRESHOLDS = (1e-3, 1e-2, 1e-1)


def hessians(d: Path) -> tuple[np.ndarray, np.ndarray] | None:
    """Return the (B3LYP, ωB97X) projected Hessians the trainer reads, or None."""
    for tag in ("_analytic", ""):
        lo, hi = d / f"hessian_b3lyp{tag}.npz", d / f"hessian_wb97x{tag}.npz"
        if lo.is_file() and hi.is_file():
            with np.load(lo) as a, np.load(hi) as b:
                return np.asarray(a["H_projected"], float), np.asarray(b["H_projected"], float)
    return None


def molecule_rows(modules: dict, d: Path) -> list[tuple] | None:
    """Return (id, class, F_low, G, ΔF) for every off-diagonal pattern-f pair of one molecule."""
    T2, RB, RT = modules["T2"], modules["RB"], modules["RT"]
    pair = hessians(d)
    g = json.loads((d / "geometry.json").read_text(encoding="utf-8"))
    if pair is None or "masses_amu" not in g:
        return None
    lo, hi = pair
    coords = np.asarray(g["coords_bohr"], float)
    B, _types = T2.internals(g["symbols"], coords)
    Bp = np.linalg.pinv(B, rcond=RT.PINV_RCOND)
    F_low = Bp.T @ lo @ Bp
    dF = Bp.T @ (hi - lo) @ Bp
    inv_mass = np.repeat(1.0 / np.asarray(g["masses_amu"], float), 3)
    G = (B * inv_mass) @ B.T
    pairs, _feat, pcls, _B = RB.molecule_pairs(g["symbols"], coords, F_low, pattern="f")
    return [(d.name, int(c), F_low[i, j], G[i, j], dF[i, j]) for (i, j), c in zip(pairs, pcls, strict=True) if i != j]


def summary(rows: list[tuple]) -> list[str]:
    """Return the shares and multiplier quantiles over all rows."""
    F = np.array([r[2] for r in rows])
    G = np.array([r[3] for r in rows])
    dF = np.array([r[4] for r in rows])
    E = float((dF**2).sum())
    f_rel, g_rel = np.abs(F) / np.sqrt(np.mean(F**2)), np.abs(G) / np.sqrt(np.mean(G**2))
    lines = [f"pairs {len(rows)}; RMS F_low {np.sqrt(np.mean(F**2)):.3e}, G {np.sqrt(np.mean(G**2)):.3e}, label {np.sqrt(np.mean(dF**2)):.3e}"]
    for t in THRESHOLDS:
        lines.append(f"|carrier|/RMS < {t:g}: label share where F_low small {((dF**2)[f_rel < t]).sum() / E:.4f} "
                     f"({(f_rel < t).mean():.3f} of pairs); G small {((dF**2)[g_rel < t]).sum() / E:.4f}; "
                     f"both small {((dF**2)[(f_rel < t) & (g_rel < t)]).sum() / E:.4f} ({((f_rel < t) & (g_rel < t)).mean():.3f} of pairs)")
    ratio = np.abs(dF) / np.maximum(np.abs(F), 1e-300)
    q = np.quantile(ratio, [0.5, 0.9, 0.99, 0.999])
    lines.append(f"|ΔF/F_low| quantiles 50/90/99/99.9 %: {q[0]:.3g} {q[1]:.3g} {q[2]:.3g} {q[3]:.3g}; label share where it exceeds 1: "
                 f"{((dF**2)[ratio > 1]).sum() / E:.4f}, 10: {((dF**2)[ratio > 10]).sum() / E:.4f}")
    return lines


def main() -> None:
    """Scan every corpus molecule with a geometry and a Hessian pair."""
    m05, corpus, out = (Path(p) for p in sys.argv[1:4])
    sys.path.insert(0, str(m05.resolve()))
    import e7_rungB_pairs as RB
    import e7_t2_sqm as T2
    import rungC_targets as RT
    modules = {"T2": T2, "RB": RB, "RT": RT}
    dirs = [d for d in sorted((corpus / "molecules").iterdir()) if (d / "geometry.json").is_file()]
    rows: list[tuple] = []
    skipped = 0
    for k, d in enumerate(dirs, 1):
        got = molecule_rows(modules, d)
        if got is None:
            skipped += 1
        else:
            rows.extend(got)
        if k % 50 == 0:
            print(f"carrier: {k} of {len(dirs)} read", flush=True)
    tmp = out.with_suffix(".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["id", "pair_class", "F_low", "G", "dF"])
        w.writerows(rows)
    tmp.replace(out)
    for line in summary(rows):
        print(line, flush=True)
    print(f"carrier done: {len(dirs) - skipped} molecules, {skipped} without a Hessian pair", flush=True)


if __name__ == "__main__":
    main()
