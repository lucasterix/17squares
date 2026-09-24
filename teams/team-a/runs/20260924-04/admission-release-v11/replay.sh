#!/bin/sh
# Replay of Team A admission release v1.1 (run 20260924-04, worker admission-release-v11).
# Usage: sh teams/team-a/runs/20260924-04/admission-release-v11/replay.sh
# At most 2 processes; read-only git; standard-library Python. python -O is used ONLY in step 7,
# the -O invariance test of the suite (no verdict or certificate rests on an -O run).
set -e
D=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$D/../../../../.." && pwd)
PY=/opt/homebrew/bin/python3
GIT=/Library/Developer/CommandLineTools/usr/bin/git
P=research/master/open-search-20260923
V1R="$ROOT/teams/team-a/runs/20260923-04/admission-release"
R3="$ROOT/teams/team-a/runs/20260923-03"
mkdir -p "$D/logs"

# 1. Frozen master inputs (00050cf, be99299) equal release v1's inputs/ copies.
for f in verify_rational_packing.py test_verifier.py reference_U.json CANDIDATE_FORMAT.md control_packing_at_V.json; do
  $GIT -C "$ROOT" show "00050cf:$P/$f" | cmp - "$V1R/inputs/$f"
  $GIT -C "$ROOT" show "be99299:$P/$f" | cmp - "$V1R/inputs/$f"
done
echo "FROZEN INPUTS OK"

# 2. Release v1 is intact (its own SHA256SUMS; asset hash), and v1.1 keeps every unrepaired file byte-identical.
(cd "$V1R/v1" && shasum -a 256 -c SHA256SUMS > /dev/null)
test "$(shasum -a 256 "$V1R/dist/team-a-admission-v1.tar.gz" | cut -d' ' -f1)" = 9a0523a8bd75744eebb0386d1fcb9fdce886532a8e26f78b89a1c96363a429c6
for f in verify_rational_packing_v1.py verify_rational_packing_v1.diff rotated_contacts.py reference_U.json \
         control_packing_at_V.json control_E1_rational_L_4.6755301.json CANDIDATE_FORMAT_v1.md RELEASE_PROOF.md; do
  cmp "$V1R/v1/$f" "$D/v11/$f"
done
test "$(shasum -a 256 "$D/v11/verify_rational_packing_v1.py" | cut -d' ' -f1)" = 122cff2643508dd89d6828127a3cff547d3228ad7dfc003c37735b2eaaa89168
cmp "$R3/resolve/adversary-admit-f0/repaired/admit_indep_R2.py" "$V1R/v1/admit_indep_R2.py"
echo "UNCHANGED FILES OK (verifier sha256 122cff26...a89168)"

# 3. The verifier diff against the frozen prototype is unchanged.
diff -u --label a/research/master/open-search-20260923/verify_rational_packing.py \
        --label b/verify_rational_packing_v1.py \
        "$V1R/inputs/verify_rational_packing.py" "$D/v11/verify_rational_packing_v1.py" > "$D/logs/diff.tmp" || true
cmp "$D/logs/diff.tmp" "$D/v11/verify_rational_packing_v1.diff"
rm -f "$D/logs/diff.tmp"
echo "DIFF OK"

# 4. The published v1 -> v1.1 diff is current.
#    (unified diffs with the file timestamps stripped from the ---/+++ lines)
TAB=$(printf '\t')
(cd "$ROOT/teams/team-a/runs" && diff -ruN 20260923-04/admission-release/v1 20260924-04/admission-release-v11/v11 \
   | sed -E "s/^((---|\+\+\+) [^$TAB]*)$TAB.*\$/\1/" > "$D/logs/v1_to_v11.tmp") || true
cmp "$D/logs/v1_to_v11.tmp" "$D/v1_to_v11.diff"
(cd "$ROOT/teams/team-a/runs" && for f in build_release.py make_sums.py corpus_check.py; do
   diff -u 20260923-04/admission-release/$f 20260924-04/admission-release-v11/$f; done \
   | sed -E "s/^((---|\+\+\+) [^$TAB]*)$TAB.*\$/\1/" > "$D/logs/tooling.tmp") || true
cmp "$D/logs/tooling.tmp" "$D/tooling_v1_to_v11.diff"
rm -f "$D/logs/v1_to_v11.tmp" "$D/logs/tooling.tmp"
echo "V1->V1.1 DIFF OK"

# 5. Checksums and manifest.
(cd "$D/v11" && shasum -a 256 -c SHA256SUMS > /dev/null)
$PY -B "$D/make_sums.py" --check

# 6. Release test suite (expected: PASS: 344 explicit checks ...).
$PY -B "$D/v11/test_verifier_v1.py" --repo-root "$ROOT" --tmpdir "$D/work/tmp" > "$D/logs/test_verifier_v11.log" 2>&1
tail -1 "$D/logs/test_verifier_v11.log"

# 7. -O invariance test ONLY (expected: the same PASS line, optimize flag 1).
$PY -O -B "$D/v11/test_verifier_v1.py" --repo-root "$ROOT" --tmpdir "$D/work/tmp" > "$D/logs/test_verifier_v11_O.log" 2>&1
tail -1 "$D/logs/test_verifier_v11_O.log"

# 8. Mutation check (expected: MUTANTS: 26/26 caught in a designated section; unmodified v1 PASS).
$PY -B "$D/v11/mutants_v1.py" --jobs 2 --tmpdir "$D/work/tmp" > "$D/logs/mutants_v11.log" 2>&1
tail -1 "$D/logs/mutants_v11.log"

# 8b. Before/after for check item 6: the v1 suite misses X-num-len-off-by-one, the v1.1 suite catches it in S1
#     with exactly the two new checks (expected: MUTANT DEMO OK).
$PY -B "$D/mutant_demo.py" > "$D/logs/mutant_demo.log" 2>&1
tail -1 "$D/logs/mutant_demo.log"

# 9. Corpus regression, both checkers (expected: CORPUS OK).
$PY -B "$D/corpus_check.py" > "$D/logs/corpus_check_v11.log" 2>&1
tail -1 "$D/logs/corpus_check_v11.log"

# 10. R2 v1 -> v1.1 verdict regression on every existing R2 control (expected: R2 REGRESSION OK).
$PY -B "$D/r2_regression.py" --jobs 2 > "$D/logs/r2_regression.log" 2>&1
tail -1 "$D/logs/r2_regression.log"

# 11. O-R2-help: -h/--help/--he/--h and abbreviations exit 2 without a verdict (expected: R2 HELP CHECK OK).
sh "$D/r2_help_check_v11.sh" > "$D/logs/r2_help_check_v11.log" 2>&1
tail -1 "$D/logs/r2_help_check_v11.log"

# 12. The compressed release asset is reproducible (expected: RELEASE ASSET REPRODUCED sha256 ...).
$PY -B "$D/build_release.py" --check

# 13. The extracted asset is self-contained (expected: 15 lines OK, then PASS: 340 explicit checks ...).
mkdir -p "$D/work"; X=$(mktemp -d "$D/work/adm11-x.XXXXXX")
tar -xzf "$D/dist/team-a-admission-v1.1.tar.gz" -C "$X"
(cd "$X/team-a-admission-v1.1" && shasum -a 256 -c SHA256SUMS | grep -c ': OK$')
$PY -B "$X/team-a-admission-v1.1/test_verifier_v1.py" --tmpdir "$D/work/tmp" > "$D/logs/test_verifier_v11_extracted.log" 2>&1
tail -1 "$D/logs/test_verifier_v11_extracted.log"
rm -rf "$X"
echo "REPLAY OK"
