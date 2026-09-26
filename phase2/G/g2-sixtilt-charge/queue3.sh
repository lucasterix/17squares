#!/bin/zsh
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g2-sixtilt-charge
# wait for queue2's universal + class B runs, then kill queue2 before its alpha loop
for i in $(seq 1 400); do
  if [ -f out/scanB_a20_T4.645.log ] && grep -q "== done" out/scanB_a20_T4.645.log; then break; fi
  sleep 5
done
pkill -f queue2.sh; sleep 2; pkill -f "cp2.py --T 11689/2500"
# column generation at V, alpha=20: points + triangles
./run.sh 4800 src/cg.py --T 11689/2500 --alpha 20 --nsmall 16 --nlarge 16 --boxes 3 --cp_iters 6 --outer 12 --K 40 --tri 40 --budget_s 4200 --out out/cgV_a20
# short class-A runs at V for the other alphas (UB after <= 10 iterations)
for A in 0.8952 10 15 25; do
  ./run.sh 900 src/cp2.py --T 11689/2500 --alpha $A --nsmall 16 --nlarge 16 --boxes 3 --iters 10 --budget_s 700 --out out/V_a$A
done
