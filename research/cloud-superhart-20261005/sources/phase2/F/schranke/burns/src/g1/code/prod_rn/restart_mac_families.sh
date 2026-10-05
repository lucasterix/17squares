#!/bin/zsh
# Sicherer Neustart der Mac-Familien: erst Wrapper/Queues, dann Steuerprozess (tbnb.py), zuletzt die Worker.
# Worker vor dem Steuerprozess zu beenden erzeugt 'error'-Ergebnisse (BrokenProcessPool) – das vermeiden wir.
# Danach werden 'error'-Ergebnisse aus events.jsonl entfernt, damit diese Knoten neu gerechnet werden.
cd ~/s17/17squares/research/claude-global-20260928/steps/local
pkill -f "[t]bnb_mac.sh"; sleep 1
pkill -f "[t]bnb_queue_local.sh"; sleep 1
TP=($(pgrep -f "python3 -u [t]bnb.py tbnb_f10_"))
typeset -A KIDS; for p in $TP; do KIDS[$p]="$(pgrep -P $p | tr '\n' ' ')"; done
kill -9 $TP 2>/dev/null; sleep 2
for p in $TP; do kill ${=KIDS[$p]} 2>/dev/null; done; sleep 3
# nur UNSERE Familien prüfen (andere Sessions nutzen dieselbe venv/tbnb.py, z. B. Solo-Lead fa-branch)
for p in $TP; do kill -0 $p 2>/dev/null && { echo "noch eigene Prozesse übrig: $p"; exit 1; }; done
pgrep -fl "python3 -u [t]bnb.py tbnb_f10_" && { echo "noch eigene Prozesse übrig"; exit 1; }
for d in tbnb_f10_c3 tbnb_f10_c4; do
  n=$(grep -c '"status": "error"' $d/events.jsonl)
  if [ "$n" -gt 0 ]; then cp $d/events.jsonl $d/events.jsonl.bak_$(date +%H%M); grep -v '"status": "error"' $d/events.jsonl > $d/events.tmp && mv $d/events.tmp $d/events.jsonl; echo "$d: $n error-Ergebnis(se) entfernt"; fi
done
# optionale Bereinigungen vor dem Start (z. B. PRUNE="prune_thm.py" nach CLOUD_DECISION Nachtrag 8)
for pr in ${=PRUNE:-}; do
  for d in tbnb_f10_c3 tbnb_f10_c4; do .venv/bin/python $pr $d; done
done
# beliebige Befehle zwischen Stopp und Start (eine Zeile je Befehl), z. B. prune_subtree.py nach Nachtrag 13
if [ -n "${PRUNE_CMDS:-}" ]; then
  for cmd in "${(@f)PRUNE_CMDS}"; do [ -n "$cmd" ] && { echo "+ $cmd"; eval "$cmd"; }; done
fi
NP=${NP:-3} nohup ./tbnb_mac.sh > tbnb_mac.log 2>&1 &
sleep 3; pgrep -fl "[t]bnb_queue_local" | grep -v caffeinate
