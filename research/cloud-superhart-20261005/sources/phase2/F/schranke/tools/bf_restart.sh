#!/bin/bash
# einen Band-zuerst-Baum mit anderer Parallelität neu starten (F/schranke, 02.10.2026): Treiber-PID explizit (argv exakt),
# Zustand bleibt; laufende Schritte laufen weiter (der neue Treiber wartet auf sie).  usage: BFDIR=bf2 tools/bf_restart.sh FAM RID PAR [GRID]
source /root/schranke/env.sh; M=$S; B=$M/${BFDIR:-bf2}; source $B/env.sh
fam=$1; rid=$2; par=$3; grid=${4:-mid:11.8,hug:11.8,int:36}
pid=$($PY - "$B/tools/tree_driver.py" "$fam" "$rid" <<'PYEOF'
import os, sys
want = sys.argv[1:]
for p in os.listdir('/proc'):
    if not p.isdigit(): continue
    try: a = open('/proc/%s/cmdline' % p, 'rb').read().decode(errors='replace').split('\0')[:-1]
    except OSError: continue
    if len(a) > 3 and a[1:4] == want: print(p)
PYEOF
)
[ -n "$pid" ] && { kill $pid; for i in $(seq 1 20); do [ -e /proc/$pid ] || break; sleep 1; done; }
nohup $PY $B/tools/tree_driver.py $fam $rid --slots 32 --par $par --rss_gb 8 --max_nodes 5000 --prio 30 --root_rounds 9 --node_rounds 20 \
    --node_gain 0.003 --node_maxgap 1.0 --shallow_first 4 --adaptive --warm support --tilt_first --band_fast --sib_warm --grid "$grid" \
    < /dev/null >> $B/logs/treedrv_${fam}_${rid}.out 2>&1 &
echo "$! $fam $rid" >> $B/pids.txt; echo "neu: $fam $rid par $par (alt ${pid:-keiner}, neu $!)"
