"""Choose the molecules of split1 and split2 that dft354 labels in their place (the user, 29 Dec 2026: first help, then the size test).

A split server walks its ids.txt from the largest molecule down, so the help takes the tail: the smallest molecules whose labels
have not started. The tail's size makes the three servers end together, on a power law in molecule size fitted to the label
times so far (size = bytes of geometry.json), with a margin so the help ends first and its Hessians are copied home before the
split server reaches them.

    python choose_help.py <sizes_split1.txt> <sizes_split2.txt> <hours until dft354 is free> <out dir>

A sizes file holds one line per molecule in ids.txt order: id, bytes, label seconds or '-', count of 'labels started' lines.
"""

import math
import sys
from dataclasses import dataclass
from pathlib import Path

LANES = 4
MARGIN = 0.9  # the help's share below an even third: it must end before the split servers reach its molecules


@dataclass(frozen=True)
class Molecule:
    name: str
    size: float
    seconds: float | None
    started: bool


def read_sizes(path: Path) -> list[Molecule]:
    molecules = []
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) != 4 or not parts[1].isdigit():
            continue
        seconds = None if parts[2] == "-" else float(parts[2])
        molecules.append(Molecule(parts[0], float(parts[1]), seconds, int(parts[3]) > 0))
    if not molecules:
        raise ValueError(f"no molecule lines in {path}")
    return molecules


def fit_power_law(done: list[Molecule]) -> tuple[float, float]:
    xs = [math.log(m.size) for m in done]
    ys = [math.log(m.seconds) for m in done]
    mean_x, mean_y = sum(xs) / len(xs), sum(ys) / len(ys)
    slope = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys, strict=True)) / sum((x - mean_x) ** 2 for x in xs)
    return mean_y - slope * mean_x, slope


def choose(molecules: list[Molecule], hours_until_free: float) -> tuple[list[tuple[Molecule, float]], dict[str, float]]:
    intercept, slope = fit_power_law([m for m in molecules if m.seconds is not None])

    def predicted(m: Molecule) -> float:
        return math.exp(intercept + slope * math.log(m.size))

    running = [m for m in molecules if m.seconds is None and m.started]
    waiting = [m for m in molecules if m.seconds is None and not m.started and m.size > 0]
    remaining = sum(predicted(m) for m in waiting) + 0.5 * sum(predicted(m) for m in running)
    at_handover = max(remaining - hours_until_free * 3600 * LANES, 0.0)
    target = MARGIN * at_handover / 3
    chosen: list[tuple[Molecule, float]] = []
    total = 0.0
    for m in sorted(waiting, key=lambda m: m.size):
        if total + predicted(m) > target:
            break
        chosen.append((m, predicted(m)))
        total += predicted(m)
    facts = {
        "exponent": slope,
        "remaining_lane_hours": remaining / 3600,
        "help_lane_hours": total / 3600,
        "split_hours_after_handover": (at_handover - total) / LANES / 3600,
    }
    return chosen, facts


def main() -> None:
    if len(sys.argv) != 5:
        raise SystemExit(__doc__)
    hours_until_free = float(sys.argv[3])
    out = Path(sys.argv[4])
    help_lane_hours = 0.0
    all_chosen: list[tuple[str, Molecule, float]] = []
    for host, path in (("split1", Path(sys.argv[1])), ("split2", Path(sys.argv[2]))):
        chosen, facts = choose(read_sizes(path), hours_until_free)
        help_lane_hours += facts["help_lane_hours"]
        all_chosen += [(host, m, seconds) for m, seconds in chosen]
        print(
            f"{host}: exponent {facts['exponent']:.2f}, {facts['remaining_lane_hours']:.0f} lane-hours left now, "
            f"help takes {len(chosen)} molecules ({facts['help_lane_hours']:.0f} lane-hours), "
            f"the server then ends {facts['split_hours_after_handover']:.0f} h after the handover"
        )
    print(f"dft354: {len(all_chosen)} molecules, {help_lane_hours / LANES:.0f} h at {LANES} lanes")
    all_chosen.sort(key=lambda row: -row[2])  # largest first: the lanes end together
    lines = ["# id\thome\tbytes\tpredicted_s (choose_help.py; the largest first)"]
    lines += [f"{m.name}\t{host}\t{m.size:.0f}\t{seconds:.0f}" for host, m, seconds in all_chosen]
    target = out / "ids.txt"
    temp = target.with_suffix(".tmp")
    temp.write_text("\n".join(lines) + "\n", encoding="utf-8")
    temp.replace(target)


if __name__ == "__main__":
    main()
