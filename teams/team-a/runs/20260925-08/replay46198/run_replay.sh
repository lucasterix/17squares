#!/bin/zsh
# A-023 fresh FULL independent replay of the NEW 4.6198 certificate with the UNCHANGED kernel.
# Budget (master): at most 2 processes, 100 aggregate CPU minutes, 120 elapsed minutes. Never python -O.
# Fresh output files (no old-row cache). A cap hit leaves an incomplete prefix: never PASS.
set -u
cd "$(dirname "$0")"
PY=/opt/homebrew/bin/python3
CERT=inputs/candidate_46198.json
K=inputs/indep_sweep.py
echo "start $(date -u +%FT%TZ)" > out/run_meta.txt
shasum -a 256 $CERT $K >> out/run_meta.txt
$PY --version >> out/run_meta.txt 2>&1
rm -f out/fullA.jsonl out/fullB.jsonl
$PY $K $CERT --range 0 3927 --spot 0 --out out/fullA.jsonl > out/fullA.log 2>&1 &
PA=$!
$PY $K $CERT --range 3927 7853 --spot 0 --out out/fullB.jsonl > out/fullB.log 2>&1 &
PB=$!
echo "pids $PA $PB" >> out/run_meta.txt
T0=$(date +%s)
cpu_sec() { ps -o time= -p $1 2>/dev/null | awk -F'[:.]' '{ if (NF==4) print $1*3600+$2*60+$3; else if (NF==3) print $1*60+$2; else print 0 }'; }
LAST_A=0; LAST_B=0
while kill -0 $PA 2>/dev/null || kill -0 $PB 2>/dev/null; do
  sleep 20
  A=$(cpu_sec $PA); B=$(cpu_sec $PB)
  [ -n "$A" ] && [ "$A" -gt 0 ] && LAST_A=$A
  [ -n "$B" ] && [ "$B" -gt 0 ] && LAST_B=$B
  TOT=$((LAST_A + LAST_B)); EL=$(( $(date +%s) - T0 ))
  NA=$(wc -l < out/fullA.jsonl 2>/dev/null || echo 0); NB=$(wc -l < out/fullB.jsonl 2>/dev/null || echo 0)
  echo "$(date -u +%TZ) elapsed=${EL}s cpu_total=${TOT}s rowsA=$NA rowsB=$NB" >> out/progress.log
  if [ $TOT -ge 6000 ] || [ $EL -ge 7200 ]; then
    echo "CAP REACHED elapsed=${EL}s cpu_total=${TOT}s -> killing (INCOMPLETE, never PASS)" >> out/run_meta.txt
    kill $PA $PB 2>/dev/null; break
  fi
done
wait $PA; EA=$?; wait $PB; EB=$?
echo "end $(date -u +%FT%TZ) exitA=$EA exitB=$EB elapsed=$(( $(date +%s) - T0 ))s cpu_total=$((LAST_A + LAST_B))s rowsA=$(wc -l < out/fullA.jsonl) rowsB=$(wc -l < out/fullB.jsonl)" >> out/run_meta.txt
echo DONE
