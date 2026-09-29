#!/bin/bash
# Import local-worker results (branches local-results = Mac, local-results-ws = workstation) and
# re-verify everything in the cloud.  Only files under steps/local/ that are NEW or CHANGED relative
# to the cloud branch are considered (the local package contains copies of cloud certificates).
#  - untied certificates *_ucert.json: exact pool (exact_pool.py) + JS pool replay, recomputed here;
#  - tied B&B families tbnb_f*_c*/ (root.json, events.jsonl, lib/*.npy): exact certification of the
#    tree and all leaves (tbnb_certify.py --partial --verify --js, JS on a sample) in local_tbnb/<branch>/.
set -u
exec 9>.import_local.lock; flock -n 9 || { echo "import already running"; exit 0; }
export KLEDDAMAG_SRC=/tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/kleddamag/bounds/4.66001/global_src
cd /tmp/claude-0/-home-user-17squares/7696c40a-9d1f-598b-bbc7-bb5643162789/scratchpad/charge
R=/home/user/17squares
P=research/claude-global-20260928/steps/local
git -C $R fetch -q origin claude/epic-wozniak-59y8ab 2>/dev/null
mkdir -p local_in local_tbnb
for br in local-results local-results-ws cloud-f7-results; do
  git -C $R fetch -q origin $br 2>/dev/null || { echo "no branch $br yet"; continue; }
  changed=$(git -C $R diff --name-only --diff-filter=AM origin/claude/epic-wozniak-59y8ab origin/$br -- $P/)
  for f in $(echo "$changed" | grep -E 'u[0-9]+_[A-Za-z]+_[0-9]{4}_ucert\.json$'); do
    b=$(basename $f .json); t=${b%_ucert}
    [ -f local_in/${b}.json ] && continue
    git -C $R show origin/$br:$f > local_in/${b}.json
    if [ -f ${b}.json ] && cmp -s local_in/${b}.json ${b}.json && [ -f ${t}_ucert_pool.json ]; then
      echo "IMPORT $t ($br) identical to an already verified cloud certificate"; continue
    fi
    if [ -f ${b}.json ] && ! cmp -s local_in/${b}.json ${b}.json; then
      mv ${b}.json ${b}.cloud_prev.json; mv ${t}_ucert_pool.json ${t}_ucert_pool.cloud_prev.json 2>/dev/null
    fi
    cp local_in/${b}.json ${b}.json
    rm -f ${t}_ucert_pool.json js_pool_${t}_out.json
    touch .jsrun_$t                      # the JS daemon must not start a second replay of this pool
    python3 exact_pool.py ${b}.json > log_import_${t}.txt 2>&1
    ./js_pool_check.sh ${b}.json >> log_import_${t}.txt 2>&1
    echo "IMPORT $t ($br) $(grep -h 'JSPOOL' log_import_${t}.txt)"
  done
  for d in $(echo "$changed" | grep -oE 'tbnb_f[0-9]+_c[0-9]+/' | sort -u); do
    d=${d%/}; dst=local_tbnb/$br/$d; mkdir -p $dst/lib
    for f in $(git -C $R ls-tree -r --name-only origin/$br -- $P/$d/ | grep -E "/(root\.json|events\.jsonl|lib/[^/]+\.npy)$"); do
      rel=${f#$P/$d/}
      git -C $R show origin/$br:$f > $dst/$rel.tmp && mv $dst/$rel.tmp $dst/$rel
    done
    JS_SAMPLE=0.25 nice -n 8 python3 -u tbnb_certify.py $dst --partial --verify --js > log_import_tbnb_${br}_$d.txt 2>&1
    echo "IMPORT-TBNB $d ($br) $(grep -h '^STATUS' log_import_tbnb_${br}_$d.txt | tail -1)"
  done
done
python3 verify_coverage.py 5 11 '[[["BL","BR","TL","TR"],[1,2,2,2]]]' iv_fa4_verify.json iv_f5_c*_verify.json u*_ucert_pool.json 2>/dev/null | head -1
