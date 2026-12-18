#!/bin/bash
# TASKS 429: `aromir spectrum` with its anharmonic step on benzene and benzonitrile, with the real
# xtb binary (6.7.1) and dxtb (0.4.0), from the aromir worktree pinned at the branch's commit
# b4a86f2 (C:\Users\thebr\Documents\aromir-anharm-run), so later edits of the branch do not reach
# the run. Each molecule's result folder is real/<name>; first_run_checks.py reads them against
# module 08.
# no-set-e: each molecule's exit code is reported and the loop goes on to the next molecule
set -u
CODE=/mnt/c/Users/thebr/Documents/aromir-anharm-run
OUT=/mnt/c/Users/thebr/Documents/CapstonePlan/plans/05_delta-probed-ir-pipeline/probes/results_m1/aromir_anharmonic_2026-12-17/real
CAPPED=/mnt/c/Users/thebr/Documents/CapstonePlan/plans/05_delta-probed-ir-pipeline/probes/wsl_capped.sh
export PYTHONPATH=$CODE/src
export AROMIR_XTB=$HOME/miniforge3/envs/xtb/bin/xtb
export AROMIR_DXTB_PYTHON=$HOME/miniforge3/envs/dxtb/bin/python
export OMP_NUM_THREADS=8 PYTHONUNBUFFERED=1 PYTHONUTF8=1
export PYSCF_TMPDIR=$HOME/qc_tmp TMPDIR=$HOME/qc_tmp
mkdir -p "$HOME/qc_tmp" "$OUT"
echo "=== (AROMIR) start: aromir branch anharmonic-step at b4a86f2, from $CODE"
for pair in "benzene c1ccccc1" "benzonitrile N#Cc1ccccc1"; do
    set -- $pair
    echo "=== (AROMIR) molecule $1 ($2) $(date '+%F %T')"
    bash "$CAPPED" 6144 -- /usr/bin/time -f "(AROMIR) $1 max RSS %M kB, wall %e s" \
        "$HOME/aromir_dev/bin/aromir" spectrum "$2" --out "$OUT/$1" --threads 8 \
        --max-memory-mb 2048 --anharmonic-processes 2
    echo "=== (AROMIR) $1 exit $? $(date '+%F %T')"
done
echo "=== (AROMIR) done: both molecules $(date '+%F %T')"
