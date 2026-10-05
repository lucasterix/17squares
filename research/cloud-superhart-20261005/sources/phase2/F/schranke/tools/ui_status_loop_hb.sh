#!/bin/bash
# Mac: jede Minute laufende Jobs auf s17, s18 (204.168.253.23) und dem Mac für die UI-Kopie erfassen
# (ui_runs/schranke/status_<host>.json).  Stopp: Datei STOP_UISTATUS.
source /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke/env.sh; cd "$S" || exit 1
# 02.10. 16:50: uv-CPython 3.12.13 wird auf dem Mac beim Start beendet (SIGKILL); ui_status.py braucht nur die Standardbibliothek
PY=/opt/homebrew/bin/python3
K="$HOME/.ssh/s17_hetzner_ed25519"
REMOTE='ps -eo etimes,args; echo MEMFREE $(free -g | awk "/Mem:/{print \$7}")'
while true; do
  {
    echo HOST s17; ssh -o BatchMode=yes -o ConnectTimeout=15 s17 "$REMOTE" 2>/dev/null
    echo HOST s18; ssh -o BatchMode=yes -o ConnectTimeout=15 -i "$K" -o IdentitiesOnly=yes root@204.168.253.23 "$REMOTE" 2>/dev/null
    echo HOST mac; ps -Ao etime,args | grep "$S\|tools/" | grep -v grep
  } | $PY tools/ui_status.py >> logs/ui_status.log 2>&1
  [[ -f STOP_UISTATUS ]] && break
  sleep 60
done
