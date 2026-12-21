"""The region read on synthetic records with the edge cases, before any real record is read (TASKS 448).

    python region_cells_synthetic.py <aromir src folder>

Every case prints one line; a failed case ends the script with its reason.
"""

from __future__ import annotations

import sys

import numpy as np
import region_cells as rc


def bands(name: str, rows: list[tuple[float, float, str]]) -> rc.MoleculeBands:
    """A molecule from (error, partner's position, kind) rows."""
    return rc.MoleculeBands(name, np.array([r[0] for r in rows], float), np.array([r[1] for r in rows], float),
                            tuple(r[2] for r in rows))


def full_molecule(name: str, error: float) -> rc.MoleculeBands:
    """A molecule with two bands of every kind inside the range, all with one error."""
    return bands(name, [(error, 3050.0, "CH-stretch"), (-error, 3060.0, "CH-stretch"), (error, 1500.0, "ring-ip"),
                        (-error, 1600.0, "ring-ip"), (error, 750.0, "CH-oop"), (-error, 850.0, "CH-oop"),
                        (error, 1200.0, "other"), (-error, 400.0, "other")])


def check(label: str, condition: bool, detail: str) -> None:
    if not condition:
        raise SystemExit(f"FAILED {label}: {detail}")
    print(f"ok  {label}: {detail}")


def refused(label: str, action, expected: str) -> None:
    """A case that must be refused with a reason holding the expected words."""
    try:
        action()
    except ValueError as error:
        check(label, expected in str(error), f"refused: {error}")
        return
    raise SystemExit(f"FAILED {label}: not refused")


def main() -> None:
    sys.path.insert(0, sys.argv[1])
    from aromir import evaluation, families  # the interval and the kinds are aromir's own

    interval = evaluation.interval
    check("kinds", tuple(families.FAMILIES) == rc.FAMILIES and evaluation.DECIMALS == rc.DECIMALS,
          f"aromir's kinds {families.FAMILIES} and its {evaluation.DECIMALS} decimals are the read's")

    border = bands("border", [(1.0, 500.0, "ring-ip"), (9.0, 499.99, "ring-ip"), (9.0, 3400.0, "CH-stretch"),
                              (1.0, 3399.99, "CH-stretch"), (1.0, 800.0, "CH-oop")])
    one = rc.read_set([border], interval)
    check("border", one["judged"]["ring-ip"] == one["judged"]["ring-ip"] | {"n_modes": 1, "rms_cm": 1.0}
          and one["judged"]["CH-stretch"]["n_modes"] == 1 and one["judged"]["CH-stretch"]["rms_cm"] == 1.0
          and one["beside"]["outside the range"]["ring-ip"]["rms_cm"] == 9.0
          and one["beside"]["outside the range"]["CH-stretch"]["rms_cm"] == 9.0,
          "500.00 is inside, 499.99 outside, 3399.99 inside, 3400.00 outside")

    no_ch = bands("no CH bonds", [(1.5, 1500.0, "ring-ip"), (-1.5, 1000.0, "other"), (0.5, 300.0, "other")])
    two = rc.read_set([full_molecule("m1", 1.0), no_ch], interval)
    check("molecule without CH bonds", two["judged"]["CH-stretch"]["n_molecules"] == 1
          and two["judged"]["ring-ip"]["n_molecules"] == 2 and two["judged"]["ring-ip"]["n_modes"] == 3
          and "interval_cm" in two["judged"]["CH-stretch"],
          f"CH cells count 1 of 2 molecules, ring in-plane 3 bands of 2; CH-stretch interval {two['judged']['CH-stretch']['interval_cm']}")

    empty = rc.read_set([no_ch], interval)
    check("empty cell", empty["judged"]["CH-oop"] == {"rms_cm": None, "n_modes": 0, "n_molecules": 0},
          "no band: no rms, no interval, counts 0")
    refused("empty judged cell", lambda: rc.verdict({"a": empty}), "the rule cannot be read")

    good = {"a": rc.read_set([full_molecule(f"m{i}", 1.0 + 0.1 * i) for i in range(8)], interval)}
    check("reached", rc.verdict(good) == (rc.REACHED, []), f"every cell at most 2.00: {rc.verdict(good)[0]}")

    exact = {"a": rc.read_set([full_molecule(f"m{i}", 2.0) for i in range(8)], interval)}
    check("exactly on the line", rc.verdict(exact)[0] == rc.REACHED and exact["a"]["judged"]["ring-ip"]["rms_cm"] == 2.0
          and exact["a"]["judged"]["ring-ip"]["interval_cm"] == [2.0, 2.0], "rms 2.00 with an interval ending at 2.00 is reached")

    spread = {"a": rc.read_set([full_molecule(f"m{i}", e) for i, e in enumerate((0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 3.6))], interval)}
    word, cells = rc.verdict(spread)
    check("interval over the line", word == rc.NOT_SHOWN and len(cells) == 3 and spread["a"]["judged"]["ring-ip"]["rms_cm"] <= 2.0,
          f"rms {spread['a']['judged']['ring-ip']['rms_cm']}, {cells[0]}")

    bad_one = [full_molecule(f"m{i}", 1.0) for i in range(7)]
    bad_one.append(bands("m7", [(9.0, 3050.0, "CH-stretch"), (1.0, 1500.0, "ring-ip"), (1.0, 800.0, "CH-oop")]))
    mixed = {"a": spread["a"], "b": rc.read_set(bad_one, interval)}
    word, cells = rc.verdict(mixed)
    check("rms over the line wins", word == rc.NOT_REACHED and cells == [c for c in cells if c.startswith("set b, CH-stretch")]
          and len(cells) == 1, f"{word}: {cells}")

    just_under = {"a": rc.read_set([full_molecule("m", 2.004)], interval)}
    just_over = {"a": rc.read_set([full_molecule("m", 2.006)], interval)}
    check("rounding", rc.verdict(just_under)[0] == rc.REACHED and rc.verdict(just_over)[0] == rc.NOT_REACHED,
          "2.004 is recorded as 2.00 and reached, 2.006 as 2.01 and not reached")

    refused("lengths", lambda: rc.MoleculeBands("x", np.zeros(2), np.zeros(3), ("other", "other")), "one length")
    refused("not finite", lambda: rc.MoleculeBands("x", np.array([np.nan]), np.array([900.0]), ("other",)), "not finite")
    refused("unknown kind", lambda: rc.MoleculeBands("x", np.zeros(1), np.array([900.0]), ("ring",)), "unknown kind")
    refused("no molecules", lambda: rc.read_set([], interval), "without molecules")
    print("all synthetic cases pass")


if __name__ == "__main__":
    main()
