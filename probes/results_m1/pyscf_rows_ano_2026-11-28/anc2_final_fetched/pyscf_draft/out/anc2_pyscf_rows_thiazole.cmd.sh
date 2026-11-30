#!/bin/bash
cd /root/pyscf_draft/out || exit 1
export PYTHONUNBUFFERED=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4
bash /root/pyscf_draft/probes/wsl_capped.sh 7000 -- env PYTHONPATH=/root/pyscf_draft/pyscf OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 PYSCF_TMPDIR=/root/pyscf_draft/tmp /root/miniforge3/envs/pyscfdraft/bin/python /root/pyscf_draft/probes/upstream_dfmp2_grad/pyscf_rows.py --like /root/anor/rows/M_1bfde91cd4/dfmp2_rows_anopvqz.npz --symbols-from /root/dft2/molecules/M_1bfde91cd4/geometry.json --basis-file /root/pyscf_draft/basis/ano-pvqz.nwchem.txt --df-basis-scf cc-pvqz-jkfit --df-basis-mp2 cc-pvqz-ri --max-memory-mb 5000 --out /root/pyscf_draft/out/thiazole_anopvqz_pyscf_rows.npz "$@"
