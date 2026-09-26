#!/bin/zsh
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g2-sixtilt-charge
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
V=11689/2500
# 1-3: FOUR-TILT / FIVE-TILT at V (repo classes k=3, k=4 at 1/64 rad; and FOUR-TILT at 20 deg)
./run.sh 1100 src/cp2.py --T $V --alpha 0.8952 --ns 14 --na 3 --nsmall 16 --nlarge 16 --boxes 3 --iters 16 --budget_s 900 --out out/V4_a0.8952
./run.sh 1100 src/cp2.py --T $V --alpha 0.8952 --ns 13 --na 4 --nsmall 16 --nlarge 16 --boxes 3 --iters 16 --budget_s 900 --out out/V5_a0.8952
./run.sh 1100 src/cp2.py --T $V --alpha 20 --ns 14 --na 3 --nsmall 16 --nlarge 16 --boxes 3 --iters 16 --budget_s 900 --out out/V4_a20
echo "== stage FOUR/FIVE done"
# 4: SIX-TILT per alpha at V (Kleddamag orbits only)
for A in 0.8952 10 15 20 25; do
  ./run.sh 900 src/cp2.py --T $V --alpha $A --nsmall 16 --nlarge 16 --boxes 3 --iters 10 --budget_s 700 --out out/V_a$A
done
echo "== stage SIX per alpha done"
