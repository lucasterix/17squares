#!/bin/bash
# Exakte Prüfung eines ausschließenden Zustands mit vielen Spalten (F/schranke, 03.10.2026):
# 1. Verdichtung (tools/compact_state.py: Spalten mit Gewicht 0 weg, Basis-Präfix unverändert) nach tmp/compact/<name>.pkl
# 2. unveränderter Prüfweg tools/cert_batch.sh (Export -> Python-Prüfer -> JS-Prüfer -> Abgleich) im Verzeichnis von ENVSH.
# usage: tools/cert_root.sh STATE.pkl ENVSH
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
ST=$1; ENVSH=$2
source $M/env.sh; unset SHADOW_LIB
b=$(basename $ST)
$PY $M/tools/compact_state.py $ST $M/tmp/compact/$b
ENVSH=$ENVSH $M/tools/cert_batch.sh $M/tmp/compact/$b
