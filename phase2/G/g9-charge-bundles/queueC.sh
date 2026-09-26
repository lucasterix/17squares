#!/bin/bash
# g9 queueC (fresh file; never edited while running). Waits for PID $WAITPID to exit, then runs specs sequentially.
# specs: "label|lpopt args" | "TAB:label:tilings[:classes]" | "VER:label:n[:nsample]" | "CMD:name|python-script args"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
cd /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g9-charge-bundles
echo "$$ queueC.sh started $(date +%T) (waits for $WAITPID)" >> pids.txt
run_lp () {
  lab=$1; shift
  echo "LP start $lab $(date +%T)"
  /usr/bin/time -p nice -n 5 $PY src/lpopt.py --out out/lp/$lab "$@" > logs/$lab.out 2>&1
  echo "LP end $lab $(date +%T) $(grep '== done' logs/$lab.out | cut -c1-150) $(grep -E '^user' logs/$lab.out)"
}
run_tab () {
  lab=$1; tl=$2; cl=$3
  echo "TAB start $lab n=$tl cls=$cl $(date +%T)"
  extra=""
  if [ -n "$cl" ]; then extra="--classes $cl"; fi
  /usr/bin/time -p nice -n 5 $PY src/tables.py --bundle out/lp/${lab}_bundle.json --n ${tl//,/ } $extra --out tables/${lab}.json > logs/tab_${lab}.out 2>&1
  echo "TAB end $lab $(date +%T) $(grep -E 'cpu_s|Error|Trace' logs/tab_${lab}.out | cut -c1-150) $(grep -E '^user' logs/tab_${lab}.out)"
}
run_ver () {
  lab=$1; n=$2; ns=${3:-12}
  echo "VER start $lab n=$n $(date +%T)"
  /usr/bin/time -p nice -n 5 $PY src/verify.py --bundle out/lp/${lab}_bundle.json --tables tables/${lab}.json --n $n --nsample $ns > logs/ver_${lab}_n$n.out 2>&1
  rc=$?
  echo "VER end $lab n=$n $(date +%T) exit=$rc $(grep -E 'status' logs/ver_${lab}_n$n.out | cut -c1-200) $(grep -E '^user' logs/ver_${lab}_n$n.out)"
}
run_cmd () {
  name=$1; shift
  echo "CMD start $name $(date +%T)"
  /usr/bin/time -p nice -n 5 $PY "$@" > logs/cmd_$name.out 2>&1
  rc=$?
  echo "CMD end $name $(date +%T) exit=$rc $(grep -E '^user' logs/cmd_$name.out)"
}
if [ -n "$WAITPID" ]; then
  while kill -0 $WAITPID 2>/dev/null; do sleep 20; done
fi
for spec in "$@"; do
  case $spec in
    CMD:*) IFS='|' read -r head args <<< "${spec#CMD:}"; run_cmd "$head" $args ;;
    VER:*) IFS=: read -r _ lab n ns <<< "$spec"; run_ver "$lab" "$n" "$ns" ;;
    TAB:*) IFS=: read -r _ lab tl cl <<< "$spec"; run_tab "$lab" "$tl" "$cl" ;;
    *) IFS='|' read -r lab args <<< "$spec"; run_lp $lab $args ;;
  esac
done
echo "QUEUE DONE $(date +%T)"
