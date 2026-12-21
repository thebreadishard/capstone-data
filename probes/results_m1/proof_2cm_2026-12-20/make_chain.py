"""Write the chain and run spec of the proof registration's first arm from v1.8's own (TASKS 448, amendment 1).

The recipe is v1.8's training step with three changes, all of them the registration's: the cation layer P3c is out of the
pool, the molecules with fluorine or chlorine are out of the pool, and test set b is also read without such molecules.
Run from plans/05_delta-probed-ir-pipeline.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

V18_CHAIN = Path("probes/runs/v18_retrain.json")
V18_SPEC = Path("probes/runspecs/v18_retrain.json")
CHAIN_OUT = Path("probes/runs/proof_neutral_arm1.json")
SPEC_OUT = Path("probes/runspecs/proof_neutral_arm1.json")
TAG = "PN1"
OUT = "out/proof_neutral_arm1"
STEM = "E7_rungC_proof_neutral_arm1"
EXCLUDE = "corpus/pool_exclude_fluorine_chlorine_2026-12-20.txt"
SET_B = "b30=corpus/holdout_b_no_fluorine_chlorine_2026-12-20.txt"
DROPPED_LABELS = ("symmetrize the corpus", "v1.8 read")
DROPPED_SOURCES = ("probes/version_read.py", "probes/carrier_screen_read.py", "probes/promotion_read.py")


def renamed(text: str) -> str:
    """A v1.8 path or label carried over to this arm's names."""
    return (text.replace("out/v18/E7_rungC_v18_c07", f"{OUT}/{STEM}").replace("out/v18/eval_v18_", f"{OUT}/eval_")
            .replace("eval_v18_", "eval_").replace("v18_retrain", "proof_neutral_arm1").replace("v1.8", "proof arm 1"))


def set_option(argv: list[str], option: str, value: str) -> None:
    """Replace the value that follows an option the recipe already carries."""
    argv[argv.index(option) + 1] = value


def arm_step(step: dict) -> dict:
    """One v1.8 step turned into this arm's step."""
    new = {**step, "label": renamed(step["label"]), "log": renamed(step["log"]), "argv": [renamed(a) for a in step["argv"]]}
    argv = new["argv"]
    if "m05/rungC_train.py" in argv:
        new["label"] = "train proof arm 1 (v1.8's recipe; pool A,A2,B,P3 without F or Cl; seeds 0,1,2)"
        set_option(argv, "--pool-layers", "A,A2,B,P3")
        argv.extend(["--exclude-ids-file", EXCLUDE])
    if "../../probes/rungC_eval_saved.py" in argv:
        argv.extend(["--eval-ids-file", SET_B])
    if "m05/model_registry.py" in argv:
        set_option(argv, "--note", "proof arm 1 (TASKS 448): v1.8's recipe on the neutral pool without F or Cl; measurement networks")
    return new


def write_json(path: Path, record: dict) -> None:
    """Write a record through a temp file moved over the target."""
    temp = path.with_suffix(".json.tmp")
    temp.write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    os.replace(temp, path)


def main() -> None:
    chain = json.loads(V18_CHAIN.read_text(encoding="utf-8"))
    steps = [arm_step(s) for s in chain["steps"] if s["label"] not in DROPPED_LABELS]
    if len(steps) != len(chain["steps"]) - len(DROPPED_LABELS):
        raise SystemExit("v1.8's chain no longer has the two steps this arm leaves out")
    write_json(CHAIN_OUT, {
        "_about": "TASKS 448, the proof registration's first arm after amendment 1 (prepared 20 Dec 2026): v1.8's recipe "
                  "(probes/runs/v18_retrain.json, the training step unchanged but for the pool) on the layers A,A2,B,P3 of "
                  "the symmetrized corpus as v1.8 left it, without the cation layer and without the molecules that hold "
                  "fluorine or chlorine; seeds 0, 1, 2; the module's evaluator reads the two test sets and test set b "
                  "without F or Cl (b30). The registered read is aromir's evaluate on these networks, a later step. "
                  "Written by probes/results_m1/proof_2cm_2026-12-20/make_chain.py.",
        "name": TAG, "poll_s": chain["poll_s"], "wait": [], "steps": steps,
        "outputs": [f"modules/05_support_predictor/{OUT}/{STEM}.json",
                    f"modules/05_support_predictor/{OUT}/{STEM}_product_error.json"],
    })
    spec = json.loads(V18_SPEC.read_text(encoding="utf-8"))
    spec.update(
        name="proof_neutral_arm1",
        purpose="TASKS 448: the proof registration's first arm - v1.8's recipe on the neutral pool A,A2,B,P3 without F or Cl, "
                "seeds 0,1,2, and the module's read of the two test sets; aromir's evaluate follows by hand",
        command="python ../chain_runner.py probes/runs/proof_neutral_arm1.json",
        sources=[s for s in spec["sources"] if s["local"] not in DROPPED_SOURCES
                 and s["local"] != "modules/05_support_predictor/m05/symmetrize_corpus.py"],
        memory={"peak_gb": 9.5, "basis": "v1.8's bound (chain 41's trainer peak 7.7 GB at n = 972-978, scaled to a pool of "
                                         "1,203); this pool is smaller, so the bound holds; one training at a time"},
        estimate={"hours": 18.0, "basis": "v1.8 trained about 8 h per seed on a pool of 1,196; this pool is about 800 "
                                          "(the trainer prints it), so about 5.5 h per seed, plus the three reads"},
    )
    for key in ("progress", "marker_regex", "end_regex", "fail_regex"):
        spec[key] = json.loads(json.dumps(spec[key]).replace("V18", TAG))
    write_json(SPEC_OUT, spec)
    print(f"wrote {CHAIN_OUT} ({len(steps)} steps) and {SPEC_OUT}")


if __name__ == "__main__":
    main()
