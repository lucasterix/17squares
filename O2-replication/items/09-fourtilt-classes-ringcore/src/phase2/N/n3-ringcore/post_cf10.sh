#!/bin/zsh
# after path B: controls, retarget, re-run path A with the final verifier version, then scan3
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/N/n3-ringcore
C=certs/cf10/cf10_rho1_10_V.json
echo "== compare A/B"; ./run.sh 300 src/compare_ab.py certs/cf10/pathA_minima.jsonl certs/cf10/pathB_part0.jsonl,certs/cf10/pathB_part1.jsonl,certs/cf10/pathB_part2.jsonl,certs/cf10/pathB_part3.jsonl; echo "compare exit=$?"
echo "== controls"; ./run.sh 2400 src/rc_controls.py $C certs/cf10/controls; echo "controls exit=$?"
echo "== retarget T=5"; ./run.sh 600 src/rc_make_cert.py --T 5 --stmt cf:10:1/10 --ns 1 --wi out/f1_cf10_r1_10_best.npz --out certs/cf10/retarget_T5.json
./run.sh 900 src/rc_retarget.py certs/cf10/retarget_T5.json 0,100,433,1567,2047; echo "retarget exit=$?"
echo "== path A rerun (final verifier)"; ./run.sh 1800 src/verify_rc_a.py $C --out certs/cf10/pathA_minima_final.jsonl; echo "pathA exit=$?"
echo "== post done"
