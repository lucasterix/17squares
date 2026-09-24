#!/bin/sh
# Replay of the non-author admission-release-check (run 20260923-04). About 60-70 min (the
# max-size probe alone takes ~17 min; crosscheck on it ~15 min). At most 2 processes.
# Read-only git; standard-library Python. NOTE: python -O is used ONLY to run the release test
# suite (and its mutants) as the assignment requires; no certificate here relies on an -O run.
set -e
D=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$D/../../../../.." && pwd)
PY=/opt/homebrew/bin/python3
GIT=/Library/Developer/CommandLineTools/usr/bin/git
P=research/master/open-search-20260923
cd "$D"
mkdir -p proto logs tmp work
for f in verify_rational_packing.py test_verifier.py reference_U.json CANDIDATE_FORMAT.md control_packing_at_V.json; do
  $GIT -C "$ROOT" show "00050cf:$P/$f" > "proto/$f"
  $GIT -C "$ROOT" show "be99299:$P/$f" | cmp - "proto/$f"
done
rm -rf work/v1 && cp -R ../admission-release/v1 work/v1
(cd work/v1 && shasum -a 256 -c SHA256SUMS > /dev/null) && echo "RELEASE SUMS OK"
grep -q '122cff2643508dd89d6828127a3cff547d3228ad7dfc003c37735b2eaaa89168  verify_rational_packing_v1.py' work/v1/SHA256SUMS && echo "V1 PIN OK"
diff -u proto/verify_rational_packing.py work/v1/verify_rational_packing_v1.py > logs/my_diff.txt || true
test "$(grep -c '^@@' logs/my_diff.txt)" = 5 && echo "5 HUNKS"
$PY -B my_static_diff.py | tail -1                 # STATIC OK
$PY -B o_invariance.py work/v1 | tail -1           # O-INVARIANCE OK
$PY -B sturm_mutant_analysis.py | tail -1          # => mutant EQUIVALENT on the pinned reference
mkdir -p tmp/t0 tmp/t1
$PY -B work/v1/test_verifier_v1.py --repo-root "$ROOT" --tmpdir tmp/t0 | tail -1      # PASS: 331 ...
$PY -O -B work/v1/test_verifier_v1.py --repo-root "$ROOT" --tmpdir tmp/t1 | tail -1   # PASS: 331 ... (under -O)
$PY -B my_corpus.py | tail -1                      # MYCORPUS OK
$PY -B my_tarball.py | tail -1                     # TARBALL OK
$PY -B tmp/extract/test_verifier_v1.py --tmpdir tmp/t0 | tail -1                      # PASS: 327 ...
$PY -B my_mutants.py --plain-too --jobs 2 > logs/my_mutants.log || true
tail -1 logs/my_mutants.log   # expected: MYMUTANTS caught 67/73 (unexpected survivors: X-num-len-off-by-one, X-sturm-signed-normalization, both modes)
$PY -B work/v1/mutants_v1.py --jobs 2 --tmpdir tmp/am | tail -1   # MUTANTS: 25/25 ...
$PY -B my_probes.py | tail -1                      # PROBES OK
sh r2_help_check.sh                                # R2 -h exit 0 (objection); repaired copy exit 2
echo "CHECK REPLAY DONE"
