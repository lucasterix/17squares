#!/bin/zsh
# p2-s12b-types: must-fail negative controls for the SLOT certificate at rho = 3/100 (both checkers).
# Every line of logs/exit_codes_negctl.txt must show exit=1 for the NEG_* runs (0 for the generators).
P=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
D=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12b-types
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
cd $D/data
EC=$D/logs/exit_codes_negctl.txt; : > $EC
run() { local name=$1; shift; /usr/bin/time "$@" > $D/logs/$name.log 2>&1; local e=$?; echo "$name exit=$e" | tee -a $EC; }
run gen_tamperbb $P $D/code/make_tampered_bb.py r0.03_L4
run NEG_A_tamperbb $P $D/code/check_slotA.py cert_bb_r0.03_L4_TAMPERBB.npz cert_slot_r0.03_L4_TAMPERBB.npz 3/100 1/1000
run NEG_A_tamperbb_flag $P $D/code/check_slotA.py cert_bb_r0.03_L4.npz none 3/100 1/1000 --tamper-bb
run NEG_B_tamperbb $P $D/code/check_slotB.py r0.03_L4_TAMPERBB 3/100 1/1000
run gen_tamperslot $P $D/code/make_tampered_slot.py r0.03_L4
run NEG_A_tamperslot $P $D/code/check_slotA.py cert_bb_r0.03_L4_TAMPERSLOT.npz cert_slot_r0.03_L4_TAMPERSLOT.npz 3/100 1/1000
run NEG_B_tamperslot $P $D/code/check_slotB.py r0.03_L4_TAMPERSLOT 3/100 1/1000
TAMPER_CONST=1 run gen_tamperconst $P $D/code/slot_search.py 3/100 4 1/1000 r0.03_L4_TAMPERCONST --no-arc
run NEG_A_tamperconst $P $D/code/check_slotA.py cert_bb_r0.03_L4_TAMPERCONST.npz none 3/100 1/1000
run NEG_B_tamperconst $P $D/code/check_slotB.py r0.03_L4_TAMPERCONST 3/100 1/1000
run gen_drop5 $P $D/code/slot_search.py 3/100 4 1/1000 r0.03_L4_drop5 --drop 5 --no-arc
run NEG_A_drop5 $P $D/code/check_slotA.py cert_bb_r0.03_L4_drop5.npz none 3/100 1/1000
run NEG_B_drop5 $P $D/code/check_slotB.py r0.03_L4_drop5 3/100 1/1000
echo "done $(date)" | tee -a $EC
