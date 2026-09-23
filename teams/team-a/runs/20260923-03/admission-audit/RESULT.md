<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_eec18441-e2f). -->

# Result — admission-audit

## Summary

# admission-audit (A-20260923-006, items 1-4 of BRIEF.md): non-author audit of the exact admission prototype, plus an independent exact checker

(The harness refused a REPORT.md write, so per the run rules the report is REPORT.txt. This is its full text.)

- Claim ID / family: audit of master verify_rational_packing.py; new candidate TEAM-A-R02-ADMIT (the independent checker admit_indep.py; see claim.json). Family: exact admission of packings (construction track).
- Producer and immutable base: master 00050cf, research/master/open-search-20260923/. The bytes are identical at ba22bc4 (git diff is empty). The auditor did not author the prototype, its lemma or its tests.
- Status: audit COMPLETE for items 1-4; TEAM-A-R02-ADMIT is a candidate awaiting non-author audit.
- Domain: exact rational inputs in the CANDIDATE_FORMAT; unit squares a+R_theta[-1/2,1/2]^2 with unrestricted rotations; closed container [0,L]^2; disjoint interiors, boundary contact allowed; no tolerance, no sampling. Nothing here bears on lower bounds, on G, or on algebraic candidates.
- Dependencies: none for the geometry. The comparator is self-contained; reading U as E1's side uses E1 (inherited-exact). No use of RP3/RP4, MP6/MP7, CM9, WP147, RC1 or any candidate claim.

## Verdicts (prototype, sha256 f81c4eab...c4904a)

- A1 SOUND. Vertices a+(eps*u+del*v)/2 with u=(c,s), v=(-s,c); arbitrary signs; quarter turns.
- A2 SOUND. Containment: the four vertices are tested against the closed walls.
- A3 SOUND. All 136 pairs, the 4 edge normals of both squares, both orders, gap>=0 allowed; no contact list is used.
- A4 SOUND. Canonical Sturm chain with positive normalization; zero signs deleted in the variation count.
- A5 SOUND. reference() isolation and compare_reference, with L below, inside and above the bracket, plus the 'equal' branch.
- A6 SOUND. reference_U.json matches the archive; I also proved exactly that U = L(t0).
- A7 REPAIRABLE. Input guards: duplicate keys, ignored unknown keys, Unicode digits and leading zeros.
- A8 REPAIRABLE. Deep JSON nesting raises an uncaught RecursionError, so the exit code is 1 instead of 2.
- A9 REPAIRABLE. The sibling reference_U.json is neither hash-checked nor reported in the output.
- A10 REPAIRABLE. test_verifier.py passes, but it is assert-based (empty under python -O) and misses the A7-A9 cases.

No item FAILED. On the parsed values I found no false geometric PASS and no false improvement: 75 files x 2 modes x 2 checkers, 0 unexpected exit codes.

## Findings with counterexamples and repairs

- **A7a (duplicate keys).** controls/I30 is the 5x5 grid with "L":"4","L":"5". Python keeps the last value, so the prototype passes it at L=5. A first-wins parser or a human reader sees L=4, which is below U. The program's own output does say L=5, so it never claims an improvement. I31 does the same with a duplicated square x. Repair: reject duplicates via object_pairs_hook.
- **A7b (ignored keys).** I33 carries a per-square "theta" that contradicts cos/sin; it is ignored silently. Repair: reject unknown per-square keys, or list them in the output.
- **A7c (digit set).** The \d pattern accepts I34 ('١/2', parsed as 1/2) and I35 ('01/2'). Repair: use [0-9] or re.ASCII.
- **A8 (exit code).** I32 (200000 '[') raises RecursionError, printing a traceback with exit 1. This is platform-dependent: at 100000 levels or fewer it is a ValueError and exit 2. It is never exit 0. Repair: catch the error and return 2.
- **A9 (pinning).** In demo_unpinned_reference/, the verbatim program next to a swapped x^2-26 reference reports the grid at L=5 as a strict improvement (exit 0), and the output does not identify the reference used. The committed state is correct. Repair: embed or hash-check the coefficients, and print the reference hash.

## Independent checker admit_indep.py

Usage: /opt/homebrew/bin/python3 admit_indep.py CANDIDATE.json [--require-improvement] [--witnesses] [--allow-extra-keys] [--quiet]

- **Exit codes.** 0 means feasible (and, under the flag, L<U exactly). 1 means a violation, each with an exact witness, or L>=U under the flag. 2 means invalid input or an internal inconsistency; it is never a verdict.
- **Arithmetic.** Fraction and integers only; nothing imported from the producer; no assert statements.
- **Guards.** Exactly 17 squares; values are JSON integers or ASCII p/q strings; floats, NaN, booleans and null are rejected; c^2+s^2=1 exactly; duplicate, missing and unknown keys are rejected; bad UTF-8 and deep nesting give exit 2.
- **Geometry (ADMISSION_LEMMA.tex, my own derivation, checked structurally only).**
  - Containment uses support-function margins, cross-checked exactly against the vertices.
  - Pair gaps g(n)=|(a_j-a_i).n|-h_i-h_j are cross-checked exactly against vertex projections in both orders.
  - PASS relies only on the elementary direction of the lemma.
  - Completeness comes from the Minkowski difference plus an eps-argument.
  - Every overlap is reported with an exact rational point strictly inside both squares, taken from exact clipping and re-verified.
- **Sturm comparator.** It builds its own primitive integer chain and verifies isolation, the sign change and square-freeness. The Sturm count and the sign test must agree.

## Reference U (check_reference.py, 10/10 PASS)

- R1: The coefficients and bracket are identical in admit_indep, reference_U.json and the archive's root_exact3.py PL_c. The archive sha matches.
- R2: PL has exactly one root in the bracket and is square-free.
- R3: U is irrational, so 'equal' never occurs for a rational L.
- R4: Res_t(P_t, (L+1)t^2+(6-2L)t+(5-L)) = -65536*PL exactly.
- R5: U = L(t0), the archived parametrization of E1's side.
- R6: The archived decimals agree with U to 1e-58.
- For comparison only: the producer's Sturm chain is elementwise a positive multiple of mine, and the two comparators agree on 457 rationals (0 disagreements).

## Controls (75 deterministic files)

- **Feasible above U.**
  - The V-control is byte-identical to Team B's E1 at V (532630f and 49d4f23). Both checkers pass it and report L>U; min wall margin 187/25000000, tightest pair (3,13) with gap about 1.49e-5.
  - Also passing: the grid with exact contacts, rotated contact configurations (vertex-edge, edge-edge and wall contacts), all container symmetries, and pair (3,13) moved to exact contact.
  - My own rationalization of Team A's E1 data at L=46755301/10^7 (U+6.4e-9) is exactly FEASIBLE. It is not an improvement.
- **Violations (exit 1).** 1e-30 overlaps and wall pushes, duplicate squares, and L<U with an infeasible packing.
- **Invalid inputs (exit 2).** 16 squares, floats, non-unit rotations, malformed files, and E1's decimal data.
- **Self-tests.** selftest_admit.py runs 1620 checks with 0 failures, including toy-reference improvement paths and 1200 stress decisions.

## Replay and remaining gap

Replay: run `sh replay.sh` in the audit directory; it ends with REPLAY OK. SHA256SUMS.txt lists every file. Key hashes: admit_indep.py 004215ae...3848; ADMISSION_LEMMA.tex b0ccc52d...41e9d; check_reference.py 3e2ab97a...57a.

Team B had exported no candidate at origin/codex/team-b ac19a81.

Remaining gap: TEAM-A-R02-ADMIT needs a non-author audit; the producer repairs are proposals for master; algebraic candidates need a separate certificate format. Bounds and G are unchanged, and E1 is never excluded.

## Overall

Prototype: geometry and Sturm comparison are SOUND; guards, exit codes and reference pinning are REPAIRABLE; nothing FAILED. An independent exact checker (admit_indep.py, candidate TEAM-A-R02-ADMIT) is delivered with 75 controls. There are no improvements and no new bounds, and G is unresolved.

### A1-A3 geometry of verify_rational_packing.py (vertices, quarter turns and signs, containment, SAT on all 136 pairs and 4 axes, both orders, boundary equality) — SOUND

Checked against my own lemma (support functions plus Minkowski difference). Both checkers agree on all 75 controls, including 1e-30 overlaps and wall pushes with rotated exact contacts.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/admission-audit/ADMISSION_LEMMA.tex, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/admission-audit/controls_results.json

### A4-A6 Sturm comparator and reference_U.json — SOUND

Zero-sign deletion is valid, and the isolation and the less/inside/greater/equal logic are correct. The coefficients match the archive. I independently proved U=L(t0) (resultant -65536*PL) and that U is irrational. The producer's chain is a positive multiple of mine, and the two agree on 457 rationals.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/admission-audit/check_reference.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/admission-audit/compare_producer_sturm.py

### A7 input guards — REPAIRABLE

Duplicate JSON keys are resolved last-wins (I30: first L=4, accepted as L=5; I31). An unknown 'theta' key is ignored (I33). Unicode digits and a leading zero are accepted (I34, I35). None of these gives a false PASS on the parsed values.

Repair / gap: Reject duplicates via object_pairs_hook, use [0-9] or re.ASCII, and reject or report unknown keys.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/admission-audit/controls/I30_duplicate_L_key.json

### A8 return codes — REPAIRABLE

I32 (200000 nested '[') raises an uncaught RecursionError, giving exit 1 (read as a violation) instead of 2. It is never exit 0.

Repair / gap: Catch RecursionError and any parse exception, and return 2.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/admission-audit/controls/I32_deep_nesting.json

### A9 reference pinning — REPAIRABLE

With a swapped sibling reference_U.json, the verbatim program reports a strict improvement for the grid at L=5, and its output does not identify the reference used.

Repair / gap: Embed the coefficients or check sha256 5442c892...; print the reference hash.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/admission-audit/demo_unpinned_reference/reference_U.json

### A10 test_verifier.py — REPAIRABLE

The tests pass on the copy, but they are assert-based (empty under -O) and do not cover the A7-A9 cases or rotated exact contacts.

Repair / gap: Use explicit checks and add the I30-I35 cases, I32 and rotated contacts.

### TEAM-A-R02-ADMIT independent checker admit_indep.py — UNVERIFIED

This is my own candidate: exact arithmetic, redundant cross-checks, self-verifying violation witnesses, and a two-method Sturm comparator. It passes 1620 self-checks and 300 control runs. It still needs a non-author audit.

Repair / gap: Non-author audit.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/admission-audit/admit_indep.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/admission-audit/claim.json

