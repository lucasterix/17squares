#!/bin/bash
# master queue after the sampling driver: rehash (fixed contact grouping), re-run n=17 censuses, degree survey, n=12,13
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g5-kkt-enum/src
until grep -q ALLDONE ../logs/sampling.log; do sleep 20; done
echo "queue4 start $(date)" >> ../logs/queue4.log
for n in 3 4 5 6 7 8; do
  mv ../out/samp_n$n.jsonl ../out/samp_n${n}_v1buggy.jsonl
  $PY rehash.py $n >> ../logs/queue4.log 2>&1
done
mv ../out/basins_frames.jsonl ../out/basins_frames_v1buggy.jsonl
$PY run_basins.py >> ../logs/queue4.log 2>&1
mv ../out/ccat_frames.jsonl ../out/ccat_frames_v1buggy.jsonl
$PY run_ccat.py >> ../logs/queue4.log 2>&1
echo "censuses done $(date)" >> ../logs/queue4.log
$PY deg_survey.py neg >> ../logs/queue4.log 2>&1
$PY deg_survey.py small 15 >> ../logs/queue4.log 2>&1
$PY deg_survey.py n17 16 >> ../logs/queue4.log 2>&1
echo "degree survey done $(date)" >> ../logs/queue4.log
for spec in "12 600" "16 600"; do
  set -- $spec
  $PY sample_small.py $1 1000 1000000 ../out/samp_n$1.jsonl $2 >> ../logs/sampling.log 2>&1
done
echo "QUEUE4DONE $(date)" >> ../logs/queue4.log
