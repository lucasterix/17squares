#!/bin/bash
# Prüfer auf aktuellen Daten: Mac-Bäume lokal, s17-Bäume auf s17 (F/schranke, 05.10.2026).  usage: tools/audit_all.sh
M=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F/schranke
cd $M && source env.sh
$PY tools/tree_audit.py --host mac "$@"
S17=$(awk '$1 == "s17" {printf "%s:%s:%s:%s ", $1, $2, $3, $4}' tmp/watch_trees.txt)
ssh -o BatchMode=yes -o ConnectTimeout=20 s17 "cd $M && source env.sh && \$PY tools/tree_audit.py $S17 $*"
