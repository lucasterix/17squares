#!/bin/bash
# cons-class launcher v2 (new file; tools/launch.sh is kept unchanged for the v1 batches C01-M02).
# Usage: tools/launch_v2.sh CAMPAIGN_ID SAFETY_MINUTES "sub1|args..." ["sub2|args..." ...]
# Snapshots runner/class_search_v2.js (sha256 recorded, must equal PINNED) into campaigns/CAMPAIGN_ID/,
# records the sha256 of every executable used and the HEAD commit, and runs each sub-batch (at most 3)
# in parallel with its own output directory and --batch/--retainRoot/--commit for the v2 retention path.
# Budgets are deterministic (--starts K in the args); SAFETY_MINUTES is only a safety cap (a sub-batch that
# hits it is labelled 'wall_time_limit' = wall-clock experiment, prefix-reproducible only). Discovery only.
set -e
cd "$(dirname "$0")/.."
PINNED=2b14ba1be4f8293cf329d96a9b3b1a077ae43b153c213b6cbc473a46fde14b31
CID=$1; C=campaigns/$CID; MIN=$2; shift 2
if [ -e "$C" ]; then echo "campaign dir $C exists; refusing"; exit 1; fi
if [ "$#" -gt 3 ]; then echo "at most 3 sub-batches (process limit)"; exit 1; fi
GOT=$(sha256sum runner/class_search_v2.js | cut -d' ' -f1)
if [ "$GOT" != "$PINNED" ]; then echo "runner v2 hash mismatch: $GOT"; exit 1; fi
mkdir -p $C
cp runner/class_search_v2.js $C/runner_snapshot.js
echo "$GOT" > $C/runner_sha256.txt
HEADC=$(git rev-parse HEAD 2>/dev/null || echo unknown)
{ echo "runner/class_search_v2.js $GOT"; sha256sum runner/exact_class.py runner/certify.py inputs/verify_rational_packing.py inputs/reference_U.json tools/launch_v2.sh; echo "HEAD $HEADC (worktree may carry uncommitted cons-class files)"; } > $C/pinned_hashes.txt
date -u +%Y-%m-%dT%H:%M:%SZ > $C/started_at.txt
for spec in "$@"; do
  sub="${spec%%|*}"; args="${spec#*|}"
  echo "$sub: node runner_snapshot.js search $args --minutes $MIN --out $C/$sub --batch ${CID}_$sub --retainRoot . --commit $HEADC+worktree --quiet" >> $C/commands.txt
  (node $C/runner_snapshot.js search $args --minutes $MIN --out $C/$sub --batch ${CID}_$sub --retainRoot . --commit $HEADC+worktree --quiet > $C/$sub.log 2>&1) &
done
wait
date -u +%Y-%m-%dT%H:%M:%SZ > $C/finished_at.txt
echo "campaign $CID finished"
