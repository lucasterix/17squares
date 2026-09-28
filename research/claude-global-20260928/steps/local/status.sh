#!/bin/bash
# Live-Anzeige des Laufs:  ./status.sh      (Strg+C beendet nur die Anzeige)
cd "$(dirname "$0")" && . .venv/bin/activate && exec python -u status.py "$@"
