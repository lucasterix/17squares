#!/bin/sh
# Independent replay of the same-cell certificate: runs checker.py (imports nothing from exact_core) on all 16 cell files,
# 8 processes in parallel; prints done/total per cell and a final verdict line per process. Exit code 0 iff every process passed.
cd "$(dirname "$0")"
fail=0
for grp in "00 01" "02 03" "10 11" "12 13" "20 21" "22 23" "30 31" "32 33"; do
  files=""; for c in $grp; do files="$files cert_k${c%?}r${c#?}.jsonl"; done
  ( python3 checker.py $files > replay_$(echo $grp | tr ' ' '_').log 2>&1; echo "exit $?" >> replay_$(echo $grp | tr ' ' '_').log ) &
done
wait
for f in replay_[0-9]*_[0-9]*.log; do tail -1 "$f" | grep -q "^exit 0$" || fail=1; done
grep -h "leaves\|verified\|PASSED\|FAILED" replay_[0-9]*_[0-9]*.log
echo "REPLAY OVERALL: $([ $fail -eq 0 ] && echo PASSED || echo FAILED)"
exit $fail
