#!/bin/zsh
cd /Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/r3_20260922/family-F/explore
jobs_list=()
for beta in 7.5 8; do for model in exact twoframe; do for nT in 3 4 5 6 8 10 12 14 17; do
  jobs_list+=("$model $nT $beta")
done; done; done
# run 8 at a time
i=0
for j in "${jobs_list[@]}"; do
  set -- ${=j}
  python3 continuation2.py $1 $2 $3 7 6 > run_${1}_nT${2}_b${3}.txt 2>&1 &
  i=$((i+1))
  if (( i % 8 == 0 )); then wait; fi
done
wait
echo BATCH2DONE
