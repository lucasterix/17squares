#!/bin/zsh
# Holt alle 15 min die Server-Familien (f=10 c=2, c=1) auf den Mac; pusht nur, wenn eine Server-Familie fertig ist.
setopt null_glob
cd ~/s17/17squares/research/claude-global-20260928/steps/local
G=/Library/Developer/CommandLineTools/usr/bin/git
pull() {
  rsync -a --exclude rows/ s17:/root/s17/local/tbnb_f10_c1 s17:/root/s17/local/tbnb_f10_c2 ./ 2>/dev/null
  rsync -a s17:/root/s17/local/log_tbnb_f10_c1.txt s17:/root/s17/local/log_tbnb_f10_c2.txt ./ 2>/dev/null
  rsync -a s17:/root/s17/local/log_tbnb_queue_local.txt ./log_tbnb_queue_server.txt 2>/dev/null
}
push() {
  $G add -- tbnb_f10_c[12]/root.json tbnb_f10_c[12]/events.jsonl tbnb_f10_c[12]/lib/*.npy log_tbnb_f10_c[12].txt log_tbnb_queue_server.txt
  $G diff --cached --quiet || { $G commit -q -m "server: tied family $1" && $G push -q origin local-results && echo "$(date) pushed $1"; }
}
seen=0
while true; do
  pull
  n=$(grep -c " END " log_tbnb_queue_server.txt 2>/dev/null); n=${n:-0}
  if [ "$n" -gt "$seen" ]; then seen=$n; push "$(grep ' END ' log_tbnb_queue_server.txt | tail -1 | awk '{print $3}') finished (Hetzner)"; fi
  # nur beenden, wenn der Server ERREICHBAR ist und server_run.sh dort nicht mehr läuft (Netzausfall ≠ fertig)
  st=$(ssh -o BatchMode=yes -o ConnectTimeout=20 s17 'pgrep -f "[s]erver_run.sh" >/dev/null && echo RUN || echo DONE' 2>/dev/null)
  if [ "$st" = "DONE" ]; then pull; push "f=10 c=2/c=1 server queue finished"; echo "$(date) server fertig"; break; fi
  sleep 900
done
