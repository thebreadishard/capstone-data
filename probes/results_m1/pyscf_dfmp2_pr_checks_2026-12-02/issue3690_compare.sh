#!/usr/bin/env bash
# pyscf issue #3690's reproduction with lib/, scf/, dft/ and hessian/ as on master 307b0c86b (the DF-MP2 tree differs from it only in mp/ and df/) and on PR #3708's branch (b7c92062f), two threads each.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
PY=/home/thebreadishard/qc215/bin/python
for tree in /home/thebreadishard/pyscf-wt-dfmp2grad2 /home/thebreadishard/pyscf-wt-krylovfloor; do
  echo "== $tree at $(git -C "$tree" log --oneline -1)"
  OMP_NUM_THREADS=2 "$PY" "$HERE/issue3690_repro.py" "$tree"
done
