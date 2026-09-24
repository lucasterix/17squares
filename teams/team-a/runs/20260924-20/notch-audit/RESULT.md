<!-- Materialized by the Team A spawner from the worker's structured final output (wf_8e2f0dc2-769). -->

# Result: notch-audit (non-author audit of the master's NOTCH / CENTRE-STARS / CENTRE-STAR-CEILING)

Overall: **SOUND. All three objects hold up: the NOTCH theorems (Theorem 1 iff criterion, Theorem 2 gap budget, the wall lemma and the uniform cylinder), the analytic CENTRE-STARS theorem, and the CENTRE-STAR-CEILING witness. Every proof was re-derived and every number checked with my own exact code. Only editorial repairs E1-E4 are needed. I also proved two optional strengthenings, S1 (positive rectangle sizes suffice) and S2 (count threshold of height 4809/5000 at V), filed as candidate TEAM-A-R20-NOTCH-CORNER. Relevance is separate: no scalar-bound change (461300/99853 < s_17 <= U) and zero demonstrated coverage gain against accepted scopes. The next action is to release notch-consumer.**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** non-author analytic audit delivered. It covers the NOTCH theorems (the Theorem 1 iff criterion, the Theorem 2 gap budget, the wall lemma and the uniform three-square cylinder), the analytic CENTRE-STARS theorem, and the CENTRE-STAR-CEILING witness at 46743/10000. All are SOUND, with editorial repairs E1-E4 only.
- **Auditor's own strengthenings (candidate TEAM-A-R20-NOTCH-CORNER, proved, not yet independently checked):**
  - **S1:** finite rectangles of ANY positive size give exactly the infinite-notch criterion; only the corner wedges matter. This removes the w, h >= 1/sqrt2 size premise, which is relevant to the master's A25 raw-XR size guard.
  - **S2:** a count threshold of height 4809/5000 at V.
- **Gain against the ACCEPTED scopes:** none. There is no scalar-bound change and no demonstrated coverage gain. CENTRE-STAR-CEILING is a ceiling for its combined relaxation only.
- **Proposed decision:** hand everything to the master for admission. S1/S2 need a separate non-author check before any use; the master decides.

## Verdicts

- **1. NOTCH Theorem 1: exact iff criterion (finite vs infinite notch, boundary contacts, triangular-cap necessity and sufficiency, segment dual with endpoint cases)**: SOUND. Every step re-derived. (1) Avoiding the rectangles is equivalent to the left part of the square lying in the closed strip. (2) The cap is triangular exactly when the frame is feasible: a non-triangular cut, or an axis frame, has chord >= 1 > a+b. (3) Inequality (2) forces T < cs. (4) Segment dual: the variational inequality holds at clamped endpoints too, and formula (3) holds only in the interior case. Exact tests: 143528 SAT checks over 718 instances with 0 mismatches, all 17963 non-triangular instances infeasible, and a sharp double contact with SAT margin exactly 0. The hypothesis d < 1/2 is shown essential. Strengthening S1 (PROVED): any positive rectangle widths and heights suffice; only the corner wedges matter. Note: None needed for soundness. Optional: adopt S1 (positive sizes). Editorial E3: only the exclusion direction transfers to the squares that contain the rectangles.
- **2. Uniform three-square cylinder: six-coordinate centre box with all angles free, forced-core containment, exact pair controls**: SOUND. Wall lemma re-derived. Core half-side is >= 2500/5001 for every orientation. Both forced rectangles lie inside the core for every centre in the box (worst slack 0.4998). Notch hypotheses hold uniformly, and M is monotone in a, b and d, so the t=1/4 certificate bounds the whole box: 159^2+121^2 = 39922 < 40000. Sharper exact bound: M^2 <= 121695624801/488324000000. Pair controls are exact and positive, with margins 120498789/5e9, 1671069/1.7e10 and a vertical gap of 562672101/1e9, all inside [0,46743/10000]^2. Note: None.
- **3. Collective gap budget (Theorem 2) and its four-rectangle counting consequence**: SOUND. Checked: no centre can sit at a rectangle height; the identity behind 2d >= w - g(w^2-1) holds exactly; the concave bound gives g >= sqrt2 - 2d; at most one centre per gap is strict and needs G < sqrt3/2; and V - 4 sigma = 3693/5000 < 3/4. The common-edge and width premises are real and are not supplied by any theorem. Under S1 they reduce to positive surviving width after truncating to X = min(right edges). S2 (PROVED): t <= 1 whenever (G+2)^2 <= 8, i.e. heights >= 4809/5000 at V; with sigma-cores the unique centre has d > 0.3378. E1V passes every applicable instance: 17 notch checks, 26 chains and 8 centres. Note: No theorem yet makes stacked forced cores available in residual classes such as k=7. E4: the registry summary should state the vertical range of the strip.
- **4a. Old bottom-wall cylinder (joint witness centres 9 and 13, rho=1e-4)**: SOUND. Exact squared margin 1176426256717319349165588927663/3907833722990892250000000000000000, identical to the author's value. I also gave my own analytic certificate that star 10 is impossible, using the top wall and the incircle of square 7 (margin about 1.645e-3). Note: None.
- **4b. CENTRE-STARS theorem (analytic) and the 'not a full solver' wording**: SOUND. Re-derived the equality lines (10), the completeness argument over boundary points, the line/circle formula (11), the seven-neighbour bound (corner values 2-sqrt2, 3/4 and (2+sqrt2)/4) and the arc formula (12). No text presents the projection as a full packing solver. The brief software check of centre_stars.py, run on a copy and disclosed, found 0 disagreements in 599 differential cases; this is not a software admission. Note: Software admission of centre_stars.py remains pending. E1: missing backslashes before quad/qquad in the TeX.
- **4c. CENTRE-STAR-CEILING witness at 46743/10000 (all old predicates, 272 circle constraints, uniform notch contradiction)**: SOUND. Checked with my own exact code: containment, 320 bars, 21 tilted pairs, 45 S1, 70 S2, the width and rank screens, 136 orientation-distance rows and 272 square/incircle rows all pass with positive minima; there are exactly 10 full-square overlaps; and L < 4.6755 < U. Centres 1, 15 and 7 lie in the boxes (4), so Corollary 4 excludes every orientation. The direct notch check on the actual squares 1 and 15 gives M^2 about 0.24861 < 1/4. No LP was run. Note: This is a ceiling for that combined relaxation only; it gives no global coverage.

## Report

notch-audit: NON-AUTHOR analytic audit of NOTCH (NOTCH_AND_CENTRES.tex) and its exact applications
Team A run 20260924-20, task A-20260924-017 revision 1 (queue revision 24, origin/main ea72fa9).
The worker notch-audit is not an author of any audited file. The harness refused a REPORT.md write, so this
report is REPORT.txt. Labels (WORKER_RULES): PROVED, COMPUTED_RIGOROUS, COMPUTED, HEURISTIC, CONDITIONAL.

==========================================================================================================
0. OBJECT, PINS, DEPENDENCY STATUS, DISCLOSURE
==========================================================================================================
Object: research/master/centre-stars-20260924/ at ea72fa9, read with `git show ea72fa9:<path>`. My checker
re-verifies all 17 MANIFEST sha256 values; all match. Key hashes: NOTCH_AND_CENTRES.tex 9bd57ad8...,
RELAXATION_WITNESS_SIMPLE.json fb26342a..., check.py 5d343d8a..., centre_stars.py 7e855f9e....

Dependency status (control/claims.json at ea72fa9, the only status source used here):
- NOTCH: master-proof-audit-pending. This is the object. Its dependencies are [].
- CENTRE-STARS: master-proof-audit-pending. This is the object.
- CENTRE-STAR-CEILING: master-proof-audit-pending. This is the object. Its dependencies are [E1].
- E1: inherited-exact, used through E1V = research/master/spatial-structure-20260924/inputs/e1v.json. That is
  an exact rational admissible packing at L = V = 11689/2500; I re-verified it exactly (section 2).
- EXT461: accepted-master-audited. Together with E1 it gives the bounds 461300/99853 < s_17 <= U.
- WALL-ADAPTIVE-CORE: accepted-master-audited. It is the same lemma as the object's Lemma 3, which the
  object re-proves. I re-derived it too.
- JOINT-CEILING: accepted-master-audited. Its TeX (joint-model-20260924/JOINT_CEILING.tex) is where I took
  the definitions of the "old-model predicates" items 1-6 and (7). Its witness WITNESS_SIMPLE.json has
  sha256 1436aff5..., which matches.
- Comparison only: ROTATION-ARC and FREE-SQUARE-Q4, both accepted-master-audited.

Disclosure: I read check.py for information only and did NOT import or execute it. Every verdict rests on
the derivations below and on my own exact code, audit_notch.py. That code uses Fraction and integers only
and reads its inputs by `git show`. Its geometry is written independently: a vertex separating-axis test over
all four edge normals, a clamped segment projection, and interval (box) monotonicity. For the
lower-priority software item only, I ran a COPY of centre_stars.py from the scratchpad, as information. I did
NOT run compare_notch.py or discover_once.py, because both write into the master directory. No LP was run.
No TeX engine and no Lean were used. The TeX was checked structurally: braces are 138/138, begin/end pairs
match, and every \ref resolves.

Conventions audited. Squares and rectangles are closed. Disjoint means disjoint interiors, so boundary contact
is allowed. An orientation is (c,s) = (cos t, sin t) with t in [0, pi/2]. A quarter turn does not change a
square.

==========================================================================================================
1. ITEM VERDICTS WITH DERIVATIONS
==========================================================================================================
ITEM 1  NOTCH Theorem 1 (the exact iff criterion). SOUND (PROVED), with one optional strengthening S1.
Setup. Translate so that X = 0 and the centre is p = (d,0). Then the gap is [-b,a], with 0 < d < 1/2, a,b >= 0
and a+b < 1.
(1a) Left part in the strip. Every point q of S satisfies |q-p| <= 1/sqrt2. Equality holds only at vertices.
  So a point with q_x < 0 and q_y > a satisfies -w_+ < q_x < 0 and a < q_y < a+h_+. For the second bound:
  q_y = 1/sqrt2 would force q to be the vertex directly above p, and then q_x = d > 0. Hence q lies in int R_+.
  Since S = cl(int S), the interiors meet. The converse is immediate. Thus avoiding both rectangles is
  equivalent to S cap {x<0} lying in the closed strip -b <= y <= a. I re-derived this; it is correct.
(1b) Triangular cap. The leftmost vertex is (-(c+s)/2, (c-s)/2). Its neighbours lie at horizontal distances
  c (top vertex) and s (bottom vertex). The intrusion depth is T = (c+s)/2 - d, which is > 0.
  - NECESSITY. Suppose c = 0 or s = 0. The chord at x = 0 has length 1. Suppose instead T >= min(c,s), say
    c >= s. Then T < (c+s)/2 <= c, so the cut lies between the bottom and top vertices. It meets the two edges
    of direction (c,s), and the chord has length 1/c >= 1. The symmetric case gives 1/s. Either way the chord
    is longer than a+b, so it cannot lie in the strip.
  - Endpoints. I re-derived the cut endpoints 1/(2c) - d s/c and -1/(2s) + d c/s. Containment in [-b,a] is
    exactly (2): a c + d s >= 1/2 and d c + b s >= 1/2.
  - SUFFICIENCY. (2) forces c,s > 0, because d < 1/2. Divide the two inequalities of (2) by c and s and add.
    Using c^2+s^2 = 1 this gives T/(cs) <= a+b < 1, so T < cs <= min(c,s). The cap is then triangular. Its
    highest and lowest points are the two cut endpoints, so the cap lies in the strip.
  Exact test (COMPUTED_RIGOROUS; evidence only, the proof is analytic): 143528 exact SAT checks over 718
  (a,b,d) instances. These are a grid plus 400 seeded random instances, with 55 grid frames and 40 random
  rational frames. Rectangle sizes were 17/24 (> 1/sqrt2), 1, 5, and the tiny 1/100, in symmetric and
  asymmetric combinations. There are 0 mismatches between "SAT-disjoint from both rectangles" and (2). All
  17963 non-triangular frame instances are infeasible. Every frame satisfying (2) has T < cs.
(1c) Segment dual and endpoint cases.
  - Direction =>. For every unit vector u and every z in [v,w], min(v.u, w.u) <= z.u <= |z|. So (2) implies
    M >= 1/2.
  - Direction <=. Let z be the nearest point of the segment to 0. It is nonzero (one coordinate is at least
    t d or equals d) and it has nonnegative coordinates. The variational inequalities (v-z).z >= 0 and
    (w-z).z >= 0 hold also at a clamped endpoint, where one of them is trivially 0. So u = z/|z| satisfies
    (2) with slack M - 1/2.
  - When M >= 1/2, the orientation u is automatically non-axial, because v.u >= M forces a nonzero component
    of u.
  - Formula (3) is the distance to the LINE through v and w. It equals M only when 0 < t_* < 1. Otherwise
    it is a lower bound for M, so it is sufficient for feasibility but not necessary. The object says the
    endpoint cases are essential, which is correct.
  - Exact checks: 105 interior cases and 213 endpoint cases reproduce (3) and t_*. In all 85 feasible
    instances, v.z >= |z|^2 and w.z >= |z|^2 hold exactly. In 47 instances an explicit rational frame near
    z/|z| is exact-SAT verified against rectangles of size 17/24 and 1/100. The eight (a,b,d) controls in
    NOTCH_SOLVER_COMPARISON.json give the same verdicts under my own criterion (information only).
(1d) Boundary contacts. The criterion is weak (M >= 1/2), and equality in (2) is contact.
  - Sharp control a = 7/30, b = 23/80, d = 9/20: t_* = 9/13, z = (3/10, 2/5), M^2 = 1/4. The frame (3/5,4/5)
    has SAT margin exactly 0 against both unit obstacles (a double contact), and d -/+ 1/1000 flips the
    verdict.
  - The case a = 0 or b = 0 is covered by the grid.
  - The hypothesis d < 1/2 is essential. At d = 1/2 with a = b = 0 we get M < 1/2, yet the axis-parallel
    square fits (exact).
(1e) Finite rectangles versus an infinite notch; strengthening S1 (PROVED; auditor's addition, not needed for
  soundness). The size hypothesis w_+-, h_+- >= 1/sqrt2 can be replaced by w_+-, h_+- > 0.
  - Proof of necessity. The point (X,y) is at distance d < 1/2 from the centre, so it lies in the open
    incircle and hence in int S. Suppose the chord S cap {x = X} contained a point (X,y1) with y1 > Y_+.
    Every point of the segment from (X,y) up to (X,y1), excluding (X,y1), lies in int S. In particular
    (X, Y_+ + delta) is in int S for small delta > 0.
  - Since int S is open, (X - eta, Y_+ + delta) is in int S for small eta > 0. That point lies in int R_+
    once eta < w_+ and delta < h_+, a contradiction. So the chord at x = X lies in [Y_-, Y_+].
  - By (1b), the chord has length >= 1 unless the cap is triangular. If it is triangular, its endpoints are
    the two cut endpoints, so (2) holds.
  - Sufficiency. (2) places the whole left part in the strip, and that avoids any rectangles lying in
    {x <= X} above Y_+ or below Y_-.
  - The necessity direction needs only interior "corner wedges" (X-eta, X) x (Y_+, Y_+ + eta) and
    (X-eta, X) x (Y_- - eta, Y_-). Two forced rectangles with different right edges may therefore be cut to
    X = min(right edges), which is the best choice because M increases with d. The only condition is that
    each surviving width is positive, i.e. the two x-projections overlap.
  - Evidence: the exact tests with 1/100 sizes above (0 mismatches). Answer to the brief: finite rectangles of
    ANY positive size give exactly the infinite-notch criterion. The corners are what matter.

ITEM 2  Uniform three-square application (Lemma 3, Corollary 4 and the controls). SOUND (PROVED, and every
  number checked exactly).
- Lemma 3. Write w = |cos| + |sin|. The wall gives w/2 <= x <= H. The concentric axis square of side 1/w has
  support w/(2w) = 1/2 on each unit edge normal, so it lies in S. Since 1/(2H) <= 1/w, the smaller square
  also lies in S. Interiors are contained in interiors.
- Forced-core containment over the whole six-dimensional centre box.
  - For x <= H = 5001/10000 the core half-side is at least k = 2500/5001 > 0.4999, for every orientation of
    the wall square.
  - [lo - k, hi + k] can shrink as the centre moves over its box, but it always contains
    [hi - k, lo + k] ⊇ R. I checked this exactly for both coordinates of R_+ and R_-. The worst slack is
    0.4998 < 2500/5001, as stated.
  - All widths and heights exceed 3/4.
- Uniform notch hypotheses on the middle box:
  - d in [2141/5000, 857/2000], inside (0, 1/2).
  - a in [757/2500, 3031/10000] and b in [1301/5000, 521/2000], both nonnegative.
  - a + b = 5633/10000 < 1, constant, since Y_+ and Y_- are fixed.
- Certificate. Each coordinate of t v + (1-t) w is nondecreasing in a, b and d, so M is monotone. Hence
  t = 1/4 at (a_max, b_max, d_max) bounds the whole box: coefficients 7943/20000 <= 159/400 and 121/400;
  then 159^2 + 121^2 = 39922 < 40000.
  - My sharper exact bound: sup over the box of M^2 <= 121695624801/488324000000 ≈ 0.249211, a margin of
    about 7.9e-4. The corner (a_max, b_max) is not attainable, so this is an upper bound.
- The angles of all three squares are free. The only other hypothesis is that the two wall squares lie in
  x >= 0. Since the corollary uses only that wall, it is invariant under vertical translation.
- Exact positive controls. With the witness centres (6) at L = 46743/10000:
  - Pair (7,1) with frame (3/5,4/5) has SAT margin 120498789/5000000000.
  - Pair (7,15) with frame (15/17,8/17) has SAT margin 1671069/17000000000. This is thin but exact and
    positive.
  - Pair (1,15), both axis-parallel, has vertical gap 562672101/1000000000.
  - All six squares are contained in [0,L]^2.
  - So each pair is separately feasible while the triple is not. The claim of a genuinely simultaneous
    obstruction is CONFIRMED.

ITEM 3  Collective gap budget (Theorem 2) and the four-rectangle consequence. SOUND (PROVED). Premise audit
  below; strengthening S2.
- No centre at a height occupied by a rectangle. The open incircle reaches x = X - eta at that height, which
  is inside the rectangle. This needs only a positive width, and it covers the closed height range.
- Per gap. Apply Theorem 1 with a, b > 0 and g = a + b <= G < 1. Divide the two inequalities of (2) by c and
  s and add. This gives the exact identity
    (ac+ds-1/2)/c + (dc+bs-1/2)/s = g - (w-2d)/(2cs),  with 2cs = w^2 - 1.
  I checked it on rational frames. It yields 2d >= w - g(w^2-1). The right side is concave in w, so its
  minimum on [1, sqrt2] is min(1, sqrt2 - g). Since 2d < 1, g >= sqrt2 - 2d > sqrt2 - 1.
- Uniqueness within each gap. Two centres in one gap have |dx| < 1/2 and |dy| < g < sqrt3/2, both strictly.
  So their distance is < 1, which contradicts disjoint open incircles. The claim is correct and needs
  G < sqrt3/2 only for this step.
- Summing over the distinct occupied gaps gives (13). Also 2(sqrt2-1) > 3/4, because 2*64 > 121.
- Project scale: V - 4*3937/4000 = 3693/5000 < 3/4 < sqrt3/2. This is exact.
- Premises. The TeX's warning is correct: a count of near-axis squares does not supply the common edge.
  Under S1 the width premise reduces to POSITIVE surviving width after cutting to X = min(right edges).
  - For sigma-cores of near-axis squares (|tau| <= 1/64 gives 1/(cos tau + sin tau) > sigma by the
    support-function lemma; compare ATC, accepted), that means all centre x-coordinates lie within
    sigma of each other. The x-projections then pairwise overlap, so by one-dimensional Helly they share a
    common point.
  - The author's version instead needs an x-spread of at most sigma - 1/sqrt2 ≈ 0.277.
  - Disjoint interiors together with a common edge automatically give vertical ordering.
- Strengthening S2 (PROVED, exact). By (13), t >= 2 forces G > 2(sqrt2-1). So t <= 1 whenever
  (G+2)^2 <= 8. This also gives G <= 2sqrt2 - 2 < sqrt3/2, so Theorem 2's hypothesis holds.
  - With four rectangles of height >= h in a container of height <= V, G <= V - 4h. For h = 4809/5000 we get
    (V - 4h + 2)^2 <= 8, and this is the limit: h = 9617/10000 fails.
  - The equivalent core condition is w <= 5000/4809, roughly unsigned tilt <= 2.3 degrees, instead of the
    1/64 rad sigma-core.
  - With t = 1 and sigma-cores, the unique centre has d >= (sqrt2 - 3693/5000)/2 > 3378/10000.
- Actual-packing negative control (E1V, all four notch directions, all axis cores of side 1/w):
  - 17 Theorem-1 instances with positive width, 8 of them in the author's width scope. All have M >= 1/2;
    the minimum M^2 - 1/4 is ≈ 1.79e-5. E1's square 7 sits in an almost tight notch between squares 1 and 15.
  - All 17 per-gap bounds hold.
  - 26 aggregate chains with G < sqrt3/2 contain 8 strip centres in total. Each has at most one centre per
    gap, no centre sits at a core height, and the budget (13) holds.

ITEM 4  Separate assertions.
(4a) Old bottom-wall cylinder (centres 9 and 13, rho = 1/10000). SOUND (PROVED).
  - H = y9 + rho and k = 1/(4H), valid for every orientation of 9 in y >= 0. Moving both centres by at most
    rho changes each coordinate difference by at most 2 rho.
  - So the squared distance from p13 to the core is at most
    sum (|Delta_m| + 2 rho - k)_+^2 = 1/4 - 1176426256717319349165588927663/3907833722990892250000000000000000.
    This is identical to CHECKS.json.
  - The open incircle then meets the closed core, hence its interior, so the squares overlap.
  - Additionally, I gave my own analytic certificate for the second impossible star, 10. It uses the top
    wall (H = 125000337/250000000) and the incircle of 7: squared margin ≈ 1.645e-3, exact. The software
    output that stars 9 and 10 are impossible is therefore certified independently at the fixed centres.
(4b) CENTRE-STARS Theorem 5 (analytic). SOUND (PROVED).
  - I re-derived containment (8) and the distance formula (9).
  - I re-derived the equality lines (10): if only one positive part is nonzero, |X| = 1; if both are, use
    X^2 + Y^2 = D^2 + E^2.
  - Completeness. The feasible set is closed. A nonempty proper subset has a boundary point, where some
    constraint is active by finiteness and continuity. Candidates are the line/circle points (11), which I
    re-derived, plus (1,0).
  - Seven-neighbour bound. The corner values are 2 - sqrt2, 3/4 and (2+sqrt2)/4, all < 1. For the
    (1,R) corner, R^2 = (3+2sqrt2)/4 gives exactly 3/4. The function is separately convex, so its maximum is
    at a corner.
  - The quadratic field is chosen per star.
  - The arc formula (12) re-derived, including the switch at sqrt5/2 and the full circle at (1+sqrt2)/2.
(4c) CENTRE-STAR-CEILING witness (RELAXATION_WITNESS_SIMPLE.json). SOUND (COMPUTED_RIGOROUS with my own
  code; predicates from JOINT_CEILING.tex items 1-6 and (7)).
  - Setup: L = 46743/10000 < 46755/10000 < U. All 17 frames are exactly unit. The ten near frames are exactly
    (1,0).
  - Every check below passes with a positive minimum:
    - containment: minimum wall margin 4907/10^9;
    - 320 bar/full-square SAT margins: minimum 4907/5*10^8;
    - 21 tilted pairs: minimum ≈ 9.81e-6;
    - 45 S1: minimum 4907/5*10^8;
    - 70 S2 (with c* = 8191/8192): minimum ≈ 1.18e-5;
    - width screens w(1) > 2289/2000, w(2) > 5479/5000, w(3) > 21/20, and the rank bound
      L >= 2915495672245/705919163033 ≈ 4.1301;
    - 136 orientation-distance inequalities: minimum ≈ 1.96e-5;
    - all 272 directed square/incircle constraints: minimum
      2465241037457638131845536340443159329/251220601635341449544449000000000000000000, identical to
      CHECKS.json.
  - Full squares overlap in exactly the 10 pairs listed in CHECKS.json.
  - Uniform notch contradiction. Centres 1, 15 and 7 lie in the boxes (4), and squares 1 and 15 lie in
    x >= 0. So by Corollary 4 no simultaneous choice of orientations exists.
    - Also, directly on the actual squares 1 and 15 (not the cores): M^2 = 10938694654492186574393835132864361/43999325152068193000000000000000000 ≈ 0.2486105 < 1/4 (exact).
  - No LP was rerun.
(4d) "Not a full solver" wording. SOUND. I grepped every file for solver, decide, complete, sufficient and
  algorithm, and none presents the centre projection as a packing solver:
  - centre_stars.py says: "NECESSARY relaxation ..., not a full packing decision procedure".
  - The TeX says: "arithmetic-operation bounds, not a claim about the complete square-packing problem".
  - It also says: "does not make (7) sufficient".
  - RR-050 says: "a filter, with the ceiling attached".
  - The "full angle solver" in REPORT.md refers to the accepted FREE-SQUARE-Q4 kernel.
(4e) Brief software check of centre_stars.py (lower priority; information only, NOT a software admission).
  - I read the code. Quad.sign is correct. line_circle matches (11). The sensitivity test
    (r^2 < 3/4 or (r^2 - 3/4)^2 < 1/2) is exactly r < (1+sqrt2)/2. The candidate lines match (10) and (8).
  - A copy run on 600 random stars against my own dense float angle scan (DISCOVERY) gave 599 agreements,
    0 disagreements, and 1 thin case skipped.
  - The copy reproduces the three verdicts in CHECKS.json: joint [9,10] impossible, E1V feasible, and the
    new witness feasible.

ITEM 5  Editorial repairs (not load-bearing).
- E1. The TeX has missing backslashes: ",qquad" in (2) and in the corner-value display, and ",quad" twice
  in (10). They compile but typeset literal italic letters.
- E2. Tag (13) appears between (3) and (4). This is a numbering-order issue only.
- E3. After (3): "The same theorem applies ... to any rectangles already proved to lie in distinct packed
  squares". For the containing squares only the EXCLUSION direction (M < 1/2 implies overlap) is inherited,
  not the iff. Every use in the object is of the exclusion direction.
- E4. The registry NOTCH summary says "at most one further centre in the adjacent half-unit strip". It
  should add "with height between the bottom of the lowest and the top of the highest core", as the TeX does.
- E5 (optional). Adopt S1 (positive sizes) and S2 (height threshold 4809/5000) if master accepts them.
- The PDF was not re-rendered. I checked the TeX structurally only.

==========================================================================================================
2. NEGATIVE CONTROLS AND E1
==========================================================================================================
- E1V is an exact packing at V (minimum pair SAT margin ≈ 1.49e-5). It satisfies every applicable Theorem 1 and
  Theorem 2 instance.
- Neither E1V nor E1 (legacy 60-digit decimals read as exact rationals) has a triple matching the boxes (4).
  I checked all 8 symmetries of the square together with arbitrary vertical translation.
- No claim audited here excludes any configuration at L <= V that contains E1. The corollary is a universal
  three-square statement. The ceiling is a feasibility statement for a relaxation.
- E1 is never excluded, and no optimality of E1 is assumed.

==========================================================================================================
3. REPLAY
==========================================================================================================
From the worktree root (Python 3.14 standard library, no -O, about 22 s, one process):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-20/notch-audit/audit_notch.py
Expected first line: "PASS notch-audit exact checks". It writes audit_notch_output.json
(sha256 a91c4c2d231c15539d6acc847a72f68d2be42c7363bc1e495f437072ba8d792b) and audit_notch_stdout.txt.
The script's own sha256 is 382d09c73e5aba78fb61ad4f3da1f47a1053928598bedda8b544b6edb300e34a. The
centre_stars differential run (discovery, floats) is not a deliverable; it lives in the session scratchpad.

==========================================================================================================
4. RELEVANCE (separate from validity)
==========================================================================================================
Validity stage:
- NOTCH (Theorems 1 and 2, Lemma 3, Corollary 4): author proof plus this complete non-author analytic audit.
  Verdict SOUND. It is now an independently audited candidate; master acceptance is pending.
- CENTRE-STARS analytic theorem: SOUND. The software has only a brief differential check.
- CENTRE-STAR-CEILING: independently re-verified exactly with separate code. SOUND.
- S1 and S2 are new auditor candidates (TEAM-A-R20-NOTCH-CORNER, claim.json). They need master review.

Exact gain against ACCEPTED scopes:
- The scalar bounds do not change: 461300/99853 < s_17 <= U.
- NOTCH gives a sharp, closed-form, box-uniform two-obstacle angle elimination. The accepted
  ROTATION-ARC / FREE-SQUARE-Q4 treat fixed rational obstacle poses. The corollary excludes one
  positive-volume six-dimensional centre box for all angles.
- That box was built around a model witness. It is not shown to meet any residual class of an accepted
  scope, so the demonstrated coverage gain is zero.
- JOINT-CEILING (accepted) already shows the old combined model has a witness at 4.674 < U. The new ceiling
  shows that adding all 272 square/incircle rows (every angle eliminated) still leaves a below-U witness at
  4.6743. It is a method obstruction for that combined relaxation only. The notch (shared-angle) constraint
  removes this witness.

Remaining gap:
- No theorem makes notches available in an actual residual class, for example the k = 7 complement. That
  would need four stacked forced cores with a common truncation edge, or two cores and a centre in the right
  range.
- There is no global centre cover.
- S1 and S2 weaken the premises (positive surviving width, heights >= 4809/5000), but they do not supply
  them.

Proposed decision:
1. Admit NOTCH as a proof ingredient ("Fortschritt in Aufgabe Interface"), with editorial repairs E1-E4.
2. Admit CENTRE-STAR-CEILING as a method obstruction ("Nachgewiesene Grenze eines Ansatzes"), exact scope only.
3. Admit the CENTRE-STARS analytic theorem. Keep centre_stars.py software admission pending.
4. Review S1 and S2 as Team A candidates.
5. Release notch-consumer now, per PLAN. It may use the author's hypotheses, or S1/S2 labelled CONDITIONAL
   until they are accepted. No LP, no campaign, no XR1B-78.
