#!/bin/bash
# g4a restart: complete S4.2's w=3/20 pocket slab [50.25,50.5] (87 missing roots; = M2 hub [39.5,39.75]) and check the full [45,50.5]
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export S42_KAPPA_BB=26180/10000000 S42_KAPPA_FF=52360/10000000
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
ME=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2
S42=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s42-burns
for i in $(seq 1 1100); do grep -q "w15C done" $ME/runs/w15.log && break; [ -f $ME/runs/STOP_W15 ] && exit 0; sleep 10; done
echo "w15gap start $(date)" >> $ME/runs/w15.log
cp $S42/cert_w15/pocket.jsonl $ME/s42copy/cert/w15_pocket_full.jsonl
cd $ME/s42copy/code
/usr/bin/time -p $PY bb.py pocket ../cert/w15_pocket_full.jsonl 21 22 --w 3/20 > ../runs/bb_w15_gap.log 2> ../runs/bb_w15_gap.time
echo "exit $? bb w15 gap slab 21 $(date) $(grep -E '^(user|sys)' ../runs/bb_w15_gap.time | tr '\n' ' ')" >> $ME/runs/w15.log
cd $ME/s42copy/checker
clang++ -O2 -ffp-contract=off -std=c++17 -DW_DEG_V=0.15000000000000002 -DW_STR='"3/20"' -DKAPPA_BB_V=0.0026180 -DKAPPA_FF_V=0.0052360 -DHANDOVER_V=50.5 -DCHAIN_SLAB_V=0.25 -DPOCKETW_HI=50.5 -DREGC_ON -o check_w15pw505 check_w.cpp
/usr/bin/time -p ./check_w15pw505 --domain pocketw ../cert/w15_pocket_full.jsonl > ../runs/check_w15pw505.log 2>&1; echo "exit $? check w15 pocketw [45,50.5] $(date)" >> $ME/runs/w15.log
./check_w15pw505 --target 4.69 --domain pocketw ../cert/w15_pocket_full.jsonl > ../runs/nc_w15pw505_target.log 2>&1; echo "exit $? NC raised target w15 [45,50.5] (must be nonzero) $(date)" >> $ME/runs/w15.log
echo "w15gap done $(date)" >> $ME/runs/w15.log
