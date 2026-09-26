#!/bin/bash
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
T=/usr/bin/time
$T -p $PY -u code/common_box.py C-arch L3-H > runs/common_box_pocket2.log 2> runs/common_box_pocket2.time
$T -p $PY -u code/relax.py C-arch L3-H > runs/relax2_pocket.log 2> runs/relax2_pocket.time
( cd code/s42l3 && G4B_W=1/10 $T -p $PY -u bb_l3prod.py ../../cert/l3_t4950_g3600.jsonl 99/2 36 1/4 > ../../runs/bb_l3.log 2> ../../runs/bb_l3.time )
( cd checker && /usr/bin/time -p ./check_l3 ../cert/l3_t4950_g3600.jsonl > ../runs/check_l3.log 2> ../runs/check_l3.err; echo "exit $?" >> ../runs/check_l3.log )
( cd code && $T -p $PY -u nc_l3.py > ../runs/nc_l3.log 2> ../runs/nc_l3.time )
echo L3_BB_DONE > runs/l3bb.done
$T -p $PY -u code/windows.py C-full L3-full > runs/windows_full.log 2> runs/windows_full.time
$T -p $PY -u code/common_box.py C-full L3-full > runs/common_box_full.log 2> runs/common_box_full.time
$T -p $PY -u code/relax.py C-full L3-full > runs/relax2_full.log 2> runs/relax2_full.time
echo CHAIN2_DONE > runs/chain2.done
