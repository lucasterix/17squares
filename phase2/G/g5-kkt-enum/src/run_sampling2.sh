#!/bin/bash
# second sampling driver (load average ~40 on 10 cores -> reduced CPU caps); waits for the running n=5 job
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g5-kkt-enum/src
while pgrep -f "sample_small.py 5 " > /dev/null; do sleep 10; done
for spec in "6 400" "7 400" "8 450" "9 500" "10 700" "11 800"; do
  set -- $spec
  $PY sample_small.py $1 1000 1000000 ../out/samp_n$1.jsonl $2 >> ../logs/sampling.log 2>&1
done
echo ALLDONE >> ../logs/sampling.log
