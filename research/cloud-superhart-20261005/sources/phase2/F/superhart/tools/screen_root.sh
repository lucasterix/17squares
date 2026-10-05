#!/bin/zsh
# Screening einer Wurzel: M_first (feste Zeilen, ein Solve) für G (Gitter), P (exakte Punkte), PR (Punkte + Regeln),
# jeweils 600 Spalten.  Läuft seriell (ein schwerer Prozess).  usage: tools/screen_root.sh f10_c1 r.9
source /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke/env.sh
cd $S
fam=$1; id=$2; st=state/${fam}_${id}_s0.pkl
for v in PR P G; do
  if [[ $v == PR ]]; then args=(--npts 300 --nrules 300); else args=(--npts 600 --nrules 0); fi
  echo "== $(date '+%H:%M:%S') screen $v $fam $id"
  nice -n 15 /usr/bin/time -l $PY tools/rulecg.py $st scr$v --variant $v $args --screen > logs/screen_${fam}_${id}_$v.log 2>&1
  grep -E "^RESULT|Traceback|Error|WATCHDOG" logs/screen_${fam}_${id}_$v.log | cut -c1-1200
  grep -E "maximum resident" logs/screen_${fam}_${id}_$v.log
done
echo "== $(date '+%H:%M:%S') fertig"
