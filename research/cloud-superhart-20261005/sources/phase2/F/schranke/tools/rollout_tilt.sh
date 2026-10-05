#!/bin/bash
# Band-Zerlegung ausrollen (F/schranke, 02.10.2026): auf diesem Rechner für alle Bäume aus data/root_trees.json mit
# host == HOST: Treiber anhalten (eigene, eindeutig zugeordnete PID), tools/resplit.py (Teilungen ohne bewertete Kinder
# zurücknehmen), Treiber mit den Optionen der Konfiguration neu starten.  Wächter-Pause und Einfrieren um den ganzen Lauf.
# usage: ENVSH=... tools/rollout_tilt.sh HOST
source "${ENVSH:?ENVSH fehlt}"; cd "$S" || exit 1
HOST=$1
touch slots/WATCH_PAUSE slots/GOV_FREEZE; sleep 6
for key in $($PY -c "import json;c=json.load(open('data/root_trees.json'));print(' '.join(k.replace(' ','|') for k,v in sorted(c.items()) if v['host']=='$HOST'))"); do
  fam=${key%|*}; rid=${key#*|}
  [[ -f state/tree_${fam}_${rid}.json ]] || continue
  P=$(ps -eo pid=,args= | awk -v f="$fam" -v r="$rid" '{for(i=1;i<=NF;i++) if($i=="tools/tree_driver.py" && $(i+1)==f && $(i+2)==r) print $1}' | head -1)
  if [[ -n "$P" ]]; then kill "$P"; for i in $(seq 1 30); do [[ -e /proc/$P ]] || break; sleep 1; done; fi
  echo "== $fam $rid (Treiber ${P:-keiner})"
  $PY tools/resplit.py "$fam" "$rid" 2>&1 | head -1
  O=$($PY -c "import json;print(' '.join(json.load(open('data/root_trees.json'))['$fam $rid']['opts']))")
  nohup $PY tools/tree_driver.py "$fam" "$rid" $O < /dev/null > "logs/treedrv_${fam}_${rid}.out" 2>&1 &
  echo "$! $fam $rid" >> pids_trees.txt
  sleep 1
done
sleep 10; rm -f slots/GOV_FREEZE slots/WATCH_PAUSE
python3 tmp/check_opts.py
