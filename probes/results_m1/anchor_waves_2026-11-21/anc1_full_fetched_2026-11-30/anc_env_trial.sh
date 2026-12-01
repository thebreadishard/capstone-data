#!/usr/bin/env bash
# One-off trial on a fresh anchor server: system packages, miniforge, env qc2151 (pyscf 2.15.1) — to learn whether the CC probe and its
# kernels run on the newest pyscf before any repository code is changed. Runs ON the server.
set -u
export DEBIAN_FRONTEND=noninteractive
apt-get update -q > /tmp/apt.log 2>&1
apt-get install -yq build-essential rsync htop >> /tmp/apt.log 2>&1 || { echo "APT FAILED"; exit 1; }
if [ ! -x /root/miniforge3/bin/conda ]; then
  curl -sL https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-Linux-x86_64.sh -o /tmp/mf.sh
  bash /tmp/mf.sh -b -p /root/miniforge3 > /tmp/mf.log 2>&1 || { echo "MINIFORGE FAILED"; exit 1; }
fi
[ -x /root/miniforge3/envs/qc2151/bin/python ] || /root/miniforge3/bin/conda create -y -q -n qc2151 python=3.12 > /tmp/env.log 2>&1
/root/miniforge3/envs/qc2151/bin/pip install -q pyscf==2.15.1 numpy scipy psutil pytest >> /tmp/env.log 2>&1 || { echo "PIP FAILED"; tail -5 /tmp/env.log; exit 1; }
/root/miniforge3/envs/qc2151/bin/pip freeze | grep -i -E "^(pyscf|numpy|scipy)=="
