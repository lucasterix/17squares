#!/bin/bash
# Mac: Abgleich wie tools/ui_sync.sh, aber die Python-Schritte (tree_certify --all, ui_export, result_tables, alle 3 Läufe
# auch chain_watch) laufen auf s18 im Spiegel /root/schranke/agg (seit 02.10. ≈ 17:00: der uv-Interpreter CPython 3.12.13
# der Mac-venv wird beim Start beendet, RESULT §9.5).  Auf dem Mac nur rsync, ssh und Homebrew-Python (Standardbibliothek).
# Stopp: Datei STOP_UISYNC.
S=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke; cd "$S" || exit 1
K="$HOME/.ssh/s17_hetzner_ed25519"
E18="ssh -o BatchMode=yes -o ConnectTimeout=20 -i $K -o IdentitiesOnly=yes"
H18=root@204.168.253.23; A=/root/schranke/agg
i=0
while true; do
  rsync -a --exclude '*.lock' --exclude '*.tmp' s17:/root/schranke/state/ state/ 2>/dev/null
  rsync -a --exclude '*.tmp' s17:/root/schranke/certs/ certs/ 2>/dev/null
  rsync -a s17:/root/schranke/logs/ logs_s17/ 2>/dev/null
  rsync -a --exclude '*.lock' --exclude '*.tmp' -e "$E18" $H18:/root/schranke/state/ state/ 2>/dev/null
  rsync -a --exclude '*.tmp' -e "$E18" $H18:/root/schranke/certs/ certs/ 2>/dev/null
  rsync -a -e "$E18" $H18:/root/schranke/logs/ logs_s18/ 2>/dev/null
  # Spiegel auf s18 auffrischen (Mac-Bestand: Zustände beider Server, Zertifikate, Logs, Burns-Daten, RESULT.md)
  rsync -a --exclude '*.lock' --exclude '*.tmp' -e "$E18" state/ $H18:$A/state/ 2>/dev/null
  rsync -a --exclude '*.lock' --exclude '*.tmp' -e "$E18" certs/ $H18:$A/certs/ 2>/dev/null
  rsync -a -e "$E18" logs_s17/ $H18:$A/logs_s17/ 2>/dev/null
  rsync -a --exclude 'tree_certify.log' --exclude 'ui_export.log' --exclude 'result_tables.log' -e "$E18" logs/ $H18:$A/logs/ 2>/dev/null
  rsync -a --exclude 'data/watch*' --exclude 'ALARM_*' -e "$E18" burns/ $H18:$A/burns/ 2>/dev/null
  rsync -a -e "$E18" RESULT.md $H18:$A/RESULT.md 2>/dev/null
  CW=""; [[ $((i % 3)) == 0 ]] && CW='; $PY tools/chain_watch.py >> logs/chain_watch.log 2>&1'
  $E18 $H18 "cd $A && source env.sh && \$PY tools/tree_certify.py --all > logs/tree_certify.log 2>&1; \$PY tools/ui_export.py > logs/ui_export.log 2>&1; \$PY tools/result_tables.py >> logs/result_tables.log 2>&1 $CW" < /dev/null
  # Ergebnisse zurück: UI-Daten (ohne die Statusdateien des Mac), Baumzertifikate, Logs, AUTO-Blöcke, Kettenbeobachter
  rsync -a --exclude 'status_*.json' -e "$E18" $H18:$A/ui_runs/ ui_runs/ 2>/dev/null
  rsync -a --include 'tree_*_cert.json' --exclude '*' -e "$E18" $H18:$A/certs/ certs/ 2>/dev/null
  rsync -a -e "$E18" $H18:$A/logs/tree_certify.log $H18:$A/logs/ui_export.log $H18:$A/logs/result_tables.log $H18:$A/logs/chain_watch.log logs/ 2>/dev/null
  rsync -a --include 'watch*' --exclude '*' -e "$E18" $H18:$A/burns/data/ burns/data/ 2>/dev/null
  rsync -a --include 'ALARM_*' --exclude '*' -e "$E18" $H18:$A/burns/ burns/ 2>/dev/null
  rsync -a -e "$E18" $H18:$A/RESULT.md tmp/RESULT_agg.md 2>/dev/null && /opt/homebrew/bin/python3 tools/merge_auto.py tmp/RESULT_agg.md >> logs/merge_auto.log 2>&1
  echo "$(date '+%H:%M:%S') s18-Spiegel: $(tail -1 logs/ui_export.log) | $(tail -1 logs/result_tables.log) | Bäume PASS $(grep -c ' PASS ' logs/tree_certify.log) | $(tail -1 logs/merge_auto.log)" >> logs/ui_sync.log
  [[ -f STOP_UISYNC ]] && break
  i=$((i + 1))
  sleep 600
done
