"""Element census of the symmetrized corpus per layer, and of the frozen test set b (a check on make_id_files.py)."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

MODULE = Path("modules/05_support_predictor")
MOLECULES = MODULE / "corpus" / "molecules_symmetrized"


def main() -> None:
    per_layer: dict[str, Counter] = {}
    for folder in sorted(MOLECULES.iterdir()):
        geometry = folder / "geometry.json"
        if not geometry.is_file():
            continue
        symbols = set(json.loads(geometry.read_text(encoding="utf-8"))["symbols"])
        counter = per_layer.setdefault(folder.name.split("_")[0], Counter())
        counter["molecules"] += 1
        for element in symbols - {"C", "H"}:
            counter[element] += 1
    for layer, counter in sorted(per_layer.items()):
        print(layer, dict(sorted(counter.items())))
    manifest = MODULE / "corpus" / "manifest.json"
    print("manifest exists:", manifest.is_file(), [p.name for p in (MODULE / "corpus").glob("manifest*")][:6])


if __name__ == "__main__":
    main()
