#!/bin/zsh
# a4b-slot-exact: independent second checker (check2_vertex.py) on all certificates, 2 parts in parallel,
# plus negative controls for both checkers on tampered certificates.  Exit codes -> runs/exit_codes_check2.txt
P=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4b-slot-exact
EC=runs/exit_codes_check2.txt; : > $EC
for spec in "rho0.01_L5 0.01" "rho0.005_L4 0.005" "rho0.008_L4 0.008"; do
  t=${spec% *}; r=${spec#* }
  nice -n 5 $P check2_vertex.py $t $r --part 0/2 > runs/CHECK2_${t}_part0.log 2>&1 &
  p0=$!
  nice -n 5 $P check2_vertex.py $t $r --part 1/2 > runs/CHECK2_${t}_part1.log 2>&1
  e1=$?; wait $p0; e0=$?
  echo "CHECK2_${t} part0 exit=$e0 part1 exit=$e1" | tee -a $EC
done
# negative controls (must exit 1)
$P make_tampered_slot.py rho0.005_L4 > runs/make_tampered_slot.log 2>&1
nice -n 5 $P check2_vertex.py rho0.005_L4_TAMPERSLOT 0.005 > runs/NEG2_tamperslot.log 2>&1; echo "NEG2_tamperslot exit=$?" | tee -a $EC
nice -n 5 $P check_exact.py cert_bb_rho0.005_L4_TAMPERSLOT.npz cert_slot_rho0.005_L4_TAMPERSLOT.npz 0.005 > runs/NEG_tamperslot_check_exact.log 2>&1; echo "NEG_tamperslot_check_exact exit=$?" | tee -a $EC
nice -n 5 $P check2_vertex.py rho0.005_L4_TAMPERCONST 0.005 > runs/NEG2_tamperconst.log 2>&1; echo "NEG2_tamperconst exit=$?" | tee -a $EC
nice -n 5 $P check2_vertex.py rho0.005_L4_drop5 0.005 > runs/NEG2_drop5.log 2>&1; echo "NEG2_drop5 exit=$?" | tee -a $EC
echo "done $(date)" | tee -a $EC
