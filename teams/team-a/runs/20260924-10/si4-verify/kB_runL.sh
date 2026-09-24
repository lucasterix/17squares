#!/bin/zsh
# si4-verify: lock-aware kernel B runner (byte-identical c14x_verify.py, 930223c9...), ONE process per instance.
# Claims a view by 'mkdir locks/<view>' (atomic); skips views whose report is in kB_out/. Several instances may run.
PY=/opt/homebrew/bin/python3
cd "$(dirname "$0")"
mkdir -p locks
for v in $(ls views | grep '^kB_'); do
  if [ -f kB_out/$v.json ]; then continue; fi
  mkdir locks/$v 2>/dev/null || continue
  echo "start $v $(date) [$$]" >> logs/kB_pipeline.log
  C14X_VERIFY_PROCS=1 $PY -B kernels/kernelB/c14x_verify.py views/$v > logs/$v.log 2>&1
  rc=$?
  echo "end $v rc=$rc $(date) [$$]" >> logs/kB_pipeline.log
  if [ $rc -eq 0 ] && grep -q "VERIFY PASS" logs/$v.log; then cp views/$v/verify.json kB_out/$v.json; fi
done
echo "KB RUNNER DONE $(date) [$$]" >> logs/kB_pipeline.log
