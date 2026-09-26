#!/bin/zsh
# positive exact certificate SIX-TILT(20deg; T) at the largest convenient T in {4.643, 4.642}
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g2-sixtilt-charge
for i in $(seq 1 2000); do pgrep -f "queue4.sh" >/dev/null || break; sleep 5; done
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
T=4.643
./run.sh 1500 src/cp2.py --T $T --alpha 20 --nsmall 16 --nlarge 16 --boxes 3 --iters 40 --budget_s 1200 --out out/cA_T$T
LB=$($PY -c "import numpy as np; print(float(np.load('out/cA_T$T''_best.npz')['LB']))")
echo "LB at $T = $LB"
if $PY -c "import sys; sys.exit(0 if $LB >= 1.0002 else 1)"; then echo "use $T"; else
  T=4.642
  ./run.sh 1500 src/cp2.py --T $T --alpha 20 --nsmall 16 --nlarge 16 --boxes 3 --iters 40 --budget_s 1200 --out out/cA_T$T
fi
echo "T=$T" > out/pos_cert_T.txt
./run.sh 7000 src/fullpass.py --T $T --alpha 20 --init out/cA_T$T''_last.npz --passes 10 --boxes 1 --budget_s 6000 --out out/fpA_T$T
