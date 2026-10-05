#!/bin/bash
# Physisches Blatt eines Baumknotens bauen und prüfen (F/schranke, 05.10.2026; PHYSISCHES_BLATT_BEWEIS.md).
# usage: tools/build_physical_leaf.sh FTDIR FAM RID NID PHYS_2111.pkl PHYS_2210.pkl PHYS_2120.pkl
#   PHYS_*.pkl: Zustände von analysis/phys/tools/physical_frame_lp.py (PHYS_R=6/5) für die drei Wandzahl-Vertreter am Knoten NID.
#   EXPORT_S: das S des physischen Laufs (Code-Stand für den Systemaufbau; Standard analysis/phys, für Läufe mit S=F/schranke
#   EXPORT_S=$M setzen; 05.10. 22:55)
# Ergebnis in FTDIR/certs/phys_<NID>/: node_classes.json, chain.json, je Vertreter cert_<c>.json mit Python- (cert_<c>_py.json)
# und JS-Bericht (cert_<c>_js.json), Blattberichte leaf_py.json und leaf_js.json.  Danach (Treiber angehalten):
#   S=FTDIR $PY tools/apply_physical_leaf.py FAM RID NID certs/phys_<NID>
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
FT=$M/$1; FAM=$2; RID=$3; NID=$4; P2111=$5; P2210=$6; P2120=$7
source $M/env.sh
cd $FT || exit 1
LD=certs/phys_$NID; mkdir -p $LD
$PY -c "import json; t=json.load(open('state/tree_${FAM}_${RID}.json')); json.dump(t['nodes']['$NID']['classes'], open('$LD/node_classes.json','w'))" || exit 1
cp $M/analysis/physcert/full_chain.json $LD/chain.json
for pair in 2111:$P2111 2210:$P2210 2120:$P2120; do
  c=${pair%%:*}; pk=${pair#*:}
  S=${EXPORT_S:-$M/analysis/phys} $PY $M/tools/export_physical.py $pk $LD/cert_$c.json > $LD/export_$c.log 2>&1 || { echo "Export $c fehlgeschlagen"; exit 1; }
  ( S=$FT nice -n 5 $PY $M/tools/verify_physical_profile.py $LD/cert_$c.json $KLEDDAMAG_SRC/../certificate.json > $LD/cert_${c}_py.json 2> $LD/cert_${c}_py.err ) &
  ( nice -n 5 node $M/code/verify_physical.js $LD/cert_$c.json $LD/cert_${c}_js.json > $LD/cert_${c}_js.log 2>&1 ) &
done
wait
A="$LD/node_classes.json $LD/chain.json"
for c in 2111 2210 2120; do A="$A $LD/cert_$c.json $LD/cert_${c}_py.json $LD/cert_${c}_js.json"; done
$PY $M/tools/verify_physical_leaf.py $A > $LD/leaf_py.json 2> $LD/leaf_py.err
node $M/code/verify_physical_leaf.js $A $LD/leaf_js.json > $LD/leaf_js.log 2>&1
$PY -c "
import json
for f in ('$LD/leaf_py.json', '$LD/leaf_js.json'):
    try:
        d = json.load(open(f)); print(f, d['status'], [c['surplus'] for c in d['certificates']])
    except Exception as e:
        print(f, 'FEHLT/FEHLER', repr(e)[:120])
"
