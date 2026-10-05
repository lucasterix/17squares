#!/bin/bash
# Blattprüfungen der s17-Bäume auf dem Mac (F/schranke, 05.10.2026, 01:25; Übernahme).  s17 ist ausgelastet, der Rückstand an
# ungeprüften Blättern wächst (f9_c4: 33).  Alle 3 min: für jeden s17-Baum aus tmp/watch_trees.txt die ausgeschlossenen Blätter
# der zurückgeholten Baumdatei ohne JS-Ergebnis; das Blatt wird auf s17 beansprucht (FTDIR/tmp/certstart_<b>, dieselbe Marke wie
# tools/ft_certloop.sh, das solche Blätter überspringt), auf dem Mac unverändert geprüft (tools/cert_root.sh: Verdichtung,
# Export, Python-Prüfer, JS-Prüfer, Abgleich) und die Zertifikate nach s17 zurückkopiert.  Höchstens NPAR (2) Prüfungen
# gleichzeitig.  Stopp über die Datei STOP_REMOTECERT.  usage: tools/remote_cert.sh [NPAR]
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
NPAR=${1:-2}
cd $M || exit 1
LOG=$M/logs/remote_cert.log
source $M/env.sh
while [ ! -f $M/STOP_REMOTECERT ]; do
  # Vorrang für die Mac-Bäume: deren Prüfschleifen zählen alle cert_root.sh-Prozesse des Rechners; warten dort Blätter, keine
  # Fremdprüfung starten
  own=$($PY -c "
import json, os
n = 0
for line in open('tmp/watch_trees.txt'):
    f = line.split()
    if len(f) != 4 or f[0] != 'mac': continue
    host, ft, fam, rid = f
    try: t = json.load(open('%s/state/tree_%s_%s.json' % (ft, fam, rid)))
    except Exception: continue
    for nid, nd in t['nodes'].items():
        if nd['status'] == 'excluded' and nd.get('final_tag'):
            b = '%s_%s_%s' % (fam, nid, nd['final_tag'])
            if not os.path.exists('%s/certs/%s_js_out.json' % (ft, b)) and not os.path.exists('%s/tmp/certstart_%s' % (ft, b)):
                n += 1
print(n)" 2>/dev/null)
  if [ "${own:-0}" != "0" ]; then sleep 180; continue; fi
  for FT in $(awk '$1 == "s17" {print $2}' tmp/watch_trees.txt); do
    read FAM RID <<< "$(awk -v f=$FT '$2 == f {print $3, $4}' tmp/watch_trees.txt)"
    for b in $($PY -c "
import json, os
t = json.load(open('$FT/state/tree_${FAM}_${RID}.json'))
for nid, nd in t['nodes'].items():
    if nd['status'] == 'excluded' and nd.get('final_tag'):
        b = '${FAM}_%s_%s' % (nid, nd['final_tag'])
        if not os.path.exists('$FT/certs/%s_js_out.json' % b) and os.path.exists('$FT/state/%s.pkl' % b):
            print(b)
" 2>/dev/null); do
      n=$(pgrep -f "tools/cert_root.sh $M/ft_" | wc -l | tr -d ' ')
      [ $n -ge $NPAR ] && break 2
      r=$(ssh -o BatchMode=yes -o ConnectTimeout=20 s17 "cd $M/$FT && if [ -f tmp/certstart_$b ] || [ -f certs/${b}_js_out.json ]; then echo belegt; else touch tmp/certstart_$b && echo frei; fi" 2>/dev/null)
      [ "$r" = "frei" ] || continue
      echo "$(date +%H:%M) Prüfung startet $FT $b (Mac)" >> $LOG
      ( nice -n 5 $M/tools/cert_root.sh $M/$FT/state/$b.pkl $M/$FT/env.sh >> $LOG 2>&1
        rsync -a $M/$FT/certs/${b}_* s17:$M/$FT/certs/ >> $LOG 2>&1 && echo "$(date +%H:%M) Prüfung fertig $FT $b, Zertifikate auf s17" >> $LOG ) &
      sleep 5
    done
  done
  sleep 180
done
