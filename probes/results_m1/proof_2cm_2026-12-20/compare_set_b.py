"""Test set b here against the ids in aromir's v1.8 record (which molecule differs, and why)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

B_FILE = Path("modules/05_support_predictor/corpus/holdout_b_no_fluorine_chlorine_2026-12-20.txt")
FROZEN = Path("modules/05_support_predictor/corpus/holdout_b_frozen_2026-10-08.txt")


def ids_of(path: Path) -> set[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return {s.strip() for s in lines if s.strip() and not s.startswith("#")}


def find_ids(node: object, found: set[str]) -> None:
    """Collect every string that looks like a corpus id from a nested record."""
    if isinstance(node, dict):
        for key, value in node.items():
            find_ids(key, found)
            find_ids(value, found)
    elif isinstance(node, list):
        for value in node:
            find_ids(value, found)
    elif isinstance(node, str) and node.split("_")[0] in {"A", "A2", "B", "P3", "P3c", "T", "D", "G"} and len(node) < 20:
        found.add(node)


def main() -> None:
    record = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print("top-level keys:", list(record)[:12])
    in_record: set[str] = set()
    find_ids(record, in_record)
    here, frozen = ids_of(B_FILE), ids_of(FROZEN)
    print(f"ids in the record: {len(in_record)}; frozen b in the record: {len(frozen & in_record)} of {len(frozen)}")
    print("frozen b not in the record:", sorted(frozen - in_record))
    print("b without F/Cl here but not in the record:", sorted(here - in_record))


if __name__ == "__main__":
    main()
