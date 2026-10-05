#!/bin/bash
# Wurzelschluss eintragen nach bestandener exakter Prüfung (F/schranke, 03.10.2026, 23:00)
# Nur wenn Python-Prüfer PASS, JS-Prüfer PASS und gleicher Überschuss: tools/root_tree.py (Ein-Knoten-Baum, alle Runden-Logs
# des Wurzelfalls für die CPU-Bilanz), tools/tree_certify.py (unverändert, entscheidet), UI-Export, Tabellen in RESULT.md.
# usage: tools/root_close.sh FAM RID TAG STATE.pkl
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
cd $M && source env.sh
b=${1}_${2}_${3}
ok=$($PY -c "
import json
v = json.load(open('certs/${b}_verify.json')); j = json.load(open('certs/${b}_js_out.json'))
print('ja' if v['status'] == 'PASS' and j['status'] == 'PASS' and int(j['surplus']) == int(v['surplus']) else 'nein')" 2>/dev/null)
if [ "$ok" != "ja" ]; then
  echo "$(date +%H:%M) $b: Prüfung nicht bestanden oder unvollständig, kein Eintrag"; exit 1
fi
# 04.10. 05:54: Sperre (mkdir) für den gemeinsamen Teil, weil autocert.sh jetzt bis zu 2 Prüfungen parallel startet
until mkdir $M/tmp/rr_lib/close.lock 2>/dev/null; do sleep 10; done
trap 'rmdir $M/tmp/rr_lib/close.lock 2>/dev/null' EXIT
$PY tools/root_tree.py $1 $2 $3 $4 && $PY tools/tree_certify.py $1 $2 || exit 1
$PY tools/ui_export.py > logs/ui_export.log 2>&1
$PY tools/result_tables.py >> logs/result_tables.log 2>&1
echo "$(date +%H:%M) $b: Wurzelschluss eingetragen; $(grep -o 'davon [0-9]* exakt geschlossen' RESULT.md | head -1)"
