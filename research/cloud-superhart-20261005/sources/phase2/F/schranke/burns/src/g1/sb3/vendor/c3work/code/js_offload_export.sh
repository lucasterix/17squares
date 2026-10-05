#!/bin/bash
# Export the cloud tbnb families (root.json, events.jsonl, lib/*.npy) for the server-side JS replay
# into steps/js_offload/<family>/ of the cloud branch (commit + push by the caller).
set -u
cd "$(dirname "$0")"
R=/home/user/17squares/research/claude-global-20260928/steps/js_offload
mkdir -p $R
for d in tbnb_3333 tbnb_f*_c*; do
  [ -f $d/events.jsonl ] || continue
  mkdir -p $R/$d/lib
  cp $d/root.json $d/events.jsonl $R/$d/
  rsync -a --delete $d/lib/ $R/$d/lib/ 2>/dev/null || cp $d/lib/*.npy $R/$d/lib/
done
