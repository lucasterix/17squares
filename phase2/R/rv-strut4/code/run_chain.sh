#!/bin/zsh
# rv-strut4 chained background job: wait for run_big.sh (pid file logs/run_big.pid) to write DONE, then run the
# counterexample search (run_counterex.sh). Keeps at most ONE heavy process of ours alive at a time.
D=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-strut4
cd $D
echo $$ > logs/run_chain.pid
for i in $(seq 1 600); do
  if grep -q DONE logs/exit_codes_big.txt 2>/dev/null; then break; fi
  sleep 10
done
echo "run_big finished at $(date)" >> logs/run_chain.log
./code/run_counterex.sh >> logs/run_chain.log 2>&1
echo "counterex finished at $(date)" >> logs/run_chain.log
echo CHAIN_DONE >> logs/exit_codes_cx.txt
