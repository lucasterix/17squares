#!/bin/sh
# Replay of resolve/admission-audit-f1 (objection A8, return codes). About one minute.
# Usage (from anywhere inside the worktree):  sh teams/team-a/runs/20260923-03/resolve/admission-audit-f1/replay.sh
set -e
cd "$(dirname "$0")"
ROOT=$(cd ../../../../../.. && pwd)
PY=/opt/homebrew/bin/python3
G=/Library/Developer/CommandLineTools/usr/bin/git
mkdir -p producer_copy
for f in verify_rational_packing.py reference_U.json; do
  "$G" -C "$ROOT" show 00050cf:research/master/open-search-20260923/$f > producer_copy/$f
done
"$PY" probe_json_depth.py        # P1-P4; ends with PROBE OK
"$PY" make_patched.py            # R1, R12 from the sha-pinned copy; prefix unchanged: True
"$PY" make_inputs.py             # exact feasibility of D2-D4, S2; ends with INPUTS OK
"$PY" run_exitcodes.py           # 38 specific runs + 3 x 150 corpus runs; ends with EXITCODES OK
shasum -a 256 -c SHA256SUMS.txt >/dev/null && echo 'SHA256SUMS OK'
echo 'REPLAY OK'
