#!/bin/sh
# scaling probes (Layer 1 only, FLOAT): leaf counts vs delta, weights W_a, theta in [0.52,1.23], umin -0.16
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12a-strut4/code
while pgrep -f run_tamper.sh > /dev/null; do sleep 3; done
for d in 0.01 0.02 0.025 0.035 0.04 0.05; do
  WTS=2.2,2.2,2.0,2.2,2.2,1.6,2.0,2.0,1.8 /usr/bin/time -p $PY search.py $d -0.16 ../cert/scal_d$d.npz 6000000 0.52 1.23 2>../logs/scal_d$d.err
  tail -3 ../logs/scal_d$d.err
done
