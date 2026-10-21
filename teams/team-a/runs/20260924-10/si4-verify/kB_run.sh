#!/bin/zsh
# si4-verify: kernel B (byte-identical c14x_verify.py, 930223c9...) on every kB_ view, ONE process
# (C14X_VERIFY_PROCS=1), resumable: skips views whose report is already in kB_out/.
PY=/opt/homebrew/bin/python3
cd "$(dirname "$0")"
for v in $(ls views | grep '^kB_'); do
  if [ -f kB_out/$v.json ]; then continue; fi
  echo "start $v $(date)" >> logs/kB_pipeline.log
  C14X_VERIFY_PROCS=1 $PY -B kernels/kernelB/c14x_verify.py views/$v > logs/$v.log 2>&1
  rc=$?
  echo "end $v rc=$rc $(date)" >> logs/kB_pipeline.log
  if [ $rc -eq 0 ] && grep -q "VERIFY PASS" logs/$v.log; then cp views/$v/verify.json kB_out/$v.json; fi
done
echo "KB PIPELINE DONE $(date)" >> logs/kB_pipeline.log
