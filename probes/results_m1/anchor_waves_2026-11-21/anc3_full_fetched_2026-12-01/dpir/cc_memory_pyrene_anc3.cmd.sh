#!/bin/bash
cd /root/dpir || exit 1
export PYTHONUNBUFFERED=1 OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8
env OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8 PYSCF_TMPDIR=/root/qc_tmp /usr/bin/time -v /root/miniforge3/envs/qc05/bin/python probes/e8_cc_hessian_fd.py /root/dpir/pyrene_A_cce0ad25a5_geometry.json /root/dpir/probes/results/cc_memory_pyrene_anc3 --threads 8 --only-reference --max-memory 10000 --fast-t-density --fast-t-lambda --two-route-check separate "$@"
