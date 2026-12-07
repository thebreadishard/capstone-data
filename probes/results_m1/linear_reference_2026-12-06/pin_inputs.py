"""TASKS 349 regression pin: module 05's primitive-built inputs for every corpus molecule, as hashes.

Run once with the trunk's code and once with the branch's: under the carried and the canonical settings it
hashes Wilson B from both builders (`e7_t2_sqm.internals`, `e7_rungB_pairs.molecule_pairs`), the pattern's
pairs, features and classes, and the parities (`rungC_hybrid.primitive_parity`). F_low is a fixed
pseudo-random symmetric matrix per molecule: what the code derives from the real one downstream does not
change with the primitives' construction. `--linear-reference` passes that setting (the branch's only).

Usage: pin_inputs.py M05_DIR CORPUS_DIR OUT.json [--linear-reference lab|molecule]
"""

import argparse
import hashlib
import json
import sys
import zlib
from pathlib import Path

import numpy as np

SETTINGS = {"carried": {}, "canonical_cos": {"angle_choice": "canonical", "dihedral_encoding": "cos"}}


def digest(*arrays: object) -> str:
    """Return one sha256 over the arrays' dtypes, shapes and bytes."""
    h = hashlib.sha256()
    for a in arrays:
        arr = np.ascontiguousarray(np.asarray(a))
        h.update(f"{arr.dtype}{arr.shape}".encode())
        h.update(arr.tobytes())
    return h.hexdigest()


def pin_one(modules: dict, symbols: list[str], coords: np.ndarray, settings: object, mol_id: str) -> dict[str, str]:
    """Return the hashes of one molecule's inputs under one setting, or the error each builder raised."""
    T2, RB, RH = modules["T2"], modules["RB"], modules["RH"]
    out: dict[str, str] = {}
    try:
        B, types = T2.internals(symbols, coords, settings)
        out["t2_B"] = digest(B)
        out["has_linear"] = str(any(t[0] == "linear" for t in types))
    except Exception as error:  # noqa: BLE001  the pin records what each side raises
        out["t2_B"] = f"error: {type(error).__name__}: {error}"
        return out
    rng = np.random.default_rng(zlib.crc32(mol_id.encode()))
    A = rng.normal(size=(len(B), len(B)))
    F_low = (A + A.T) / 2
    try:
        pairs, pfeat, pcls, B2 = RB.molecule_pairs(symbols, coords, F_low, settings=settings)
        out["pairs"] = digest(pairs, pfeat, pcls)
        out["rb_B"] = digest(B2)
    except Exception as error:  # noqa: BLE001
        out["pairs"] = f"error: {type(error).__name__}: {error}"
    try:
        odd, s = RH.primitive_parity(list(symbols), coords, settings)
        out["parity"] = digest(odd, s)
    except Exception as error:  # noqa: BLE001
        out["parity"] = f"error: {type(error).__name__}: {error}"
    return out


def main() -> None:
    """Pin every corpus molecule with a geometry."""
    ap = argparse.ArgumentParser()
    ap.add_argument("m05", type=Path)
    ap.add_argument("corpus", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--linear-reference", default=None)
    ap.add_argument("--limit", type=int, default=None, help="the first N molecules only (a smoke)")
    a = ap.parse_args()
    sys.path.insert(0, str(a.m05.resolve()))
    import e7_rungB_pairs as RB  # from the code root named on the command line
    import e7_t2_sqm as T2
    import internal_coords as IC
    import rungC_hybrid as RH
    modules = {"T2": T2, "RB": RB, "RH": RH}
    extra = {} if a.linear_reference is None else {"linear_reference": a.linear_reference}
    settings = {name: IC.PrimitiveSettings(**kw, **extra) for name, kw in SETTINGS.items()}
    dirs = [d for d in sorted((a.corpus / "molecules").iterdir()) if (d / "geometry.json").is_file()][: a.limit]
    record: dict[str, dict] = {}
    for k, d in enumerate(dirs, 1):
        g = json.loads((d / "geometry.json").read_text(encoding="utf-8"))
        coords = np.asarray(g["coords_bohr"], float)
        record[d.name] = {name: pin_one(modules, g["symbols"], coords, s, d.name) for name, s in settings.items()}
        if k % 50 == 0:
            print(f"pin: {k} of {len(dirs)} read", flush=True)
    tmp = a.out.with_suffix(".tmp")
    tmp.write_text(json.dumps({"m05": str(a.m05), "linear_reference": a.linear_reference, "molecules": record}, indent=0),
                   encoding="utf-8")
    tmp.replace(a.out)
    n_lin = sum(r["carried"].get("has_linear") == "True" for r in record.values())
    n_err = sum(v.startswith("error") for r in record.values() for s in r.values() for v in s.values())
    print(f"pin done: {len(record)} molecules, {n_lin} with linear centres, {n_err} builder errors", flush=True)


if __name__ == "__main__":
    main()
