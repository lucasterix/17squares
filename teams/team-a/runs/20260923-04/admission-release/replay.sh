#!/bin/sh
# Replay of Team A admission release v1 (run 20260923-04, task A-20260923-006).
# Usage: sh teams/team-a/runs/20260923-04/admission-release/replay.sh   (about 20-40 min on a loaded
# machine; at most 2 processes). Read-only git; standard-library Python; never python -O.
set -e
D=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$D/../../../../.." && pwd)
PY=/opt/homebrew/bin/python3
GIT=/Library/Developer/CommandLineTools/usr/bin/git
P=research/master/open-search-20260923
R3="$ROOT/teams/team-a/runs/20260923-03"
mkdir -p "$D/logs"

# 1. The frozen master inputs are unchanged (00050cf and be99299) and equal inputs/.
for f in verify_rational_packing.py test_verifier.py reference_U.json CANDIDATE_FORMAT.md control_packing_at_V.json; do
  $GIT -C "$ROOT" show "00050cf:$P/$f" | cmp - "$D/inputs/$f"
  $GIT -C "$ROOT" show "be99299:$P/$f" | cmp - "$D/inputs/$f"
done
echo "FROZEN INPUTS OK"

# 2. Byte-identical copies in the release.
cmp "$D/inputs/reference_U.json" "$D/v1/reference_U.json"
cmp "$D/inputs/control_packing_at_V.json" "$D/v1/control_packing_at_V.json"
cmp "$R3/resolve/adversary-admit-f0/repaired/admit_indep_R2.py" "$D/v1/admit_indep_R2.py"
cmp "$R3/resolve/admission-audit-f3/rotated_contacts.py" "$D/v1/rotated_contacts.py"
cmp "$R3/admission-audit/controls/P09_teamA_e1_rational_L_4.6755301.json" "$D/v1/control_E1_rational_L_4.6755301.json"
echo "COPIES OK"

# 3. The published diff is the diff of v1 against the frozen prototype.
diff -u --label a/research/master/open-search-20260923/verify_rational_packing.py \
        --label b/verify_rational_packing_v1.py \
        "$D/inputs/verify_rational_packing.py" "$D/v1/verify_rational_packing_v1.py" > "$D/logs/diff.tmp" || true
cmp "$D/logs/diff.tmp" "$D/v1/verify_rational_packing_v1.diff"
rm -f "$D/logs/diff.tmp"
echo "DIFF OK"

# 4. Checksums and manifest.
(cd "$D/v1" && shasum -a 256 -c SHA256SUMS > /dev/null)
$PY -B "$D/make_sums.py" --check

# 5. Release test suite (expected: PASS: 331 explicit checks ...).
$PY -B "$D/v1/test_verifier_v1.py" --repo-root "$ROOT" > "$D/logs/test_verifier_v1.log" 2>&1
tail -1 "$D/logs/test_verifier_v1.log"

# 6. Mutation check (expected: MUTANTS: 25/25 caught in a designated section; unmodified v1 PASS).
$PY -B "$D/v1/mutants_v1.py" --jobs 2 > "$D/logs/mutants_v1.log" 2>&1
tail -1 "$D/logs/mutants_v1.log"

# 7. Corpus regression against the admission-audit corpus (expected: CORPUS OK).
$PY -B "$D/corpus_check.py" > "$D/logs/corpus_check.log" 2>&1
tail -1 "$D/logs/corpus_check.log"

# 8. For information only: the frozen prototype run through the new suite (expected exit 1;
#    the failures are the A7-A9 findings).
$PY -B "$D/v1/test_verifier_v1.py" --target "$D/inputs/verify_rational_packing.py" \
    > "$D/logs/prototype_on_v1_suite.log" 2>&1 || true
grep '^sections:' "$D/logs/prototype_on_v1_suite.log"

# 9. The compressed release asset is reproducible.
$PY -B "$D/build_release.py" --check
echo "REPLAY OK"
