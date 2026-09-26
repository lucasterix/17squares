#!/bin/bash
# after the arch main run (+check, NCs, validation): drop the paused chain1 remainder, run the arch extension and its
# check, the L3 NLP type-violation starts, common box v2, the L3 rigorous run (+check, NCs), relax2, then the rest.
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
T=/usr/bin/time
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
while ! grep -q ALL_DONE runs/bb.done 2>/dev/null; do sleep 15; done
for p in $(pgrep -f "code/run_chain1.sh") $(pgrep -f "code/nlp.py"); do kill -CONT $p 2>/dev/null; kill $p 2>/dev/null; done
echo "chain1 remainder (L3 A tail, L3 C, L3 B, full-word runs) dropped at $(date)" > runs/chain1.stopped
code/run_ext.sh
( cd checker && cat ../cert/arch_35_39.jsonl ../cert/arch_ext.jsonl > ../cert/arch_35_4125_all.jsonl && \
  $T -p ./check_arch_ext ../cert/arch_35_4125_all.jsonl > ../runs/check_arch_ext.log 2> ../runs/check_arch_ext.err; echo "exit $?" >> ../runs/check_arch_ext.log )
$T -p $PY -u code/nlp.py L3 B >> runs/nlp_L3.log 2>> runs/nlp_L3.time
$T -p $PY -u code/common_box.py C-arch L3-H > runs/common_box_pocket2.log 2> runs/common_box_pocket2.time
( cd code/s42l3 && G4B_W=1/10 $T -p $PY -u bb_l3prod.py ../../cert/l3_t4950_g3600.jsonl 99/2 36 1/4 > ../../runs/bb_l3.log 2> ../../runs/bb_l3.time )
( cd checker && $T -p ./check_l3 ../cert/l3_t4950_g3600.jsonl > ../runs/check_l3.log 2> ../runs/check_l3.err; echo "exit $?" >> ../runs/check_l3.log )
( cd code && $T -p $PY -u nc_l3.py > ../runs/nc_l3.log 2> ../runs/nc_l3.time )
echo L3_DONE > runs/l3bb.done
$T -p $PY -u code/relax.py C-arch L3-H > runs/relax2_pocket.log 2> runs/relax2_pocket.time
$T -p $PY -u code/windows.py C-full L3-full > runs/windows_full.log 2> runs/windows_full.time
$T -p $PY -u code/common_box.py C-full L3-full > runs/common_box_full.log 2> runs/common_box_full.time
echo SWITCH3_DONE > runs/switch3.done
