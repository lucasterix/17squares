#!/bin/zsh
# c14r2-merge pipeline (resumable; at most 2 processes at any time; run from this directory)
# 1. (already started separately) kernel A pairs + mpairs -> logs/kA_phase1_done
# 2. coupled/triple kernel (kc_replay.py copy) on certs/, decoupled triples for si 4,111,138,155
# 3. kernel B on every view in kB_views/ (skips views whose report exists in kB_out/)
PY=/opt/homebrew/bin/python3
cd "$(dirname "$0")"
until [ -f logs/kA_phase1_done ]; do sleep 5; done
if [ ! -f logs/kc_done ]; then
  $PY kc/kc_replay.py certs merged 2 --dm 4,111,138,155 >> logs/kc_merged.log 2>&1 && echo done > logs/kc_done
fi
for v in $(ls kB_views); do
  if [ -f kB_out/$v.json ]; then continue; fi
  echo "start $v $(date)" >> logs/kB_pipeline.log
  C14X_VERIFY_PROCS=2 $PY kernelB/c14x_verify.py kB_views/$v > logs/kB_$v.log 2>&1
  rc=$?
  echo "end $v rc=$rc $(date)" >> logs/kB_pipeline.log
  if [ $rc -eq 0 ] && grep -q "VERIFY PASS" logs/kB_$v.log; then cp kB_views/$v/verify.json kB_out/$v.json; fi
done
echo "PIPELINE DONE $(date)" >> logs/kB_pipeline.log
