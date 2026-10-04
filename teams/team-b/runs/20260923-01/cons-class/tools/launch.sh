#!/bin/bash
# Usage: tools/launch.sh CAMPAIGN_ID MINUTES "sub1|args..." ["sub2|args..." ...]
# Snapshots the runner (sha256 recorded) into campaigns/CAMPAIGN_ID/ and runs each sub-batch
# (at most 3) in parallel with its own output directory; waits for all. Discovery only.
set -e
cd "$(dirname "$0")/.."
C=campaigns/$1; MIN=$2; shift 2
mkdir -p $C
cp runner/class_search.js $C/runner_snapshot.js
sha256sum runner/class_search.js | cut -d' ' -f1 > $C/runner_sha256.txt
date -u +%Y-%m-%dT%H:%M:%SZ > $C/started_at.txt
for spec in "$@"; do
  sub="${spec%%|*}"; args="${spec#*|}"
  echo "$sub: node runner_snapshot.js search $args --minutes $MIN --out $C/$sub --quiet" >> $C/commands.txt
  (node $C/runner_snapshot.js search $args --minutes $MIN --out $C/$sub --quiet > $C/$sub.log 2>&1) &
done
wait
date -u +%Y-%m-%dT%H:%M:%SZ > $C/finished_at.txt
echo "campaign $1 finished"
