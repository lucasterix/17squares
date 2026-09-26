#!/bin/zsh
# p2-s12b-types: SLOT/SHELF/STRUT-13 at rho = 17/500 = 0.034 (item d), then FLOAT scan at 1/25 (expected pipeline failure).
P=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
D=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12b-types
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
EC=$D/logs/exit_codes_034.txt; : > $EC
cd $D/code
run() { local name=$1; shift; /usr/bin/time -l "$@" > $D/logs/$name.log 2>&1; local e=$?; echo "$name exit=$e $(date +%H:%M)" | tee -a $EC; return $e; }
if run search_r0.034 $P slot_search.py 17/500 4 1/1000 r0.034_L4; then
  $P float_s5.py r0.034_L4 17/500 > $D/logs/float_s5_r0.034.log 2>&1
  cd $D/data
  run checkA_r0.034_L4 $P $D/code/check_slotA.py cert_bb_r0.034_L4.npz cert_slot_r0.034_L4.npz 17/500 1/1000
  run checkB_r0.034_L4 $P $D/code/check_slotB.py r0.034_L4 17/500 1/1000
  cd $D/code
fi
run search_r0.04 $P slot_search.py 1/25 4 1/1000 scan_1_25
rm -f $D/data/cert_bb_scan_1_25.npz $D/data/cert_slot_scan_1_25.npz
echo "done $(date)" | tee -a $EC
