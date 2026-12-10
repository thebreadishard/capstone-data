"""TASKS 236 step 2 regression pin: module 05's B⁺ from numpy's cutoffs against `internal_coords.pseudo_inverse`, every corpus molecule.

For each molecule with a geometry and each of two settings (the carried construction; the retrain's canonical angles with the
molecule's linear reference — the encoding does not enter B) it builds Wilson B with `e7_t2_sqm.internals` and records:
singular values 3N − 6 and 3N − 5 as shares of the largest, how many values numpy's default cutoff (inputs, eval) and the label
cutoff `rcond=1e-10` (`rungC_targets.projected_target`) keep, whether the count rule refuses B, and the largest |old − new| of B⁺
over max|new| for both old routes. A molecule where a cutoff keeps another count than 3N − 6 is listed by id.

Usage: pinv_pin.py M05_DIR CORPUS_DIR OUT.json [--limit N]
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

SETTINGS = {"carried": {}, "retrain": {"angle_choice": "canonical", "dihedral_encoding": "cos", "linear_reference": "molecule"}}
LABEL_RCOND = 1e-10
DEFAULT_RCOND = 1e-15


def kept(values: np.ndarray, rcond: float) -> int:
    """How many singular values numpy's pinv keeps at this cutoff."""
    return int(np.sum(values > rcond * values[0]))


def relative_gap(old: np.ndarray, new: np.ndarray) -> float:
    """Largest |old − new| over the largest |new|."""
    return float(np.abs(old - new).max() / np.abs(new).max())


def pin_one(T2: object, IC: object, symbols: list[str], coords: np.ndarray, settings: object) -> dict:
    """The record of one molecule under one setting, or the error the builder or the count rule raised."""
    try:
        B, _types = T2.internals(symbols, coords, settings)
    except Exception as error:  # noqa: BLE001  the pin records what the builder raises
        return {"build_error": f"{type(error).__name__}: {error}"}
    n_internal = B.shape[1] - 6
    values = np.linalg.svd(B, compute_uv=False)
    out = {"n_internal": n_internal, "real": float(values[n_internal - 1] / values[0]),
           "null": float(values[n_internal] / values[0]) if len(values) > n_internal else 0.0,
           "kept_default": kept(values, DEFAULT_RCOND), "kept_label": kept(values, LABEL_RCOND)}
    try:
        new = IC.pseudo_inverse(B)
    except ValueError as error:
        out["refused"] = str(error)
        return out
    out["gap_default"] = relative_gap(np.linalg.pinv(B), new)
    out["gap_label"] = relative_gap(np.linalg.pinv(B, rcond=LABEL_RCOND), new)
    return out


def summary(record: dict) -> dict:
    """Per setting: counts of refusals and of other counts, the largest gaps where the count agrees, and the ids that differ."""
    out = {}
    for name in SETTINGS:
        rows = {i: r[name] for i, r in record.items()}
        ok = {i: r for i, r in rows.items() if "gap_default" in r}
        same_default = [r["gap_default"] for r in ok.values() if r["kept_default"] == r["n_internal"]]
        same_label = [r["gap_label"] for r in ok.values() if r["kept_label"] == r["n_internal"]]
        out[name] = {
            "molecules": len(rows),
            "build_errors": sorted(i for i, r in rows.items() if "build_error" in r),
            "refused": sorted(i for i, r in rows.items() if "refused" in r),
            "default_other_count": sorted(i for i, r in ok.items() if r["kept_default"] != r["n_internal"]),
            "label_other_count": sorted(i for i, r in ok.items() if r["kept_label"] != r["n_internal"]),
            "largest_gap_default_same_count": max(same_default, default=0.0),
            "largest_gap_label_same_count": max(same_label, default=0.0),
            "smallest_real": min((r["real"] for r in ok.values()), default=None),
            "largest_null": max((r["null"] for r in ok.values()), default=None),
        }
    return out


def main() -> None:
    """Pin every corpus molecule with a geometry."""
    ap = argparse.ArgumentParser()
    ap.add_argument("m05", type=Path)
    ap.add_argument("corpus", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--limit", type=int, default=None, help="the first N molecules only (a smoke)")
    a = ap.parse_args()
    sys.path.insert(0, str(a.m05.resolve()))
    import e7_t2_sqm as T2  # from the code root named on the command line
    import internal_coords as IC
    settings = {name: IC.PrimitiveSettings(**kw) for name, kw in SETTINGS.items()}
    dirs = [d for d in sorted((a.corpus / "molecules").iterdir()) if (d / "geometry.json").is_file()][: a.limit]
    record: dict[str, dict] = {}
    for k, d in enumerate(dirs, 1):
        g = json.loads((d / "geometry.json").read_text(encoding="utf-8"))
        coords = np.asarray(g["coords_bohr"], float)
        record[d.name] = {name: pin_one(T2, IC, g["symbols"], coords, s) for name, s in settings.items()}
        if k % 50 == 0:
            print(f"pin: {k} of {len(dirs)} read", flush=True)
    result = {"m05": str(a.m05), "numpy": np.__version__, "summary": summary(record), "molecules": record}
    tmp = a.out.with_suffix(".tmp")
    tmp.write_text(json.dumps(result, indent=1), encoding="utf-8")
    tmp.replace(a.out)
    for name, s in result["summary"].items():
        print(f"pin {name}: {s['molecules']} molecules, {len(s['build_errors'])} build errors, {len(s['refused'])} refused, "
              f"default cutoff other count {len(s['default_other_count'])}, label cutoff other count {len(s['label_other_count'])}, "
              f"largest gap where the count agrees {s['largest_gap_default_same_count']:.1e} / {s['largest_gap_label_same_count']:.1e}, "
              f"smallest real {s['smallest_real']}, largest null {s['largest_null']}", flush=True)
    print(f"pin done: {len(record)} molecules", flush=True)


if __name__ == "__main__":
    main()
