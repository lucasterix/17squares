#!/bin/bash
# Exakte Prüfung einer festen Liste von Blättern eines Baumverzeichnisses, nacheinander (F/schranke, 05.10.2026, 23:20).
# Wie tools/ft_certloop.sh (gleicher Prüfweg tools/cert_root.sh, gleiche Marken tmp/certstart_*), aber nur für die genannten
# Blätter; danach einmal tools/tree_certify.py.  Anlass: f9_c4-Prüfschleife ruht (STOP_CERT), die Blätter im entarteten Ast
# r.0.5.3.0 sollen durch physische Blätter ersetzt werden; die übrigen Blätter werden hiermit geprüft.
# usage: tools/cert_list.sh FTDIR FAM RID BASE1 [BASE2 ...]   (BASE = <FAM>_<NID>_<TAG>)
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
FT=$M/$1; FAM=$2; RID=$3; shift 3
cd $M; source $M/env.sh
LOG=$FT/logs/certloop_${FAM}_${RID}.log
for b in "$@"; do
  [ -f $FT/certs/${b}_js_out.json ] && continue
  touch $FT/tmp/certstart_${b}
  echo "$(date +%H:%M) Prüfung startet $b (cert_list)" >> $LOG
  nice -n 5 $M/tools/cert_root.sh $FT/state/${b}.pkl $FT/env.sh >> $LOG 2>&1
  echo "$(date +%H:%M) Prüfung fertig $b (cert_list)" >> $LOG
done
r=$(S=$FT $PY $M/tools/tree_certify.py $FAM $RID 2>&1 | tail -1)
echo "$(date +%H:%M) $r (cert_list)" >> $LOG
