#!/bin/bash
# g4a restart: pocket sub-word, window 3/20, FAR domain Burns hub [10,45] (= M2 hub [45,80]); primary (bb_far.py, env window) + checker
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
ME=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2
for i in $(seq 1 200); do grep -q "w15 done" $ME/runs/w15.log && break; sleep 5; done
cd $ME/s42copy/code
G4A_W=3/20 S42_KAPPA_BB=26180/10000000 S42_KAPPA_FF=52360/10000000 G4A_FAR_MAXNODES=20000 /usr/bin/time -p $PY bb_far.py pocketfar ../cert/w15_pocketfar.jsonl > ../runs/bb_w15_pocketfar.log 2> ../runs/bb_w15_pocketfar.time
echo "exit $? bb w15 pocketfar $(date) $(grep -E '^(user|sys)' ../runs/bb_w15_pocketfar.time | tr '\n' ' ')" >> $ME/runs/w15.log
cd $ME/s42copy/checker
./check_w15pw --domain pocketfar ../cert/w15_pocketfar.jsonl > ../runs/check_w15_pocketfar.log 2>&1; echo "exit $? check w15 pocketfar $(date)" >> $ME/runs/w15.log
./check_w15pw --target 4.69 --domain pocketfar ../cert/w15_pocketfar.jsonl > ../runs/nc_w15_pocketfar_target.log 2>&1; echo "exit $? NC raised target w15 pocketfar (must be nonzero) $(date)" >> $ME/runs/w15.log
echo "w15far done $(date)" >> $ME/runs/w15.log
