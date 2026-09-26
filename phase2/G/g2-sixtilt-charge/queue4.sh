#!/bin/zsh
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g2-sixtilt-charge
for i in $(seq 1 1400); do pgrep -f queue3.sh >/dev/null || break; sleep 5; done
./run.sh 900 src/cp2.py --T 11689/2500 --alpha 20 --nsmall 16 --nlarge 16 --boxes 3 --iters 10 --budget_s 700 --out out/V_a20
for A in 0.8952 10 15 20 25; do
  ./run.sh 900 src/dual_cert.py --T 11689/2500 --alpha $A --mode A --dual out/V_a${A}_last.npz --exactpos out/V_a${A}_exactpos.json --out certs/dual/dualA_a${A}_V.json
  ./run.sh 900 src/check_dual.py certs/dual/dualA_a${A}_V.json
  echo "check exit $?"
done
