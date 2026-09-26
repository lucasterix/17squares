#!/bin/zsh
# T-scan: class A (alpha=20) then universal, stop when UB<1 or converged
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g2-sixtilt-charge
for T in 4.65 4.645 4.655; do
  ./run.sh 1500 src/cp2.py --T $T --alpha 20 --nsmall 16 --nlarge 16 --boxes 3 --iters 30 --stop_below 0.999 --budget_s 1300 --out out/scanA_a20_T$T
done
for T in 4.645 4.65; do
  ./run.sh 1500 src/cp2.py --T $T --ns 0 --na 17 --alpha 20 --nsmall 16 --nlarge 16 --boxes 3 --iters 30 --stop_below 0.999 --budget_s 1300 --out out/scanU_T$T
done
