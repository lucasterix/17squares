#!/bin/zsh
# p2-s12b-types: FLOAT radius scan of the SLOT pipeline (Layer 1 + float stage-5 margins); not a proof.
P=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
D=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12b-types
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 NUMBA_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2
cd $D/code
for r in "8/250" "7/200" "1/25"; do
  t=$(echo $r | tr '/' '_')
  /usr/bin/time $P slot_search.py $r 4 1/1000 scan_$t > $D/logs/scan_search_$t.log 2>&1
  echo "scan $r search exit=$?" >> $D/logs/scan_summary.txt
  grep "kept\|CAPACITY" $D/logs/scan_search_$t.log >> $D/logs/scan_summary.txt
  if [ -f $D/data/cert_slot_scan_$t.npz ]; then
    $P float_s5.py scan_$t $r >> $D/logs/scan_summary.txt 2>&1
    rm -f $D/data/cert_slot_scan_$t.npz $D/data/cert_bb_scan_$t.npz
  fi
  rm -f $D/data/cert_bb_scan_$t.npz
done
echo "done $(date)" >> $D/logs/scan_summary.txt
