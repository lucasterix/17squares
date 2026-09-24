<!-- Materialized by the Team A spawner from the worker's structured final output. -->

# Result — admission-release-check (non-author)

## Summary

# admission-release-check (run 20260923-04): non-author check of Team A admission release v1

(The harness refused a REPORT.md write, so per the run rules this report is REPORT.txt.)

- **Claim ID / family:** Stage-2 non-author diff/acceptance check of `team-a-admission-v1` (task A-20260923-006), from `teams/team-a/runs/20260923-04/admission-release/v1/`. Family: exact admission tooling (construction track). This is an audit; it makes no new candidate claim.
- **Producer and base:** the release is the uncommitted working copy of the admission-release worker, checked by sha256:
  - verify_rational_packing_v1.py 122cff26...a89168
  - test_verifier_v1.py ab64eecd...8d19
  - crosscheck_v1.py 2b5ca08a...26ea
  - admit_indep_R2.py 6549fc62...87ae
  - the full list is in its SHA256SUMS, and all entries were re-verified.
- **Frozen base:** `00050cf:research/master/open-search-20260923/` (verify_rational_packing.py f81c4eab..., test_verifier.py cbed0ec5..., reference_U.json 5442c892...). It is byte-identical at `be99299`.
- **Proved repairs checked against:**
  - run 03 `admission-audit`, findings A1-A10;
  - `resolve/admission-audit-f0..f3` (A7, A8, A9, A10);
  - `resolve/adversary-admit-f0` (R2).
  - The byte-identical copies of the R2 checker and rotated_contacts.py match the committed versions dad9678/8cff644, and cmp confirms it.
- **Non-authorship:** I wrote none of the prototype, the audits, the resolutions or the release.
- **Disclosure:** I ran the release programs (v1, the test suite, mutants_v1.py, crosscheck_v1.py, R2) only as objects under test, on a copy in `work/v1/`. My checks are my own scripts. They import nothing from the release, except that the mutation driver reads the author's MUTANTS list as literal data. Running crosscheck_v1.py creates its private temp copy in the system temp directory, which is the program's own design.
- **Status:** COMPLETE. Label: COMPUTED_RIGOROUS for the exact and byte checks, PROVED for the equivalence and exposure arguments below.
- **Domain:** exact rational candidate files for 17 unit squares a+R[-1/2,1/2]^2 in the closed box [0,L]^2. Interiors must be disjoint; boundary contact is allowed.
- **Dependencies:** A1-A6 (Team-A-audited SOUND, not master-accepted) for what a geometric PASS means; E1 (inherited-exact) only to read U as E1's side. WP147, CM9, F15, RC1 and all candidates (C14-TOK, C14X, C13-TOK, RD-EXT, H16-R3, S1, S2, W+) are not used.
- **On `python -O`:** the worker rules forbid it, but this assignment requires the release tests to be run under -O to show they still fail on mutants. I used -O only for that. No certificate here rests on an -O run.

## Verdicts

| # | Item | Verdict |
|---|---|---|
| 1 | Every diff hunk maps to a finding | SOUND |
| 2 | No weakening of geometry or comparator | SOUND |
| 3 | Strict grammar (A7a/A7b/A7c) | SOUND |
| 4 | Pinned U and its digest (A9) | SOUND |
| 5 | Exit codes 0/1/2 (A8) and Theorem V1 in RELEASE_PROOF.md | SOUND |
| 6 | Tests hold under -O and fail on mutants (A10) | REPAIRABLE (one uncovered boundary in the tests only) |
| 7 | Cross-checker and disagreement script | SOUND |
| 8 | Corpus regression (75 files x 2 modes) | SOUND |
| 9 | Packaging: SHA256SUMS, MANIFEST, reproducible tar.gz, standalone | SOUND |
| 10 | Objection O-R2-help (admit_indep_R2 standalone) | REPAIRABLE; the release is not exposed |
| 11 | E1 negative control | SOUND |

### 1. Hunk mapping: SOUND

My own `diff -u` of the frozen prototype against v1 is byte-identical to the published `verify_rational_packing_v1.diff`. It has 5 hunks, with 14 lines removed and 143 added, as CHANGELOG states.

| Hunk | What it contains | Finding |
|---|---|---|
| 1 | Docstring only | REL |
| 2 | NUMERAL/MAX_DIGITS/`rational`, `unique_members`, `reject_token`, `load_candidate` | A7c, A7a (f0 R1/R2 + strict_guard) |
| 3 | Embedded PL_c and bracket, digest self-check, sibling pin, `reference_identity` | A9 (f2 R*) |
| 4 | One inserted `if`: exact members {x, y, cos, sin} | A7b (f0 C5 / f3 R) |
| 5 | `digit_limit`; `main` with add_help=False and allow_abbrev=False, `except Exception` → 2, verdict serialized before printing, parse under the default digit limit and geometry unlimited, output identity fields | A8 (f1 R1, R2, O2), A9 (iii), A7b (f0 R3) |

No hunk lacks a finding. The six declared deviations are each stricter than the delivered repair texts, and I checked each against the code.

### 2. No weakening: SOUND (`my_static_diff.py`, STATIC OK)

- trim, evaluate, remainder, sturm, variations, compare_reference and vertices have identical source text and identical AST.
- verify() has an AST identical to the prototype once the single inserted A7b `if` is removed.
- reference() keeps `lru_cache(maxsize=1)` and the same isolation test (lo < hi, PL(lo)PL(hi) != 0, V(lo)-V(hi) = 1). Only the source of (p, lo, hi) changed: from the file beside the program to the embedded constants.
- The exit-code expression is unchanged.
- `except Exception` can only turn an escaping exception into exit 2, never into 0 or 1.

### 3. Grammar: SOUND

- The release suite's S1 (47 checks) passes.
- My own probes (`my_probes.py`, PROBES OK) add cases outside the suite:

| Input | Exit |
|---|---|
| Numerator of 4001 digits over a 1-digit denominator | 2 |
| String integer of 4001 digits | 2 |
| String integer of exactly 4000 digits | 0 |
| Negative 4300-digit JSON integer in a note (format rule 2) | 0 |
| 4301-digit JSON integer in a note | 2 |
| Trailing garbage | 2 |
| Two concatenated objects | 2 |
| UTF-32 | 2 |
| BOM | 2 |
| `-0` as L | 2 |
| `-0/5` | 0 |
| JSON integer 5 as L | 0 |
| Lone-surrogate top-level member name | 0, and the name is reported in the parsed output |

- R2 uses the same numeral language: the same regex, and `len(str(abs(v))) > 4000` is equivalent to `abs(v) >= 10^4000`.

### 4. Pinned U: SOUND

Checked independently, with the archive read by ast and a Sturm chain written by me:

- The embedded coefficients and interval equal the frozen reference_U.json (sha256 5442c892... = the pinned file hash) and the archive's PL_c (root_exact3.py, e09308b6...).
- The recomputed compact-JSON digest is f719157810f2b09aaa462dc6b5cebe623538eaaa27a96e00d59f95dc2c7a5eae, which matches the pinned value.
- PL is square-free and has 4 real roots, exactly 1 of them in (9351/2000, 11689/2500). That root is also in (4.67553009360455, 4.67553009360456), and hi = V.
- The suite's S3 (swapped, wrong-bracket or reformatted sibling, edited coefficient, interval or digest: all exit 2) passes.

### 5. Exit codes and Theorem V1: SOUND

I re-derived the control flow:
- Nothing outside the try can raise, apart from argparse's SystemExit(2).
- `code` is set only after verify returned and json.dumps succeeded.
- The printing is guarded.

My probes confirm: `--require-improvement=yes` gives 2, `--requ` gives 2, a missing argument gives 2, a repeated flag is accepted, and stdout is a single JSON object on pass, fail and reject.

Theorem V1 (a)-(c) holds relative to A1-A6 and to the language 𝓛 of CANDIDATE_FORMAT_v1.md.

Remark, not a defect: 𝓛 excludes "nesting deeper than the parser can read", so its boundary depends on the platform (about 116k levels here). This affects only which files get exit 2, never a 0 or 1 verdict.

Operational note: a maximal-size admissible input, with every part near 4000 digits, takes 145 s with v1 and 895 s through crosscheck. That is within the pinned timeouts (600 s per suite CLI call, 3600 s per crosscheck checker).

### 6. Tests under -O and mutation: REPAIRABLE

What holds:
- My own static check (`o_invariance.py`) finds 0 asserts and 0 uses of `__debug__` in every release .py, and marshal-identical code at optimize 0 and 1. As a control, it detects the frozen test's 17 asserts.
- The suite passes 331/331 plain and 331/331 under -O with `--repo-root`. From the extracted asset it passes 327/327, plain and under -O.
- The author's mutants_v1.py plain replay gives 25/25.
- **Under -O, my driver (`my_mutants.py`) catches all 25 author mutants**, each in a designated section.

My own 20 verifier mutants and 4 cross-checker mutants, run both plain and -O:

- **Caught:**
  - BOM accepted; errors='replace'; `+` sign; match instead of fullmatch; bool accepted; sign dropped; leading zero in the denominator; INT_BOUND off by one; MAX_DIGITS 3999; duplicates checked only for L; norm check weakened; top wall dropped; adjacent pairs skipped; reflected vertices; one-order gap; except → 1; FAIL → 0.
  - A 1e-40 overlap tolerance was caught too, by S2's overlap of about 10^-1241.
  - In the cross-checker: disagreement giving exit 0, no gap comparison, no L comparison.
- **Survivor 1, `X-num-len-off-by-one`** (`len(num) > MAX_DIGITS + 1`): not caught, plain or -O.
  - Cause: S1's "numerator of 4001 digits" case also has a 4001-digit denominator, so the denominator guard rejects it.
  - The release program itself is correct here (my probe: exit 2). The gap is in the tests only.
  - **Repair:** add to S1 `"L": "1"+"0"*4000` and `"L": "1"+"0"*4000+"/2"`, both expecting exit 2, and bump the pinned S1 count.
- **Survivor 2, `X-sturm-signed-normalization`** (`x/r[-1]` instead of `x/abs(r[-1])`): not caught.
  - PROVED equivalent on the pinned reference (`sturm_mutant_analysis.py`). The PL chain does have negative leading terms. But none of p_1..p_m has a root in [lo, hi] (each root count comes from its own Sturm chain). So for every L in the bracket, only p_0 changes sign, the difference V(lo)-V(L) is unchanged, and no verdict can differ.
  - The S6 toys never produce a negative leading term. **Optional repair:** a toy x^3+x on (-1, 1), where the mutant counts 3 roots instead of 1.
- `XC-no-feas-compare` survives because of redundant checks: the plain exit codes and the exit/feasibility consistency test already catch it. This is informational.

### 7. Cross-checker: SOUND

- The suite's S7 passes.
- My probes:
  - crosscheck on the V-control and the E1 rational control gives AGREE, 'greater', improvement false, digest f7191578; with the flag, exit 1.
  - The max-size input gives AGREE with exit 0; the same squares at L = 467/100 give AGREE with exit 1.
  - A per-square `id` member gives exit 3 DISAGREE. This is the documented policy difference.
  - A one-byte-tampered R2 gives exit 2 CHECKER_PIN_MISMATCH.
- **End-to-end disagreement detection:** in a copy with v1 replaced by a mutant and crosscheck re-pinned to it, the contact-rejecting mutant on the contact grid gives exit 3, and the comparator-flipped mutant on the E1 control gives exit 3.

### 8. Corpus: SOUND (`my_corpus.py`, MYCORPUS OK)

- 150 runs: v1 exit counts are {0: 24, 1: 50, 2: 76}. Every run equals the admission-audit EXPECTED value 'mine'.
- The prototype and v1 differ on exactly 12 runs: I30, I31, I32, I33, I34 and I35 in both modes, all now exit 2.
- Wherever both give a verdict, v1's output equals the prototype's on every prototype key.
- crosscheck: 74 AGREE and 76 BOTH_REJECTED, with no disagreement.

### 9. Packaging: SOUND (`my_tarball.py`, TARBALL OK)

- The asset's sha256 is 9a0523a8bd75744eebb0386d1fcb9fdce886532a8e26f78b89a1c96363a429c6, equal to the .sha256 file.
- It has 16 safe members, equal byte-for-byte to the release copy (SHA256SUMS plus itself).
- My independent rebuild from the stated spec is byte-identical.
- MANIFEST.json lists the 14 other files with the correct hashes (it cannot list itself), and SHA256SUMS lists MANIFEST.
- INTEGRATION.md's commands and expected outputs match what I observed.

### 10. O-R2-help: REPAIRABLE, not exposed

- **Confirmed:** `admit_indep_R2.py -h`, `--he` and `--help` exit 0 without reading a file. `--require` is accepted as an abbreviation.
- **Repair** (`r2_help_check.sh`, on a scratch copy): pass add_help=False and allow_abbrev=False to the ArgumentParser, a one-line change. Then -h, --he and --help exit 2, and the V-control still exits 0.
- **Why the release is not exposed:** crosscheck_v1 builds R2's argv as fixed flags (`--witnesses` or `--require-improvement`), then `--`, then the absolute path of a private temp copy (line 51). So no candidate name can reach R2's option parser. The objection stays unresolved for R2 as a standalone tool until R2 is re-released.

### 11. E1 control: SOUND

- The V-control (E1 at V) and the E1 rational control at 46755301/10^7 pass: exit 0 plain, exit 1 flagged, compared as 'greater'.
- The E1 squares at L = 4.67553 < U fail with a wall violation.
- E1 is never excluded.

## Reproduction

`sh teams/team-a/runs/20260923-04/admission-release-check/replay.sh` takes about 60-70 minutes, runs at most 2 processes and ends with `CHECK REPLAY DONE`. Key lines:

- STATIC OK, O-INVARIANCE OK
- PASS: 331 (plain and -O)
- MYCORPUS OK, TARBALL OK
- PASS: 327 (extracted asset)
- MYMUTANTS caught 67/73, with only the two documented survivors
- MUTANTS: 25/25
- PROBES OK

Logs are in `logs/`, and file hashes are in `SHA256SUMS.txt`.

## Remaining gap

- **Before or with master acceptance:** add the two S1 boundary cases, and optionally the S6 toy x^3+x. This requires a v1.1 of test_verifier_v1.py and new hashes; the verifier itself needs no change.
- **For R2:** apply the argparse repair in its own future release.
- A1-A6 remain Team-A-audited, not master-accepted. Master acceptance is pending.
- No bound changes: 147/32 <= s_17 <= U. No packing below U exists or is claimed. G and OPT stay open.

## Overall

Release v1 is SOUND for the verifier, the U pin, the exit codes, the cross-checker, the corpus regression and the packaging. The test suite is REPAIRABLE for one test-only boundary gap: a 4001-digit numerator over a short denominator is never tested alone. R2's -h exiting 0 is REPAIRABLE but does not reach the release. No bound changes: 147/32 <= s_17 <= U, and E1 is never excluded.

### 1. Every hunk of verify_rational_packing_v1.py maps to a finding — SOUND

My own diff -u against 00050cf is byte-identical to the published verify_rational_packing_v1.diff: 5 hunks, 14 lines removed and 143 added.

- Hunk 1: docstring (REL).
- Hunk 2: A7c grammar and A7a strict JSON.
- Hunk 3: A9 embedded U.
- Hunk 4: A7b exact square members.
- Hunk 5: A8 R1/R2/O2, A9(iii) and the A7b report.

No hunk lacks a finding. The six declared deviations are all stricter than the repair texts.

### 2. No weakening of the geometry or the comparator — SOUND

- trim, evaluate, remainder, sturm, variations, compare_reference and vertices have identical source and identical AST.
- verify() has an identical AST once the single inserted A7b if is removed.
- reference() keeps lru_cache and the same isolation test; only its data source is now the embedded constants.
- The exit-code expression is unchanged.
- except Exception can only produce exit 2.

### 3. Strict grammar (A7a/A7b/A7c) — SOUND

- The suite's S1 (47 checks) passes.
- My own extra probes all behave as expected:
  - exit 2: a 4001-digit numerator over a short denominator; a 4001-digit string integer; a 4301-digit JSON integer in a note; trailing garbage; two concatenated objects; UTF-32; a BOM; -0 as L;
  - exit 0: a 4000-digit string integer; a negative 4300-digit JSON integer in a note; -0/5; a JSON integer L; a lone-surrogate top-level member name.
- R2 uses the same numeral language.

### 4. Pinned U and its digest (A9) — SOUND

- The embedded constants equal the frozen reference_U.json (5442c892...) and the archive's PL_c (e09308b6...).
- The recomputed digest is f7191578...5eae, equal to the pinned value.
- My own Sturm chain shows PL is square-free, with 4 real roots and exactly 1 in (9351/2000, 11689/2500). That root is also in (4.67553009360455, 4.67553009360456), and hi = V.
- The S3 sibling and edit attacks all exit 2.

### 5. Exit codes 0/1/2 (A8) and RELEASE_PROOF Theorem V1 — SOUND

- I re-derived the control flow: only argparse's exit 2 lies outside the try, and code is set only after verify and json.dumps return.
- Probes: an abbreviation gives 2, `=value` on the flag gives 2, a missing argument gives 2, and every mode prints a single JSON object.
- Theorem V1 holds relative to A1-A6 (Team-A-audited, not master-accepted).
- Remark: the language 𝓛's nesting clause makes its boundary depend on the platform. This affects only exit 2.
- A maximal-size input takes 145 s in v1 and 895 s in crosscheck, within the timeouts.

### 6. Tests hold under -O and fail on mutants (A10) — REPAIRABLE

What holds:
- 0 asserts, and identical code at optimize 0 and 1, for every release file. My check detects the frozen test's 17 asserts.
- The suite passes 331/331 plain and under -O.
- Under -O, all 25 author mutants are caught in their designated sections; the plain author replay also gives 25/25.
- 18 of my 20 verifier mutants and 3 of my 4 cross-checker mutants are caught in both modes.

Survivors:
- X-num-len-off-by-one: a genuine test gap. S1's 4001-digit numerator case also has a 4001-digit denominator. v1 itself is correct here.
- X-sturm-signed-normalization: PROVED equivalent on the pinned U, since no term p_1..p_m of the chain has a root in [lo, hi].
- XC-no-feas-compare: survives because other checks cover the same case (redundant).

Repair: Add S1 cases L="1"+"0"*4000 and L="1"+"0"*4000+"/2" (both expecting exit 2) and bump the pinned S1 count. Optionally add an S6 toy x^3+x on (-1,1) to kill the signed-normalization mutant. This is a test-only v1.1; the verifier does not change.

### 7. Cross-checker crosscheck_v1.py and disagreement detection — SOUND

- V-control and E1 control: AGREE, greater, not an improvement.
- Max-size input: AGREE. Below-U input: AGREE with exit 1.
- Metadata key: exit 3 (the documented policy difference).
- Tampered R2: exit 2, pin mismatch.
- Re-pinned v1 mutants (contact-rejecting; comparator-flipped): exit 3 DISAGREE end to end.

### 8. Corpus regression (75 files x 2 modes) — SOUND

- v1 matches EXPECTED 'mine' on all 150 runs.
- It differs from the prototype only on I30-I35 (12 runs, now exit 2).
- It matches the prototype's output on every prototype key.
- crosscheck: 74 AGREE, 76 BOTH_REJECTED, 0 disagreements.

### 9. Packaging: SHA256SUMS, MANIFEST, compressed asset — SOUND

- The tar.gz sha256 is 9a0523a8...29c6.
- Its 16 safe members are byte-equal to the release.
- My independent rebuild is byte-identical.
- MANIFEST is consistent.
- The extracted asset passes 327/327, plain and under -O.

### 10. Objection O-R2-help (admit_indep_R2 exits 0 on -h/--he/--help) — REPAIRABLE

- Confirmed: -h, --he and --help all exit 0, and abbreviations are accepted.
- A one-line repair (add_help=False, allow_abbrev=False) on a scratch copy gives exit 2 for all three, while the V-control still exits 0.
- The release is not exposed: crosscheck passes fixed flags, then --, then an absolute temp path.

Repair: Apply the argparse repair in a future R2 release. The objection stays unresolved for standalone R2 until then.

### 11. E1 negative control — SOUND

- The V-control and the E1 rational control at 46755301/10^7 exit 0 plain and 1 flagged, compared as greater.
- The E1 squares at 4.67553 fail with a wall violation.
- E1 is never excluded.

