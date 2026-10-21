<!-- Materialized by the Team A spawner from the worker's structured final output (wf_9a7eb835-100). -->

# Result: xaudit-order-research (non-author)

Overall: ****

## Verdicts

- **SLICE-ORDER**: SOUND. Re-derived steps (a)-(d). Fact O holds for any compact convex K; I supplied the missing strictness a_K<b_K on P_K. Step (c) is correct: the vertex with minimal right endpoint gives a common active line (max l, r_m) for p, m, n, which lets the minimal cycle be shortened. The closed-projection version is correctly refuted by C1, which I checked exactly. The transposed statement follows by reflection. The nonempty-interior hypothesis is necessary: a horizontal segment inside a square has disjoint interior from it but no vertical order. Repair: Add the proof of a_K<b_K on P_K: the convex hull of the point q in K with q_x=l_K and a ball B(c,e) in int K has a positive vertical chord at every x in (l_K,c_x]; the case x>=c_x is symmetric.
- **SEP-CONE**: SOUND. C_ij is a sublevel set of the sublinear function h_{Ki-Kj}, so it is a closed convex cone. It is nonzero because int Ki does not meet Kj, and pointed because both Ki and Kj have interior. e_x or -e_x in C_ij contradicts the open overlap. The connected direction arc therefore lies in one open half-circle, or in one open quadrant when both projections overlap. u_y>0 gives b_i<=a_j. The sign convention matches SHARED-ANGLE eq.(sat): <n,q-p> >= h+h is equivalent to n in C_pq. The eight normals come from independent frames, so no common angle is needed. Exactly on E1, every valid normal of every oriented pair has one nonzero sign of n_y (resp. n_x).
- **ORDER-TRANSFER**: GAP. The mathematics is sound: A<B and B<C, and if P_A∩P_C is nonempty then C<A would form a 3-cycle, so A<C. The width bound (w_A+w_C)/2>=1 is exact for unit squares. The wording has three defects. (1) REPORT.txt claims 'exactly one' of (i),(ii), but (ii) holds vacuously when (i) holds. (2) 'If C is below A on any line then (i) holds' is vacuous, because such a line already contradicts (i). (3) When applied to model pieces, the width in (i) is the piece width, not >=1. Repair: (ii) := 'P_A∩P_C nonempty and b_A<=a_C on it'. Replace the 'in particular' sentence with 'if C is below A on some line in P_A∩P_C, the hypotheses are inconsistent (no admissible packing)'. For pieces, (i) reads |x_A-x_C| >= (s_A+s_C)/2 with the piece widths (s=3937/4000 for core bars).
- **CROSS-STACK**: SOUND. The disjoint Bset slices lie in [0,a_M(x1)] and the Cset slices in [b_M(x2),L]; summing gives the inequality. The ATC corollary gives sec(tau)+tan(tau)(x2-x1) >= 1-|x2-x1|/63, with the exact bound tan(1/64) <= 128/8191 < 1/63. The general bound b_M(x2)-a_M(x1) >= -|cos-sin| >= -1 is correct but weak. The binding 2+1+2 instance fails at every L<=V, because |x2-x1|<L<63(5-V). On E1 the inequality holds in 20 exact instances. Precision note on control C2: '5>V' requires replacing M's positioned chords by the pose bound; on the positioned chords the left side is 3<=V. C2 therefore separates CROSS-STACK only from length-only data (as the claim states), and no unit-square pose realises C2. Repair: Record the C2 wording as 'realisable only as length-only data; literal positioned left side = 3'.
- **BAND-OBSTRUCTION**: SOUND. It reduces to the pieces being pairwise interior-disjoint, which is inherited from ATC-CROSS (320 margins, tilted squares pairwise disjoint, V_k contained in Q_k) and from COREBAR-CEILING conditions 2 and 3. I recomputed this independently with exact SAT for the V- and H-piece families, at the SAC17 reference poses (near angles 0) and in the COREBAR table: all pairs are disjoint, both orders are acyclic, and the SEP-CONE signs are consistent. The full-square overlap counts 2 and 10 match those claims. Scope: BAND covers only model-piece data. A full-square ORDER-TRANSFER instance would use corner information outside the model. I checked only the reference points; the rho neighbourhoods rest on the accepted margins.
- **E1-CONTROL**: SOUND. Checked with my own exact code; the E1 sha256 80517f41... matches. Frames, containment and SAT on all 136 pairs are exact. There are 56 x-oriented and 51 y-oriented pairs. For each pair all valid normals share one nonzero sign, which proves constancy on the whole overlap (stronger than the author's 9 samples); slices at the 1/4, 1/2 and 3/4 points agree. Both orders are acyclic, and the author's sigma is a valid topological order of my own arcs. 21 pairs overlap on both axes, and the union relation has exactly ten 2-cycles, which confirms the JOINT refutation. C4 has the single valid normal (4/5,-3/5), an exact 2-cycle. E1 is never excluded.
- **FIXED-ANGLE-LP-IMPLIES-CYCLE-RULE**: SOUND. With fixed angles and one eq.(sat) branch per pair, every feasible point is a packing. Adding the strict linear overlap inequalities, SEP-CONE makes the orientation equal the branch bits, so SLICE-ORDER forces LP infeasibility whenever the bits contain a cycle. This implication is semantic and needs exact handling of the strict inequalities. It is not exact over angle intervals, and applying it to order bits requires a census over branches. The author's description 'pre-filter only' is accurate.

## Report

Non-author adversarial audit of order-research (A-022, run 20260925-06, queue rev 32, 7250a76). The full report is at /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260925-06/xaudit-order-research/REPORT.txt; the harness refused the .md write. Its content is condensed below.

DEPENDENCIES (control/claims.json at 7250a76)
- accepted-master-audited: ATC, ATC-CROSS, COREBAR-CEILING, SHARED-ANGLE.
- master-proof-audit-pending: CORE-BUDGET-SCOPE. It is mentioned only and not used.
- The author's status labels match the registry.

VERDICTS
- SOUND: SLICE-ORDER, SEP-CONE, CROSS-STACK, BAND-OBSTRUCTION (within its model-piece scope), E1-CONTROL, the JOINT refutation, and the claim that "the fixed-angle joint LP implies the cycle rule".
- GAP, wording only: ORDER-TRANSFER.

PRIORITY TARGETS
- Step (c), the minimal right endpoint: correct. From l_p, l_m, l_n < r_m <= r_p, r_n, the interval (max l, r_m) is a common active line for p, m and n. The pair (p, n) is then oriented with p < n. For k = 3 the arc n -> p contradicts (a); for k >= 4 the shortcut gives a shorter cycle.
- Fact O: correct. I supplied the missing proof that a_K < b_K on P_K, using the convex hull of a boundary point and an interior ball; step (a) uses this.
- Nonempty interior is necessary. K1 = [0,1]^2 and the segment K2 = [-1,2] x {1/2} have disjoint interiors but no vertical order.
- SEP-CONE sign convention: checked against SHARED-ANGLE eq. (sat), <n, q-p> >= h + h. The valid branch n lies in C_pq, and no common angle is needed.
- ORDER-TRANSFER repairs:
  1. "Exactly one" fails because (ii) is vacuous when (i) holds. Repair (ii) to "P_A∩P_C nonempty and A below C on it".
  2. "If C is below A on any line then (i)" is vacuous. Repair: that situation makes the hypotheses inconsistent.
  3. For model pieces, the width in (i) is (s_A + s_C)/2 with s = 3937/4000, not >= 1.
- CROSS-STACK: correct. The ATC slope bound is tan(1/64) <= 128/8191 < 1/63, exact. The general bound b_M(x2) - a_M(x1) >= -|cos - sin| >= -1 is correct but weak.
- CROSS-STACK binding instance: it always fails at L <= V, so no near-axis 2+1+2 staircase exists. On E1 the inequality holds in 20 exact instances.
- C2 precision note: "5 > V" appears only after M's positioned chords are replaced by the pose bound. On the positioned chords themselves the left side is 3 <= V. C2 therefore separates CROSS-STACK only from length-only data, as the claim says. No unit-square pose realises C2.
- BAND: I independently recomputed exact SAT for the pieces {V_i or H_i : near} ∪ {tilted Q_j}, for the SAC17 reference poses (near angles 0) and for the COREBAR table. All four families are pairwise interior-disjoint, with acyclic orders and consistent SEP-CONE signs. The full-square overlap counts, 2 and 10, match those claims. I checked only the reference points; the rho neighbourhoods rest on the accepted margins.
- Fixed-angle LP: correct in the semantic sense. With strict overlap inequalities and exact solving, every LP feasible point is a packing, so a cycle forces infeasibility. This is not exact with angle intervals, and using order bits needs a census over branches.

E1 (sha256 80517f41..., matches the author)
- Containment and SAT on all 136 pairs hold exactly.
- 56 x-oriented and 51 y-oriented pairs. For every pair, all valid normals have one nonzero sign, which proves constancy by SEP-CONE; the author only sampled.
- Both orders are acyclic, and the author's sigma is a valid topological order of my own arcs.
- 21 pairs overlap on both axes, giving ten union 2-cycles; C4 is exact.
- E1 is never excluded.

REPLAY (my own code, Fraction only, nothing imported from the author)
- Command: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-06/xaudit-order-research/xcheck.py
- Expected last line: XAUDIT_EXPECTED. Runtime about 0.4 CPU s, 1 process, about 25 minutes wall in total.

RELEVANCE
- Validity stage: an author-proved candidate, now independently audited (non-author, Team A). It is not master accepted.
- Exact gain against accepted scopes: none as an exclusion. The bounds 461300/99853 < s_17 <= U are unchanged.
- The order bit is a proved coarsening of the SHARED-ANGLE branches.
- BAND is a verified method obstruction on the ATC-CROSS/SAC17 and COREBAR-CEILING model pieces.
- Remaining gap: there is no census-free consumer of order bits with angle intervals.
- Proposed decision: admit SLICE-ORDER, SEP-CONE, CROSS-STACK and BAND as proof_ingredient plus method_obstruction, after the ORDER-TRANSFER wording repair and with the C2 note recorded. STOP the family as an exclusion mechanism and open no order census.
