#!/bin/bash
cd /root/mp2r || exit 1
export PYTHONUNBUFFERED=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4
bash probes/dfmp2_lane.sh /root/mp2r MPR /root/dft2/anc2_dft_rings.log '=== \(MR\) all done' "$@"
