#!/bin/zsh
# queue runner (moving-0 shard): pops the first line of queue.txt (a run_stages.sh spec) until empty
cd "$(dirname "$0")"
while true; do
  spec=$(head -1 queue.txt 2>/dev/null)
  [[ -z $spec ]] && break
  tail -n +2 queue.txt > queue.tmp && mv queue.tmp queue.txt
  "$PWD/run_stages.sh" "$spec"
done
echo "QUEUE EMPTY $(date)" >> stages.log
