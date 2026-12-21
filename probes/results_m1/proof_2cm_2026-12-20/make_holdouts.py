"""The two test sets of the proof registration in aromir's layout (TASKS 448): set a as v1.8's record has it, set b without
the molecules that hold fluorine or chlorine. Copies of the files `aromir evaluate` read for v1.8.

    python make_holdouts.py        (from plans/05_delta-probed-ir-pipeline)
"""

from __future__ import annotations

import shutil
from pathlib import Path

SOURCE = Path("probes/results_m1/aromir_v18_release_2026-12-17/holdouts")
TARGET = Path("probes/results_m1/proof_2cm_2026-12-20/holdouts")
SET_B = Path("modules/05_support_predictor/corpus/holdout_b_no_fluorine_chlorine_2026-12-20.txt")
EXPECTED = {"a": 8, "b": 30}


def ids_of(path: Path) -> set[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return {s.strip() for s in lines if s.strip() and not s.startswith("#")}


def main() -> None:
    if TARGET.exists():
        raise SystemExit(f"{TARGET} exists: remove it by hand to build it again")
    wanted_b = ids_of(SET_B)
    chosen = {"a": sorted((SOURCE / "a").glob("*.npz")),
              "b": sorted(p for p in (SOURCE / "b").glob("*.npz") if p.stem.split("_", 1)[1] in wanted_b)}
    for name, files in chosen.items():
        if len(files) != EXPECTED[name]:
            raise SystemExit(f"set {name}: {len(files)} files, the registration has {EXPECTED[name]}")
    for name, files in chosen.items():
        (TARGET / name).mkdir(parents=True)
        for path in files:
            shutil.copy2(path, TARGET / name / path.name)
        print(f"set {name}: {len(files)} molecules -> {TARGET / name}")


if __name__ == "__main__":
    main()
