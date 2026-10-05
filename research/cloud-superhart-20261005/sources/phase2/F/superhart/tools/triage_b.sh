#!/bin/bash
# Bash-Fassung von triage.sh (F/schranke).  usage: ENVSH=... tools/triage_b.sh MAXROUNDS fam:id [fam:id ...]
source "${ENVSH:?ENVSH fehlt}"; cd "$S" || exit 1
maxr=$1; shift; RSS=${RSS_GB:-4.5}
for fi in "$@"; do
  fam=${fi%%:*}; id=${fi#*:}
  echo "== $(date '+%H:%M:%S') $fam $id restore"
  if [[ ! -f state/${fam}_${id}_s0.pkl ]]; then
    if [[ "${FRESH:-0}" == 1 ]]; then
      nice -n 5 /usr/bin/time -v $PY tools/fresh_root.py $fam $id --rss_gb $RSS > logs/restore_${fam}_${id}.log 2>&1
    else
      RESTORE_CENTRAL=0 nice -n 5 /usr/bin/time -v $PY tools/restore_root.py $fam $id > logs/restore_${fam}_${id}.log 2>&1
    fi
  fi
  grep -E "^RESULT|Traceback" logs/restore_${fam}_${id}.log | grep -o '"M_prod": [0-9.]*\|"dM": [-0-9.e]*\|"status": "[a-z_]*"\|"gap": [-0-9.e]*\|"rows": [0-9]*\|"cpu": [0-9.]*\|Traceback.*' | tr '\n' ' '; echo
  prev=state/${fam}_${id}_s0.pkl
  for r in $(seq 1 $maxr); do
    tag=PR$r; log=logs/round_${fam}_${id}_${tag}.log
    if [[ ! -f state/${fam}_${id}_${tag}.pkl ]]; then
      nice -n 5 /usr/bin/time -v $PY tools/rulecg.py $prev $tag --variant PR --npts 300 --nrules 300 --rss_gb $RSS --tbudget 7200 > $log 2>&1
    fi
    line=$(grep -E "^RESULT" $log)
    echo "   $(date '+%H:%M:%S') $tag $(echo "$line" | grep -o '"status": "[a-z_]*"\|"M": [0-9.]*\|"gap": [-0-9.e]*\|"UB": [0-9.]*\|"surplus": [-0-9.e]*\|"cpu": [0-9.]*' | tr '\n' ' ') $(grep -E 'Traceback|WATCHDOG' $log | head -1)"
    if [[ -z "$line" ]] || echo "$line" | grep -q '"status": "excluded"'; then break; fi
    prev=state/${fam}_${id}_${tag}.pkl
  done
done
echo "== $(date '+%H:%M:%S') fertig"
