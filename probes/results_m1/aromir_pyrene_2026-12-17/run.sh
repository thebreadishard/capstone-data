#!/bin/bash
# TASKS 189: `aromir spectrum` on pyrene with the bundled release (v1.8), harmonic only, for the metro-line slide of
# the module 09 defence deck: the low-level Hessian, the network's correction and the corrected spectrum are drawn
# from this folder. Code: a worktree of aromir main pinned at 781a1a8 (C:\Users\thebr\Documents\aromir-main-run),
# run with the ~/aromir_dev environment (pyscf 2.15.0, torch 2.14.0) under probes/wsl_capped.sh.
# --dry-run: `aromir check` only, nothing computed.
# no-set-e: aromir's exit code is caught and reported as a marker line before the script exits with it
set -u
CODE=/mnt/c/Users/thebr/Documents/aromir-main-run
HERE=/mnt/c/Users/thebr/Documents/CapstonePlan/plans/05_delta-probed-ir-pipeline/probes/results_m1/aromir_pyrene_2026-12-17
CAPPED=/mnt/c/Users/thebr/Documents/CapstonePlan/plans/05_delta-probed-ir-pipeline/probes/wsl_capped.sh
SMILES="c1cc2ccc3cccc4ccc(c1)c2c34"
export PYTHONPATH=$CODE/src
export OMP_NUM_THREADS=8 PYTHONUNBUFFERED=1 PYTHONUTF8=1
export PYSCF_TMPDIR=$HOME/qc_tmp TMPDIR=$HOME/qc_tmp
mkdir -p "$HOME/qc_tmp"
if [ "${1:-}" = "--dry-run" ]; then
    "$HOME/aromir_dev/bin/aromir" check "$SMILES" --no-anharmonic
    exit $?
fi
[ ! -e "$HERE/pyrene" ] || { echo "=== (AROMIR) STOPPED: $HERE/pyrene exists; aromir writes into a new folder"; exit 1; }
echo "=== (AROMIR) start: pyrene ($SMILES), aromir 781a1a8 from $CODE, harmonic only $(date '+%F %T')"
bash "$CAPPED" 6144 -- /usr/bin/time -f "(AROMIR) pyrene max RSS %M kB, wall %e s" \
    "$HOME/aromir_dev/bin/aromir" spectrum "$SMILES" --out "$HERE/pyrene" --threads 8 \
    --max-memory-mb 2048 --no-anharmonic
code=$?
echo "=== (AROMIR) pyrene exit $code $(date '+%F %T')"
[ $code -eq 0 ] || { echo "=== (AROMIR) RUN FAILED: exit $code"; exit $code; }
echo "=== (AROMIR) done: $(ls "$HERE/pyrene" | tr '\n' ' ') $(date '+%F %T')"
