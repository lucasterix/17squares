#!/bin/bash
# sequential batch (one heavy process at a time); waits for atlas_words.py to finish. Machine is oversubscribed -> priority order.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
ME=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2
cd $ME
while pgrep -f "code/atlas_words.py" > /dev/null; do sleep 20; done
echo "batch start $(date)" >> runs/batch.log
for job in "barriers.py" "m2_relax.py" "m2_profile.py" "m2_scan.py hfix" "m2_nlp.py D" "m2_nlp.py B" "m2_box.py" "m2_scan.py h36" "m2_nlp.py A" "m2_scan.py full"; do
  if [ -f runs/STOP_BATCH ]; then echo "STOP file, skipping $job" >> runs/batch.log; continue; fi
  tag=$(echo $job | tr ' .' '__')
  echo "start $job $(date)" >> runs/batch.log
  /usr/bin/time -p $PY code/$job > runs/$tag.log 2> runs/$tag.time
  echo "exit $? $job $(date) $(grep -E '^(user|sys)' runs/$tag.time | tr '\n' ' ')" >> runs/batch.log
done
echo "batch done $(date)" >> runs/batch.log
