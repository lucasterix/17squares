<!-- Materialized by the Team A spawner from the worker's structured final output. -->

# Result — admission-release

## Summary

Team A admission release v1 (A-20260923-006, tasks 1-4) is delivered in teams/team-a/runs/20260923-04/admission-release/v1/.

- **Verifier.** verify_rational_packing_v1.py (sha256 122cff26...a89168) is the frozen 00050cf prototype with all A7-A10 repairs, in 5 hunks. Each hunk cites its finding (CHANGELOG.md; the diff is in verify_rational_packing_v1.diff). The geometry and Sturm code is unchanged byte for byte.
  - Input rules: strict JSON; no repeated names at any depth; no floats, NaN, BOM or UTF-16 anywhere; each square has exactly the keys x, y, cos, sin; numbers follow an exact ASCII grammar with at most 4000 digits per part.
  - Exit codes: every exception before a verdict gives exit 2, and the verdict is serialized before printing. `-h` and option abbreviations are disabled. Digit limits cannot break a valid input.
  - U is embedded. Its digest f7191578...5eae is pinned, self-checked at run time and printed with every verdict. An optional reference_U.json beside the program must match its pinned sha256 and is never read for the verdict.
- **Proof.** RELEASE_PROOF.md proves the exit-code meaning (Theorem V1), relative to the Team A verdicts A1-A6. Those verdicts are Team-A-audited, not master-accepted.
- **Tests.** test_verifier_v1.py has no assert and pinned per-section check counts; the compiled code is the same with and without -O. It runs 327 checks (331 with --repo-root), and all pass on v1. They cover A7-A10, the controls, 160 certified rotated exact-contact fixtures, the cross-checker and E1 controls near U.
- **Mutation check.** mutants_v1.py builds 25 mutants. The first run caught 24/25: an environment digit-limit mutant survived, which exposed a gap in the tests. I added a 4000-digit JSON-integer case; the replay now catches 25/25.
- **Cross-checker.** crosscheck_v1.py pins both v1 and admit_indep_R2 by sha256 and runs them in isolated interpreters. It prints separate feasibility and L-versus-U verdicts and exits 3 on any disagreement.
- **Corpus regression.** On the 75-file admission-audit corpus (150 runs), v1 matches the expected results everywhere. It differs from the prototype only on the A7/A8 files (I30-I35). Both checkers agree, or both reject, on every run.
- **Release files.** CHANGELOG.md, SHA256SUMS, MANIFEST.json (master format, proposed destination research/master/admission-release-v1/), INTEGRATION.md with placement and test commands and expected outputs, and CANDIDATE_FORMAT_v1.md.
- **Compressed release asset.** dist/team-a-admission-v1.tar.gz, sha256 9a0523a8...29c6. It builds reproducibly and works when extracted on its own. It is not uploaded; the spawner attaches it.
- **Replay.** `sh replay.sh` ended with REPLAY OK.
- **Objection O-R2-help, unresolved in R2.** admit_indep_R2.py exits 0 on `-h`/`--he` without reading any file (run here). The repair is add_help=False. The release is not exposed, because crosscheck passes an absolute path after `--`.
- **Known policy difference.** R2 accepts per-square metadata keys that v1 rejects, so such files make crosscheck exit 3.

No bound changes: 147/32 <= s_17 <= U. No packing below U exists or is claimed, and E1 is never excluded. Still pending: the Stage-2 non-author check and master acceptance.

## Report

# admission-release (A-20260923-006, tasks 1-4): Team A admission release v1

(The harness refused a REPORT.md write, so per the run rules the report is REPORT.txt.)

- Claim ID / family: TEAM-A-R02-ADMIT-V1 (candidate; claim.json). Family: exact admission of packings (construction track). Tooling only.
- Producer and immutable base: the frozen master prototype `00050cf:research/master/open-search-20260923/`, byte-identical at `be99299`. The repairs come from Team A run 20260923-03: admission-audit (A7-A10), resolve/admission-audit-f0 to -f3, and resolve/adversary-admit-f0 (R2).
- Status: release v1 delivered in `v1/`. Theorem V1 is PROVED relative to the inherited A1-A6 verdicts (see RELEASE_PROOF.md). Still pending: the Stage-2 non-author diff/acceptance check and master acceptance.
- Domain:
  - any argv, any candidate bytes, any state of the program directory;
  - CPython >= 3.11 (tested 3.14.6);
  - unit squares a + R[-1/2,1/2]^2 with cos^2 + sin^2 = 1 exactly; closed container [0,L]^2; disjoint interiors, boundary contact allowed;
  - exact rational data only.
- Dependencies:
  - A1-A6 (Team-A-audited SOUND, not master-accepted). The geometry and Sturm code is byte-identical to the prototype.
  - f0 Theorem R, f1 C1, f2 Lemma C / Theorem R*.
  - E1 (inherited-exact), only to read U as E1's side.
  - Not used: WP147, CM9, F15, RC1, or any C14/C13/RD/H16/S1/S2/W+ candidate.
- Frozen inputs: in `inputs/`, copied with git show. They are unchanged, and their hashes equal master's MANIFEST:
  - verify_rational_packing.py f81c4eab...
  - test_verifier.py cbed0ec5...
  - reference_U.json 5442c892...
  - CANDIDATE_FORMAT.md d734ea97...
  - control_packing_at_V.json 80517f41...

## Deliverables (v1/, sha256 in v1/SHA256SUMS)

1. **verify_rational_packing_v1.py** (122cff2643508dd89d6828127a3cff547d3228ad7dfc003c37735b2eaaa89168).
   - This is the prototype with 5 hunks: 14 lines removed, 143 added. The diff is in verify_rational_packing_v1.diff (92cb1867...).
   - Every hunk comment cites its finding; CHANGELOG.md has the table.
   - A7a: duplicate names are rejected at any depth (object_pairs_hook). JSON floats, exponents, NaN and Infinity are rejected anywhere, as are a BOM, UTF-16 and invalid UTF-8.
   - A7b: each square has exactly the keys x, y, cos, sin. Top-level extras are allowed and listed in `undocumented_top_level_members`.
   - A7c: exact ASCII grammar `-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?`, with at most 4000 digits per part. JSON integers have at most 4000 digits. This is the same language as admit_indep_R2.
   - A8:
     - `except Exception` gives exit 2, and the verdict is decided and serialized before printing;
     - add_help=False and allow_abbrev=False, so `-h`/`--he` no longer exit 0;
     - JSON is parsed under the default digit limit, and everything after parsing runs with the limit lifted (fixes f1-O2);
     - robust against PYTHONINTMAXSTRDIGITS.
   - A9: U is embedded (PL_c and (9351/2000, 11689/2500)).
     - Its canonical digest `U_definition_sha256 = f719157810f2b09aaa462dc6b5cebe623538eaaa27a96e00d59f95dc2c7a5eae` is pinned, self-checked at run time and printed with every verdict (PASS and FAIL).
     - An optional sibling reference_U.json must be byte-identical to 5442c892... and is never used.
     - The output also carries program_sha256 and release.
2. **test_verifier_v1.py** (ab64eecd...).
   - It has no assert and no `__debug__`. S5 shows that the code objects compiled at optimize=0 and optimize=1 are identical for all six release programs.
   - Section check counts are pinned, so a vanished check is a failure.
   - 327 checks (331 with --repo-root):
     - S0: original controls made explicit;
     - S1: 47 grammar cases (A7);
     - S2: 22 exit-code cases (A8, including 4300+-digit exact gaps and PYTHONINTMAXSTRDIGITS=640);
     - S3: 15 pinned-U cases (swapped, wrong-bracket and byte-different siblings; edited coefficient, interval and digest);
     - S4: the 160 certified rotated exact-contact fixtures (f3 rotated_contacts.py);
     - S6: comparator branches;
     - S7: the cross-checker, including synthetic disagreements;
     - S8: E1 controls near U;
     - S9: archive pin of PL_c.
3. **crosscheck_v1.py** (2b5ca08a...) together with **admit_indep_R2.py** (byte-identical, 6549fc62...).
   - It pins both checkers by sha256 and runs each twice (plain and flagged) under `python -I -B` on a private copy of the input.
   - It prints separate feasibility and L-versus-U verdicts.
   - Exit 3 on ANY disagreement: exit codes, feasibility, L, the comparison with U, the U digests, the wall margin, all 136 exact gaps, the first violation, or the input hash.
4. **CHANGELOG.md, SHA256SUMS, MANIFEST.json and INTEGRATION.md.**
   - MANIFEST.json uses master's format, with paths under the proposed `research/master/admission-release-v1/`.
   - INTEGRATION.md gives placement commands, expected outputs, and the text of an addition to verification/run_checks.py.
   - Also: CANDIDATE_FORMAT_v1.md, RELEASE_PROOF.md, and mutants_v1.py (25 mutants).
   - Controls: control_packing_at_V.json and reference_U.json are byte-identical to the frozen master files. control_E1_rational_L_4.6755301.json is admission-audit P09.
5. **Compressed release asset** (per the user's "compressed github releases"): `dist/team-a-admission-v1.tar.gz`.
   - sha256 9a0523a8bd75744eebb0386d1fcb9fdce886532a8e26f78b89a1c96363a429c6, 45873 bytes, 16 files.
   - Deterministic (ustar, mtime 0, gzip mtime 0), built by build_release.py; `--check` reproduces it byte-for-byte.
   - Not uploaded: the spawner attaches it.

## Proof (RELEASE_PROOF.md, Theorem V1)

- **(a)** Exit 0 implies:
  - the file lies in the strict language;
  - every reader that maps objects to name/value maps and reads numerals in base 10 gets the same tuple;
  - that tuple is an admissible packing;
  - with the flag, also L < U.
- **(b)** Exit 1 implies either an exact violation or, under the flag, an admissible packing with L > U.
- **(c)** Every other normal termination is exit 2. On valid inputs, exit 2 never comes from the size of a number.
- Ingredients of the proof:
  - the control flow of main();
  - reference() depends only on the embedded constants, and f2 Lemma C applies to them;
  - the json hooks and grammar, plus f0 Theorem R restricted to a smaller language;
  - unchanged geometry (A1-A3);
  - the digit-limit argument.

## Reproduction

`sh teams/team-a/runs/20260923-04/admission-release/replay.sh` (at most 2 processes; about 30-40 min under the current load). It runs these steps in order:
1. git show / cmp of the frozen inputs at 00050cf and be99299 (FROZEN INPUTS OK);
2. byte-identity of the copies (COPIES OK);
3. regeneration of the diff (DIFF OK);
4. shasum -c and make_sums --check (SUMS UP TO DATE);
5. the test suite (PASS: 331 explicit checks ...);
6. the mutants (MUTANTS: 25/25 ...);
7. the corpus (CORPUS OK);
8. the frozen prototype on the new suite, for information;
9. build_release --check (RELEASE ASSET REPRODUCED).

It ends with REPLAY OK.

Results obtained here:
- **test_verifier_v1.py:** PASS on v1.
  - 327 checks; 331 with --repo-root.
- **Mutation check:**
  - The first run caught 24/25 (logs/mutants_v1_run1_before_S2_fix.log).
  - Mutant A8-O2-env-limit (JSON parsed under an environment digit limit of 640) SURVIVED. The reason: S2 tested only a 4000-digit STRING numeral, and string numerals are converted after the limit is lifted, so the check could not see the mutation.
  - Repair: a 4000-digit JSON-integer case was added to S2 (22 checks). The mutant is now caught (1/1); the full rerun is in the replay.
- **Corpus (corpus_check.py): CORPUS OK.** It used the 75 admission-audit files x 2 modes (150 runs); v1 exit histogram {0:24, 1:50, 2:76}.
  - v1 equals the independent expectations on every run.
  - v1 and the prototype differ only on I30-I35. On all other files, the outputs coincide on every prototype key.
  - crosscheck gives AGREE or BOTH_REJECTED on all 150 runs.
- **Frozen prototype on the new suite (information only; producer code run as a staged copy, not as evidence):**
  - It fails 47 of 327 checks, all in S0 (1), S1 (18), S2 (15) and S3 (13), which are exactly the A7-A9 findings.
  - It passes S4-S8: geometry, comparator and E1 controls.
- **Negative controls (E1 never excluded):**
  - The V-control and Team A's rational E1 at L = 46755301/10^7 (inside the isolating bracket, so the Sturm branch is exercised) are PASS, 'greater', exit 1 under the flag.
  - The same squares at L = 4.67553 < U are exit 1, wall violation.

## Adversarial checks and objections

- **O-R2-help (objection to admit_indep_R2, TEAM-A-R02-ADMIT; own derivation; certified counterexample).**
  - R2's argparse keeps the default help action. `python3 admit_indep_R2.py -h` and `--he` exit 0 without reading any file (run here: exit 0 and 0). f1 noted this for the object.
  - The claim "exit 0 means feasible" is therefore false for these argv strings.
  - Repair proposal: `argparse.ArgumentParser(..., add_help=False, allow_abbrev=False)`, as in v1.
  - In the release it is neutralized: crosscheck_v1.py always passes an absolute path after `--` (its own -h gives exit 2).
  - R2 is kept byte-identical to its audited form. The repair is left to the TEAM-A-R02-ADMIT owner. Status: unresolved in R2, harmless in the release.
- **Policy difference (not a defect):**
  - R2 tolerates the per-square metadata keys i, id, label, name and note; v1 rejects them.
  - Such a file makes crosscheck exit 3. S7 tests this and it is documented.
- **Declared deviations from the delivered repair texts (all stricter):**
  - leading zeros rejected;
  - unknown square keys rejected, not merely reported;
  - floats, NaN, a BOM and UTF-16 rejected everywhere;
  - a 4000-digit limit per part;
  - the NO_VERDICT label;
  - the U digest self-check.
- Disclosure: the producer's prototype and R2 were executed only as programs under test. Expectations come from the corpus author's EXPECTED.json, from rotated_contacts.py certificates, or from derivations in the test file.

## Coverage gained and exact remaining gap

- **Gained:** one consolidated, versioned, sha-pinned admission release:
  - robust exits;
  - a pinned algebraic U with a printed digest;
  - -O-proof, count-pinned tests;
  - a mutation check;
  - a two-checker disagreement gate for candidates.
- No mathematical coverage: 147/32 <= s_17 <= U is unchanged. OPT and G are open. No candidate below U exists or is claimed, and E1 is never excluded.
- **Remaining gaps:**
  - Stage-2 non-author diff/acceptance check;
  - master acceptance;
  - A1-A6 are Team-A-audited, not master-accepted;
  - R2 is still a candidate, and O-R2-help is unresolved in R2;
  - algebraic candidates need a separate certificate format.

## Replay status (final)

`sh replay.sh` was run to the end here (logs/replay.log):
- FROZEN INPUTS OK;
- COPIES OK;
- DIFF OK;
- SUMS UP TO DATE;
- PASS: 331 explicit checks;
- MUTANTS: 25/25 caught in a designated section (unmodified v1 PASS);
- CORPUS OK;
- prototype sections S0 26/27, S1 29/47, S2 7/22, S3 2/15, S4-S8 all pass (information only);
- RELEASE ASSET REPRODUCED sha256 9a0523a8...29c6;
- REPLAY OK, exit 0.

A standalone check was also run. The asset was extracted to a scratch directory and `shasum -a 256 -c SHA256SUMS` gave 15/15 OK. Inside it, test_verifier_v1.py reports PASS with 327 checks. Running `crosscheck_v1.py control_packing_at_V.json` gives exit 0: AGREE, FEASIBLE, L_vs_U greater, improvement false.

