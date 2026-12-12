"""v1.8's trainer argv from the chain, run as a smoke (--smoke, two threads, output in the scratchpad) in the worktree on its symmetrized
corpus; then the saved model's record must carry symmetrize and the off/on refusals must hold."""
import json
import subprocess
import sys
from pathlib import Path

WT = Path(r"C:\Users\thebr\Documents\CapstonePlan-wt-sym\plans\05_delta-probed-ir-pipeline")
OUT = Path(__file__).parent / "v18_smoke" / "E7_rungC_v18_smoke"
OUT.parent.mkdir(exist_ok=True)
chain = json.loads((WT / "probes" / "runs" / "v18_retrain.json").read_text(encoding="utf-8"))
argv = list(chain["steps"][1]["argv"])
argv[0] = sys.executable
argv[3] = str(OUT)
argv[argv.index("--threads") + 1] = "2"
argv[argv.index("--seeds") + 1] = "0"
argv += ["--smoke"]
print(" ".join(argv[1:4]), "... --symmetrize" if "--symmetrize" in argv else "NO SYMMETRIZE", flush=True)
r = subprocess.run(argv, cwd=WT / "modules" / "05_support_predictor", capture_output=True, text=True, encoding="utf-8",
                   env={**__import__("os").environ, "PYTHONUTF8": "1", "OMP_NUM_THREADS": "2"})
print(r.stdout[-1500:], r.stderr[-1500:], "exit", r.returncode)
