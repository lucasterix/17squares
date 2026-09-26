#!/bin/bash
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
ME=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2
cd $ME
while pgrep -f "code/run_batch.sh" > /dev/null; do sleep 20; done
echo "post start $(date)" >> runs/post.log
/usr/bin/time -p $PY code/regB_probe.py > runs/regB_probe.log 2> runs/regB_probe.time
echo "exit $? regB_probe $(date) $(grep -E '^(user|sys)' runs/regB_probe.time | tr '\n' ' ')" >> runs/post.log
if [ ! -f runs/STOP_BATCH ]; then
  /usr/bin/time -p $PY code/polish_other.py 40 > runs/polish_other.log 2> runs/polish_other.time
  echo "exit $? polish_other $(date) $(grep -E '^(user|sys)' runs/polish_other.time | tr '\n' ' ')" >> runs/post.log
fi
# rigorous region-C extension of the h-word open type: S4.2's primary B&B (own copy) on the pocket, Burns-frame hub [57,80]
if [ ! -f runs/STOP_BATCH ]; then
  cd $ME/s42copy/code
  rm -f ../cert/pocketfar2.jsonl
  /usr/bin/time -p $PY bb.py pocketfar2 ../cert/pocketfar2.jsonl > ../runs/bb_pocketfar2.log 2> ../runs/bb_pocketfar2.time
  echo "exit $? bb pocketfar2 $(date) $(grep -E '^(user|sys)' ../runs/bb_pocketfar2.time | tr '\n' ' ')" >> $ME/runs/post.log
  cd $ME/s42copy/checker
  ./check --domain pocketfar2 ../cert/pocketfar2.jsonl > ../runs/check_pocketfar2.log 2>&1; echo "exit $? check pocketfar2 $(date)" >> $ME/runs/post.log
  ./check --domain pocketfar ../../../../S4/s42-burns/cert/pocketfar.jsonl > ../runs/check_pocketfar_s42.log 2>&1; echo "exit $? check S4.2 pocketfar (validation of the copy) $(date)" >> $ME/runs/post.log
  # negative controls: raised target must be rejected; a certificate with one root removed must be rejected
  ./check --target 4.69 --domain pocketfar2 ../cert/pocketfar2.jsonl > ../runs/nc_target.log 2>&1; echo "exit $? NC raised target (must be 1) $(date)" >> $ME/runs/post.log
  sed '5d' ../cert/pocketfar2.jsonl > ../cert/nc_missing_root.jsonl
  ./check --domain pocketfar2 ../cert/nc_missing_root.jsonl > ../runs/nc_missing.log 2>&1; echo "exit $? NC missing root (must be nonzero) $(date)" >> $ME/runs/post.log
  # region-B edges with window 0.1 deg (may fail near the h-word minimum; node cap 4000 per root)
  cd $ME/s42copy/code
  for dom in pocketfar3 pocketfar4 pocketfar5; do
    rm -f ../cert/$dom.jsonl
    G4A_FAR_MAXNODES=4000 /usr/bin/time -p $PY bb.py $dom ../cert/$dom.jsonl > ../runs/bb_$dom.log 2> ../runs/bb_$dom.time
    echo "exit $? bb $dom $(date) $(grep -E '^(user|sys)' ../runs/bb_$dom.time | tr '\n' ' ')" >> $ME/runs/post.log
    cd $ME/s42copy/checker; ./check --domain $dom ../cert/$dom.jsonl > ../runs/check_$dom.log 2>&1; echo "exit $? check $dom $(date)" >> $ME/runs/post.log; cd $ME/s42copy/code
  done
  cd $ME
fi
# (float region-B samples dropped: superseded by the rigorous region-B pieces in code/run_regB.sh)
echo "post done $(date)" >> $ME/runs/post.log
