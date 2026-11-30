#!/bin/bash
cd /root/pyscf_draft/out || exit 1
export PYTHONUNBUFFERED=1 OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8
bash /root/pyscf_draft/probes/wsl_capped.sh 20000 -- env PYTHONPATH=/root/pyscf_draft/pyscf OMP_NUM_THREADS=8 MKL_NUM_THREADS=8 OPENBLAS_NUM_THREADS=8 PYSCF_TMPDIR=/root/pyscf_draft/tmp /root/miniforge3/envs/pyscfdraft/bin/python /root/pyscf_draft/probes/upstream_dfmp2_grad/pyscf_rows.py --geometry /root/pyscf_draft/geom/A_76e053ce6a/geometry.json --basis ano-pvqz --basis-file /root/pyscf_draft/basis/ano-pvqz.nwchem.txt --df-basis-scf cc-pvqz-jkfit --df-basis-mp2 cc-pvqz-ri --max-memory-mb 14000 --out /root/pyscf_draft/out/A_76e053ce6a_anopvqz_pyscf_row0.npz --only-row 0 "$@"
