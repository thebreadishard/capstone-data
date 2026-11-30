#!/bin/bash
cd /root/anor_c || exit 1
export PYTHONUNBUFFERED=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4
PSIPATH=/root/ano_basis/psi LANE_BASES=ano-pvqz FIT_SCF=cc-pvqz-jkfit FIT_MP2=cc-pvqz-ri THREADS=4 MEMORY_GB=5 CAP_MB=7000 bash /root/anor/probes/dfmp2_lane.sh /root/anor_c ANC /root/dpir/anc2_wave_rings.log '=== \(AS3W\) wave done' "$@"
