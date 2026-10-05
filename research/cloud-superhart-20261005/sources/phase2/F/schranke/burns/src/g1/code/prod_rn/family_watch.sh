#!/bin/zsh
# Wartet, bis eine WEITERE Familie (Mac oder Server) fertig ist; zählt jede Familie nur einmal
# (Neustarts einer Queue verbuchen fertige Familien erneut mit END).
cd ~/s17/17squares/research/claude-global-20260928/steps/local
fams() { cat log_tbnb_queue_local.txt log_tbnb_queue_server.txt 2>/dev/null | awk '$2=="END"{print $3}' | sort -u; }
start=$(fams | wc -l)
while [ "$(fams | wc -l)" -le "$start" ]; do sleep 300; done
echo "Familie fertig:"; comm -13 <(echo) <(fams) | tail -n $(( $(fams | wc -l) - start ))
