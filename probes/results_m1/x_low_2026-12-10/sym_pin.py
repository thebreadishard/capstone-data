"""Off-path pin (TASKS 388): v1.7's recipe's input tensors for the order corpus, built by the code of the checkout named in argv[1],
saved to argv[2]; run once with the main checkout and once with the worktree, then compared bit for bit by argv[3] == 'compare'."""
import sys
from pathlib import Path

import numpy as np

if sys.argv[1] == "compare":
    a, b = np.load(sys.argv[2]), np.load(sys.argv[3])
    if sorted(a.files) != sorted(b.files):
        raise SystemExit(f"keys differ: {sorted(set(a.files) ^ set(b.files))[:10]}")
    bad = [k for k in a.files if a[k].shape != b[k].shape or not np.array_equal(a[k], b[k])]
    print(f"{len(a.files)} arrays compared, {len(bad)} differ", bad[:10])
    raise SystemExit(1 if bad else 0)

plan = Path(sys.argv[1]) / "plans" / "05_delta-probed-ir-pipeline"
sys.path[:0] = [str(plan / "probes"), str(plan / "modules" / "05_support_predictor" / "m05")]
import input_invariance as II  # noqa: E402

chain = Path(r"C:\Users\thebr\Documents\CapstonePlan\plans\05_delta-probed-ir-pipeline\probes\runs\v17_retrain.json")
cfg = II.chain_recipes(chain)[0]
head = II.head_of(cfg)
out = {}
for src in II.order_corpus():
    t = II.G.head_inputs(src, cfg, head)
    for k, v in t.items():
        if isinstance(v, np.ndarray):
            out[f"{src.name}/{k}"] = v
np.savez(sys.argv[2], **out)
print("saved", len(out), "arrays from", plan)
