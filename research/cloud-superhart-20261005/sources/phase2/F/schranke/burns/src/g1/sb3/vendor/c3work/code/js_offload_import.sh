#!/bin/bash
# Import server JS outputs (branch local-results, steps/local/js_results/<source>/<family>/*_js_out.json)
# into the matching certificate directories.  tbnb_certify.py accepts an output only if its
# certificate_sha256 equals the SHA-256 of the locally rebuilt JS input (otherwise it is discarded).
set -u
cd "$(dirname "$0")"
R=/home/user/17squares; P=research/claude-global-20260928/steps/local/js_results
git -C $R fetch -q origin local-results 2>/dev/null || exit 0
for f in $(git -C $R ls-tree -r --name-only origin/local-results -- $P/ | grep '_js_out\.json$'); do
  rel=${f#$P/}; src=${rel%%/*}; rest=${rel#*/}; fam=${rest%%/*}; base=${rest#*/}
  if [ "$src" = cloud ]; then dst=$fam/cert; else dst=local_tbnb/$src/$fam/cert; fi
  [ -d $dst ] || continue
  [ -f $dst/$base ] && continue
  git -C $R show origin/local-results:$f > $dst/$base.tmp && mv $dst/$base.tmp $dst/$base
done
