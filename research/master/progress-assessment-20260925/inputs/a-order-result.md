<!-- Materialized by the Team A spawner from the worker's structured final output (wf_9a7eb835-100). -->

# Result: order-research (A-022)

Status: **partial**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity:** candidate; non-author xaudit delivered.
  - SLICE-ORDER, SEP-CONE, CROSS-STACK, BAND-OBSTRUCTION, E1-CONTROL and FIXED-ANGLE-LP-IMPLIES-CYCLE-RULE are SOUND.
  - SLICE-ORDER needs one added proof step (a_K < b_K on P_K), which the audit supplies.
  - ORDER-TRANSFER has a GAP with an exact wording repair: the "in particular" sentence becomes an inconsistency statement. The repair is adopted.
- **Main results:**
  - **SLICE-ORDER (proved):** for compact convex bodies with disjoint interiors, the vertical slice order over OPEN x-projection overlaps is constant and acyclic, and gives a global permutation per axis.
  - **JOINT-REFUTED:** no single permutation refines both the x-order and the y-order. The actual packing E1 is a counterexample, with ten 2-cycles.
  - SEP-CONE: each order bit equals the sign of a valid SHARED-ANGLE normal. CROSS-STACK is stronger than per-line length sums.
- **Obstruction (proved):** the order constraints hold automatically on the pieces of ATC-CROSS and COREBAR, so they cannot separate either accepted witness. At fixed angles, the exact branch LP already implies the order rule.
- **Gain against the ACCEPTED scopes:** none.
- **Proposed decision:** STOP as an exclusion mechanism, and keep SLICE-ORDER and JOINT-REFUTED as structural facts. Reopen only with a consumer in which order bits act on angle intervals before the centres are fixed.

## Report

A-022 order-research: global order of convex slices. This is the full report; the file is REPORT.txt because the .md write was refused.

Claim: TEAM-A-R06-SLICE-ORDER (candidate), family "slice order / interval-graph compatibility". Worker: Team A order-research, run 20260925-06, queue revision 32, origin/main 7250a76.

Status:
- PROVED: SLICE-ORDER, SEP-CONE, ORDER-TRANSFER, CROSS-STACK and BAND. These are author proofs; a non-author audit is still pending.
- REFUTED: the JOINT statement, that one permutation refines both the x-order and the y-order. The counterexample is the exact admissible packing E1.
- No exclusion is demonstrated. Against both accepted witnesses this is a proved method obstruction.
- Cost: under 1 CPU second, 1 process. No census, tree, LP or enumeration.

Dependencies, with status from control/claims.json at 7250a76:
- ATC (accepted-master-audited): used only for the near-axis form of CROSS-STACK.
- ATC-CROSS, COREBAR-CEILING, SHARED-ANGLE (all accepted-master-audited): used only in the comparison.
- CORE-BUDGET-SCOPE (master-proof-audit-pending): mentioned only.
- The main theorem depends on no project claim.
- Input: E1 rational packing at L=V, read with git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json (sha256 80517f41...dc70). I re-verified it exactly.

0. Setting
- K_i are compact convex sets with nonempty interiors and pairwise disjoint interiors. Boundary contact is allowed.
- P_K = (l_K, r_K) is the OPEN x-projection.
- For x in P_K the slice is {x} x [a_K(x), b_K(x)]. Here a_K is convex, b_K is concave, a_K < b_K, and both are continuous on P_K. For polygons they are continuous on the closed projection.
- Fact O: U_K = {x in P_K, a_K < y < b_K} is open, so it lies in int K.
- A pair is oriented iff I_ij = P_i ∩ P_j is nonempty.
- i<j means b_i(x) <= a_j(x) for all x in I_ij. A(x) is the set of sets active at x.

1. SLICE-ORDER (PROVED)
Statement:
- (a) Each oriented pair has exactly one of i<j and j<i, and the relation is constant on I_ij.
- (b) The relation < restricted to A(x) is the strict order of the slices at x.
- (c) The directed graph of < has no cycle.
- (d) Any topological order sigma orders every vertical slice. sigma is not unique.

Boundary conventions:
- (e) OPEN projections are necessary. [0,1]^2 and [1,2]x[0,1] have identical slices at x=1 (control C1). Pairs whose open projections are disjoint or only touch are not oriented.
- (f) For polygons, at an endpoint of I_ij the weak inequality b_i <= a_j holds by continuity.

Proof of (a):
1. If the relative interiors of the slices met, the common point would lie in U_i ∩ U_j, which is inside int K_i ∩ int K_j. That contradicts disjoint interiors.
2. Both orders cannot hold at once.
3. The sets where each order holds are closed, disjoint, and cover the connected interval I_ij, so one of them is empty.

Proof of (c):
1. Take a minimal directed cycle, of length k >= 3. Length 2 is excluded by (a).
2. Let m be the cycle vertex with the smallest right endpoint r_m. Its neighbours are p<m<n.
3. l_p, l_n and l_m are all < r_m, and r_p, r_n >= r_m. So some x in (max l, r_m) has p, m and n all active.
4. By (b) and (a), p<n.
5. The shorter cycle p->n contradicts minimality.

Scope:
- The proof uses only three facts: slices are nondegenerate on open activity intervals, they are continuous, and they are disjoint where two sets are active.
- So it holds for any such positioned bands. This is BAND.
- It does not use the box, the unit side length, or n=17.

The transposed statement is PROVED by the reflection (x,y)->(y,x).

JOINT is REFUTED:
- Take the union relation: below-with-x-overlap together with left-with-y-overlap.
- In E1, 21 pairs overlap on both axes. Ten of them are of NW/SE type, which gives 2-cycles, for example (3,7) and (0,5).
- Minimal exact example C4: frame (3/5,4/5), centres (0,0) and (4/5,-3/5).

2. SEP-CONE (PROVED)
Statement:
- C_ij = {u : h_{K_i}(u) + h_{K_j}(-u) <= 0} is a closed, convex, nonzero, pointed cone.
- If the open x-projections overlap, C_ij avoids ±e_x and lies in one open half-circle. Then i<j iff u_y > 0 there.
- If the pair overlaps on both axes, C_ij lies in one open quadrant.

Proof:
1. C_ij = {h_{K_i-K_j} <= 0}, the sublevel set of a sublinear function.
2. It is nonzero by the separation theorem.
3. It is pointed because K_i-K_j has interior.
4. e_x in C_ij would mean r_i <= l_j.
5. If u_y > 0, then u.(x,b_i) <= u.(x,a_j) gives b_i <= a_j.

Consequence: the order bit is sign(n_y) of any valid branch of SHARED-ANGLE eq. (sat). The pairwise order is therefore a lossy rewriting of the 8-branch disjunction. E1 check: the normal signs agree on all 56 x-pairs and 51 y-pairs.

3. ORDER-TRANSFER, three named squares A, B, C (PROVED)
Hypotheses:
- x1 is in P_A ∩ P_B, and x2 is in P_B ∩ P_C.
- b_A(x1) <= a_B(x1) and b_B(x2) <= a_C(x2).

Conclusion, exactly one of:
- (i) P_A ∩ P_C is empty, so |x_A - x_C| >= (w_A + w_C)/2 >= 1.
- (ii) b_A <= a_C on the whole of P_A ∩ P_C, including lines where B is absent.

A vertical order observed anywhere therefore forces a horizontal separation.
Proof: (a) and (c).

4. CROSS-STACK (PROVED)
Setting: the packing lies in [0,L]^2.
- Bset: squares B with x1 in P_B and B<M.
- Cset: squares C with x2 in P_C and M<C.
- These orders may be inferred on any line.

Conclusion:
sum_B l_B(x1) + b_M(x2) - a_M(x1) + sum_C l_C(x2) <= L.

Proof: the B slices at x1 lie disjointly in [0, a_M(x1)], and the C slices at x2 lie disjointly in [b_M(x2), L].

Pose link: for an ATC near-axis M, b_M(x2) - a_M(x1) >= 1 - |x2-x1|/63. For a general unit square it is >= -1.

Binding case B1, B2 < M < C1, C2:
- The constraint reads 2 + 2 + (1 - small) <= L, which fails at every L <= V.
- Per-line sums give only 3 <= L. They miss staircase configurations.

5. Controls (COMPUTED_RIGOROUS)
C2, abstract data at L=V:
- Line x1: B1=[0,1], B2=[1,2], M=[2,3].
- Line x2: M=[0,1], C1=[1,2], C2=[2,3].
- Each line passes its length sum and positioned disjointness. The CROSS-STACK left side is 5 > V.
- No poses disjoint on both lines realise it, because CROSS-STACK follows from positioned pose-linked disjointness. Only length-only data or overlapping poses can realise it.

C3, a pair flip:
- The per-line sums pass, but constancy fails.
- For fixed poses, any order violation implies a pairwise overlap. So with fixed poses the rule is never stronger than pairwise overlap checks.

Every abstract 3-cycle needs a line where all three squares are active. Of the three witness points, the middle one lies in all three intervals.

E1 negative control, passed:
- Exact containment and 8-branch SAT on all 136 pairs.
- x-order: 56 pairs, 504 exact samples, acyclic. sigma = 2,6,9,11,12,13,3,15,16,4,5,8,0,7,1,10,14.
- y-order: 51 pairs, acyclic.
- The samples are sanity checks only; the proof is the theorem.

6. Comparison
BAND (PROVED): pairwise interior-disjoint positioned model pieces satisfy all of the above automatically.

ATC-CROSS/SAC17:
- By the 320 exact margins, V_i is disjoint from every full Q_j.
- So {V_i} ∪ {tilted Q_j} is pairwise disjoint, and core chords lie in V_i and H_i.
- Hence every order and cross-stack constraint holds on the SAC17 model data. The corner information cannot come from order.

COREBAR-CEILING:
- Conditions 2 and 3 make the same argument work, so the witness at 2337/500 passes on the model pieces.
- On its overlapping full squares, the order check is just overlap detection.
- Full-chord sums already reject that witness (CORE-BUDGET-SCOPE, pending).

Fixed-angle branch LP: every feasible point is a packing, so the cycle rule is implied and serves only as a pre-filter.

Acting before centres are fixed: with order bits and angle intervals, transfer propagation and cross-stack are valid angle-free cuts. Extracting exclusions from them would need an order census, which is forbidden and not proposed.

7. Replay
Command: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-06/order-research/order_check.py
Expected: ALL_EXPECTED.
sha256: checker 1669eb0b...4047; output 75cee87a...ca22.
Arithmetic is Fraction only, and no producer checker was imported.

8. Relevance
Validity: author-proved; audit pending. JOINT is refuted and the controls are rigorous.

Gain against ACCEPTED scopes: none as an exclusion. The bounds 461300/99853 < s_17 <= U are unchanged.
- Proved obstruction: by BAND, order holds on the model pieces of ATC-CROSS and COREBAR-CEILING.
- The pairwise order coarsens SHARED-ANGLE.
- The cycle rule is implied by the fixed-angle joint LP.
- Its only advantage is over length-only budgets.

Gap: a census-free consumer with angle intervals. None is known. The global order is proved, not missing.

Decision:
- Record SLICE-ORDER, SEP-CONE, ORDER-TRANSFER, CROSS-STACK and the JOINT refutation after audit, as a proof_ingredient plus method_obstruction record.
- STOP the slice-order family as an exclusion mechanism.
- Reopen only for a named angle-interval consumer in which pairwise contraction leaves either a projection-forced order-cyclic triangle or a CROSS-STACK staircase.

## Exact statements

- **SLICE-ORDER** [PROVED] (any finite interior-disjoint convex family, in particular admissible unit-square packings at any L): Let the K_i be compact convex sets with nonempty, pairwise disjoint interiors; boundary contact is allowed. Orient each pair whose OPEN x-projections overlap by vertical slice order. Then the orientation is constant on the whole overlap, the resulting digraph is acyclic, and any topological order restricts on every vertical line to the bottom-to-top order of the sets active there. The closed-projection version is false. The transposed statement holds separately.
  Replay: analytic proof; sanity check: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-06/order-research/order_check.py
- **SEP-CONE** [PROVED] (interior-disjoint convex pairs): The separating-direction set C_ij = {u : h_Ki(u) + h_Kj(-u) <= 0} is a closed, pointed, nonzero convex cone. If the open x-projections overlap, C_ij lies in one open half-plane, and i<j iff that half-plane is u_y>0; if both projections overlap, C_ij lies in one open quadrant. Hence the order bit equals sign(n_y) of any valid SHARED-ANGLE eight-branch normal.
  Replay: -
- **JOINT-REFUTED** [REFUTED] (actual admissible packings): Define the union relation (below with x-overlap, or left with y-overlap). It is not antisymmetric, so no single permutation refines both slice orders. Witnesses: E1 at L=V, with ten 2-cycles such as pairs (3,7) and (0,5); and the minimal example of frame (3/5,4/5) with centres (0,0) and (4/5,-3/5).
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-06/order-research/order_check.py
- **ORDER-TRANSFER** [PROVED] (admissible packings; open projections): For squares A, B, C with x1 in P_A∩P_B, x2 in P_B∩P_C, A below B at x1 and B below C at x2: either P_A∩P_C is empty, so that |x_A - x_C| >= (w_A + w_C)/2 >= 1, or A is below C on all of P_A∩P_C.
  Replay: -
- **CROSS-STACK** [PROVED] (admissible packings; the ATC corollary needs |tau_M| <= 1/64 and x1, x2 in M's open core projection): In [0,L]^2, with x1 and x2 in P_M, Bset below M and active at x1, and Cset above M and active at x2 (orders inferable on any line): sum over Bset of l_B(x1) + b_M(x2) - a_M(x1) + sum over Cset of l_C(x2) <= L. For an ATC near-axis M, b_M(x2) - a_M(x1) >= 1 - |x2 - x1|/63. The inequality is stronger than per-line length sums (control C2) and implied by positioned pose-linked per-line disjointness.
  Replay: -
- **BAND-OBSTRUCTION** [PROVED] (model pieces of ATC-CROSS (accepted-master-audited) and COREBAR-CEILING (accepted-master-audited)): Order, ORDER-TRANSFER and CROSS-STACK constraints hold automatically on any pairwise interior-disjoint positioned model pieces. In particular they hold on the ATC-CROSS/SAC17 pieces {V_i or H_i} ∪ {tilted Q_j} and on the COREBAR-CEILING pieces, by those accepted claims' exact margin conditions. They therefore cannot separate either accepted witness.
  Replay: -
- **E1-CONTROL** [COMPUTED_RIGOROUS] (E1 at L=11689/2500): The E1 rational packing at L=V is exactly admissible: containment, and 8-branch SAT on all 136 pairs. Its x-order (56 pairs) and y-order (51 pairs) are acyclic and constant at 9 exact samples per pair, and every separating normal sign agrees with the order bit.
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-06/order-research/order_check.py

## Remaining gap

No census-free consumer is known in which order bits act with angle intervals before centres are fixed. At fixed angles the exact joint branch LP already implies the order rule, and on the accepted witnesses' model pieces it holds automatically. The route is proposed STOP as an exclusion mechanism. The bounds 461300/99853 < s_17 <= U are unchanged, and a non-author audit of the proofs is pending.
