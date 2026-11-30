#!/bin/bash
cd /root/anor || exit 1
export PYTHONUNBUFFERED=1 OMP_NUM_THREADS=16 MKL_NUM_THREADS=16 OPENBLAS_NUM_THREADS=16
PSIPATH=/root/ano_basis/psi LANE_BASES=ano-pvqz FIT_SCF=cc-pvqz-jkfit FIT_MP2=cc-pvqz-ri THREADS=16 MEMORY_GB=20 CAP_MB=28000 WAIT_PGREP='[a]nchor_wave_progress.sh /root/dpir/wave_rings.txt' bash probes/dfmp2_lane.sh /root/anor ANO /root/dpir/anc2_wave_rings.log '=== \(AS3W\) wave done' "$@"
