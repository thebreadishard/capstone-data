"""On-path check (TASKS 388): v1.7's recipe with --symmetrize through the worktree's input check — every presentation of the eleven
molecules plus five other writings each; then the same recipe without --symmetrize but with the decimals rows forced, to show they
would fail it (the check's power)."""
import sys
import time
from collections import Counter
from pathlib import Path

plan = Path(r"C:\Users\thebr\Documents\CapstonePlan-wt-sym\plans\05_delta-probed-ir-pipeline")
sys.path[:0] = [str(plan / "probes"), str(plan / "modules" / "05_support_predictor" / "m05")]
import numpy as np  # noqa: E402

import input_invariance as II  # noqa: E402

chain = Path(r"C:\Users\thebr\Documents\CapstonePlan\plans\05_delta-probed-ir-pipeline\probes\runs\v17_retrain.json")
base = II.chain_recipes(chain)[0]
t0 = time.time()
sym = base.model_copy(update={"symmetrize": True})
rec = II.check_recipe(sym, II.order_corpus())
print("with --symmetrize: passed", rec["passed"], f"{time.time() - t0:.0f} s")
for m in rec["molecules"]:
    print(f"  {m['name'][:22]:22s} symmetries {m['symmetries']:3d}", dict(Counter((r['kind'], r['verdict']) for r in m["presentations"])))
print("  failures:", II.failures(rec))

head = II.head_of(base)
rng = np.random.default_rng(0)
for src in II.order_corpus():
    ref = II.G.head_inputs(src, base, head)
    rows = [II.written_row(src, base, head, ref, II.G.symmetry_images(*II.G.json_geometry(src)) if hasattr(II.G, "json_geometry") else [], x)
            for x in II.other_writings(src, rng)]
    print(f"  without --symmetrize, decimals: {src.name} {Counter(r['verdict'] for r in rows)} {sorted({k for r in rows for k in r['failing']})}")
