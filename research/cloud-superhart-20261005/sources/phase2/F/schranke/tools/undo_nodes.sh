#!/bin/bash
# Teilungen zurücknehmen, deren Kinder alle ungerechnet sind (F/schranke, 05.10.2026, 01:45; Übernahme).  Läuft auf dem Rechner
# des Baums (Mac oder s17, gleiche Pfade).  Ablauf: prüfen, dass alle Nachfahren der genannten Knoten unbewertet sind (sonst
# übersprungen); Treiber anhalten (Parallelität aus seiner Kommandozeile merken); laufende Schritte der Nachfahren beenden;
# tools/reset_subtree.py (Nachfahren entfernen, ihre Dateien wegräumen, Knoten auf pending); Treiber mit derselben
# Parallelität neu starten.  Der Treiber teilt die Knoten danach mit tools/node_ops.py neu.
# usage: tools/undo_nodes.sh FTDIR FAM RID NID [NID ...]
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
cd $M || exit 1
FT=$1; FAM=$2; RID=$3; shift 3
source $M/$FT/env.sh
ok=$(FAM=$FAM RID=$RID $PY - "$@" <<'PYEOF'
import json, sys, os
t = json.load(open(os.environ['S'] + '/state/tree_%s_%s.json' % (os.environ['FAM'], os.environ['RID'])))
N = t['nodes']; out = []
for nid in sys.argv[1:]:
    if nid not in N or N[nid]['status'] != 'split':
        print('%s: nicht geteilt, übersprungen' % nid, file=sys.stderr); continue
    d = [k for k in N if k.startswith(nid + '.')]
    busy = [k for k in d if N[k].get('steps') or N[k]['status'] != 'pending']
    print('%s: %d Nachfahren, bewertet oder laufend: %s' % (nid, len(d), busy[:5]), file=sys.stderr)
    if not busy:
        out.append(nid)
print(' '.join(out))
PYEOF
)
echo "zurückzunehmen: ${ok:-keine}"
[ -z "$ok" ] && exit 0
PID=$(ps -eo pid=,args= 2>/dev/null | awk -v pat="$FT/tools/tree_driver.py $FAM $RID" 'index($0, pat) && $0 !~ /awk|bash -c/ {print $1}')
[ -z "$PID" ] && PID=$(ps -axo pid=,args= | awk -v pat="$FT/tools/tree_driver.py $FAM $RID" 'index($0, pat) && $0 !~ /awk|bash -c/ {print $1}')
PAR=$(ps -o args= -p $PID 2>/dev/null | sed -E 's/.*--par ([0-9]+).*/\1/'); PAR=${PAR:-3}
echo "Treiber $PID (par $PAR)"; [ -n "$PID" ] && kill $PID; sleep 2
for nid in $ok; do
  for p in $( (ps -eo pid=,args= 2>/dev/null || ps -axo pid=,args=) | awk -v a="${FAM}_${nid}." -v b="--id ${nid}." 'index($0, "tools/") && (index($0, a) || index($0, b)) && $0 !~ /awk|undo_nodes/ {print $1}'); do
    echo "beende Schritt $p"; kill $p
  done
done
sleep 1
$PY tools/reset_subtree.py $FAM $RID $ok
FTDIR=$FT ROOT_ROUNDS=1 ROOT_GAIN=-1 SLOTS=$PAR BAND_FAST=0 tools/ft_launch.sh $FAM $RID $PAR 0
echo "$(date +%H:%M) $FAM $RID: Teilungen zurückgenommen: $ok (Treiber par $PAR neu)" >> $M/tmp/rr_lib/queue.log
