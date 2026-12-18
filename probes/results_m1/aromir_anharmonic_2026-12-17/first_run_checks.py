"""First-run checks of aromir's anharmonic step against module 08's real runs (TASKS 429).

The networks differ (aromir v1.8, module 08 v1.4), so bands are compared per B3LYP mode, the
order both records keep:

1. Each mode's step Δ_anh agrees with module 08's within min(0.3 × bar, 2.0) + 0.1 cm⁻¹. The
   same check on module 08's two benzonitrile runs (``--floor``) is the reproducibility of a
   fresh xtb/dxtb field.
2. No mode lost: a mode stepped in module 08 is stepped here, and the other way round.
3. Degenerate B3LYP pairs (by the point group, not by a 0.05 cm⁻¹ gap: v1.8's partners lie up
   to 0.36 cm⁻¹ apart) carry the same step on both modes, within 0.05 cm⁻¹.
4. The run states its field time and the peak memory of a program.

Usage (aromir importable):
    python first_run_checks.py <aromir folder> <module 08 folder> [--floor]
    python first_run_checks.py --self-test
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

SHARE_OF_BAR = 0.3
CAP_CM = 2.0
SLACK_CM = 0.1
PAIR_CM = 0.05


def tolerance(bar_cm: float) -> float:
    """Return check 1's tolerance for a family's printed bar."""
    return min(SHARE_OF_BAR * bar_cm, CAP_CM) + SLACK_CM


def compare_steps(ours: list[dict[str, Any]], theirs: list[dict[str, Any]],
                  bars: dict[str, float]) -> tuple[list[str], list[str], float]:
    """Return check 1's failures, check 2's failures and the largest difference."""
    if len(ours) != len(theirs):
        msg = f"{len(ours)} modes against {len(theirs)}"
        raise ValueError(msg)
    off, lost, worst = [], [], 0.0
    for a, b in zip(ours, theirs, strict=True):
        da, db = a["delta_anh_cm"], b["delta_anh_cm"]
        if (da is None) != (db is None):
            lost.append(f"mode {a['mode']}: {da} here, {db} there ({a['reason']} / {b['reason']})")
            continue
        if da is None:
            continue
        gap = abs(da - db)
        worst = max(worst, gap)
        if gap > tolerance(bars[a["family"]]):
            off.append(f"mode {a['mode']} ({a['family']}, ω {a['omega_cm']:.1f}): Δ {da:.2f} here, "
                       f"{db:.2f} there, {gap:.2f} > {tolerance(bars[a['family']]):.2f}")
    return off, lost, worst


def compare_pairs(modes: list[dict[str, Any]], pairs: list[tuple[int, int]]) -> list[str]:
    """Return check 3's failures: a degenerate pair whose two modes carry different steps."""
    out = []
    for i, j in pairs:
        di, dj = modes[i]["delta_anh_cm"], modes[j]["delta_anh_cm"]
        if (di is None) != (dj is None) or (di is not None and abs(di - dj) > PAIR_CM):
            out.append(f"pair ({i}, {j}): Δ {di} and {dj}")
    return out


def b3lyp_pairs(folder: Path) -> list[tuple[int, int]]:
    """Return the degenerate B3LYP mode pairs of an aromir result, by the point group."""
    from aromir.anharmonic import pointgroup, qff

    g = json.loads((folder / "geometry.json").read_text(encoding="utf-8"))
    symbols = tuple(g["symbols"])
    coords = np.asarray(g["coords_bohr"], float).reshape(-1, 3)
    with np.load(folder / "lowlevel.npz") as z:
        low = np.asarray(z["hessian"], float)
    with np.load(folder / "correction.npz") as z:
        corrected = low + np.asarray(z["mean"], float)
    analysis = qff.harmonic(corrected, symbols, coords)
    return pointgroup.degenerate_pairs(symbols, coords, analysis.q, analysis.omega_cm)


def report(ours_path: Path, theirs_path: Path, *, floor: bool) -> bool:
    """Print the four checks; return whether all passed."""
    from aromir.anharmonic import model

    ours = json.loads((ours_path / "anharmonic.json").read_text(encoding="utf-8"))
    theirs = json.loads((theirs_path / "anharmonic.json").read_text(encoding="utf-8"))
    bars = model.load().bars()
    off, lost, worst = compare_steps(ours["modes"], theirs["modes"], bars)
    print(f"check 1 (Δ within min(0.3 bar, 2.0) + 0.1): largest gap {worst:.2f} cm-1; "
          f"{len(off)} outside" + "".join(f"\n  {line}" for line in off))
    print(f"check 2 (no mode lost): {len(lost)}" + "".join(f"\n  {line}" for line in lost))
    passed = not off and not lost
    if not floor:
        pairs = b3lyp_pairs(ours_path)
        split = compare_pairs(ours["modes"], pairs)
        print(f"check 3 (point-group pairs alike): {len(pairs)} pairs, {len(split)} split"
              + "".join(f"\n  {line}" for line in split))
        field = ours["summary"]["field"]
        print(f"check 4: field {field['seconds']} s, peak of a program "
              f"{field['peak_memory_mb_of_a_program']} MB, {field['processes']} processes "
              f"× {field['threads_each']} threads")
        passed = passed and not split
    print("PASSED" if passed else "NOT PASSED")
    return passed


def self_test() -> None:
    """Run the checks on synthetic records with their edge cases."""
    def mode(k: int, delta: float | None, family: str = "ring-ip") -> dict[str, Any]:
        return {"mode": k, "omega_cm": 1000.0 + k, "family": family, "delta_anh_cm": delta,
                "reason": None if delta is not None else "unmeasured"}

    bars = {"ring-ip": 4.0, "CH-stretch": 9.15}
    assert tolerance(4.0) == 1.3
    assert tolerance(9.15) == 2.1
    same = [mode(0, -10.0), mode(1, None), mode(2, -130.0, "CH-stretch")]
    assert compare_steps(same, same, bars) == ([], [], 0.0)
    near = [mode(0, -11.2), mode(1, None), mode(2, -128.0, "CH-stretch")]
    off, lost, worst = compare_steps(near, same, bars)
    assert (off, lost) == ([], []) and abs(worst - 2.0) < 1e-12
    far = [mode(0, -11.4), mode(1, -3.0), mode(2, -127.8, "CH-stretch")]
    off, lost, _ = compare_steps(far, same, bars)
    assert len(off) == 2 and len(lost) == 1
    try:
        compare_steps(same[:2], same, bars)
    except ValueError:
        pass
    else:
        raise AssertionError("a lost mode count must be refused")
    pairs = [mode(0, -5.0), mode(1, -5.04), mode(2, -5.0), mode(3, None), mode(4, None)]
    assert compare_pairs(pairs, [(0, 1), (3, 4)]) == []
    assert len(compare_pairs(pairs, [(0, 1), (1, 3), (0, 2)])) == 1
    assert len(compare_pairs([mode(0, -5.0), mode(1, -5.06)], [(0, 1)])) == 1
    print("self-test passed")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    else:
        ok = report(Path(sys.argv[1]), Path(sys.argv[2]), floor="--floor" in sys.argv[3:])
        sys.exit(0 if ok else 1)
