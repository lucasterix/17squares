#!/bin/zsh
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g2-sixtilt-charge
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
for i in $(seq 1 1400); do pgrep -f "cg4.sh" >/dev/null || break; sleep 5; done
cp out/cg4_a0.8952_ext.json out/cg4_final_ext.json; cp out/cg4_a0.8952_last.npz out/cg4_final_last.npz
./run.sh 7000 src/fullpass.py --T 11689/2500 --alpha 0.8952 --ns 14 --na 3 --init out/cg4_final_last.npz --ext out/cg4_final_ext.json --passes 14 --boxes 1 --budget_s 6500 --out out/fp4
echo "== fullpass finished"
