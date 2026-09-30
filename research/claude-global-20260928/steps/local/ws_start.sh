#!/bin/bash
# Workstation: Dashboard + f=8-Rechnung starten (idempotent) und dauerhaft im Vordergrund bleiben, damit WSL nicht anhält.
# Wird von der Windows-Aufgabe "S17 Workstation" bei der Anmeldung gestartet (siehe WORKSTATION.md).
# Überwacht das Dashboard und startet es neu, falls es fehlt. Die Rechnung wird nur beim Start angestoßen
# (ein absichtlich gestoppter Lauf wird nicht von selbst neu gestartet).
cd "$(dirname "$0")"
PY=.venv/bin/python3
export NP=${NP:-4}                     # Worker pro Strom; schwere Knoten brauchen bis 2,7 GB je Worker (gemessen), WSL memory=22GB
start_dash() { pgrep -f "python3 dashboard/server.py" >/dev/null || nohup $PY dashboard/server.py 8717 >> dashboard.log 2>&1 < /dev/null & }
start_dash
if ! pgrep -f "ws_run.sh" >/dev/null && ! pgrep -f "tbnb.py tbnb_f8_" >/dev/null; then
  # OOM-Reihenfolge: Kopf-Tests (900) vor Produktion (300) vor systemd der Sitzung (100); vererbt sich an alle Worker
  ( echo 300 > /proc/self/oom_score_adj; exec nohup ./ws_run.sh >> ws_wrapper.log 2>&1 < /dev/null ) &
fi
while true; do sleep 60; start_dash; done
