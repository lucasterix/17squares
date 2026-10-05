#!/bin/zsh
# Watchdog: meldet neue Commits auf solo/step3 mit Betreff "an_cloud:" (CHAINFIX-Nachträge und stündliche Berichte) (Nachträge der Solo-Fork).
# Übernimmt NICHTS automatisch – beendet sich mit der Commit-Liste, damit sie geprüft werden kann.
cd ~/s17/17squares
G=/Library/Developer/CommandLineTools/usr/bin/git
STATE=~/s17/17squares/research/claude-global-20260928/steps/local/.chainfix_seen
base=$(cat $STATE 2>/dev/null)
[ -z "$base" ] && base=$($G ls-remote origin refs/heads/solo/step3 | cut -f1) && echo $base > $STATE
echo "$(date) Watchdog Start, Basis ${base:0:8}"
while true; do
  head=$($G ls-remote origin refs/heads/solo/step3 2>/dev/null | cut -f1)
  if [ -n "$head" ] && [ "$head" != "$base" ]; then
    $G fetch -q origin solo/step3 2>/dev/null
    hits=$($G log --format="%h %ci %s" $base..$head 2>/dev/null | grep "an_cloud:")
    echo $head > $STATE
    if [ -n "$hits" ]; then echo "NEUE an_cloud-COMMITS:"; echo "$hits"; exit 0; fi
    echo "$(date) neue Commits ohne an_cloud ($($G log --oneline $base..$head | wc -l | tr -d ' ')), weiter"
    base=$head
  fi
  sleep 180
done
