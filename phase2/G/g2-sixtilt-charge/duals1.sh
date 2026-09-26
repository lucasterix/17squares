#!/bin/zsh
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g2-sixtilt-charge
V=11689/2500
for spec in "V4_a0.8952 0.8952 14" "V5_a0.8952 0.8952 13" "V_a0.8952 0.8952 12" "V4_a20 20 14"; do
  set -- ${=spec}
  nice -n 10 ./run.sh 900 src/dual_cert.py --T $V --alpha $2 --mode A --ncond $3 --dual out/$1_last.npz --exactpos out/$1_exactpos.json --out certs/dual/dual_$1.json
  nice -n 10 ./run.sh 900 src/check_dual.py certs/dual/dual_$1.json
  echo "check $1 exit $?"
done
