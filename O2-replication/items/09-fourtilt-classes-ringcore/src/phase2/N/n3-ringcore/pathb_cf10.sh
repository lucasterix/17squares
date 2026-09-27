#!/bin/zsh
# path B for the CF(10,1/10) certificate: all 2048 intervals in 4 sequential parts, then the final decision
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/N/n3-ringcore
C=certs/cf10/cf10_rho1_10_V.json
for p in 0 1 2 3; do
  L=$(python3 -c "print(','.join(str(i) for i in range($p*512, ($p+1)*512)))")
  ./run.sh 3600 src/pathb_rc.py --cert $C --only $L --out certs/cf10/pathB_part$p.jsonl
  echo "part $p exit=$?"
done
./run.sh 600 src/pathb_rc.py --cert $C --final --parts certs/cf10/pathB_part0.jsonl,certs/cf10/pathB_part1.jsonl,certs/cf10/pathB_part2.jsonl,certs/cf10/pathB_part3.jsonl
echo "final exit=$?"
