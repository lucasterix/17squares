#!/bin/bash
# Fertigen Teilungsbaum aus einem Baumverzeichnis in die Hauptergebnisse übernehmen (F/schranke, 04.10.2026).
# Nur wenn FTDIR/certs/tree_<FAM>_<RID>_cert.json PASS meldet: alte Baumdatei in state/ sichern (.vor_ftbaum_HHMM), Baumdatei,
# Knotenzustände (<FAM>_<RID>.*_*.pkl) und Blattzertifikate (<FAM>_<RID>.*_*) nach state/ bzw. certs/ kopieren, dann
# tools/tree_certify.py (unverändert) im Hauptverzeichnis, UI-Export und Tabellen.  usage: tools/ft_merge.sh FTDIR FAM RID
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
FT=$M/$1; FAM=$2; RID=$3
cd $M && source env.sh
st=$($PY -c "import json; print(json.load(open('$FT/certs/tree_${FAM}_${RID}_cert.json'))['status'])" 2>/dev/null)
[ "$st" = "PASS" ] || { echo "$FAM $RID: Baumzertifikat in $1 nicht PASS ($st), keine Übernahme"; exit 1; }
until mkdir $M/tmp/rr_lib/close.lock 2>/dev/null; do sleep 10; done
trap 'rmdir $M/tmp/rr_lib/close.lock 2>/dev/null' EXIT
[ -f state/tree_${FAM}_${RID}.json ] && cp -p state/tree_${FAM}_${RID}.json state/tree_${FAM}_${RID}.json.vor_ftbaum_$(date +%H%M)
cp -p $FT/state/tree_${FAM}_${RID}.json state/
for f in $FT/state/${FAM}_${RID}.*_*.pkl; do [ -f "$f" ] && cp -p "$f" state/; done
for f in $FT/certs/${FAM}_${RID}.*_*; do [ -f "$f" ] && cp -p "$f" certs/; done
# 05.10. 23:40: physische Blätter (Status excluded_physical) haben ihre Berichte in certs/phys_<NID>/ (Pfade relativ zu S);
# ohne Treffer bleibt der Glob als Literal stehen, [ -d ] fängt das ab
for d in $FT/certs/phys_*; do [ -d "$d" ] && cp -pR "$d" certs/; done
$PY tools/tree_certify.py $FAM $RID
$PY tools/ui_export.py > logs/ui_export.log 2>&1
$PY tools/result_tables.py >> logs/result_tables.log 2>&1
echo "$(date +%H:%M) $FAM $RID: Baum aus $1 übernommen; $(grep -o 'davon [0-9]* exakt geschlossen' RESULT.md | head -1)"
