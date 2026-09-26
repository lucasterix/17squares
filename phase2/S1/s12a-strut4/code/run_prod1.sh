#!/bin/sh
# production searches (Layer 1) + weight probes; one heavy process at a time
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12a-strut4/code
while pgrep -f run_variants.sh > /dev/null; do sleep 5; done
/usr/bin/time -p $PY search.py 0.02 -0.16 ../cert/cert_D02.npz 3000000 0.09 1.665 2>../logs/search_D02.err
tail -3 ../logs/search_D02.err
for W in "2.2,2.2,2.0,2.2,2.2,1.6,2.0,2.0,1.8" "3.0,3.0,2.6,3.0,3.0,2.0,1.4,1.4,1.3" "2.2,2.2,2.0,2.2,2.2,1.6,1.4,1.4,2.2"; do
  WTS=$W /usr/bin/time -p $PY search.py 0.03 -0.16 ../cert/wtest.npz 2600000 0.52 1.23 2>../logs/search_wtest.err
  tail -3 ../logs/search_wtest.err
done
