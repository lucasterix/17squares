#!/bin/bash
# Bash-Fassung von children.sh (F/schranke).  usage: ENVSH=... tools/children_b.sh STATE_PARENT "I DIM CUT" MAXPR k1 [k2 ...]
source "${ENVSH:?ENVSH fehlt}"; cd "$S" || exit 1
parent=$1; read -r si sdim scut <<< "$2"; maxpr=$3; shift 3; RSS=${RSS_GB:-4.5}
fam=$($PY -c "import pickle; print(pickle.load(open('$parent','rb'))['meta']['fam'])")
pid=$($PY -c "import pickle; print(pickle.load(open('$parent','rb'))['meta']['id'])")
for kk in "$@"; do
  cid="${pid}.${kk}"; log0="logs/child_${fam}_${cid}_I0.log"
  echo "== $(date '+%H:%M:%S') ${cid} I0"
  if [[ ! -f "state/${fam}_${cid}_I0.pkl" ]]; then
    nice -n 5 /usr/bin/time -v $PY tools/child_init.py $parent --split $si $sdim $scut --k ${kk} --rss_gb $RSS > "$log0" 2>&1
  fi
  line=$(grep -E "^RESULT" "$log0")
  echo "   $(echo "$line" | grep -o '"classes": \[[^]]*\]\]\|"need": [0-9]*\|"inherited_points": [0-9]*\|"inherited_rules": [0-9]*\|"M_first": [0-9.]*\|"status": "[a-z_]*"\|"M": [0-9.]*\|"gap": [-0-9.e]*\|"UB": [0-9.]*\|"surplus": [-0-9.e]*\|"cpu": [0-9.]*' | tr '\n' ' ') $(grep -E 'Traceback|WATCHDOG' "$log0" | head -1)"
  if [[ -z "$line" ]] || echo "$line" | grep -q '"status": "excluded"'; then continue; fi
  prev="state/${fam}_${cid}_I0.pkl"
  for r in $(seq 1 $maxpr); do
    tag="PR${r}"; log="logs/round_${fam}_${cid}_${tag}.log"
    if [[ ! -f "state/${fam}_${cid}_${tag}.pkl" ]]; then
      nice -n 5 /usr/bin/time -v $PY tools/rulecg.py $prev $tag --variant PR --npts 300 --nrules 300 --rss_gb $RSS --tbudget 7200 > "$log" 2>&1
    fi
    line=$(grep -E "^RESULT" "$log")
    echo "   $(date '+%H:%M:%S') ${tag} $(echo "$line" | grep -o '"status": "[a-z_]*"\|"M": [0-9.]*\|"gap": [-0-9.e]*\|"UB": [0-9.]*\|"surplus": [-0-9.e]*\|"cpu": [0-9.]*' | tr '\n' ' ') $(grep -E 'Traceback|WATCHDOG' "$log" | head -1)"
    if [[ -z "$line" ]] || echo "$line" | grep -q '"status": "excluded"'; then break; fi
    prev="state/${fam}_${cid}_${tag}.pkl"
  done
done
echo "== $(date '+%H:%M:%S') fertig"
