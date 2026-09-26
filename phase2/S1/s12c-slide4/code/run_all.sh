#!/bin/bash
# production re-verification with the final checker code + delta=0.02 certificates + negative controls
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12c-slide4
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
F=logs/exit_codes_final.txt; N=logs/exit_codes_neg.txt
: > $F; : > $N
# (1) delta = 0.02 certificates (Layer 1)
$PY code/search.py S0 2 100 4e6 cert/S0_d02.npz 2> logs/search_S0_d02.err > logs/search_S0_d02.out; echo "search S0_d02 exit $?" >> $F
$PY code/search.py SA 2 100 -14 100 2e7 cert/SA_d02_c14.npz 2> logs/search_SA_d02_c14.err > logs/search_SA_d02_c14.out; echo "search SA_d02_c14 exit $?" >> $F
$PY code/search.py SB 2 100 -16 100 -14 100 0 2e7 cert/SB_d02_u16_c14.npz 2> logs/search_SB_d02_u16_c14.err > logs/search_SB_d02_u16_c14.out; echo "search SB_d02_u16_c14 exit $?" >> $F
# (2) both checkers on all certificates (final code)
for pair in "S0_d03 S0_d03" "SA_d03_c14 SA_d03_c14" "SB_d03_u16_c14_w SB_d03_u16_c14_w" "S0_d02 S0_d02" "SA_d02_c14 SA_d02_c14" "SB_d02_u16_c14 SB_d02_u16_c14"; do
  set -- $pair
  for c in 1 2; do
    /usr/bin/time -p $PY code/check$c.py cert/$1.npz $2 > logs/check${c}_$1.json 2> logs/check${c}_$1.time
    echo "check$c $1 as $2 exit $?" >> $F
  done
done
# (3) genuine configurations
$PY code/negctl.py > logs/negctl.out 2> logs/negctl.err; echo "negctl genuine exit $? (must be 0)" >> $N
# (4) tampered certificates
$PY code/tamper.py > logs/tamper.out 2>&1; echo "tamper generator exit $?" >> $N
for t in TA:SA_d03_c14 TB:SA_d03_c14 TC:SA_d03_c14 TD:SB_d03_u16_c14_w TE:SB_d03_u16_c14_w TF:SB_d03_u16_c14_w TG:S0_d03; do
  n=${t%%:*}; d=${t##*:}
  for c in 1 2; do
    $PY code/check$c.py cert/tamper_$n.npz $d --failfast > logs/neg_check${c}_$n.json 2>&1
    echo "check$c tamper_$n as $d exit $? (must be 1)" >> $N
  done
done
# (5) true certificates presented under false / reduced domains
for t in SA_d03_c14:SA_d03_c12 SB_d03_u16_c14_w:SB_d03_u12_c14_w SA_d03_c14:SA_d03_c14_noR2 SA_d03_c14:SA_d03_c14_nofloor SB_d03_u16_c14_w:SB_d03_u16_c14_w_no13; do
  f=${t%%:*}; d=${t##*:}
  for c in 1 2; do
    $PY code/check$c.py cert/$f.npz $d --failfast > logs/neg_check${c}_${f}_as_$d.json 2>&1
    echo "check$c $f as $d exit $? (must be 1)" >> $N
  done
done
# (6) Layer-1 searches that must FAIL (genuinely false or neighbour removed)
$PY code/search.py SA 3 100 -12 100 4e6 cert/neg_SA_c12.npz > logs/neg_search_SA_c12.out 2> logs/neg_search_SA_c12.err; echo "search SA c13=-0.12 exit $? (must be 1: genuinely false)" >> $N
$PY code/search.py SB 3 100 -12 100 -14 100 1 4e6 cert/neg_SB_u12.npz > logs/neg_search_SB_u12.out 2> logs/neg_search_SB_u12.err; echo "search SB umin=-0.12 exit $? (must be 1: genuinely false)" >> $N
DISABLE=33 $PY code/search.py SA 3 100 -14 100 4e6 cert/neg_SA_noR2.npz > logs/neg_search_SA_noR2.out 2> logs/neg_search_SA_noR2.err; echo "search SA without square 2 (R2) exit $? (must be 1)" >> $N
DISABLE=32 $PY code/search.py SA 3 100 -14 100 4e6 cert/neg_SA_nofloor.npz > logs/neg_search_SA_nofloor.out 2> logs/neg_search_SA_nofloor.err; echo "search SA without floor exit $? (must be 1)" >> $N
DISABLE=20,21,22,30,31,40 $PY code/search.py SB 3 100 -16 100 -14 100 1 4e6 cert/neg_SB_no13.npz > logs/neg_search_SB_no13.out 2> logs/neg_search_SB_no13.err; echo "search SB without square 13 exit $? (must be 1)" >> $N
echo DONE >> $N
