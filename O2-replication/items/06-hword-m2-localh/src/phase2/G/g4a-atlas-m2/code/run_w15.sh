#!/bin/bash
# g4a restart: independent check of S4.2's PRIMARY w=3/20 pocket certificate on Burns hub [45,50.25] (= M2 hub [39.75,45] via sigma)
ME=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4a-atlas-m2
cd $ME/s42copy/checker
echo "w15 start $(date)" >> $ME/runs/w15.log
/usr/bin/time -p ./check_w15pw --domain pocketw ../cert/w15_pocket_45_50p25.jsonl > ../runs/check_w15pw.log 2>&1; echo "exit $? check w15 pocketw [45,50.25] $(date)" >> $ME/runs/w15.log
./check_w15pw --target 4.69 --domain pocketw ../cert/w15_pocket_45_50p25.jsonl > ../runs/nc_w15_target.log 2>&1; echo "exit $? NC raised target (must be nonzero) $(date)" >> $ME/runs/w15.log
sed '$d' ../cert/w15_pocket_45_50p25.jsonl > ../cert/nc_w15_missing.jsonl
./check_w15pw --domain pocketw ../cert/nc_w15_missing.jsonl > ../runs/nc_w15_missing.log 2>&1; echo "exit $? NC missing root (must be nonzero) $(date)" >> $ME/runs/w15.log
rm -f ../cert/nc_w15_missing.jsonl
echo "w15 done $(date)" >> $ME/runs/w15.log
