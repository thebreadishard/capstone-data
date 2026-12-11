"""Per presentation of gate_v16.json: band shift, pairs reversed, and the x_low / F_int / pfeat gaps — is x_low's gap the reversal?"""
import json
import sys

d = json.load(open(sys.argv[1], encoding="utf-8"))


def walk(o, path=""):
    if isinstance(o, dict):
        if "kind" in o and isinstance(o.get("gaps"), dict):
            yield path, o
        for k, v in o.items():
            yield from walk(v, f"{path}/{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk(v, f"{path}[{i}]")


print("top keys:", list(d)[:12])
mol0 = d["molecules"][0]
print("molecule keys:", list(mol0))
pres0 = mol0["presentations"][0]
print("presentation keys:", list(pres0))
for m in d["molecules"]:
    for p in m["presentations"]:
        g = p.get("gaps") or p.get("inputs") or {}
        shift = p.get("band_shift_cm", p.get("max_band_shift_cm", p.get("shift_cm")))
        print(f'{m["name"][:22]:22s} {p["kind"]:9s} shift={shift} rev={g.get("pairs_reversed")} x_low={g.get("x_low")} '
              f'F_gauge={g.get("F_int_gauge")} pfeat={g.get("pfeat")} unmatched={g.get("primitives_unmatched")} one_side={g.get("pairs_one_side")}')
