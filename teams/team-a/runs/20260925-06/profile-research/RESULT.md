<!-- Materialized by the Team A spawner from the worker's structured final output (wf_9a7eb835-100). -->

# Result: profile-research (A-021)

Status: **partial**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity:** candidate; non-author xaudit delivered.
  - T1, T2, T3, OBSTRUCTION-P and C1 are SOUND.
  - A side remark (the T3 illustration) is REFUTED, with an exact counterexample. It was not a claimed statement.
  - LEMMA-W has a GAP with an exact repair: its bound is sharp only for v in (1/2, sqrt2/2]; for v in (sqrt2/2, 1) the exact minimum is larger. The repair is adopted.
- **New proof ingredients (candidate):**
  - T1, the sharp one-line envelope. It gains more than 0.0819 over the angle-free band on [s/2, 1/2).
  - T2, the exact common-angle two-line profile. The gap is positive iff one line has offset u > u* (the D band) and another has offset in the Z band.
  - T3 (one D line and n Z lines).
  - Lemma W (repaired), the wall chord.
- **Obstruction (proved):** the common-angle gain vanishes at exact tangency, and that is precisely where the E1 stacks sit.
- **Gain against the ACCEPTED scopes:** none. A consumer would need a proved global near-tangency incidence lemma in an unresolved class, and none is available. Novelty against WALL-ADAPTIVE-CORE is unknown.
- **Proposed decision:** STOP at the first checkpoint and hand the ingredients to the master. Reopen only with a named near-tangency incidence input.

## Report

A-021 rev1, profile-research (Team A run 20260925-06). Everything is pinned at 7250a76, and the registry control/claims.json@7250a76 decides dependency status. The full report text is below. The deliverable files are in /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260925-06/profile-research/.

# A-021 rev1 profile-research: sharp shared-angle chord profiles
Registry statuses: ATC, ATC-CROSS, SHARED-ANGLE, FREE-SQUARE-Q4, COREBAR-CEILING, UNIT-CHORD-FENCE, THREE-CORE-BUDGET, F15 and CM9 are accepted-master-audited. CORE-BUDGET-SCOPE (the brief calls it "CHORD-BUDGET-SCOPE") is master-proof-audit-pending. Bounds are unchanged: 461300/99853 < s_17 <= U. Nothing here assumes that E1 or U is optimal. I did not read order-research. Compute used: one process, about 2.5 CPU seconds. There was no tree search, LP, census or campaign.

Replay command, run from the worktree root. It should print PASS as its last line and takes about 3 s:
`/opt/homebrew/bin/python3 teams/team-a/runs/20260925-06/profile-research/profile_check.py`
The output goes to profile_checks.json. The input copy COREBAR_WITNESS_7250a76.json matches its pinned sha256 (316506e1...7e28).

## Conventions
- Unsigned tilt t is taken in [0, pi/4]. Write c = cos t, z = sin t and S = c + z, which lies in [1, sqrt2]. Then cz = (S^2 - 1)/2.
- A square is near-axis when t <= eps = 1/64. Chords are interior chords, so a tangent edge contributes 0.
- The chord on any axis line, vertical or horizontal, depends only on the offset u of the line from the centre:
  - for t > 0: l(u,t) = max(0, min(1/c, (S - 2u)/(S^2 - 1)));
  - for t = 0: l(u,0) = [u < 1/2].
- So a joint profile over several lines depends only on the offsets and on one common variable S. The sloped chords are rational in S.
- Monotonicity (M):
  - For u < 1/2, the function (S - 2u)/(S^2 - 1) is strictly decreasing. Its derivative has the sign of -(S - 2u)^2 + 4u^2 - 1.
  - For a weighted mean offset ubar <= 1/2 it is decreasing.
  - For ubar > 1/2 it is quasi-concave on S > 2ubar.
- Constants, enclosed exactly:

| Symbol | Definition | Value |
|---|---|---|
| u0 | (c-z)/2 at eps | 0.4921268 |
| u* | S_eps/2 - cz | 0.4921287 |
| U1 | S_eps/2 | 0.5077511 |
| m_- | (S_eps - 1)/(2cz) | 0.4961542 |
| kappa | 2 m_- | 0.9923085 |
| sec eps - 1 | | < 1.23e-4 |

## T1 (PROVED): sharp one-line envelope
- m(u) = min over t in [0, eps] of l(u,t). It equals:
  - 1 on [0, u*];
  - (S_eps/2 - u)/(cos eps sin eps) on [u*, 1/2);
  - 0 for u >= 1/2.
- The minimum is attained. For u <= u* or u >= 1/2 it is attained at t = 0; on [u*, 1/2) it is attained at t = eps.
- Proof: 1/c increases in t. h_u decreases by (M) and tends to +infinity as t tends to 0.
- Tangent jump: m(1/2-) = m_- ~ 0.496 but m(1/2) = 0. The value 0 is reached only at t = 0, because l(1/2, t) >= m_- for every t > 0.
- Gain over the angle-free band g(u) = min(1, sqrt2 - 2u): on [s/2, 1/2), m - g > m_- - (sqrt2 - 1) > 0.0819. Exact Fraction check.

## T2 (PROVED): complete two-line common-angle classification
Line types: F is u <= u*; D is u* < u < 1/2; Z is 1/2 <= u < U1; N is u >= U1.
- (a) Pairs whose separate minima fall at the same endpoint: the gap is 0.
- (b) D+F: 0 <= gap <= b(sec eps - 1).
- (c) D+Z with weights a, b >= 0, any line directions and any sum u+v:
  - min over t = min(a, 2a(v-u)/(4v^2-1), (a(S_eps - 2u) + b(S_eps - 2v))/(2 cos eps sin eps)).
  - The gap is positive if and only if a, b > 0 and u > u*.
  - With equal weights and u + v <= 1, the gap is min(1 - m(u), l(v, eps)).
  - Proof: split S at S_v = 2v. Below S_v use (M). Above it the sum is min(a/c + b h_v, K), and K is quasi-concave, so the minimum sits at an endpoint. Every term of the formula is attained.
  - Float discovery check only: 60 random cases, maximum difference 7.1e-6.
  - Example: two lines at distance 1 with u -> 1/2-. The common minimum is kappa ~ 0.992 while the separate minima sum to ~ 0.496. At u = v = 1/2 both are 0.

## T3 (PROVED): one D line plus n Z lines
- Hypotheses: equal weights and u + sum v_j <= (n+1)/2.
- Result: min = min(1, h_u(S_eps) + sum over active j of h_{v_j}(S_eps)), where a Z line is active if v_j < U1. The gap is min(1 - m, sum of l(v_j, eps)).
- Unweighted pairs are strictly weaker than this three-line profile.
- CONJECTURED, not proved: optimally weight-split pairs recover it.

## Lemma W (PROVED): containment is a Z line of infinite weight
- Setting: a unit square of any tilt, contained in {x >= W}, whose centre is at distance v from the wall with v in (1/2, 1).
- Result: its chord on the line x = W+1 is >= min(1, 2/(2v+1)). The bound is sharp.
- Proof: S <= 2v, then apply (M).
- At v = 1/2 the chord is 0.

## Obstruction P (PROVED)
- Take any centre box whose offsets contain (1/2, 1/2). There the infimum of the common-angle profile and the infimum of the sum of separate minima are both 0.
- The same holds for Lemma W on any box that contains v = 1/2.
- E1's axis-parallel stacks sit exactly at these tangencies.

## Controls (validation only, not new coverage)
C1, COMPUTED_RIGOROUS, on the COREBAR witness at L0 = 2337/500:
- T1 alone, all lines, complete event set: the maximum is below L0 - 0.0244 on x and below L0 - 0.0129 on y. So per-line sharpness does not escape the ceiling.
- Lemma W coupling on the lines x = 1 (squares 1, 2, 6, 15) and y = 1837/500 (squares 1, 10, 14), with all near tilts quantified: the sum exceeds L0 + 1/125. The separate envelopes on those lines give about L0 - 2.0 and L0 - 1.5.
- The model was already excluded, so this is not a new exclusion.

C2, COMPUTED, on E1 (60-digit decimals): the sums are at most V with margin >= 3. Every wall square is exactly tangent. E1 is not excluded.

## Comparison with accepted and candidate scopes
- ATC: covers core lines only, one line at a time.
- ATC-CROSS: says the off-core regions carry information. T2 and Lemma W quantify that information exactly in S.
- SHARED-ANGLE: a common-sine relaxation of support constraints. It has no coupling to chord lengths.
- Overlap with the accepted wall-adaptive tests: unknown.
- CORE-BUDGET-SCOPE: its b can be improved by more than 0.0819 per square, but that improvement alone still passes its witness. The coupling is what escapes.
- FREE-SQUARE-Q4: not used.

## Remaining gap
- No packing class is excluded.
- Every gain needs a near-tangent incidence: a D band of width about 0.0079 together with a Z line or a wall.
- The gain vanishes at exact tangency, which is where E1 sits.
- A consumer would need a global incidence lemma in an unresolved class (k >= 5, or k = 4 beyond 13.5 degrees). No such lemma is assumed.

## Relevance
- Validity stage: reported and author-checked. No non-author adversary has reviewed it yet.
- Exact gain against accepted scopes: no change to any bound or domain. The result is a proof ingredient.
- Remaining gap: as stated above.
- Proposed decision: classify as proof_ingredient plus method_obstruction. Assign a bounded non-author adversary to T2(c), Lemma W and C1. Start no consumer and no scan.

## Exact statements

- **T1** [PROVED] (one unit square, unsigned tilt in [0,1/64], any axis line, interior chords): For all u>=0: min_{t in [0,1/64]} interior chord l(u,t) = 1 on [0,u*], (S_eps/2-u)/(cos eps sin eps) on [u*,1/2), 0 for u>=1/2 (attained; zero at 1/2 only at t=0; left limit m_-~0.49615). Gain over angle-free g on [s/2,1/2) > 0.0819.
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-06/profile-research/profile_check.py
- **T2** [PROVED] (one unit square, tilt in [0,1/64], two axis lines of any directions, all offsets): Exact common-angle two-line profile: gap 0 for same-preference pairs, <= b(sec eps-1) for D+F, and for D+Z (u<1/2<=v<S_eps/2, weights a,b>=0): min_t = min(a, 2a(v-u)/(4v^2-1), (a(S_eps-2u)+b(S_eps-2v))/(2 cos eps sin eps)); gap>0 iff a,b>0 and u>u*.
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-06/profile-research/profile_check.py
- **T3** [PROVED] (one square, tilt in [0,1/64], n+1 axis lines): One D line plus n Z lines, equal weights, u+sum v_j<=(n+1)/2: min_t = min(1, h_u(S_eps)+sum over active h_{v_j}(S_eps)). Whether optimally weight-split pairs recover it is conjectured, not proved.
  Replay: -
- **LEMMA-W** [PROVED] (any unit square, any tilt, any wall direction by symmetry): Unit square of any tilt contained in {x>=W}, centre offset v in (1/2,1): interior chord on x=W+1 >= min(1,2/(2v+1)), sharp; equals 0 in the tangent case v=1/2.
  Replay: -
- **OBSTRUCTION-P** [PROVED] (centre-box quantification of T2 and Lemma W): On any centre box containing the doubly tangent offsets (1/2,1/2), or v=1/2 for Lemma W, the infimum common-angle gain is 0; E1 stacks sit exactly there.
  Replay: -
- **C1** [COMPUTED_RIGOROUS] (pinned witness at L0=2337/500 (not a packing)): COREBAR witness (control only): the T1 single-line envelope passes on all lines (max < L0-0.0244 on x, < L0-0.0129 on y); the Lemma W coupled sums at x=1 and y=1837/500 exceed L0+1/125 with near tilts quantified over [0,1/64].
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-06/profile-research/profile_check.py
- **C2** [COMPUTED] (E1 60-digit decimals): E1 negative control: budgets <= V with margin >= 3 on x,y in {1, L_E-1}; all wall squares exactly tangent; E1 not excluded.
  Replay: -

## Remaining gap

No packing class is excluded and no bound changes. Every gain needs a near-axis square with an offset in the D band (u*,1/2) paired with a Z line or a wall at offset in (1/2,1). The gain vanishes at exact tangency, which is where E1 sits. A consumer would need a proved global near-tangency incidence lemma in an unresolved class (k>=5, or k=4 beyond 13.5 deg); none is assumed. Novelty against the accepted wall-adaptive tests is unknown. Whether optimally weight-split pairs recover the three-line profile (T3) is only conjectured.
