"""The two id files of the proof registration's first arm (TASKS 448, amendment 1).

Written from the symmetrized corpus: every molecule that holds fluorine or chlorine (the trainer's --exclude-ids-file drops
those of the pool; the test sets are untouched by that option), and test set b without such molecules (read by
rungC_eval_saved.py --eval-ids-file). Run from plans/05_delta-probed-ir-pipeline.
"""

from __future__ import annotations

import json
import os
from collections import Counter
from pathlib import Path

MODULE = Path("modules/05_support_predictor")
MOLECULES = MODULE / "corpus" / "molecules_symmetrized"
HOLDOUT_B = MODULE / "corpus" / "holdout_b_frozen_2026-10-08.txt"
EXCLUDE_OUT = MODULE / "corpus" / "pool_exclude_fluorine_chlorine_2026-12-20.txt"
B_OUT = MODULE / "corpus" / "holdout_b_no_fluorine_chlorine_2026-12-20.txt"
OUT_OF_SCOPE = {"F", "Cl"}
ANALYTIC_LABEL = "hessian_wb97x_analytic.npz"


def ids_of(path: Path) -> list[str]:
    """The ids of an id file: one per line, '#' lines are comments."""
    lines = path.read_text(encoding="utf-8").splitlines()
    return [s.strip() for s in lines if s.strip() and not s.startswith("#")]


def holds_out_of_scope(folder: Path) -> bool:
    """Whether the molecule in a corpus folder holds fluorine or chlorine."""
    symbols = json.loads((folder / "geometry.json").read_text(encoding="utf-8"))["symbols"]
    # the corpus writes chlorine as 'CL'
    return bool(OUT_OF_SCOPE.intersection(s.capitalize() for s in symbols))


def is_low_level_minimum(folder: Path) -> bool:
    """Whether the B3LYP Hessian of the molecule in a corpus folder has no imaginary mode."""
    return json.loads((folder / "result.json").read_text(encoding="utf-8"))["n_imaginary_b3lyp"] == 0


def write_ids(path: Path, header: list[str], ids: list[str]) -> None:
    """Write an id file through a temp file moved over the target."""
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text("".join(f"# {line}\n" for line in header) + "".join(f"{i}\n" for i in ids), encoding="utf-8", newline="\n")
    os.replace(temp, path)


def main() -> None:
    folders = sorted(p for p in MOLECULES.iterdir() if (p / "geometry.json").is_file())
    if not folders:
        raise SystemExit(f"no molecules under {MOLECULES}")
    halogen = [p.name for p in folders if holds_out_of_scope(p)]
    per_layer = Counter(i.split("_")[0] for i in halogen)
    all_layers = Counter(p.name.split("_")[0] for p in folders)
    write_ids(EXCLUDE_OUT, [
        "Molecules of the symmetrized corpus that hold fluorine or chlorine (the user, 20 Dec 2026: out of the research).",
        "For rungC_train.py --exclude-ids-file: its pool loses these; the test sets are untouched by that option.",
        "Written by probes/results_m1/proof_2cm_2026-12-20/make_id_files.py.",
    ], halogen)
    frozen = ids_of(HOLDOUT_B)
    missing = [i for i in frozen if not (MOLECULES / i).is_dir()]
    if missing:
        raise SystemExit(f"{len(missing)} ids of {HOLDOUT_B.name} have no folder: {missing[:5]}")
    labelled = [i for i in frozen if (MOLECULES / i / ANALYTIC_LABEL).is_file()]
    minima = [i for i in labelled if is_low_level_minimum(MOLECULES / i)]
    kept = [i for i in minima if i not in set(halogen)]
    write_ids(B_OUT, [
        "Test set b of the proof registration (TASKS 448): the frozen hold-out (b) of 8 Oct 2026 with analytic labels,",
        "a minimum at the low level (9-nitrofluorene has an imaginary B3LYP mode and is out, as in aromir's record),",
        "without the molecules that hold fluorine or chlorine.",
        "Written by probes/results_m1/proof_2cm_2026-12-20/make_id_files.py.",
    ], kept)
    print(f"corpus: {len(folders)} molecules; with F or Cl: {len(halogen)}")
    for layer in sorted(all_layers):
        print(f"  layer {layer:4s} {per_layer.get(layer, 0):4d} of {all_layers[layer]:4d}")
    print(f"test set b: frozen {len(frozen)}, with analytic labels {len(labelled)}, minima at the low level {len(minima)}, without F or Cl {len(kept)}")
    print(f"wrote {EXCLUDE_OUT} and {B_OUT}")


if __name__ == "__main__":
    main()
