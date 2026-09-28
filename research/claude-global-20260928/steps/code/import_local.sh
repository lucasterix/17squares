#!/bin/bash
# Import local-worker certificates from branch local-results; recompute everything in the cloud.
set -u
export KLEDDAMAG_SRC=/tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/kleddamag/bounds/4.66001/global_src
cd /tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/charge
R=/home/user/17squares
git -C $R fetch -q origin local-results 2>/dev/null || { echo "no local-results branch yet"; exit 0; }
mkdir -p local_in
for f in $(git -C $R ls-tree -r --name-only origin/local-results | grep -E 'u(10|8|9|[0-9]+)_[A-Za-z]+_[0-9]{4}_ucert\.json$'); do
  b=$(basename $f .json); t=${b%_ucert}
  [ -f local_in/${b}.json ] && continue
  git -C $R show origin/local-results:$f > local_in/${b}.json
  cp local_in/${b}.json ${b}.json          # certificate only; pool/JS recomputed here
  rm -f ${t}_ucert_pool.json js_pool_${t}_out.json
  python3 exact_pool.py ${b}.json > log_import_${t}.txt 2>&1
  ./js_pool_check.sh ${b}.json >> log_import_${t}.txt 2>&1
  echo "IMPORT $t $(grep -h 'JSPOOL' log_import_${t}.txt)"
done
python3 verify_coverage.py 5 11 '[[["BL","BR","TL","TR"],[1,2,2,2]]]' iv_fa4_verify.json u*_ucert_pool.json | head -3
