#!/bin/zsh
# AOF(10,1/2) n=7 certification (LP done: out/f3_aof10_n7_best.npz, LB=UB=1.0117348)
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/N/n3-ringcore
mkdir -p certs/aof7; C=certs/aof7/aof10_half_n7_V.json
./run.sh 600 src/rc_make_cert.py --T 11689/2500 --stmt aof:10:1/2 --ns 7 --wi out/f3_aof10_n7_best.npz --out $C
echo "== path A"; ./run.sh 1800 src/verify_rc_a.py $C --out certs/aof7/pathA_minima.jsonl; echo "pathA exit=$?"
for p in 0 1 2 3; do
  L=$(python3 -c "print(','.join(str(i) for i in range($p*512, ($p+1)*512)))")
  ./run.sh 3600 src/pathb_rc.py --cert $C --only $L --out certs/aof7/pathB_part$p.jsonl
  echo "part $p exit=$?"
done
P=certs/aof7/pathB_part0.jsonl,certs/aof7/pathB_part1.jsonl,certs/aof7/pathB_part2.jsonl,certs/aof7/pathB_part3.jsonl
./run.sh 600 src/pathb_rc.py --cert $C --final --parts $P; echo "pathB final exit=$?"
./run.sh 300 src/compare_ab.py certs/aof7/pathA_minima.jsonl $P; echo "compare exit=$?"
./run.sh 2400 src/rc_controls.py $C certs/aof7/controls; echo "controls exit=$?"
./run.sh 600 src/rc_make_cert.py --T 5 --stmt aof:10:1/2 --ns 7 --wi out/f3_aof10_n7_best.npz --out certs/aof7/retarget_T5.json
./run.sh 900 src/rc_retarget.py certs/aof7/retarget_T5.json 0,100,432,1567,2047; echo "retarget exit=$?"
echo "== aof7 cert done"
