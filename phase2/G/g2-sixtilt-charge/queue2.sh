#!/bin/zsh
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g2-sixtilt-charge
# wait for the running cp2 (T=4.645 class A) to finish (<= 20 min)
for i in $(seq 1 240); do pgrep -f "cp2.py --T 4.645 --alpha 20" >/dev/null || break; sleep 5; done
# universal and class B at 4.645
./run.sh 1500 src/cp2.py --T 4.645 --ns 0 --na 17 --nsmall 16 --nlarge 16 --boxes 3 --iters 25 --stop_below 0.999 --budget_s 1200 --out out/scanU_T4.645
./run.sh 1500 src/cp2.py --T 4.645 --swap --ns 6 --na 11 --alpha 20 --nsmall 16 --nlarge 16 --boxes 3 --iters 25 --stop_below 0.999 --budget_s 1200 --out out/scanB_a20_T4.645
# class A at V for other alphas (best surplus per alpha), short runs
for A in 0.8952 10 15 25; do
  ./run.sh 1100 src/cp2.py --T 11689/2500 --alpha $A --nsmall 16 --nlarge 16 --boxes 3 --iters 14 --budget_s 900 --out out/V_a$A
done
