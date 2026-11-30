#!/bin/bash
cd /root/anor || exit 1
export PYTHONUNBUFFERED=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4
mkdir -p /root/anor/thread_test && export PSIPATH=/root/ano_basis/psi PSI_SCRATCH=/root/psi4_scratch CAP_SCOPE=system OMP_NUM_THREADS=4 && bash probes/wsl_capped.sh 8192 -- /root/miniforge3/envs/qc/bin/python probes/dfmp2_rows.py rows --geometry /root/dft2/molecules/M_1bfde91cd4/geometry.json --basis ano-pvqz --df-basis-scf cc-pvqz-jkfit --df-basis-mp2 cc-pvqz-ri --only-row 8 --out /root/anor/thread_test/thiazole_anopvqz_row8_t4.npz --threads 4 --memory-gb 6 && echo '=== ANO THREAD TEST thiazole row done' "$@"
