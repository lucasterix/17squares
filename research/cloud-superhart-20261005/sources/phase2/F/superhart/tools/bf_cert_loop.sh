#!/bin/bash
# Band-zuerst-Bäume (F/schranke, 02.10.2026): alle 10 min exakte Baumprüfung (tools/tree_certify.py --all, S = BF-Verzeichnis)
# und Stand (tools/bf_status.py) nach S/state/bf_status.txt.  usage: ENVSH=/root/schranke/bf2/env.sh tools/bf_cert_loop.sh
source "${ENVSH:?ENVSH fehlt}"; cd "$S" || exit 1
while true; do
  { date '+%Y-%m-%d %H:%M:%S'; nice -n 5 $PY tools/tree_certify.py --all 2>&1 | tail -20; $PY tools/bf_status.py 2>&1; } > state/bf_status.tmp && mv state/bf_status.tmp state/bf_status.txt
  [[ -f STOP_BFCERT ]] && break
  sleep 600
done
