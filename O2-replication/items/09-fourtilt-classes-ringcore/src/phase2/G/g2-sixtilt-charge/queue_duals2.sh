#!/bin/zsh
# per-alpha SIX-TILT exact dual ceilings (Kleddamag orbit set, split transport, T=V); runs after path B
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g2-sixtilt-charge
PB=$(cat logs/verB_rest3.pid)
for i in $(seq 1 700); do ps -p $PB >/dev/null || break; sleep 5; done
V=11689/2500
for A in 20 10 15 25; do
  ./run.sh 1500 src/cp2.py --T $V --alpha $A --ns 12 --na 5 --nsmall 16 --nlarge 16 --boxes 3 --iters 16 --budget_s 1200 --out out/V6_a$A
  ./run.sh 1200 src/dual_cert.py --T $V --alpha $A --mode A --ncond 12 --dual out/V6_a${A}_last.npz --exactpos out/V6_a${A}_exactpos.json --out certs/dual/dual_V6_a$A.json
  ./run.sh 1200 src/check_dual.py certs/dual/dual_V6_a$A.json
  echo "check V6_a$A exit $?"
done
echo "== queue_duals2 done"
