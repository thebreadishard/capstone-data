"""TASKS 389: how far symmetrizing moves each molecule's label (wB97X - B3LYP harmonic wavenumber per mode, sorted), per tolerance.

    python label_tol.py <plan folder with the symmetry code> <corpus/molecules> <out.json>

Per folder and tolerance: the number of maps, the largest atom move, each Hessian's relative change under the averaging, and the
largest change of a B3LYP wavenumber and of a label. Read-only on the corpus."""
import json
import sys
import time
from pathlib import Path

import numpy as np

PLAN, CORPUS, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
sys.path.insert(0, str(PLAN / "modules" / "05_support_predictor" / "m05"))
import molecular_symmetry as MS  # noqa: E402

TOLS = (1e-3, 3e-3, 1e-2)
TO_CM = 5140.4871
LEVELS = ("b3lyp", "wb97x")


def wavenumbers(H: np.ndarray, masses: np.ndarray) -> np.ndarray:
    w = np.repeat(masses, 3) ** -0.5
    lam = np.linalg.eigvalsh(H * w[:, None] * w[None, :])
    lam = lam[np.argsort(np.abs(lam))][6:]
    return np.sort(np.sign(lam) * np.sqrt(np.abs(lam)) * TO_CM)


def stored(d: Path) -> tuple[dict, dict]:
    H, analytic = {}, {}
    for tag in LEVELS:
        analytic[tag] = (d / f"hessian_{tag}_analytic.npz").is_file()
        with np.load(d / f"hessian_{tag}{'_analytic' if analytic[tag] else ''}.npz") as z:
            H[tag] = np.array(z["H_projected"])
    return H, analytic


def row(d: Path) -> dict:
    g = json.loads((d / "geometry.json").read_text(encoding="utf-8"))
    symbols, x, m = list(g["symbols"]), np.asarray(g["coords_bohr"], float), np.asarray(g["masses_amu"], float)
    H, analytic = stored(d)
    w0 = {t: wavenumbers(H[t], m) for t in LEVELS}
    out = {"atoms": len(m), "charge": g.get("charge"), "analytic": analytic, "imaginary": bool((w0["b3lyp"] < 0).any() or (w0["wb97x"] < 0).any()),
           "tol": {}}
    for tol in TOLS:
        try:
            y, maps = MS.symmetrized_geometry(symbols, x, tol)
        except ValueError as e:
            out["tol"][str(tol)] = {"refused": str(e)[:120]}
            continue
        Hs = {t: MS.symmetrized_hessian(H[t], maps) for t in LEVELS}
        w1 = {t: wavenumbers(Hs[t], m) for t in LEVELS}
        label = np.abs((w1["wb97x"] - w1["b3lyp"]) - (w0["wb97x"] - w0["b3lyp"]))
        k = int(np.argmax(label))
        out["tol"][str(tol)] = {
            "maps": len(maps), "moved_bohr": float(np.abs(y - x).max()),
            "H_change": {t: float(np.abs(Hs[t] - H[t]).max() / np.abs(H[t]).max()) for t in LEVELS},
            "low_max": float(np.abs(w1["b3lyp"] - w0["b3lyp"]).max()), "label_max": float(label[k]), "label_at_cm": float(w0["b3lyp"][k])}
    return out


def main() -> None:
    rows, skipped, t0 = {}, [], time.time()
    folders = sorted(p for p in CORPUS.iterdir() if p.is_dir())
    for k, d in enumerate(folders, 1):
        try:
            rows[d.name] = row(d)
        except (OSError, KeyError) as e:
            skipped.append((d.name, type(e).__name__))
        if k % 200 == 0:
            print(f"{k}/{len(folders)} {time.time() - t0:.0f} s", flush=True)
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps({"tols": TOLS, "rows": rows, "skipped": skipped}, indent=1), encoding="utf-8")
    tmp.replace(OUT)
    print(f"{len(rows)} molecules, {len(skipped)} skipped, {time.time() - t0:.0f} s")
    for tol in TOLS:
        r = [v["tol"][str(tol)] | {"imag": v["imaginary"]} for v in rows.values()]
        ok = [v for v in r if "refused" not in v]
        real = [v for v in ok if not v["imag"]]
        counts = {c: sum(v["label_max"] > c for v in real) for c in (0.1, 0.5, 1.0)}
        print(f"tol {tol:g}: refused {len(r) - len(ok)}, more than one map {sum(v['maps'] > 1 for v in ok)}, moved > 1e-3: "
              f"{sum(v['moved_bohr'] > 1e-3 for v in ok)}; label change (no imaginary mode, {len(real)}): {counts}, "
              f"largest {max(v['label_max'] for v in real):.2f}; with imaginary modes > 0.5: {sum(v['label_max'] > 0.5 for v in ok)}")


if __name__ == "__main__":
    main()
