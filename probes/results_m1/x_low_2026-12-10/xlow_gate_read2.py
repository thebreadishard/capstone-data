"""Split every failing listing/tie of gate_v16.json into 'reversal only' (same primitives, F_int equal) and 'primitive set differs',
with the largest band shift of each, per molecule."""
import json
import sys

d = json.load(open(sys.argv[1], encoding="utf-8"))
b0 = d["molecules"][0]["presentations"][0]["bands"]
print("bands keys:", list(b0) if isinstance(b0, dict) else type(b0))


def shift(p):
    b = p["bands"]
    for k in ("max_shift_cm", "max_abs_cm", "worst_cm", "max_cm"):
        if isinstance(b, dict) and k in b:
            return b[k]
    return b


for m in d["molecules"]:
    groups = {}
    for p in m["presentations"]:
        if p["kind"] not in ("listing", "tie"):
            continue
        g = p["inputs"]
        kind = "set differs" if g.get("primitives_unmatched") or g.get("F_int_gauge", 0) > 1e-6 else (
            "reversal only" if g.get("pairs_reversed") else "identical")
        s = p["bands"]["measurement"]["seed_max_cm"], p["bands"]["measurement"]["seed_mean_cm"]
        groups.setdefault(kind, []).append(s)
    print(f'{m["name"][:24]:24s} ' + " | ".join(f"{k}: n={len(v)} max {max(x[0] for x in v):.3f} (seed mean {max(x[1] for x in v):.3f})"
                                                for k, v in groups.items()))
