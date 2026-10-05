#!/bin/bash
# Weitere PR-Runden an einem Zustand (F/schranke).  usage: ENVSH=... tools/rounds_b.sh STATE FAM ID FROM TO
source "${ENVSH:?ENVSH fehlt}"; cd "$S" || exit 1
prev=$1; fam=$2; id=$3; from=$4; to=$5; RSS=${RSS_GB:-4.5}
for r in $(seq $from $to); do
  tag=PR$r; log=logs/round_${fam}_${id}_${tag}.log
  if [[ ! -f state/${fam}_${id}_${tag}.pkl ]]; then
    nice -n 5 /usr/bin/time -v $PY tools/rulecg.py $prev $tag --variant PR --npts 300 --nrules 300 --rss_gb $RSS --tbudget 7200 > $log 2>&1
  fi
  line=$(grep -E "^RESULT" $log)
  echo "   $(date '+%H:%M:%S') $fam $id $tag $(echo "$line" | grep -o '"status": "[a-z_]*"\|"M": [0-9.]*\|"gap": [-0-9.e]*\|"UB": [0-9.]*\|"surplus": [-0-9.e]*\|"cpu": [0-9.]*' | tr '\n' ' ') $(grep -E 'Traceback|WATCHDOG' $log | head -1)"
  if [[ -z "$line" ]] || echo "$line" | grep -q '"status": "excluded"'; then break; fi
  prev=state/${fam}_${id}_${tag}.pkl
done
echo "== $(date '+%H:%M:%S') fertig"
