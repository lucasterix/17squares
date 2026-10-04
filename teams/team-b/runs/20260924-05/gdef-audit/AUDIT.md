# gdef-audit: non-author analytic audit of DEFICIT_SATURATION.tex

Queue task B-20260924-008 rev 1 (queue revision 11, master `e62f6ff`), Team B run
20260924-05, auditor `gdef-audit`. I did not write the draft (the master did) and I
did not write H16W.

- Object: `research/master/h16w-admission-20260924/DEFICIT_SATURATION.tex`. It was last
  changed in `e0e12a38` and is identical at `e62f6ff4` and at the launching Team B
  commit `206358c3`. SHA-256 of the committed bytes:
  `0541c8da6d0cdefe007a899fd38f3ff5f32d3e4e4a2087d09675a2b2c7ba3694`.
- Context read: REPORT.md, MASTER_ANALYSIS.md and TEAM_B_NEXT.md in the same directory,
  and H16W_lemmas/rules/results/limits.tex. H16 and H16W are accepted background and
  were not re-audited.
- Exact controls: `check_gdef.py` in this directory. It uses Python 3.12, stdlib
  Fractions only, and raises explicitly on every failure. Its inputs are read with
  `git show 206358c3:<path>`. Replay from the repository root with
  `python teams/team-b/runs/20260924-05/gdef-audit/check_gdef.py`. Expected last line:
  `GDEF AUDIT CHECKS PASS`. Log: `check_gdef.log`. Script SHA-256:
  `820fea85...28a5`. Randomised parts use a fixed seed and are sanity checks, not proofs.
- No external sources were used.

## Verdicts

| Item | Verdict |
|---|---|
| 1 Joint completion | SOUND. Pitfalls are shown by exact examples, and a repaired rule for anchor boxes (BA) is given. |
| 2 Equal-coordinate labels, offset order | SOUND |
| 3 Connectedness, closure directions | SOUND. The corollary needs a wording repair (W1). Addendum BJ: distinct labels lie in distinct squares. |
| 4 Line counts, exact saturation | SOUND. Addenda NE (intervals never empty) and LB (line bijection). |
| 5 True-angle quantifier | SOUND-WITH-REPAIR. The final paragraph is true but is not yet a usable rule. Repaired rule: E_r. |
| 6 Weighted line deficit | SOUND as stated. How to certify the weights e_a was missing (not theorem-strength); the proved lemma CAP supplies it. Pitfalls PB and DC are refuted exactly. |
| 7 Consistency with H16W and the witnesses | SOUND. Nothing contradicts it. The correspondence r = 1 = H16W needs S' for H16W's CL. The method limit is re-confirmed: both Z bodies are required. |

The draft contains no false statement. Every statement it makes is proved, with
correct quantifiers and closure directions. The repairs below concern statements the
pilot will need but the draft does not make (box anchors, variable anchors, weight
certificates, a usable angle rule), plus exact pitfalls.

## Constants and the grid model (checked; [1] and [9] in the log)

- Exact constants: A = 799/800, ell = 379/400 and delta = 411/2500. Also
  0 < delta < ell <= 1 and 0 < 5 - V < 1.
- The sets T_k have length delta, are ordered and are disjoint. The same holds for the B_k.
- T_k is contained in B_k, so every tight quadruple is also loose.
- Lemma 1's chord formula was checked exactly for rational rotations.
- For t > 0, the chord has length >= 1 exactly when |v| < ell(w)/2, because
  sin t cos t = (w^2-1)/2.
- A(w) and ell(w) are nonincreasing on [1, w1].
- The proof of Lemma 1 is correct. It needs the interval-hitting step, the facts that
  the chord lies in (0,V) and has length >= 1, and the loose hitting step.
- The word "increasing" in the definition of a quadruple may be read weakly or
  strictly, with the same result. The endpoint and gap conditions alone give
  x_k in T_k, hence gaps > ell - delta > 0.
- All proofs hold verbatim for any w1 in [1, w_T) whose constants satisfy (H)
  exactly. The draft instantiates w1 = 21/20.

## Item 1: joint completion (SOUND)

**The lemma is exact.** The conditions are: every offset lies in the open range;
equal indices have equal offsets; and for distinct indices, a larger index has a
strictly smaller offset. Each condition involves only pairs of points and a single
coordinate, and the indices are totally ordered. So a set that is pairwise
compatible is jointly compatible.

Completion works as follows. Fill each missing entry strictly between its specified
neighbours, or between a neighbour and the open end of the range. This is always
possible because the order is strict and the ranges are open. The two coordinates
are completed independently. For necessity: x_k lies in T_k, so s_k lies in Omega_x;
and x_{k+1} - x_k < ell gives s_{k+1} < s_k.

The randomised sanity check [2] completed 933 compatible sets into verified grids and
confirmed the offset description on 883 sampled quadruples.

**Scope: one family at a time.** Joint compatibility only makes sense inside one
family (TL, or its transpose LT). A TL anchor and an LT anchor lie in a common grid
only if both are points of that one family. The label of a point is determined by its
position within a family, because the T_k are disjoint and so are the B_m.

**Pitfall P1: independent compatibility is not joint compatibility.** This is an exact
example in an actual configuration, witness C: fourteen axis squares and three disks
at L = 23/5, in [0,V]^2, with O the union of the three disks. See [3b].

| Point | Coordinates | Location | TL label |
|---|---|---|---|
| P1 | (19/5, 14/5) | disk 1 | (4,3) |
| P3 | (19/5, 59/20) | disk 2 | (4,3) |
| P | (19/5, 15/4) | disk 3 | (4,4) |

- P is compatible with P1 (offsets 4/5 > 3/4), and P is compatible with P3.
- P1 and P3 are not compatible with each other: they are distinct points with the
  same label.
- P lies in O and in no narrow interior.

So "P is compatible with each of r anchors of O" does NOT put P into a narrow square.
The draft's hypothesis "jointly compatible" is necessary and correctly stated.

**Pitfall P2: boxes without a compatible selection.** Take x-offset boxes
[17/20, 22/25] with x-label 2 and [9/10, 19/20] with x-label 3. For target k = 1 the
naive interval (max of lower ends, b_x) = (9/10, 799/800) is nonempty. Yet no anchor
pair is compatible, since that needs s_2 > s_3 and 22/25 < 9/10. See [7].

**Repair BA (anchor boxes; proved).**

Setting:
- Let B^a, for a = 1..r, be closed offset boxes contained in Omega_x x Omega_y.
- Their labels lambda_a are pairwise distinct, and Pi_{lambda_a}(B^a) is contained in O.
- Let C be the set of selections c in prod B^a whose points are jointly compatible.
- For a label mu that is not one of the lambda_a, let R_mu be the set of label-mu
  points that are jointly compatible with Pi(c) for some c in C.

Claim: R_mu is convex, and it lies in one narrow interior, with its closure in the
closed square.

Proof:
1. In offset coordinates, let K be the set of pairs (c, o) that satisfy every
   compatibility relation. K is an intersection of boxes, open ranges and finitely
   many linear strict inequalities and equalities, so it is convex.
2. R_mu is a translate of the projection of K, so it is convex and hence connected.
3. Every point of R_mu has label mu, which differs from every lambda_a. So each such
   point differs from the anchors, and the anchors differ from each other.
4. Apply S' (item 3).

Explicit form. The coordinates separate, so R_mu is a product of two intervals. Group
the anchors by x-index. Anchors with equal index must share their x-offset, so the
group box [p_g, q_g] is the intersection of their x-projections. Suppose C is
nonempty and the target index k is not an anchor index. Then the x-interval is
exactly

(max(a_x, max over k_g > k of p_g), min(b_x, min over k_g < k of q_g)),

and it is nonempty.

- Necessity: every selected offset with a larger index is at least its p_g and is
  strictly below s.
- Sufficiency: take a feasible chain w from C. Use the greedy values: p_g raised by
  steps of size eps below s, and q_g lowered by steps of size eps above s. For eps
  smaller than the gaps of w, these values stay at or below w_g (respectively at or
  above w_g), and therefore stay inside the boxes.
- The y-coordinate is handled in the same way.
- If k equals the index of a group g0, intersect the interval above with [p_g0, q_g0].

Sanity check [12]: 1920 feasible chains; 13527 targets were each realised by an
explicit compatible selection.

With C = ∅ the formula is unsupported (P2). A certificate must therefore check
C ≠ ∅ exactly. This is a finite 1D chain test per coordinate. For r = 1 and a
single-point box, BA reduces to H16W's CL; equality was checked in 4500 cases [5].

## Item 2: equal-coordinate labels and the offset order (SOUND)

- **Equal indices** force equal coordinates. So two distinct points with the same
  label are never compatible (P1 above). A point cannot carry two x-labels, because
  the T_k are disjoint.
- **Distinct indices with equal offsets** are incompatible. A gap of exactly ell is not
  less than ell; similarly exactly 1 in the loose coordinate.
- **Anchors sharing an x-coordinate.** Anchors with the same k and the same offset but
  different m are allowed. The explicit rectangle excludes k in {k_a}. So a target at
  an anchor's index is not covered by the fixed-anchor formula, and correctly so: with
  a fixed anchor it would degenerate to a segment.
- **Box anchors at a shared index** are covered by BA and S'. With variable anchors,
  the target at the shared index ranges over the box, as in H16W CL with k' = k.
- **Direction of the formula.** I_k uses the maximum of the offsets of larger indices
  as its lower end and the minimum of the offsets of smaller indices as its upper end.
  This is the correct direction, and it was checked against H16W CL [5].

## Item 3: connectedness and closure (SOUND)

**The draft's connectedness argument is correct.** Each P in R uses its own grid.
Only the fact that P lies in *some* narrow interior is transferred. The interiors are
pairwise disjoint open sets, so a connected R covered by them meets only one of them.

**Closure directions.**
- The valid step is R ⊆ int N ⟹ cl R ⊆ N.
- Closure points are not grid-compatible. They must not be used as anchors or as
  targets.
- Anchors must lie in the open set O. A catch box must be closed and contained in O,
  so that its corners are in O.
- O ∩ N = ∅ follows from O ∩ int N = ∅ because O is open.
- cl R never contains an anchor, because the x-labels differ.

**S' (variable anchors; proved).** Let R be connected, and suppose that every P in R
lies in some grid g_P that contains r distinct points of O, all different from P. Then
R lies in one narrow interior and cl R lies in the closed square.

Proof: Pick one point of g_P in each narrow interior (Lemma 1). These 16 - r points are
distinct and are not in O. Together with the r points of O they exhaust g_P. P is not
one of the O-points, so P is one of the picked points. Conclude by connectedness.

The draft's theorem is the special case of fixed anchors. H16W's CL, with its box and
its same-index case, is S' with an anchor that depends on P. So "r = 1 is H16W"
holds exactly when S' is used.

**BJ (bijection addendum; proved).** If a grid contains r points of O, then each
narrow interior contains exactly one of its other 16 - r points. Reason: each
interior contains at least one, the points picked from different interiors are
distinct, and there are exactly 16 - r such points available.

Consequence: for one fixed set of jointly compatible point anchors, explicit
rectangles with different labels lie in pairwise DISTINCT narrow squares. Given two
labels, choose one point in each rectangle so that both are compatible with each
other and with the anchors:
- if no anchor index lies between k and k', then I_k = I_{k'}, and one can take s > s';
- otherwise every choice is correctly ordered.

Verified exactly: witness C has 6 rectangles in 6 distinct squares, and a completed
grid meets each of the 14 interiors exactly once [3c]. Witness A minus Q has
4 rectangles in 4 distinct squares [4c].

**Wording repair W1.** The corollary's phrase "force every nonempty compatible
rectangle ... into one narrow square" must be read as "each into a single narrow
square". Rectangles of different labels built from the same anchors never share a
square. As a consequence, combined-point chains (item 5) need rectangles from
different anchor sets, or full-line rectangles, joined by nonempty open overlaps.

## Item 4: line counts and exact saturation (SOUND)

Every inequality was checked:
- n <= 4, because five disjoint open chords of length >= 1 do not fit in (0, V) with V < 5.
- The sum of n(x_k) over the quadruple is at least 16 - r, because each narrow window
  contains an entry (proof of Lemma 1).
- Hence the sum of (4 - n(x_k)) is at most r.

Suppose the given lines have total certified deficit Σe_a. Extend the given lines,
together with any further compatible line at an unused label, to one quadruple. Then
any such further line satisfies 4 - n <= r - Σe_a. If Σe_a > r, this is a
contradiction. If Σe_a = r, every further line has n = 4. Distinct compatible lines
have distinct labels, so there are at most four.

For a full line: e_i >= i-1 and f_i <= V-4+i, so e_i <= V-5+i and f_i >= i, and the
i-th chord contains B_i. If an interval I of lines is full, then I x B_i lies in one
interior.

**NE (proved).** For jointly compatible point anchors, the explicit intervals I_k and
J_m are never empty. The anchor offsets strictly decrease with the index and lie in
the open ranges. So the nearest smaller index has a larger offset than the nearest
larger index. Sanity check: 10949 cases, including shared-index anchor sets [6]. The
draft's "if both intervals are nonempty" is therefore vacuous for point anchors. For
boxes it is not vacuous; see BA.

**LB (line bijection; proved).** If Σ_k (4 - n(x_k)) = r, then the sum of n(x_k) is
exactly 16 - r. So each narrow window contains exactly one entry of that quadruple.

**Exact saturated instances.**

| Instance | Deficit lines | Conclusion checked |
|---|---|---|
| Witness C, r = 2 [3d] | x = 19/5 has n = 2 = cap, deficit 2 = r | Every compatible line at k = 1..3 is full; the I x B_m rectangles lie in single squares |
| A minus Q, r = 2 [4c] | 9/5 (k = 2) and 369/100 (k = 4) each have n = 3 | Lines at k = 1 and k = 3 are full, and the explicit point rectangles lie inside the full-line rectangles |

Here "A minus Q" is witness A with the square centred at (417/100, 417/100) moved into O.

## Item 5: true-angle quantifier (SOUND-WITH-REPAIR)

The draft uses actual orientations everywhere. Lemma 1 and n(ξ) use each square's own
width and centre, and a uniform bound comes from monotonicity. The final paragraph
correctly evaluates q at the true normals and asserts nothing about hypothetical
angles. However, it does not say how rectangles come to share a square, and it does
not say how the unknown angle is to be quantified. Repaired statement:

**E_r (proved).**

Hypotheses:
- Let R^1..R^n be open sets, each proved (by DS, S', BA, the explicit rectangles or
  full lines) to lie in a single narrow interior.
- Each R^t with t >= 2 meets some earlier R^{t'}. Open overlap is required; touching
  closures is not enough (two adjacent squares).
- Let t_1 = arcsin(w1/sqrt2) - pi/4. Equivalently, bound |tan(theta/2)| by a rational
  h1 < sqrt2 - 1 with w(h1) >= w1, for example 25677/10^6.
- Finitely many closed angle intervals H_nu cover [-t_1, t_1].
- For each nu there are closure points P_nu, P'_nu of the union of the R^t with
  q_theta = (P_nu·u_theta)u_theta + (P'_nu·u'_theta)u'_theta in O for every theta in H_nu.

Conclusion: the configuration does not exist.

Proof:
1. All the R^t lie in one interior int N, by induction, since the interiors are disjoint.
2. The representative theta_N in (-pi/4, pi/4] satisfies |theta_N| <= t_1, because the
   width is increasing in |theta|.
3. theta_N lies in some H_nu, and q_{theta_N} lies in N, since its normal coordinates
   lie in N's unit intervals.
4. N ∩ O = ∅, which contradicts q_{theta_N} ∈ O.

Notes:
- A quarter-turn relabelling swaps the roles of P and P' [8], so pairs may be used in
  both orders.
- Over a parameter cell, the rectangles and the membership q ∈ O must hold for EVERY
  parameter in the cell. This includes the unknown centres and angles of Z1 and Z2 and
  the centre of D.
- By BJ, a single anchor set gives no chain; different anchor sets or full-line
  rectangles are needed.
- Convexity of N gives an equivalent form: the bounding box, rotated by the true
  angle, of the closure of the union lies in N.

## Item 6: weighted line-deficit statement (SOUND; certificate supplied)

The theorem takes the bounds n(ξ_a) <= 4 - e_a as hypotheses and follows from them
(item 4). It does not say how e_a is certified.

**CAP (capacity certificate; proved).** Let G(ξ) = (0,V) minus {y : (ξ,y) ∈ O}. Then

n(ξ) <= cap(ξ) = Σ over components K of G(ξ) of floor(|K|).

So e = 4 - cap is a valid weight.

Proof: each long chord is an open interval of length >= 1, disjoint from O and from
the other long chords. It is connected, so it lies in a single component K. At most
floor(|K|) disjoint intervals of length >= 1 fit in K.

CAP is monotone under removing more ordinates. It contains both H16W forcing
conditions:
- A chord of O longer than V - 4 gives cap <= 3.
- A chord of O meeting some B_m also gives cap <= 3. For y in (0,V),
  floor(y) + floor(V-y) = 3 exactly when y lies in the union of the B_m. Write
  y = j + f; the sum is 3 iff f > V - 4. Checked on 46755 ordinates [10].
- A chord of O longer than V - 3 gives cap <= 2, that is, weight 2.

In witness C, cap(19/5) = 2 = n [3d].

**PB (separate budgets; exact counterexample).** The TL point budget, the LT point
budget, the vertical-line budget and the horizontal-line budget are four separate
inequalities, each <= r. None of them may be added to another.

In witness C (r = 2), which is an actual configuration satisfying the hypotheses:
- the vertical line 19/5 has deficit 2;
- the horizontal tight line 15/4 (in T_4) has n' = 3, so deficit 1;
- a pooled sum would be 3 > 2 [3d].

**DC (no double counting; exact counterexample).** A point anchor at label (k,m)
certifies deficit >= 1 on its own line x_k, by CAP or by the full-line argument. That
deficit is the same unit, not an additional one.

In A minus Q (r = 2), which is an actual configuration:
- P1 = (9/5, 9/5) lies in O, on a line with n = 3 (deficit exactly 1);
- P3 = (369/100, 37/10) lies in int Q with label (4,4), and is jointly compatible with P1;
- counting "P1 plus its line" as 1 + 1 = r would force P3 into a narrow square, but
  P3 lies in O [4b].

Mixed use is valid only by converting anchors to line deficits on DISTINCT labelled
lines, or by using the point budget alone.

## Item 7: consistency (SOUND)

**r = 1.**
- Lemma 1 is H16W's P.
- The joint-compatibility lemma is comp, extended to sets.
- The deficit is G.
- Point saturation is CL for single-point boxes with k' ≠ k and m' ≠ m (equal [5]);
  CL for boxes and same-index targets needs S' or BA.
- The line theorem is W(ii)-(iv) together with FLL; CAP contains V1 and V2.

**Witnesses.**

| Witness | r | O meets | Consequence |
|---|---|---|---|
| A (15 squares + 2 disks, 467/100) [4a] | 1 | label (2,2) only, both families | at most 1 point of O per grid |
| B (15 squares + 2 disks, 467/100) [4a] | 1 | label (4,4) only, both families | at most 1 point of O per grid |
| C (14 squares + 3 disks, 23/5) [3a] | 2 | labels (4,3) and (4,4) only | no three compatible points in O |
| A minus Q [4] | 2 | labels (2,2) and (4,4) | at most 2 points of O per grid |

The saturation and line conclusions hold exactly on C and on A minus Q.

**Method limit re-confirmed.** Witness C satisfies every r = 2 rule with both Z_j
replaced by their inscribed disks. Witness A does the same with Z1 taken as one of its
axis squares and Z2 replaced by a disk. So no r = 2 exclusion can succeed unless it
uses the square bodies of both Z1 and Z2. This agrees with TEAM_B_NEXT.

**E1V.** 7 of its 17 squares have width > 21/20. This is at least 4, so E1V does not
contradict the r = 2 target [11].

**Scope.** If the r = 2 target were ever proved at 21/20, it would give tau_4 > t(21/20)
at L <= V. That would empty C14, because there tau_4 <= 1/64 rad. The target is
unverified; this audit gives no evidence for or against it.

## Wording repairs to the draft (not errors)

- **W1:** see item 3.
- **W2:** state in the corollary that D and int Z_j are disjoint from the narrow
  interiors. Containment in [0,V]^2 and D ∩ int Z_j = ∅ are needed only by later
  exclusion rules.
- **W3:** "if both intervals are nonempty" is vacuous for point anchors (NE).
- **W4:** replace the final paragraph by E_r.
- **W5:** say "grid" means one family, and that the transposed statements carry
  separate budgets (PB).

## Remaining gap and route status

The draft proves necessary conditions only. The theorem-strength missing part is the
existence of certified anchors or deficit lines, uniform over parameter cells, for
every configuration of 14 narrow squares plus Z1, Z2 and D (an 8-D parameter space).
The draft and TEAM_B_NEXT both acknowledge this. If a bounded pilot finds cells in
which no anchor, line or chain certificate can exist, this should be recorded as a
blocked sub-route, not as near-completion.

The lemmas S', BA, BJ, LB, NE, CAP and E_r are proved in this audit but were authored
by me. They need master inspection, or another non-author check, before any certified
exclusion depends on them.

## May the r = 2 pilot proceed?

Yes, as a bounded mechanism pilot, not as a global cover.

**It may rely on** the draft's:
- Lemma 1;
- the joint-compatibility lemma, one family at a time;
- the Deficit-and-saturation theorem with fixed jointly compatible anchors;
- the explicit rectangles;
- the Line-deficit theorem with externally certified weights;
- full-line containment of B_i.

Subject to the non-author check just noted, it may also use S', BA (only after an
exact C ≠ ∅ check), BJ, NE, LB, CAP as the weight certificate, and E_r as the only
form of the combined-point rule.

**It must not:**
- treat individually compatible anchors as joint (P1);
- use box formulas without a compatible selection (P2);
- pool the TL/LT or vertical/horizontal budgets (PB);
- count an anchor and its own line twice (DC);
- chain rectangles through touching closures, or through different labels of one
  anchor set;
- use closure points as anchors;
- evaluate q at any angle other than one covered by a complete cover of [-t_1, t_1];
- replace Z1 or Z2 by an inscribed disk.

**Suggested first step:** a float falsification search for 14 narrow squares + 2
arbitrary squares + a disk at L <= V. An exactly admitted configuration would refute
the r = 2 target and block the route. Witness C and A minus Q in `check_gdef.py` can
serve as ready exact lower-cardinality anchor and line controls.
