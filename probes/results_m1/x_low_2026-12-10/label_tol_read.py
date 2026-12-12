"""TASKS 389: who the molecules with a large label change are (label_tol.json)."""
import json
import sys
from pathlib import Path

d = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["rows"]
real = {k: v for k, v in d.items() if not v["imaginary"]}
t = "0.001"
big = sorted(((v["tol"][t]["label_max"], k) for k, v in real.items()), reverse=True)[:20]
for lab, k in big:
    v, r = real[k], real[k]["tol"][t]
    kind = "".join("A" if v["analytic"][x] else "F" for x in ("b3lyp", "wb97x"))
    print(f"{k:22s} q={v['charge']} n={v['atoms']:2d} {kind} maps {r['maps']:2d} moved {r['moved_bohr']:.1e} dH low {r['H_change']['b3lyp']:.1e} "
          f"high {r['H_change']['wb97x']:.1e} low dw {r['low_max']:.2f} label {lab:.2f} at {r['label_at_cm']:.0f}; at 1e-2: {v['tol']['0.01']['label_max']:.2f}")
for tol in ("0.001", "0.003", "0.01"):
    over = [v for v in real.values() if v["tol"][tol]["label_max"] > 0.5]
    fd = sum(not (v["analytic"]["b3lyp"] and v["analytic"]["wb97x"]) for v in over)
    low = sum(v["tol"][tol]["label_at_cm"] < 400 for v in over)
    ch = sum(bool(v["charge"]) for v in over)
    print(f"tol {tol}: > 0.5 cm-1: {len(over)}; a finite-difference Hessian in {fd}; charged {ch}; the mode below 400 cm-1 in {low}")
only_wide = [k for k, v in real.items() if v["tol"]["0.01"]["label_max"] > 0.5 >= v["tol"]["0.001"]["label_max"]]
print("above 0.5 only at 1e-2:", [(k, round(real[k]["tol"]["0.01"]["label_max"], 2), f"{real[k]['tol']['0.01']['moved_bohr']:.1e}") for k in only_wide])
allfd = sum(not (v["analytic"]["b3lyp"] and v["analytic"]["wb97x"]) for v in real.values())
print(f"of {len(real)} without imaginary modes: {allfd} have a finite-difference Hessian, {sum(bool(v['charge']) for v in real.values())} charged")
