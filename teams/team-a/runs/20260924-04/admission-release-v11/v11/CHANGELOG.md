# Changelog: Team A exact admission release

## v1.1 (team-a-admission-v1.1), run 20260924-04, worker admission-release-v11

Base: release v1 (`teams/team-a/runs/20260923-04/admission-release/v1/`, asset
`team-a-admission-v1.tar.gz` sha256 9a0523a8...29c6), audited by the non-author Stage-2 check
`teams/team-a/runs/20260923-04/admission-release-check/` (SOUND except two REPAIRABLE items).
v1.1 makes exactly those two repairs. **The verifier is unchanged**:
`verify_rational_packing_v1.py` is byte-identical to v1 (sha256 122cff26...a89168), so its
printed `release` field still reads `team-a-admission-v1` (that string is part of the pinned
program bytes; the bundle id is v1.1). Likewise `crosscheck_v1.py` still prints
`"release": "team-a-admission-v1"`: its only v1.1 edit is the R2 pin (and its comment). Theorem V1 (RELEASE_PROOF.md), CANDIDATE_FORMAT_v1.md,
the verifier diff and all controls are unchanged.

### Repair 1: test boundary gap (non-author check item 6, mutant X-num-len-off-by-one)

- Gap: S1's "numerator of 4001 digits" case also had a 4001-digit denominator, so the
  denominator guard alone rejected it; the mutant `len(num) > MAX_DIGITS + 1` survived.
- `test_verifier_v1.py` (name kept, header updated, so every command and the integration text
  stay valid): S1 adds `"L": "1"+"0"*4000+"/2"` (4001-digit numerator, 1-digit denominator)
  and `"L": "1"+"0"*4000` (4001-digit string integer), both expecting exit 2 INPUT_REJECTED,
  and the matching controls `"L": "1"+"0"*3999+"/2"` and `"L": "1"+"0"*3999` (exactly 4000
  digits), which pass the grammar (exit 0, PASS: the grid lies in the huge box).
  Pinned S1 count 47 -> 51.
- `mutants_v1.py`: mutant `A7c-num-len-off-by-one` added (designated S1); 26 mutants.

### Repair 2: objection O-R2-help (non-author check item 10)

- `admit_indep_R2.py` exited 0 on `-h`, `--help`, `--he` without reading a file and accepted
  abbreviations (`--require`, `--witn`, ...). One-line repair:
  `argparse.ArgumentParser(..., add_help=False, allow_abbrev=False)` (byte-identical to the
  check's scratch repair in `r2_help_check.sh`). Now `-h`, `--help`, `--he`, `--h` and every
  abbreviation exit 2 with no verdict; full option names and all verdicts are unchanged.
- Why the pin changed: the sha256 of `admit_indep_R2.py` is 6549fc62...87ae in v1 and
  43f9fa9c1c2654c016c9674c3224a3c41efa28296f3488d731f5446b8ebd589e in v1.1, because of this
  one line and nothing else. It is re-pinned in `crosscheck_v1.py` (PINNED_SHA256; crosscheck
  also compares R2's printed `checker_sha256` with this pin) and in `test_verifier_v1.py`
  (INPUT_SHA256), with the old value kept in a comment. R2's printed `checker_sha256` changes
  accordingly; no other output member changes (regression over 95 files x 6 modes).
- `test_verifier_v1.py` S7 adds 9 argv checks of the repaired R2 (four help spellings, each
  also the name of a file holding an admissible grid; four abbreviations; a file named `-h`
  after `--` is still verified). Pinned S7 count 17 -> 26.

Totals: 340 checks (344 with `--repo-root`); mutants 26/26.

## v1 (team-a-admission-v1), run 20260923-04, task A-20260923-006

Base: the frozen master prototype `00050cf:research/master/open-search-20260923/`
(verify_rational_packing.py f81c4eab..., test_verifier.py cbed0ec5...), unchanged at
`be99299`. The frozen files are NOT modified; v1 is a new, separately named file set.
Sources of the repairs (Team A run 20260923-03): `admission-audit` (findings A7-A10),
`resolve/admission-audit-f0` (A7), `-f1` (A8), `-f2` (A9), `-f3` (A10) and
`resolve/adversary-admit-f0` (R2 of the independent checker).

### verify_rational_packing_v1.py (diff: verify_rational_packing_v1.diff; 14 lines removed, 143 added)

| Hunk | Finding | Change | Source of the proved repair |
|---|---|---|---|
| `@@ -1,6 +1,6 @@` | REL | Docstring names the release; no behaviour change. | - |
| `@@ -13,16 +13,53 @@` | A7c | `rational()`: exact ASCII grammar `-?(0\|[1-9][0-9]*)(/[1-9][0-9]*)?`, at most 4000 digits per part; JSON integers (not bool) of at most 4000 digits. Rejects I34 (Unicode digits) and I35 (leading zeros). | f0 R2 (re.ASCII) with f0 `strict_guard` C6; same language as admit_indep_R2 |
| same hunk | A7a | `unique_members` (object_pairs_hook): a repeated decoded member name in any object is rejected (I30, I31, D1-D3). | f0 R1, Theorem R |
| same hunk | A7a | `reject_token`: JSON floats, exponents, NaN, Infinity rejected anywhere; `load_candidate`: strict UTF-8, BOM rejected. | f0 `strict_guard` C1, C3; admit_indep_R2 |
| `@@ -74,11 +111,60 @@` | A9 | U embedded (19 coefficients of PL_c, interval (9351/2000, 11689/2500)); pinned digest f7191578... checked at run time; optional sibling `reference_U.json` accepted only if sha256 5442c892... and equal content, never used; `reference_identity()` for the output. | f2 R*, Theorem R*, Lemma C |
| `@@ -117,6 +203,10 @@` | A7b | Each square must have exactly the members x, y, cos, sin (I33 `theta` rejected). | f0 `strict_guard` C5 (policy reject), f3 variant R |
| `@@ -157,22 +247,61 @@` | A8 | `main()`: `except Exception` gives exit 2 (RecursionError I32, MemoryError, reference errors); verdict decided and serialized before printing; guarded print. | f1 R1, C1 |
| same hunk | A8 (S1) | `add_help=False, allow_abbrev=False`: `-h`, `--help`, `--he` no longer exit 0 without verification. | f1 R2 |
| same hunk | A8 (O2) | JSON parsing under the interpreter's default digit limit (also against `PYTHONINTMAXSTRDIGITS`); string numerals, geometry and output with the limit lifted: exact gaps with more than 4300 digits no longer turn a verdict into exit 2. | f1 O2; adversary-admit-f0 R-A' |
| same hunk | A9 | Reference checked before reading the candidate; output adds `reference_U`, `U_definition_sha256`, `program_sha256`, `release`. | f2 R* (iii) |
| same hunk | A7b | Output adds `undocumented_top_level_members` (the V-control's `note`). | f0 R3 |

Unchanged (byte-identical to the prototype): `trim`, `evaluate`, `remainder`, `sturm`,
`variations`, `compare_reference`, `vertices`, and the geometry of `verify()` (wall loop,
136-pair separating-axis loop, witnesses). These are A1-A6, audited SOUND.

Declared deviations from the delivered repair texts (each is stricter, never looser):
1. Leading zeros are rejected (f0's minimal R2 allowed them); this gives v1 and
   admit_indep_R2 the same numeral language, so they cannot disagree on it.
2. Unknown per-square members are rejected (f0 R3 only reported them), as the master
   brief asks ("unknown square fields"); top-level extras are still allowed and reported.
3. Floats/NaN/Infinity anywhere, a BOM and UTF-16 are rejected (previously only floats
   in required fields). f0 proved these were not value ambiguities; this is hardening.
4. A 4000-digit limit per numeral part (as in admit_indep_R2); previously the limit was
   the interpreter's 4300-digit conversion limit, which depends on the environment.
5. Non-input exceptions are labelled `NO_VERDICT` instead of `INPUT_REJECTED` (exit 2 both).
6. The embedded U definition is additionally self-checked against its pinned digest.

### test_verifier_v1.py (replaces the role of test_verifier.py for v1; A10)

- No `assert`, no `__debug__`: every check is an explicit call; S5 proves for each release
  program that the code objects compiled at optimize=0 and optimize=1 are identical.
- Every section's number of checks is pinned; a section that stops early fails the run.
- Sections: S0 the 17 original checks made explicit (plus control certificates);
  S1 strict grammar (47 checks: I30, I31, D3, I33, I34, I35, floats, NaN, BOM, UTF-16,
  4000/4001-digit boundaries, ...); S2 exit codes (I32 at four depths, balanced and object
  nesting, `-h`/`--help`/`--h`/`--he`, missing file, directory, 4300+-digit exact gaps,
  `PYTHONINTMAXSTRDIGITS=640`, corrupted sibling); S3 pinned U (digest recomputed, swapped
  sibling x^2-26, wrong bracket, byte-different sibling, edited coefficient/interval/digest);
  S4 the 160 certified rotated exact-contact fixtures of `rotated_contacts.py` (f3);
  S5 -O invariance; S6 comparator branches; S7 the cross-checker; S8 E1 controls near U
  (Team A rational E1 at L = 46755301/10^7, inside the isolating bracket, and its squares
  at L = 4.67553 < U, infeasible); S9 (optional `--repo-root`) archive pin of PL_c.
- The target is always copied into temporary directories; the release is never modified.

### New files

- `crosscheck_v1.py`: runs v1 and admit_indep_R2 (both sha256-pinned, `python -I -B`, private
  copy of the bytes), prints separate feasibility and L-versus-U verdicts, exit 3 on any
  disagreement (exit codes, feasibility, L, comparison, U digests, wall margin, all 136
  gaps, first violation, input hash).
- `admit_indep_R2.py`: byte-identical copy of resolve/adversary-admit-f0/repaired
  (sha256 6549fc62...), the independent checker (TEAM-A-R02-ADMIT, repair R2).
- `rotated_contacts.py`: byte-identical copy of resolve/admission-audit-f3 (cfb4f83c...).
- `mutants_v1.py`: 25 single-substitution mutants of v1; each must be caught by the
  suite in a designated section.
- `control_E1_rational_L_4.6755301.json`: byte-identical copy of admission-audit control
  P09 (403eec24...). `reference_U.json`, `control_packing_at_V.json`: byte-identical
  copies of the frozen master files.
- `CANDIDATE_FORMAT_v1.md`, `INTEGRATION.md`, `SHA256SUMS`, `MANIFEST.json` (repository paths
  for the proposed destination `research/master/admission-release-v1/`).

### Scope

Exact admission tooling only. No bound changes: 147/32 <= s_17 <= U. No candidate below
U exists or is claimed. E1 is never excluded (the V-control and the E1 rational control
pass; a feasible packing above U exits 1 only under `--require-improvement`).
