"""TASKS 349: compare the branch's input pins with the trunk's.

Passes when (1) the branch under `lab` reproduces the trunk's every hash, and (2) the branch under `molecule` reproduces them for
every molecule without a linear centre. For the molecules with one it counts what changed and lists any builder error.

Usage: compare_pins.py TRUNK.json BRANCH_LAB.json BRANCH_MOLECULE.json
"""

import json
import sys
from pathlib import Path


def load(path: str) -> dict[str, dict]:
    """Return a pin's molecules."""
    return json.loads(Path(path).read_text(encoding="utf-8"))["molecules"]


def main() -> int:
    """Print the comparison; exit 1 on a violated expectation."""
    trunk, lab, molecule = (load(p) for p in sys.argv[1:4])
    failures = []
    if lab.keys() != trunk.keys() or molecule.keys() != trunk.keys():
        failures.append("the pins cover different molecules")
    lab_diff = [(i, s) for i in trunk for s in trunk[i] if lab.get(i, {}).get(s) != trunk[i][s]]
    if lab_diff:
        failures.append(f"lab differs from the trunk on {len(lab_diff)} (molecule, setting): {lab_diff[:5]}")
    linear = {i for i in trunk if trunk[i]["carried"].get("has_linear") == "True"}
    plain_diff = [(i, s) for i in trunk.keys() - linear for s in trunk[i] if molecule.get(i, {}).get(s) != trunk[i][s]]
    if plain_diff:
        failures.append(f"molecule differs on {len(plain_diff)} without a linear centre: {plain_diff[:5]}")
    errors = sorted({(i, s, k, v) for i in linear for s, h in molecule[i].items() for k, v in h.items() if v.startswith("error")})
    changed = {key: sum(molecule[i][s].get(key) != trunk[i][s].get(key) for i in linear for s in trunk[i])
               for key in ("t2_B", "rb_B", "pairs", "parity")}
    print(f"molecules {len(trunk)}: {len(trunk) - len(linear)} without a linear centre, {len(linear)} with")
    print(f"lab vs trunk: {len(lab_diff)} differences over {sum(len(v) for v in trunk.values())} (molecule, setting)")
    print(f"molecule vs trunk, without a linear centre: {len(plain_diff)} differences")
    print(f"molecule vs trunk, with a linear centre, (molecule, setting) changed per input: {changed} of {2 * len(linear)}")
    print(f"builder errors under molecule on linear molecules: {len(errors)}")
    for e in errors[:20]:
        print("  ", e)
    for f in failures:
        print("FAIL:", f)
    print("compare:", "FAIL" if failures else "PASS")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
