#!/bin/zsh
# full certification pipeline for CF(20 deg, 1/10; V): export, path A, path B (4 parts), final, compare, controls, retarget
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/N/n3-ringcore
C=certs/cf20/cf20_rho1_10_V.json
./run.sh 600 src/rc_make_cert.py --T 11689/2500 --stmt cf:20:1/10 --ns 1 --wi out/f2_cf20_r1_10_best.npz --out $C
echo "== path A"; ./run.sh 1800 src/verify_rc_a.py $C --out certs/cf20/pathA_minima.jsonl; echo "pathA exit=$?"
for p in 0 1 2 3; do
  L=$(python3 -c "print(','.join(str(i) for i in range($p*512, ($p+1)*512)))")
  ./run.sh 3600 src/pathb_rc.py --cert $C --only $L --out certs/cf20/pathB_part$p.jsonl
  echo "part $p exit=$?"
done
P=certs/cf20/pathB_part0.jsonl,certs/cf20/pathB_part1.jsonl,certs/cf20/pathB_part2.jsonl,certs/cf20/pathB_part3.jsonl
./run.sh 600 src/pathb_rc.py --cert $C --final --parts $P; echo "pathB final exit=$?"
./run.sh 300 src/compare_ab.py certs/cf20/pathA_minima.jsonl $P; echo "compare exit=$?"
./run.sh 2400 src/rc_controls.py $C certs/cf20/controls; echo "controls exit=$?"
./run.sh 600 src/rc_make_cert.py --T 5 --stmt cf:20:1/10 --ns 1 --wi out/f2_cf20_r1_10_best.npz --out certs/cf20/retarget_T5.json
./run.sh 900 src/rc_retarget.py certs/cf20/retarget_T5.json 0,100,433,867,1567,2047; echo "retarget exit=$?"
echo "== cf20 pipeline done"
