#!/bin/zsh
# Triage harter Wurzeln mit Regel-CG (F/schranke).  usage: tools/triage.sh MAXROUNDS fam:id [fam:id ...]
# Je Wurzel: Rekonstruktion (ohne IPM) -> PR1 .. PR<MAXROUNDS>, Abbruch bei 'excluded'.  Seriell (ein Prozess).
source /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke/env.sh
cd $S
maxr=$1; shift
for fi in "$@"; do
  fam=${fi%%:*}; id=${fi#*:}
  echo "== $(date '+%H:%M:%S') $fam $id restore"
  if [[ ! -f state/${fam}_${id}_s0.pkl ]]; then
    RESTORE_CENTRAL=0 nice -n 15 /usr/bin/time -l $PY tools/restore_root.py $fam $id > logs/restore_${fam}_${id}.log 2>&1
  fi
  grep -E "^RESULT|Traceback" logs/restore_${fam}_${id}.log | grep -o '"M_prod": [0-9.]*\|"dM": [-0-9.e]*\|"gap": [-0-9.e]*\|"rows": [0-9]*\|"cpu": [0-9.]*\|Traceback.*' | tr '\n' ' '; echo
  prev=state/${fam}_${id}_s0.pkl
  for r in $(seq 1 $maxr); do
    tag=PR$r
    log=logs/round_${fam}_${id}_$tag.log
    if [[ ! -f state/${fam}_${id}_$tag.pkl ]]; then
      nice -n 15 /usr/bin/time -l $PY tools/rulecg.py $prev $tag --variant PR --npts 300 --nrules 300 --rss_gb 3.0 --tbudget 7200 > $log 2>&1
    fi
    line=$(grep -E "^RESULT" $log)
    echo "   $(date '+%H:%M:%S') $tag $(echo $line | grep -o '"status": "[a-z_]*"\|"M": [0-9.]*\|"gap": [-0-9.e]*\|"UB": [0-9.]*\|"surplus": [-0-9.e]*\|"cpu": [0-9.]*' | tr '\n' ' ') $(grep -E 'Traceback|WATCHDOG' $log | head -1)"
    if [[ -z "$line" ]] || echo $line | grep -q '"status": "excluded"'; then break; fi
    prev=state/${fam}_${id}_$tag.pkl
  done
done
echo "== $(date '+%H:%M:%S') fertig"
