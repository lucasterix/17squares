#!/bin/bash
# Frische exakte Prüfung EINES ausschließenden Baumzustands, ohne historische Quittungen zu lesen (Cloud-Lauf 05.10.2026).
# Gleicher Prüfweg wie tools/cert_root.sh + tools/cert_batch.sh (Verdichtung -> export_rules -> verify_classprofile_rules (Python)
# -> verify_box.js (JS, unverändert) -> Abgleich), aber alle Ausgaben in $CLOUD_WORK/fresh/<TREE>/ und mit CPU-Zeiten.
# usage: source work/env.sh; fresh_cert.sh TREE FAM NID TAG      (TREE = ft_f9_c4 | ft_f10_c3r1 | ft_f10_c3r2)
set -u
TREE=$1; FAM=$2; NID=$3; TAG=$4
: "${CLOUD_WORK:?source work/env.sh first}"
source "$CLOUD_WORK/env.sh"   # Shell-Funktionen (cloud_use_tree) werden nicht vererbt
cloud_use_tree "$TREE" || { echo "unknown tree $TREE"; exit 2; }
OUT=$CLOUD_WORK/fresh/$TREE; mkdir -p "$OUT"
b=${FAM}_${NID}_${TAG}; st=$S/state/$b.pkl
[ -f "$st" ] || { echo "$b STATE-FEHLT"; exit 3; }
TIMEFORMAT='%U %S'
{ time $PY $S/tools/compact_state.py "$st" "$OUT/$b.pkl" > "$OUT/${b}_compact.log" 2>&1 ; } 2> "$OUT/${b}_t_compact"
{ time $PY $S/tools/export_rules.py "$OUT/$b.pkl" "$OUT/${b}_cert.json" > "$OUT/${b}_export.log" 2>&1 ; } 2> "$OUT/${b}_t_export" || { echo "$b EXPORT-FEHLER"; exit 4; }
{ time $PY $S/tools/verify_classprofile_rules.py "$OUT/${b}_cert.json" "$KLEDDAMAG_SRC/../certificate.json" > "$OUT/${b}_verify.json" 2> "$OUT/${b}_verify.err" ; } 2> "$OUT/${b}_t_py"
$PY -c "import json,sys; c=json.load(open(sys.argv[1])); c['normalized_target']=c['target']; json.dump(c,open(sys.argv[2],'w'))" "$OUT/${b}_cert.json" "$OUT/${b}_cert_js.json"
{ time node $S/code/verify_box.js "$OUT/${b}_cert_js.json" "$OUT/${b}_js_out.json" > "$OUT/${b}_js.log" 2>&1 ; } 2> "$OUT/${b}_t_js"
$PY $CLOUD_WORK/fresh/tools/fresh_match.py "$TREE" "$FAM" "$NID" "$TAG"
