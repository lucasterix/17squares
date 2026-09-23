<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_eec18441-e2f). -->

# Objection resolution — resolve/admission-audit-f2

- resolution: **repair**
- severity_if_defect: proof-gap

## Derivation

# Objection resolution: admission-audit finding A9 (reference pinning)

The harness refused a REPORT.md write, so the report is REPORT.txt.

- **Object:** master prototype research/master/open-search-20260923/verify_rational_packing.py at 00050cf (program sha256 f81c4eab...c4904a; reference_U.json sha256 5442c892...fa47). I authored neither the prototype nor the finding.
- **Resolution:** REPAIR. The objection is upheld:
  - exact counterexamples refute the unconditional step;
  - the step holds only under a hypothesis H that the program never checks;
  - I supply an explicit repair and prove it sufficient.
- **Severity:** a proof gap in the admission tool's certification chain. It is not a wrong theorem and not fatal, and no committed result is affected.
- **Conventions:**
  - candidates are rational files in CANDIDATE_FORMAT;
  - unit squares are a + R_theta[-1/2,1/2]^2 inside the closed box [0,L]^2;
  - interiors are disjoint and boundary contact is allowed;
  - the isolating interval is open;
  - an improvement means L < U strictly, so 'equal' is not an improvement.
- **Dependencies:**
  - Used: only the definition of U (claims.json E1, inherited-exact): the degree-18 root in (4.6755, 4.6756).
  - Out of scope: the geometric items A1-A3.
  - The prototype is the object of audit, never a dependency.
  - Not used: RP3/RP4, MP6/MP7, CM9, WP147, RC1 or any candidate claim.

## 1. The disputed step

Step S: if `verify_rational_packing.py X --require-improvement` exits 0, then X is an admissible packing with L < U. Here U is the unique root of the archived PL_c (from root_exact3.py) in (9351/2000, 11689/2500).

These facts come from reading the program text statically:
- **F1:** HERE is the directory of the program. reference() reads R = (p, lo, hi) from HERE/reference_U.json. The program contains no embedded coefficients, interval or hash; its only sha256 is the candidate's.
- **F2:** R is accepted if and only if lo < hi, p(lo) != 0, p(hi) != 0 and V(lo) - V(hi) = 1. V counts sign variations in the Sturm chain; each term is scaled by 1/|leading coefficient| and zero values are dropped.
- **F3:** compare_reference(L) returns:
  - 'less' if L <= lo;
  - 'greater' if L >= hi;
  - otherwise 'equal' if p(L) = 0;
  - otherwise 'greater' when V(lo) - V(L) = 1 and 'less' when it is 0.
- **F4:** a PASS output has the keys geometry, L, squares_checked, vertices_checked, pairs_checked, minimum_wall_margin, comparison_to_reference_U, strict_improvement_over_reference, pair_witnesses and scope, plus input_sha256. With the flag, the exit code is 0 exactly when geometry is PASS and the comparison is 'less'.

## 2. Lemma C (PROVED)

**Statement.** Let p be a nonconstant polynomial in Q[x], let lo and hi be rational, and suppose R = (p, lo, hi) passes F2. Then p has exactly one real root r_R in (lo, hi). For every rational L, compare_reference(L) returns 'less', 'equal' or 'greater' exactly when L < r_R, L = r_R or L > r_R respectively.

**Proof.**
- Sturm's theorem: for the canonical chain and a < b with p(a)p(b) != 0, V(a) - V(b) is the number of distinct real roots of p in (a, b). Zero values of intermediate terms are deleted before counting, and scaling a term by a positive constant changes no sign.
- So acceptance means p has exactly one root in (lo, hi).
- The branches of F3 then give the stated results:
  - If L <= lo, then L < r_R.
  - If L >= hi, then L > r_R.
  - If lo < L < hi and p(L) = 0, then L = r_R.
  - Otherwise V(lo) - V(L) is 1 if r_R < L and 0 if r_R > L.
- QED.

**Consequence.** Exit 0 with the flag certifies exactly this: geometry PASS and L < r_R, where R is whatever file sits beside the program.

## 3. Exact counterexamples (COMPUTED_RIGOROUS, Fraction)

**CE1 (the auditor's case, re-derived).**
- R_demo = (x^2 - 26, 5, 26/5), the demo file with sha256 23c98bba...
- R_demo passes F2:
  - p(5) = -1 and p(26/5) = 26/25;
  - the chain is x^2 - 26, 2x, 26;
  - V(5) = 1 and V(26/5) = 0.
- The candidate G5 has L = 5. It has 17 axis-parallel unit squares centred at ((2i+1)/2, (2j+1)/2): rows j = 0, 1, 2 in full, plus cells (0,3) and (1,3). It is the same set of squares as the admission audit's P03.
- G5 is admissible:
  - each square is [i,i+1] x [j,j+1], which lies in [0,5]^2;
  - distinct cells have |dx| >= 1 or |dy| >= 1.
- Since 5 <= lo = 5, the program returns 'less' and exits 0.
- But 5 - V = 811/2500 > 0 and U < hi = V, so L = 5 > U.

**CE2.** With the same R_demo, the master V-control (E1 at L = V) also gets 'less' and exits 0.

**CE3 (right polynomial, wrong bracket).**
- R' = (PL, 5, 6) passes F2: PL(5) < 0 < PL(6) and V(5) - V(6) = 1.
- PL has 4 real roots. They lie in (-3, -2], (467/100, 117/25] (this one is U), (487/100, 122/25] and (283/50, 567/100].
- So r_{R'} is about 5.66, and G5 at L = 5 again returns 'less' and exits 0.
- Pinning the coefficients alone is therefore not enough; the interval must be pinned too.

**The output does not name its reference.** By F4, only the two comparison keys depend on R. The outputs for G5 under the pinned reference and under R_demo differ in exactly those two keys (proved statically, and confirmed in an informational run).

**S does hold under H: "the file beside the program is the committed master file".** At 00050cf that file:
- has sha256 5442c892...fa47;
- parses to exactly the archived PL_c (the archive sha256 e09308b6... equals its source_sha256);
- carries the interval (9351/2000, 11689/2500), which equals the archive's bracket;
- is accepted by F2: PL(lo) < 0 < PL(hi), V(lo) = 10, V(hi) = 9, and PL is square-free.

So r_R = U in that case, but the program neither checks H nor records it.

## 4. Repair R* (PROVED sufficient)

The repair is repair.patch; the patched copy is repaired/verify_rational_packing_repaired.py (sha256 3dc00f05...).
- **(i)** Embed PINNED_COEFFICIENTS_DESC (the 19 integers of PL_c) and PINNED_INTERVAL = (9351/2000, 11689/2500). reference() builds (p, lo, hi) from these constants only, and the F2 test runs on them.
- **(ii)** An optional sibling reference_U.json is accepted only if it has sha256 5442c892... and parses to exactly the embedded values. Anything else is a ValueError and exit 2. main() calls reference() first, so a wrong configuration can never produce exit 0 or 1.
- **(iii)** Every verdict prints the reference (coefficients, interval, canonical sha256, pinned file hash, sibling status) and the program's own sha256.
- The geometry and comparator functions are ast-identical to the producer's.

**Theorem R\*.** For every candidate X and every state of the program's directory: if P* X --require-improvement exits 0, then the geometry check passed and L < U, and the output names the exact reference.

**Proof.**
- Reaching a verdict requires reference() to return.
- Its (p, lo, hi) depends only on the embedded constants; a sibling file can only raise an error.
- The constants are exactly PL_c and (9351/2000, 11689/2500) (checks 26-27), and they match the archive (check 5).
- F2 passes on them (check 7).
- By Lemma C, 'less' holds exactly when L < r, where r is the unique root of PL in (4.6755, 4.6756), which is U by definition.
- QED.

No hash assumption is needed, because the verdict never reads the file's contents. A hash-only check would be sound only modulo second-preimage resistance of SHA-256. When master adopts the patch, the new program hash must be pinned in MANIFEST.

**Controls under the repair:**
- E1 at V: PASS and 'greater'. It exits 0 without the flag and 1 with it, so E1 is never excluded.
- G5: 'greater'.
- 4.67553009360455 compares as 'less' and 4.67553009360456 as 'greater'.
- The swapped sibling and the wrong-bracket sibling both give exit 2.
- The verbatim program reproduces CE1, CE2 and CE3.

## Replay (from the worktree root)

- `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/resolve/admission-audit-f2/make_repaired.py` prints "repaired program sha256 3dc00f05...".
- `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/resolve/admission-audit-f2/check_a9.py` ends with "A9 CHECKS: 27 PASS, 0 FAIL". This is the evidence: Fraction only, master files read via git show, archive read via ast, nothing imported or executed from the producer.
- `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/resolve/admission-audit-f2/info_runs.py` ends with "INFO RUNS: 18 as expected, 0 unexpected". Disclosure: this script executes copies of the verbatim program and of the patched program, for information only.
- File hashes are in SHA256SUMS.txt.

## Remaining gap

- Master still has to adopt R*, or an equivalent that embeds both the coefficients and the interval, and pin the new program hash in MANIFEST.
- Findings A7, A8 and A10 are separate and not addressed here.
- No bound changes: 4.5625 <= s_17 <= U still stands, and G is unresolved.
- No Team B candidate exists yet. In an unmodified 00050cf checkout H holds. Outputs from copies of the program elsewhere cannot be traced back to a reference after the fact.
