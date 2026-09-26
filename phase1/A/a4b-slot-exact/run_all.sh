#!/bin/zsh
# a4b-slot-exact: full reproducible run (Layer-1 search, Layer-2 arb checker, negative controls, D4 table).
# Sequential; every step's exit code is recorded in runs/exit_codes.txt.
P=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4b-slot-exact
mkdir -p runs
EC=runs/exit_codes.txt; : > $EC
run() { local name=$1; shift; nice -n 5 "$@" > runs/$name.log 2>&1; local e=$?; echo "$name exit=$e" | tee -a $EC; }
run e1arb $P e1arb.py
run d4_arb $P d4_arb.py
for spec in "0.005 4" "0.008 4" "0.01 5"; do
  r=${spec% *}; L=${spec#* }
  run search_bb_rho${r} $P search_bb.py $r $L
  run search_slot_rho${r} $P search_slot.py cert_bb_rho${r}_L${L}.npz
  run CHECK_rho${r} $P check_exact.py cert_bb_rho${r}_L${L}.npz cert_slot_rho${r}_L${L}.npz $r
  run negctl_family_rho${r} $P negctl_family.py rho${r}_L${L} $r 400 2000000
  run negctl_joint_rho${r} $P negctl_joint.py rho${r}_L${L} $r 40 400000
done
# negative controls that MUST fail (exit 1)
run NEG_tamper_bb_rho0.005 $P check_exact.py cert_bb_rho0.005_L4.npz cert_slot_rho0.005_L4.npz 0.005 --tamper-bb
TAMPER_CONST=1 run NEG_tamperconst_search $P search_bb.py 0.005 4
run NEG_tamperconst_check $P check_exact.py cert_bb_rho0.005_L4_TAMPERCONST.npz none 0.005
run NEG_drop5_search $P search_bb.py 0.005 4 5
run NEG_drop5_check $P check_exact.py cert_bb_rho0.005_L4_drop5.npz none 0.005
run NEG_rho0.03_search $P search_bb.py 0.03 4
run NEG_rho0.03_check $P check_exact.py cert_bb_rho0.03_L4.npz none 0.03
run NEG_rho0.01_L4_search $P search_bb.py 0.01 4
run NEG_rho0.01_L4_check $P check_exact.py cert_bb_rho0.01_L4.npz none 0.01
echo "done $(date)" | tee -a $EC
