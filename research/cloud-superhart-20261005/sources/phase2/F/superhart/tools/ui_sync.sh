#!/bin/bash
# Mac: alle 10 min Ergebnisse von s17 und s18 (204.168.253.23) holen, im UI-Format ablegen (ui_runs), Bäume exakt prüfen
# (tools/tree_certify.py --all) und die Gesamtübersicht in RESULT.md (§7.7, tools/result_tables.py) erneuern.
# Stopp: Datei STOP_UISYNC.  Zustände ohne --ignore-existing (halb kopierte Dateien werden beim nächsten Lauf ersetzt).
source /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke/env.sh; cd "$S" || exit 1
K="$HOME/.ssh/s17_hetzner_ed25519"
E18="ssh -o BatchMode=yes -o ConnectTimeout=20 -i $K -o IdentitiesOnly=yes"
while true; do
  rsync -a --exclude '*.lock' --exclude '*.tmp' s17:/root/schranke/state/ state/ 2>/dev/null
  rsync -a --exclude '*.tmp' s17:/root/schranke/certs/ certs/ 2>/dev/null
  rsync -a s17:/root/schranke/logs/ logs_s17/ 2>/dev/null
  rsync -a --exclude '*.lock' --exclude '*.tmp' -e "$E18" root@204.168.253.23:/root/schranke/state/ state/ 2>/dev/null
  rsync -a --exclude '*.tmp' -e "$E18" root@204.168.253.23:/root/schranke/certs/ certs/ 2>/dev/null
  rsync -a -e "$E18" root@204.168.253.23:/root/schranke/logs/ logs_s18/ 2>/dev/null
  $PY tools/tree_certify.py --all > logs/tree_certify.log 2>&1
  $PY tools/ui_export.py > logs/ui_export.log 2>&1
  $PY tools/result_tables.py >> logs/result_tables.log 2>&1
  echo "$(date '+%H:%M:%S') $(tail -1 logs/ui_export.log) | $(tail -1 logs/result_tables.log) | Bäume PASS $(grep -c ' PASS ' logs/tree_certify.log)" >> logs/ui_sync.log
  [[ -f STOP_UISYNC ]] && break
  sleep 600
done
