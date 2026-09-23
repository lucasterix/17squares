<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_eec18441-e2f). -->

# Objection resolution — resolve/admission-audit-f3

- resolution: **repair**
- severity_if_defect: statement

## Derivation

# resolve/admission-audit-f3: objection A10 (producer test_verifier.py). RESOLUTION: REPAIR

(The harness refused REPORT.md; the report is REPORT.txt in this directory.)

- Object (immutable): master 00050cf, research/master/open-search-20260923/test_verifier.py (sha256 cbed0ec5...cd9ab), which tests verify_rational_packing.py (sha256 f81c4eab...4904a). The files are copied byte-identically into object_00050cf/, and the replay checks them with `git show | cmp`.
- Resolver: a non-author of the prototype and of the admission audit. I did not run or import the auditor's code. I built all cases, including I30-I35, myself.
- Verdict: the objection is UPHELD. One wording correction: under -O the test is almost empty, not literally empty. I supply an explicit repair and prove it sufficient.
- Labels: COMPUTED_RIGOROUS (exact Fraction certificates) and PROVED (the static -O argument and the certificate lemmas).
- Dependencies: none. RP3/RP4, MP6/MP7, CM9, WP147, RC1 and the candidates are not used; the prototype is the object of audit only.
- Scope: the test harness only. The bounds 4.5625 <= s_17 <= U and G are unchanged. E1 at V is never excluded; S0 certifies it admissible with my own exact geometry.

## 1. Re-derivation

The step under dispute is this: the test's PASS line ("exact admission, boundary contacts, 1e-30 violations, reference isolation, malformed inputs and CLI controls") shows those properties hold.

### (i) The test is assert-based and hollow under -O: VALID, with the wording corrected

- **Language fact.** `assert e` means `if __debug__: if not e: raise AssertionError`, and no code is generated for it under compile-time optimization (-O, or a non-empty PYTHONOPTIMIZE).
- **Static check.** `static_O_analysis.py` compiles the file at optimize=0 and optimize=1 without executing it and without python -O.
  - The original has 17 asserts: 17 assert-only AssertionError loads at level 0, 0 at level 1, and `main` differs between the levels.
  - `logs/original_test_statements_surviving_O.txt` shows the program with the asserts stripped.
- **What still runs under -O:** `verify(grid)` and `verify(control)` with their results never read; the six malformed mutations (their explicit raise survives); `sturm()`; one CLI call whose exit code is discarded; and the PASS print.
- **What is deleted:** every geometric verdict, the reference comparisons and all CLI exit-code checks.
- **Proof that this is vacuous.** Let V' be the verifier with the wall and pair loops removed, so it returns PASS for every well-formed input. Every surviving statement behaves the same for V', because none reads a verdict. So under -O the test prints PASS for a checker that admits every overlap.
- "Empty" slightly overstates this: 6 input-rejection checks and 3 no-exception calls survive. The substance of the objection holds.

### (ii) The A7-A9 cases are not covered: VALID, certified by execution

The original test exits 0 on the producer program. On my own inputs, the producer program behaves as follows:

| Input | Producer exit |
|---|---|
| I30: duplicate L key | 0 |
| I31: duplicate x key | 0 |
| I33: extra "theta" key | 0 |
| I34: U+0661 digit | 0 |
| I35: "01/2" | 0 |
| I32: '[' nested 2e5 and 1e6 deep, '{"a":' nested 2e5 deep | 1 (uncaught RecursionError; 1 is the documented code for a geometric violation) |
| A9: program copied next to a swapped reference (x^2-26 on (5,26/5)), 5x5 grid, --require-improvement | 0, announcing an improvement although 5 >= 11689/2500 > U |

Which expected outcomes are forced:
- **I30/I31:** the JSON does not fix a unique packing. A first-wins reader of I30 sees L=4 with squares reaching x=5, which is a wall violation. A first-wins reader of I31 sees square 0 on top of square 4. A last-wins reader sees a feasible packing.
- **I32:** exit 1 falsely claims a violation for a file that contains no packing.
- **A9:** the announced improvement is false.
- **I33-I35:** policy choices that the repair pins.

### (iii) Rotated exact contacts are not covered: VALID, certified counterexample

- **No exact rotated contact in the test.** The test's only rotated configurations are the V-control and its two isometric images. `control_margins.py` computes exactly that the minimum wall margin is 187/25000000 and every pair's best gap is > 0 (the smallest is about 1.49e-5, at pair (3,13)). All exact contacts in the test and all 1e-30 perturbations are axis-aligned.
- **Two mutants that act only on rotated squares both pass the ORIGINAL test** (exit 0, run normally):
  - M1float uses float axis components.
  - M2limden applies `limit_denominator(10**12)` to rotated data.
- **Their errors on my 160 certified fixtures:**
  - M1float falsely rejects all 16 admissible exact-contact packings.
  - M2limden falsely ADMITS 80 certified infeasible configurations: 32 with an exact common interior point and 48 with an exact vertex outside the box.
- **Explicit instance: `counterexample/X_11_14_id.json`.**
  - Square 11, with (c,s)=(4/5,3/5), is moved by 1e-30*(4/5,3/5) off its exact edge-edge contact with square 14.
  - An exact point z satisfies 1/2-|(z-a).u| = 5e-31 > 0 and 1/2-|(z-a).v| = 1/8 > 0 for both squares.
  - The producer program exits 1, which is correct. O_M2limden exits 0.
- **By contrast,** the axis-choice mutants M3 (first square's axes only), M4 (second square's axes only) and M5 (second axis (s,c)) ARE caught by the original test. The coverage gap is specifically exactness at rotated contacts.

## 2. Repair

The repair is two files, `test_verifier_repaired.py` and `rotated_contacts.py`.
- **Usage:** `[TARGET_DIR] [--tmpdir DIR]`. Exit 0 means all checks pass, 1 means failures (listed), 2 means a harness error.
- **Reference implementation:** it is paired with `variants/R`, my minimal implementation of the A7-A9 fixes (diff in `variants/R.diff`):
  - duplicate keys rejected;
  - square keys must be exactly x, y, cos, sin;
  - ASCII canonical integers only;
  - RecursionError, and any other exception, gives exit 2;
  - reference_U.json pinned to sha256 5442c892...fa47, with the hash printed.

The test has these sections:
- **S0:** the original checks, made explicit, plus the CLI V-control and an independent certificate that the V-control is admissible.
- **S1:** I30, I31, I33, I34, I35 must all exit 2.
- **S2:** I32 at depths 1e3, 1e5, 2e5 and 1e6, plus object nesting, must exit 2 with a JSON report.
- **S3:** with the swapped reference the program must not exit 0 or announce an improvement, and the pinned hash must be reported.
- **S4:** 160 rotated fixtures and 3 CLI round trips.
- **S5:** a runtime check that there is no assert and no `__debug__`.
- **S6 (extra):** Sturm below/inside/above the bracket, 'equal' at a rational root, a zero Sturm sign, and invalid reference files giving exit 2.

What is proved:

**(a) The checks survive -O.** The repair files have 0 asserts and 0 uses of `__debug__`, and their compiled code is identical at optimize=0 and optimize=1. The verifiers O and R are also identical at both levels.

**(b) The expectations are proved independently of any verifier.** For S = a + {(e u + d v)/2}, with u=(c,s), v=(-s,c):
- **Membership:** z is in S iff |(z-a).u| <= 1/2 and |(z-a).v| <= 1/2, and z is interior iff both are strict (u, v are orthonormal).
- **Projection:** the projection of S on a unit vector n is [a.n-h, a.n+h], with h = (|u.n|+|v.n|)/2.
- **CERT-SEP:** if g(n) = |(a_j-a_i).n| - h_i - h_j >= 0, the interiors are disjoint. An interior point lies in both OPEN projection intervals, which would force g(n) < 0.
- **Other certificates:** CERT-IN (the square is the hull of its vertices), CERT-OVERLAP (an exact point inside both squares), CERT-WALL (an exact vertex outside the box).

The fixtures:
- **16 admissible packings at L=6:** 8 container symmetries times 2 frame labellings. Each has CERT-IN, CERT-SEP on all 136 pairs, minimum wall margin exactly 0, and is 'greater' since 6 >= 11689/2500.
- **144 perturbations by 1e-30:** each has either one CERT-OVERLAP pair (with CERT-SEP on the other 135 pairs and CERT-IN), or one CERT-WALL square. This fixes the pair or square the producer's algorithm must report.
- **Contacts covered:**
  - rotated vertex on an axis edge;
  - same-angle rotated edge-edge contact (shared segment of length 1/4);
  - axis corner on a rotated edge where only the second square's axes separate;
  - rotated vertex on the edge of a square at a different angle, where only the second square's axes separate;
  - axis corner on a rotated edge where only the first square's axes separate;
  - rotated vertices exactly on x=0, x=L and y=L.

**(c) Detection.** `run_matrix.py` covers 12 variants, all as expected:
- The repaired test passes R, 208/208.
- On O it fails exactly S1 (5/5), S2 (3/5) and S3 (3/3).
- It fails R_M1float and R_M2limden only in S4.
- It fails R_M3-5 in S0 and S4.
- O and R answer all 160 fixtures correctly.

## Replay

Run `sh replay.sh` from this directory: about 2 minutes, no -O, ending in REPLAY OK. The key lines are `CERTIFICATES OK`, `NO EXACT CONTACT IN V-CONTROL`, `MATRIX OK`, `COUNTEREXAMPLE CERTIFIED` and `O and R correct on all fixtures: True`. The hashes are in SHA256SUMS.txt (test_verifier_repaired.py d5debad4..., rotated_contacts.py cfb4f83c..., R verifier c499b2b7...).

**Disclosure:** the producer program, its patched variants and the producer's test are run only as objects of testing, for information. They are never evidence. Every expected outcome is certified by `rotated_contacts.py`.

## Remaining gap

- Finite tests cannot certify a verifier; its correctness rests on the analytic audit A1-A6.
- Defects below 1e-30 are invisible to both suites.
- The repair requires the A7-A9 verifier repairs. If master adopts other policies for I33-I35, the S1 checks must pin those instead.
- The producer files are unchanged.
- No bound, exclusion or candidate status changes.
