#!/bin/zsh
# p2-s12b-types: SLOT/SHELF/STRUT-13 at rho = 1/25 (beyond the task radius; for S1.3 margin).
P=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
D=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12b-types
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
EC=$D/logs/exit_codes_040.txt; : > $EC
run() { local name=$1; shift; /usr/bin/time -l "$@" > $D/logs/$name.log 2>&1; local e=$?; echo "$name exit=$e $(date +%H:%M)" | tee -a $EC; return $e; }
cd $D/code
run search_r0.04_keep $P slot_search.py 1/25 4 1/1000 r0.04_L4 || exit 1
$P float_s5.py r0.04_L4 1/25 > $D/logs/float_s5_r0.04.log 2>&1
cd $D/data
run refineB_r0.04_prelim $P $D/code/refine_strut13.py --impl B r0.04_L4 1/25 1/1000 0.02 4
if [ -f $D/data/GO_040 ]; then
  run checkA_r0.04_L4 $P $D/code/check_slotA.py cert_bb_r0.04_L4.npz cert_slot_r0.04_L4.npz 1/25 1/1000
  run checkB_r0.04_L4 $P $D/code/check_slotB.py r0.04_L4 1/25 1/1000
fi
echo "done $(date)" | tee -a $EC
