<!-- Materialized by the Team A spawner from the worker's structured final output (wf_9a7eb835-100). -->

# Result: xaudit-profile-research (non-author)

Overall: ****

## Verdicts

- **T1**: SOUND. Re-derived: for u<1/2 and t>0 the chord is l=min(1/c,h_u(S)), where 1/c>=1 and h_u decreases in S. So m=min(1,h_u(S_eps)), attained at t=eps for u>=u* and at t=0 otherwise. The tangent case: m(1/2)=0 is attained only at t=0. The left limit is m_- = 1/(1+S_eps). The gain over g is at least 0.0819402 (exact Fraction bound). The ordering s/2<u0<u*<1/2<U1 is checked exactly.
- **T2**: SOUND. The quasi-concavity of K is confirmed. The derivative numerator -S^2+4ubar*S-1 has roots with product 1, so the smaller root is at most 1, and K increases then decreases on S>=1. Its minimum on [2v,S_eps] is therefore at an endpoint. Attainment is checked, including the omitted middle term at v=1/2. The D+F bound and the iff gap condition hold. Float discovery (not evidence) gives error 2.2e-14 over 120 cases, 24 of them with the middle term binding.
- **T3**: SOUND. The proved formula holds: inactive Z lines contribute h<=0, so K_A>=K_full, and K_full is decreasing when ubar<=1/2. The weight-split conjecture keeps its CONJECTURED label. A separate side illustration in the REPORT is wrong; see the T3-illustration entry.
- **T3-illustration (REPORT side remark: m=1/2, l(v,eps)=1/4, triple gap 1/2 vs 1/4 per pair)**: REFUTED. The example's parameters force u+v1+v2≈1.50763, which exceeds 3/2, so it lies outside T3's hypothesis. There the true common minimum is attained at the breakpoint S=2v and is far below the formula value. Repair: Take u=24997/50000 and v1=v2=251923/500000. At S=2v both Z chords are tangent (0) and the exact sum is 2(v-u)/(4v^2-1)≈0.50585. The formula gives a value >0.99993. The true triple gap is <=0.00586, not 1/2. Repair: delete the illustration.
- **LEMMA-W**: GAP. The bound 2/(2v+1) is valid for all tilts, including 2v>sqrt2, because h_{1-v} is decreasing on all of (1,inf). The unqualified word 'sharp' is false for v in (sqrt2/2,1). The tangent convention at v=1/2 is correct. Repair: Counterexample: v=4/5 gives the bound 10/13, but the exact minimum is 1. Repair: the bound is sharp (square touching the wall at S=2v) only for v in (1/2,sqrt2/2]. For v in (sqrt2/2,1) the exact minimum is min(1,sqrt2-2+2v), which equals 1 for v>=(3-sqrt2)/2.
- **OBSTRUCTION-P**: SOUND. The proof is elementary: all terms are >=0, both chords vanish at t=0 when u=v=1/2, and the gain is always >=0. E1 check (60-digit decimals read as exact rationals, COMPUTED): the wall squares have tilt 0 and wall offsets exactly 1/2, so E1 sits at the obstruction and is not excluded.
- **C1**: SOUND. Independent exact recomputation. The upper envelope is mbar=min(1,(S_hi/2-u)/cz_lo), using the left limit at u=1/2. Its breakpoint is rational. The Taylor partial sums bound in the correct direction. The event set is complete, and the closed-upper values dominate both one-sided limits, so the certificate covers the continuum. Results: max-L0 = -0.024405563 on x and -0.012911328 on y. The Lemma W sums exceed L0 by 0.0080289 and 0.0080329, both more than 1/125. Label nit: the author's 'separate ... upper_estimate' field is computed with the lower envelope, but my upper values agree to 1e-13.

## Report

I audited profile-research as the non-author adversary at 7250a76, pinned to the control/claims.json registry at that commit. Dependency status:
- accepted-master-audited: ATC, ATC-CROSS, SHARED-ANGLE, FREE-SQUARE-Q4, COREBAR-CEILING, UNIT-CHORD-FENCE, THREE-CORE-BUDGET, CM9, F15;
- master-proof-audit-pending: CORE-BUDGET-SCOPE (used only for comparison).

I wrote my own exact checker; the author's code was not imported. It passes in about 2 CPU-seconds, with one process.

**Verdicts**
- **SOUND:** T1, T2, the T3 formula, OBSTRUCTION-P and C1.
- **GAP:** Lemma W. The word "sharp" is false for v in (sqrt2/2, 1); the exact repair is below.
- **REFUTED:** the T3 side illustration, by an exact certificate. It is not one of the claimed statements.

**Key checks**
- **T2(c) endpoint argument.** The derivative numerator of K is -S^2+4ubar*S-1. When its roots are real, their product is 1, so the smaller root is at most 1. K therefore increases and then decreases on S>=1, so its minimum on [2v, S_eps] is at an endpoint.
- **Taylor enclosures.** They run in the correct direction.
- **C1.** Its event set with closed-upper values is a complete continuum certificate. My independent numbers match the author's exactly.

No bound or excluded domain changes. E1 is confirmed to sit exactly at the tangency obstruction and is not excluded.

The full report text is:

Non-author adversarial audit of profile-research (A-021 rev1, Team A run 20260925-06)

Pinned 7250a76. Dependency status is taken from control/claims.json@7250a76:
- accepted-master-audited: ATC, ATC-CROSS, SHARED-ANGLE, FREE-SQUARE-Q4, COREBAR-CEILING, UNIT-CHORD-FENCE, THREE-CORE-BUDGET, CM9, F15;
- master-proof-audit-pending: CORE-BUDGET-SCOPE (used only for comparison).

Bounds: 461300/99853 < s_17 <= U. E1 and U are not assumed optimal.

Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-06/xaudit-profile-research/xaudit_check.py (PASS). The witness is read from git 7250a76 and is byte-identical to the author's copy.

Conventions:
- l(u,t) = max(0, min(1/c, (S/2-u)/(cz))) for t>0.
- l(u,0) = [u<1/2].
- l(1/2,t) tends to 1/2 as t tends to 0+, but l(1/2,0) = 0.

(M): the numerator of the derivative is q(S) = -S^2+4wS-1.
- If w<1/2, q<0, so h is decreasing.
- If w>=1/2, the roots multiply to 1, so r1<=1. Then h is increasing and then decreasing on [1, inf), and quasi-concave on every subinterval.

**T1: SOUND.**
- m(u) = min(1, h_u(S_eps)) for u<1/2, and 0 for u>=1/2.
- The value at 1/2 is attained only at t=0.
- m_- = 1/(1+S_eps), about 0.4961542.
- The gain has infimum m_- - (sqrt2-1) >= 0.0819402 > 0.0819 (exact).

**T2: SOUND.**
- (a) and (b) re-derived; sec(eps)-1 < 1.2209e-4.
- (c) Split the tilt range at S_v = 2v.
  - For S <= S_v, the Z chord is 0, so the sum is at least min(a, a*h_u(S_v)).
  - For S > S_v, h_v <= 1/c, so the sum is at least min(a, K(S)).
  - K is quasi-concave, so its minimum is at an endpoint.
  - Attainment is checked, and the case v=1/2 is checked.
- The gap iff-condition holds.
- Float discovery: 120 cases, 24 with the middle term binding; error 2.2e-14.

**T3 formula: SOUND.** Inactive lines contribute h <= 0, so K_A >= K_full. K_full is decreasing under the mean condition.

**T3 illustration: REFUTED.**
- m=1/2 and l(v,eps)=1/4 force u+v1+v2, about 1.50763, which exceeds 3/2. The example is outside T3's hypothesis.
- Take u = 24997/50000 and v = 251923/500000. At S=2v the exact sum is 2(v-u)/(4v^2-1), about 0.50585.
- The formula value is > 0.99993.
- The true triple gap is <= 0.00586, not 1/2.
- Repair: delete the example.

**Lemma W: GAP (exact repair).**
- The bound 2/(2v+1) is valid for all tilts.
- It is sharp only for v in (1/2, sqrt2/2].
- For v in (sqrt2/2, 1), the exact minimum is min(1, sqrt2-2+2v). For example, v=4/5 gives the bound 10/13, but the true minimum is 1.
- The tangent case v=1/2 gives 0, correctly.

**OBSTRUCTION-P: SOUND.**
- The argument is elementary.
- E1 (decimal data read exactly, COMPUTED): the wall squares have tilt 0 and wall offsets exactly 1/2. E1 is not excluded.

**C1: SOUND (COMPUTED_RIGOROUS, recomputed independently).**
- Upper envelope: mbar = min(1, (S_hi/2-u)/cz_lo), with the left limit at u=1/2.
- Breakpoint: u' = S_hi/2 - cz_lo, which is rational.
- The event set is complete, and the sum is affine between events.
- Results:
  - max - L0 = -0.024405563 on x (54 events) and -0.012911328 on y (46 events);
  - Lemma W sums - L0 = 0.0080289 and 0.0080329, both greater than 1/125.
- Label nit: the author's "separate ... upper_estimate" field uses the lower envelope. My upper-envelope values agree to 1e-13.

Remaining gap:
- There is no exclusion.
- A near-tangency incidence lemma in an unresolved class is missing.
- Novelty against the accepted wall-adaptive tests is unknown.
- The T3 pair reduction is still a conjecture.

Relevance:
- **Validity stage:** independently audited candidate (not master-accepted).
- **Exact gain against accepted scopes:** none.
  Against the pending CORE-BUDGET-SCOPE, its band improves by more than 0.0819 per near non-owner square. The COREBAR witness still passes.
- **Remaining gap:** as above.
- **Proposed decision:** proof_ingredient (candidate) plus method_obstruction. The author should fix the Lemma W wording and delete the T3 illustration. Do not start a consumer or a scan.
