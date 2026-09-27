#!/bin/bash
# arch extension (lite): pairs i < 16 (tau_R in [35,39]), 22 <= j < 25 (tau_L in [40.5,41.25]); covers the neighbourhoods of
# basins 4.681980 (35.93,41.09), 4.681990 (35.93,41.10), 4.682716 (38.33,41.01)
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell/code/s42c
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 G4B_W=1/10
/usr/bin/time -p /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python -u bb_arch.py ../../cert/arch_ext22.jsonl 35 39 1/4 --pairs 0:22,0:23,0:24,1:22,1:23,1:24,2:22,2:23,2:24,3:22,3:23,3:24,4:22,4:23,4:24,5:22,5:23,5:24,6:22,6:23,6:24,7:22,7:23,7:24,8:22,8:23,8:24,9:22,9:23,9:24,10:22,10:23,10:24,11:22,11:23,11:24,12:22,12:23,12:24,13:22,13:23,13:24,14:22,14:23,14:24,15:22,15:23,15:24 > ../../runs/bb_ext22.log 2> ../../runs/bb_ext22.time
cd ../../checker
/usr/bin/time -p ./check_arch_ext22 ../cert/arch_ext22.jsonl > ../runs/check_arch_ext22.log 2> ../runs/check_arch_ext22.err; echo "exit $?" >> ../runs/check_arch_ext22.log
echo EXT22_DONE > ../runs/ext22.done
