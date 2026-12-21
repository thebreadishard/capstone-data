"""The six cells of the proof registration and their rule (TASKS 448), on plain arrays.

A band counts in the range when its ωB97X partner lies in it: 500 cm⁻¹ belongs to the range, 3400 cm⁻¹ does not. A cell is
one kind of vibration on one test set inside the range. Errors are rounded as aromir's records hold them (two decimals) and
the rule is read on the rounded numbers, as the licence is. The resampling interval is aromir's own function, handed in.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray

RANGE_CM = (500.0, 3400.0)
LINE_CM = 2.00
DECIMALS = 2
JUDGED = ("CH-stretch", "ring-ip", "CH-oop")
FAMILIES = ("ring-ip", "CH-stretch", "CH-oop", "other")
REACHED = "REACHED"
NOT_SHOWN = "REACHED, NOT YET SHOWN AT 95 %"
NOT_REACHED = "NOT REACHED"

Interval = Callable[[list[NDArray[np.float64]], float], tuple[float, float, float]]


@dataclass(frozen=True, eq=False)
class MoleculeBands:
    """One test molecule's bands: the error, the partner's ωB97X position and the kind of each."""

    name: str
    error_cm: NDArray[np.float64]
    reference_cm: NDArray[np.float64]
    family: tuple[str, ...]

    def __post_init__(self) -> None:
        if not (self.error_cm.ndim == 1 and self.error_cm.shape == self.reference_cm.shape and len(self.family) == len(self.error_cm)):
            raise ValueError(f"{self.name}: errors, positions and kinds do not have one length")
        if not (np.isfinite(self.error_cm).all() and np.isfinite(self.reference_cm).all()):
            raise ValueError(f"{self.name}: a band's error or position is not finite")
        unknown = sorted(set(self.family) - set(FAMILIES))
        if unknown:
            raise ValueError(f"{self.name}: unknown kind of vibration {unknown}")


def _selected(molecule: MoleculeBands, family: str, where: str) -> NDArray[np.float64]:
    """A molecule's errors of one kind, inside the range, outside it, or everywhere."""
    inside = (molecule.reference_cm >= RANGE_CM[0]) & (molecule.reference_cm < RANGE_CM[1])
    place = {"inside": inside, "outside": ~inside, "everywhere": np.ones_like(inside)}[where]
    return molecule.error_cm[(np.array(molecule.family, dtype=object) == family) & place]


def cell(molecules: Sequence[MoleculeBands], family: str, where: str, interval: Interval) -> dict[str, Any]:
    """One kind of vibration on one test set: the rms, the counts and the resampling interval, rounded."""
    parts = [_selected(m, family, where) for m in molecules]
    values = np.concatenate(parts) if parts else np.empty(0)
    out: dict[str, Any] = {"rms_cm": None, "n_modes": int(values.size), "n_molecules": sum(1 for p in parts if p.size)}
    if values.size:
        low, high, share = interval(parts, LINE_CM)
        out |= {"rms_cm": round(float(np.sqrt(np.mean(values**2))), DECIMALS),
                "interval_cm": [round(low, DECIMALS), round(high, DECIMALS)],
                "share_of_resamples_within_line": round(share, DECIMALS)}
    return out


def read_set(molecules: Sequence[MoleculeBands], interval: Interval) -> dict[str, Any]:
    """A test set's judged cells, and what is reported beside them and not judged."""
    if not molecules:
        raise ValueError("a test set without molecules")
    in_range = np.concatenate([np.concatenate([_selected(m, f, "inside") for f in FAMILIES]) for m in molecules])
    return {
        "n_molecules": len(molecules),
        "judged": {f: cell(molecules, f, "inside", interval) for f in JUDGED},
        "beside": {
            "other inside the range": cell(molecules, "other", "inside", interval),
            "outside the range": {f: cell(molecules, f, "outside", interval) for f in FAMILIES},
            "whole range": {f: cell(molecules, f, "everywhere", interval) for f in FAMILIES},
            "share of bands within the line, inside the range":
                round(float(np.mean(np.abs(in_range) <= LINE_CM)), 3) if in_range.size else None,
        },
    }


def verdict(sets: dict[str, dict[str, Any]]) -> tuple[str, list[str]]:
    """The registration's rule on the judged cells of every test set, with the cells that decide it.

    Raises:
        ValueError: A judged cell holds no band, so the rule cannot be read.
    """
    over_rms, over_interval = [], []
    for set_name, block in sets.items():
        for family, one in block["judged"].items():
            if not one["n_modes"]:
                raise ValueError(f"set {set_name}, {family}: no band in the range — the rule cannot be read")
            if one["rms_cm"] > LINE_CM:
                over_rms.append(f"set {set_name}, {family}: rms {one['rms_cm']:.2f}")
            elif one["interval_cm"][1] > LINE_CM:
                over_interval.append(f"set {set_name}, {family}: interval ends at {one['interval_cm'][1]:.2f}")
    if over_rms:
        return NOT_REACHED, over_rms
    if over_interval:
        return NOT_SHOWN, over_interval
    return REACHED, []
