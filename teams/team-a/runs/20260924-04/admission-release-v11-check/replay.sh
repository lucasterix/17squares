#!/bin/sh
# Replay of the non-author check admission-release-v11-check (run 20260924-04). At most 2 processes.
# Run from the worktree root:  sh teams/team-a/runs/20260924-04/admission-release-v11-check/replay.sh
# The release programs (v1, v1.1, their suites, mutants_v1.py, crosscheck_v1.py, R2) are run ONLY as
# programs under test, on copies in work/.  python -O is used ONLY as the -O invariance test (never for
# a verdict).  Expected: every step prints its OK line; last line CHECK11 REPLAY DONE.
set -u
ROOT=$(pwd)
D=teams/team-a/runs/20260924-04/admission-release-v11-check
PY=/opt/homebrew/bin/python3
GIT=/Library/Developer/CommandLineTools/usr/bin/git
cd "$D" || exit 2
rm -rf work tmp && mkdir -p work tmp logs
cp -Rp ../../20260923-04/admission-release/v1 work/v1
cp -Rp ../admission-release-v11/v11 work/v11
(cd work/v1 && shasum -a 256 -c SHA256SUMS >/dev/null) && (cd work/v11 && shasum -a 256 -c SHA256SUMS >/dev/null) && echo "COPIES OK"
(cd "$ROOT" && $GIT show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json) > tmp/e1_rational_at_V_teamB.json
$PY -B my_static_v11.py > logs/my_static_v11.log; tail -1 logs/my_static_v11.log
# the author's v1->v1.1 diff applied to a copy of v1 reproduces v1.1 byte for byte
cp -Rp work/v1 tmp/patchv1 && (cd tmp/patchv1 && patch -p3 -s < ../../../admission-release-v11/v1_to_v11.diff) \
  && for f in $(ls work/v11); do cmp -s tmp/patchv1/$f work/v11/$f || echo "PATCH DIFFERS $f"; done && echo "AUTHOR DIFF REPRODUCES V1.1"
$PY -B my_tarball_v11.py > logs/my_tarball_v11.log; tail -1 logs/my_tarball_v11.log
mkdir -p tmp/s1 tmp/s2 tmp/s3 tmp/s4
(cd "$ROOT" && $PY -B "$D/work/v11/test_verifier_v1.py" --repo-root "$ROOT" --tmpdir "$D/tmp/s1" --summary-json "$D/logs/suite_v11_plain.json") > logs/suite_v11_plain.log 2>&1; tail -1 logs/suite_v11_plain.log
(cd "$ROOT" && $PY -O -B "$D/work/v11/test_verifier_v1.py" --repo-root "$ROOT" --tmpdir "$D/tmp/s2" --summary-json "$D/logs/suite_v11_O.json") > logs/suite_v11_O.log 2>&1; tail -1 logs/suite_v11_O.log
$PY -B tmp/extract/team-a-admission-v1.1/test_verifier_v1.py --tmpdir tmp/s3 > logs/suite_extracted_plain.log 2>&1; tail -1 logs/suite_extracted_plain.log
$PY -O -B tmp/extract/team-a-admission-v1.1/test_verifier_v1.py --tmpdir tmp/s4 > logs/suite_extracted_O.log 2>&1; tail -1 logs/suite_extracted_O.log
(cd tmp/extract/team-a-admission-v1.1 && shasum -a 256 -c SHA256SUMS | grep -c ': OK$')
mkdir -p tmp/amut; $PY -B work/v11/mutants_v1.py --jobs 2 --tmpdir tmp/amut > logs/author_mutants_v11.log 2>&1; tail -1 logs/author_mutants_v11.log
$PY -B my_mutants_v11.py --jobs 2 > logs/my_mutants_v11.log 2>&1; tail -1 logs/my_mutants_v11.log
$PY -B my_r2_argv.py > logs/my_r2_argv.log 2>&1; tail -1 logs/my_r2_argv.log
$PY -B my_r2_regression.py --jobs 2 > logs/my_r2_regression.log 2>&1; tail -1 logs/my_r2_regression.log
$PY -B my_crosscheck_controls.py > logs/my_crosscheck_controls.log 2>&1; tail -1 logs/my_crosscheck_controls.log
echo "CHECK11 REPLAY DONE"
