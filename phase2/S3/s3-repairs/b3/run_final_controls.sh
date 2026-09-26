#!/bin/bash
# final runs with the final code: feasible+wsyn, tamper+w+perturbed, then the 7 theorem trees again
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-repairs/b3
shasum -a 256 check_tree_v2.py neg_controls_v2.py > runs/final_code_sha256.txt
/usr/bin/time -l $PY neg_controls_v2.py feasible wsyn > runs/final_nc_feasible_wsyn.log 2>&1; echo "feasible_wsyn exit=$?" > runs/final_status.txt
/usr/bin/time -l $PY neg_controls_v2.py tamper w perturbed > runs/final_nc_tamper_w_perturbed.log 2>&1; echo "tamper_w_perturbed exit=$?" >> runs/final_status.txt
./run_all_v2.sh; cat runs/v2_exitcodes.txt >> runs/final_status.txt
echo ALLDONE >> runs/final_status.txt
