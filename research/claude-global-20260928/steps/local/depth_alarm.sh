#!/bin/zsh
# CLOUD_DECISION Nachtrag 6: melden, falls f10_c2 mit EARLY_SPLIT=0.25 wieder über Tiefe 80 abtaucht.
# Prüft alle 10 min auf dem Server; bei Treffer: Datenstand holen, Notiz schreiben, auf local-results pushen, beenden.
cd ~/s17/17squares/research/claude-global-20260928/steps/local
G=/Library/Developer/CommandLineTools/usr/bin/git
LIMIT=${LIMIT:-80}
while true; do
  out=$(ssh -o BatchMode=yes -o ConnectTimeout=20 s17 'cd /root/s17/local && python3 -c "
import json
n={}; r={}
for l in open(\"tbnb_f10_c2/events.jsonl\"):
    e=json.loads(l)
    if e[\"kind\"]==\"node\": n[e[\"node\"][\"id\"]]=e[\"node\"][\"depth\"]
    else: r[e[\"res\"][\"id\"]]=e[\"res\"][\"status\"]
d=max(n, key=n.get)
print(n[d], len(n), len(r), sum(1 for v in r.values() if v==\"error\"), d)
"' 2>/dev/null)
  depth=${out%% *}
  echo "$(date '+%F %T') c2: max Tiefe ${depth:-?} (Knoten, fertig, error, tiefste ID: ${out#* })"
  if [[ -n $depth && $depth -gt $LIMIT ]]; then
    rsync -a --exclude rows/ s17:/root/s17/local/tbnb_f10_c2 ./ && rsync -a s17:/root/s17/local/log_tbnb_f10_c2.txt ./
    cat > DEPTH_ALARM_F10_C2.md <<EOT
# Meldung nach CLOUD_DECISION Nachtrag 6: f10_c2 wieder über Tiefe $LIMIT

Zeit: $(date -u '+%F %T') UTC. Lauf: Hetzner, EARLY_SPLIT=0.25, tbnb.py mit tbnb_names (Nachtrag 5),
Teilbaum ab r.3.5.2.7.5.7.7.6.6.5.5.5.5.5.5.5.4.4.4.4.2.2.2.2.1.1.1.1.1.1.1.1.1.3.1.1.1.1.1.1.1.1.2.1.1.0 (Tiefe 46) am 29.09. 16:10 UTC verworfen.

Stand: max. Tiefe $depth; Knoten, fertig, error, tiefste ID: ${out#* }

Daten: tbnb_f10_c2/{root.json,events.jsonl,lib/}, log_tbnb_f10_c2.txt. Der Lauf läuft unverändert weiter.
EOT
    $G add DEPTH_ALARM_F10_C2.md tbnb_f10_c2/root.json tbnb_f10_c2/events.jsonl log_tbnb_f10_c2.txt tbnb_f10_c2/lib
    $G commit -q -m "server: DEPTH ALARM f10_c2 > $LIMIT with EARLY_SPLIT=0.25 (Nachtrag 6)" && $G push -q origin local-results && echo "gepusht"
    echo "ALARM: f10_c2 Tiefe $depth > $LIMIT"
    exit 0
  fi
  sleep 600
done
