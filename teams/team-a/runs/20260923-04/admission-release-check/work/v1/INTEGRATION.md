# Integration of Team A admission release v1 (for master)

Release id: `team-a-admission-v1`. Source directory on the Team A branch:
`teams/team-a/runs/20260923-04/admission-release/v1/`. The frozen master files in
`research/master/open-search-20260923/` stay unchanged; v1 is added next to them.
Every file is listed with its sha256 in `SHA256SUMS` (and, with repository paths for
the proposed destination, in `MANIFEST.json`, the format of the existing master
MANIFEST files). A compressed copy of the same files is built by
`../build_release.py` as `../dist/team-a-admission-v1.tar.gz` (deterministic; its
sha256 is in `../dist/team-a-admission-v1.tar.gz.sha256`) for a GitHub release asset.

## 1. Place the files (proposed destination `research/master/admission-release-v1/`)

From the repository root, with `SRC_COMMIT` the immutable Team A commit that
contains this directory:

    SRC=teams/team-a/runs/20260923-04/admission-release/v1
    DST=research/master/admission-release-v1
    mkdir -p "$DST"
    git show "$SRC_COMMIT:$SRC/SHA256SUMS" > "$DST/SHA256SUMS"
    for f in $(awk '{print $2}' "$DST/SHA256SUMS"); do git show "$SRC_COMMIT:$SRC/$f" > "$DST/$f"; done
    (cd "$DST" && shasum -a 256 -c SHA256SUMS)

Expected: every line ends in `OK`. (Alternatively extract the release asset:
`tar -xzf team-a-admission-v1.tar.gz` gives `team-a-admission-v1/` with the same
files; run the same `shasum -a 256 -c SHA256SUMS` inside it.)

If master chooses another destination, only the paths in `MANIFEST.json` change
(regenerate it with `../make_sums.py --dest <dir>`); no program depends on its directory name.

## 2. Run the tests (never with `python -O`; Python 3.11 or later)

    python3 -B "$DST/test_verifier_v1.py" --repo-root .

Expected last line (about 30 s on an idle machine):

    PASS: 331 explicit checks (original controls, A7 grammar, A8 exits, A9 pinned U, 160 rotated exact-contact fixtures, -O invariance, comparator, cross-checker, E1 controls).

Without `--repo-root` the archive pin (S9) is skipped and the count is 327.
Exit codes: 0 pass, 1 a check failed (listed), 2 harness error.

    python3 -B "$DST/mutants_v1.py" --jobs 2

Expected last line (several minutes): `MUTANTS: 25/25 caught in a designated section; unmodified v1 PASS`.

## 3. Check candidates

    python3 -B "$DST/verify_rational_packing_v1.py" CANDIDATE.json
    python3 -B "$DST/verify_rational_packing_v1.py" --require-improvement CANDIDATE.json
    python3 -B "$DST/crosscheck_v1.py" CANDIDATE.json
    python3 -B "$DST/crosscheck_v1.py" --require-improvement CANDIDATE.json

Report two verdicts: exact feasibility (plain call, exit 0) and exact L < U (flagged
call, exit 0). `crosscheck_v1.py` exit 3 means the two checkers disagree: a blocker.
A path starting with `-` goes after `--`.

Expected on the master V-control:

    python3 -B "$DST/crosscheck_v1.py" research/master/open-search-20260923/control_packing_at_V.json

exit 0, `"crosscheck": "AGREE"`, `"feasibility": "FEASIBLE"`, `"L_vs_U": "greater"`,
`"improvement": false`, `"U_definition_sha256": "f7191578...5eae"`; with
`--require-improvement` exit 1 (E1 is never excluded; it is not an improvement).

## 4. Proposed `verification/run_checks.py` addition (text only; master edits)

    admission_v1 = Path('research/master/admission-release-v1')
    # add admission_v1 to the existing MANIFEST loop (its MANIFEST.json lists repository paths)
    shutil.copytree(ROOT/admission_v1, target/admission_v1, ignore=shutil.ignore_patterns('__pycache__'))
    result = subprocess.run([sys.executable, '-B', str(target/admission_v1/'test_verifier_v1.py'),
                             '--repo-root', str(ROOT)], cwd=target, text=True,
                            capture_output=True, timeout=900)
    if result.returncode:
        print(result.stdout); print(result.stderr, file=sys.stderr)
        raise RuntimeError('Admission release v1 tests failed')
    print('Admission release v1: PASS')

## 5. Documentation

`CANDIDATE_FORMAT_v1.md` (the accepted language, exit codes, U digest),
`CHANGELOG.md` (every hunk and its finding), `verify_rational_packing_v1.diff`
(the unified diff against the frozen prototype).
