#!/bin/zsh
setopt null_glob
cd ~/s17/17squares/research/claude-global-20260928/steps/local
G=/Library/Developer/CommandLineTools/usr/bin/git
while pgrep -f run_local_job2.sh >/dev/null; do
  sleep 300
  new=$($G ls-files --others --exclude-standard -- 'u*_ucert.json')
  [[ -z $new ]] && continue
  sleep 60   # rows.pkl/pool/state fertig schreiben lassen
  $G add -- u*_ucert.json u*_ucert_pool.json u*_rows.pkl cover4_state_*.json
  $G commit -q -m "local: f=10,8 new certificate(s): $(echo $new | tr '\n' ' ')" && $G push -q origin local-results && echo "$(date) pushed: $new"
done
echo "$(date) watcher stopped"
