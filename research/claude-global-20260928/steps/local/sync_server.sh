#!/bin/zsh
# Holt alle 15 min ALLE Familien beider Server (s17, s17b) (tbnb_f*_c*, ohne rows/) auf den Mac und pusht auf local-results,
# wenn eine Server-Familie fertig ist, sowie spätestens alle 2 h als Sicherung (Server-Ausfall).
setopt null_glob
cd ~/s17/17squares/research/claude-global-20260928/steps/local
G=/Library/Developer/CommandLineTools/usr/bin/git
MAC="tbnb_f10_c3 tbnb_f10_c4"
pull() {
  for H in s17 s17b; do
    fams=$(ssh -o BatchMode=yes -o ConnectTimeout=20 $H 'cd /root/s17/local && ls -d tbnb_f*_c* 2>/dev/null' 2>/dev/null)
    for f in ${=fams}; do
      [[ " $MAC " == *" $f "* ]] && continue
      rsync -a --exclude rows/ --exclude 'mincache_*' --exclude 'events.jsonl.bak_*' $H:/root/s17/local/$f ./ 2>/dev/null
      rsync -a $H:/root/s17/local/log_$f.txt ./ 2>/dev/null
    done
    rsync -a $H:/root/s17/local/log_tbnb_queue_local.txt ./log_tbnb_queue_$H.txt 2>/dev/null
  done
  cat log_tbnb_queue_s17.txt log_tbnb_queue_s17b.txt > log_tbnb_queue_server.txt 2>/dev/null
}
push() {
  for f in tbnb_f*_c*; do
    [[ " $MAC " == *" $f "* ]] && continue
    $G add -- $f/root.json $f/events.jsonl $f/lib log_$f.txt 2>/dev/null
  done
  $G add log_tbnb_queue_server.txt 2>/dev/null
  $G diff --cached --quiet || { $G commit -q -m "server: $1" && $G push -q origin local-results && echo "$(date) pushed: $1"; }
}
seen=$(grep -c " END " log_tbnb_queue_server.txt 2>/dev/null); seen=${seen:-0}; last=$(date +%s)
while true; do
  pull
  n=$(grep -c " END " log_tbnb_queue_server.txt 2>/dev/null); n=${n:-0}
  if [ "$n" -gt "$seen" ]; then seen=$n; push "Familie fertig: $(grep ' END ' log_tbnb_queue_server.txt | tail -1 | awk '{print $3}')"; last=$(date +%s); fi
  if [ $(( $(date +%s) - last )) -ge 7200 ]; then push "Sicherungsstand aller Server-Familien"; last=$(date +%s); fi
  sleep 900
done
