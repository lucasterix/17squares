#!/bin/sh
# Replay for resolve/admission-audit-f3 (objection A10). Run from this directory:
#   sh replay.sh
# About 3 minutes, two processes at most. Ends with REPLAY OK. Never uses python -O.
set -e
PY=/opt/homebrew/bin/python3
G=/Library/Developer/CommandLineTools/usr/bin/git
# 0. The local object copies are byte-identical to the immutable producer commit.
for f in test_verifier.py verify_rational_packing.py reference_U.json control_packing_at_V.json; do
  $G show 00050cf:research/master/open-search-20260923/$f | cmp - object_00050cf/$f
done
echo "inputs identical to 00050cf"
# 1. Variants (repair R and mutants) by exact-once patches; hashes printed.
$PY -B make_variants.py
# 2. Static, non-executing -O analysis (original test vs repair files).
$PY -B static_O_analysis.py object_00050cf/test_verifier.py test_verifier_repaired.py \
    rotated_contacts.py variants/R/verify_rational_packing.py | grep -vE '^    line'
$PY -B static_O_analysis.py --show-stripped object_00050cf/test_verifier.py \
    > logs/original_test_statements_surviving_O.txt
# 3. Independent exact certificates of the 160 rotated exact-contact fixtures, and
#    the V-control has no exact contact (so the original rotated tests have none).
$PY -B rotated_contacts.py
$PY -B control_margins.py
# 4. Both test suites against all 12 variants (expectations fixed in run_matrix.py).
$PY -B run_matrix.py
# 5. Explicit false-admission counterexample, and classification of every variant.
$PY -B explicit_counterexample.py
$PY -B classify_mutants.py
echo "REPLAY OK"
