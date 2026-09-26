#!/bin/bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
ME=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2
cd $ME
while pgrep -f "code/run_post.sh" > /dev/null; do sleep 20; done
echo "regB start $(date)" >> runs/regB.log
if [ -f runs/STOP_BATCH ]; then echo "STOP" >> runs/regB.log; exit 0; fi
cd $ME/s42copy/code
G4A_W=1/25 G4A_REGB=51.5,52.5,0.25 S42_KAPPA_BB=69815/100000000 S42_KAPPA_FF=139628/100000000 G4A_FAR_MAXNODES=20000 /usr/bin/time -p $PY bb_far.py regB ../cert/regB_b1.jsonl > ../runs/bb_regB_b1.log 2> ../runs/bb_regB_b1.time
echo "exit $? bb regB_b1 $(date) $(grep -E '^(user|sys)' ../runs/bb_regB_b1.time | tr '\n' ' ')" >> $ME/runs/regB.log
cd $ME/s42copy/checker
clang++ -O2 -ffp-contract=off -std=c++17 -DW_DEG_V=0.04000000000000004 -DW_STR='"1/25"' -DKAPPA_BB_V=0.00069815 -DKAPPA_FF_V=0.00139628 -DHANDOVER_V=50.5 -DCHAIN_SLAB_V=0.25 -DREGB_LO_V=51.5 -DREGB_HI_V=52.5 -DREGB_SLAB_V=0.25 -o check_regB_b1 check_w.cpp
./check_regB_b1 --domain regB ../cert/regB_b1.jsonl > ../runs/check_regB_b1.log 2>&1; echo "exit $? check regB_b1 $(date)" >> $ME/runs/regB.log
./check_regB_b1 --target 4.69 --domain regB ../cert/regB_b1.jsonl > ../runs/nc_regB_b1.log 2>&1; echo "exit $? NC raised target regB_b1 (must be 1) $(date)" >> $ME/runs/regB.log
cd $ME
if [ -f runs/STOP_BATCH ]; then echo "STOP" >> runs/regB.log; exit 0; fi
cd $ME/s42copy/code
G4A_W=1/25 G4A_REGB=54.5,55.0,0.25 S42_KAPPA_BB=69815/100000000 S42_KAPPA_FF=139628/100000000 G4A_FAR_MAXNODES=20000 /usr/bin/time -p $PY bb_far.py regB ../cert/regB_b3.jsonl > ../runs/bb_regB_b3.log 2> ../runs/bb_regB_b3.time
echo "exit $? bb regB_b3 $(date) $(grep -E '^(user|sys)' ../runs/bb_regB_b3.time | tr '\n' ' ')" >> $ME/runs/regB.log
cd $ME/s42copy/checker
clang++ -O2 -ffp-contract=off -std=c++17 -DW_DEG_V=0.04000000000000004 -DW_STR='"1/25"' -DKAPPA_BB_V=0.00069815 -DKAPPA_FF_V=0.00139628 -DHANDOVER_V=50.5 -DCHAIN_SLAB_V=0.25 -DREGB_LO_V=54.5 -DREGB_HI_V=55.0 -DREGB_SLAB_V=0.25 -o check_regB_b3 check_w.cpp
./check_regB_b3 --domain regB ../cert/regB_b3.jsonl > ../runs/check_regB_b3.log 2>&1; echo "exit $? check regB_b3 $(date)" >> $ME/runs/regB.log
./check_regB_b3 --target 4.69 --domain regB ../cert/regB_b3.jsonl > ../runs/nc_regB_b3.log 2>&1; echo "exit $? NC raised target regB_b3 (must be 1) $(date)" >> $ME/runs/regB.log
cd $ME
if [ -f runs/STOP_BATCH ]; then echo "STOP" >> runs/regB.log; exit 0; fi
cd $ME/s42copy/code
G4A_W=1/20 G4A_REGB=55.0,56.0,0.25 S42_KAPPA_BB=87268/100000000 S42_KAPPA_FF=174534/100000000 G4A_FAR_MAXNODES=20000 /usr/bin/time -p $PY bb_far.py regB ../cert/regB_b4.jsonl > ../runs/bb_regB_b4.log 2> ../runs/bb_regB_b4.time
echo "exit $? bb regB_b4 $(date) $(grep -E '^(user|sys)' ../runs/bb_regB_b4.time | tr '\n' ' ')" >> $ME/runs/regB.log
cd $ME/s42copy/checker
clang++ -O2 -ffp-contract=off -std=c++17 -DW_DEG_V=0.05000000000000006 -DW_STR='"1/20"' -DKAPPA_BB_V=0.00087268 -DKAPPA_FF_V=0.00174534 -DHANDOVER_V=50.5 -DCHAIN_SLAB_V=0.25 -DREGB_LO_V=55.0 -DREGB_HI_V=56.0 -DREGB_SLAB_V=0.25 -o check_regB_b4 check_w.cpp
./check_regB_b4 --domain regB ../cert/regB_b4.jsonl > ../runs/check_regB_b4.log 2>&1; echo "exit $? check regB_b4 $(date)" >> $ME/runs/regB.log
./check_regB_b4 --target 4.69 --domain regB ../cert/regB_b4.jsonl > ../runs/nc_regB_b4.log 2>&1; echo "exit $? NC raised target regB_b4 (must be 1) $(date)" >> $ME/runs/regB.log
cd $ME
if [ -f runs/STOP_BATCH ]; then echo "STOP" >> runs/regB.log; exit 0; fi
cd $ME/s42copy/code
G4A_W=1/100 G4A_REGB=52.5,54.5,0.25 S42_KAPPA_BB=17455/100000000 S42_KAPPA_FF=34908/100000000 G4A_FAR_MAXNODES=20000 /usr/bin/time -p $PY bb_far.py regB ../cert/regB_b2.jsonl > ../runs/bb_regB_b2.log 2> ../runs/bb_regB_b2.time
echo "exit $? bb regB_b2 $(date) $(grep -E '^(user|sys)' ../runs/bb_regB_b2.time | tr '\n' ' ')" >> $ME/runs/regB.log
cd $ME/s42copy/checker
clang++ -O2 -ffp-contract=off -std=c++17 -DW_DEG_V=0.01000000000000001 -DW_STR='"1/100"' -DKAPPA_BB_V=0.00017455 -DKAPPA_FF_V=0.00034908 -DHANDOVER_V=50.5 -DCHAIN_SLAB_V=0.25 -DREGB_LO_V=52.5 -DREGB_HI_V=54.5 -DREGB_SLAB_V=0.25 -o check_regB_b2 check_w.cpp
./check_regB_b2 --domain regB ../cert/regB_b2.jsonl > ../runs/check_regB_b2.log 2>&1; echo "exit $? check regB_b2 $(date)" >> $ME/runs/regB.log
./check_regB_b2 --target 4.69 --domain regB ../cert/regB_b2.jsonl > ../runs/nc_regB_b2.log 2>&1; echo "exit $? NC raised target regB_b2 (must be 1) $(date)" >> $ME/runs/regB.log
cd $ME
echo "regB done $(date)" >> runs/regB.log
