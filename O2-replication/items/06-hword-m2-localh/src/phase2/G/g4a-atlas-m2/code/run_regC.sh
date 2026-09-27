#!/bin/bash
# g4a restart: region C of the M2 h-word open type (M2 hub [10,33] deg = Burns hub [57,80] deg), S4.2 MAIN mode (orthant roots), w = 1/10 deg.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
ME=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2
echo "regC start $(date)" >> $ME/runs/regC.log
cd $ME/s42copy/code
S42_BRANGE_POCKET=57,60 /usr/bin/time -p $PY bb.py pocket ../cert/regC1.jsonl > ../runs/bb_regC1.log 2> ../runs/bb_regC1.time
echo "exit $? bb regC1 $(date) $(grep -E '^(user|sys)' ../runs/bb_regC1.time | tr '\n' ' ')" >> $ME/runs/regC.log
cd $ME/s42copy/checker
./check --domain regC1 ../cert/regC1.jsonl > ../runs/check_regC1.log 2>&1; echo "exit $? check regC1 $(date)" >> $ME/runs/regC.log
if [ -f $ME/runs/STOP_BATCH ]; then echo "STOP" >> $ME/runs/regC.log; exit 0; fi
cd $ME/s42copy/code
S42_BRANGE_POCKET=60,80 S42_SLAB=1/2 /usr/bin/time -p $PY bb.py pocket ../cert/regC2.jsonl > ../runs/bb_regC2.log 2> ../runs/bb_regC2.time
echo "exit $? bb regC2 $(date) $(grep -E '^(user|sys)' ../runs/bb_regC2.time | tr '\n' ' ')" >> $ME/runs/regC.log
cd $ME/s42copy/checker
./check --domain regC2 ../cert/regC2.jsonl > ../runs/check_regC2.log 2>&1; echo "exit $? check regC2 $(date)" >> $ME/runs/regC.log
# negative controls: raised target must fail; a certificate with one root removed must fail coverage
./check --target 4.69 --domain regC1 ../cert/regC1.jsonl > ../runs/nc_regC1_target.log 2>&1; echo "exit $? NC raised target regC1 (must be nonzero) $(date)" >> $ME/runs/regC.log
head -n -1 ../cert/regC2.jsonl > ../cert/nc_regC2_missing.jsonl 2>/dev/null || sed '$d' ../cert/regC2.jsonl > ../cert/nc_regC2_missing.jsonl
./check --domain regC2 ../cert/nc_regC2_missing.jsonl > ../runs/nc_regC2_missing.log 2>&1; echo "exit $? NC missing root regC2 (must be nonzero) $(date)" >> $ME/runs/regC.log
echo "regC done $(date)" >> $ME/runs/regC.log
