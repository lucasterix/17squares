#!/bin/zsh
# re-runs the resumable pilot lane until it finishes (exit 0) or stops (exit 2). One process at a time.
cd "$(dirname "$0")"
while true; do
  /opt/homebrew/bin/python3 atcbox_pilot.py
  rc=$?
  [[ $rc -eq 3 ]] || break
done
echo "pilot lane exit $rc" >> out/pilot.log
