# Result: judge:mathematical-soundness

## lens
mathematical-soundness (strict referee, discrete and computational geometry). I read all 7 JSON inputs, the 2 inline inputs and the 3 assessment digests. I re-ran cheap independent checks in /Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/judge/ (chk1-chk4.py), reusing probe-local-e1's 80-digit e1.py read-only. What I checked:
- E1 feasibility: min pair gap -2e-16, min wall gap 0.
- Chain identity, symbolically: L(c+s) - (3+2c+3s) simplifies to 0 with L = (t+1)(t+5)/(1+2t-t^2).
- Freedom of the rattler and sliders, via exact separating-axis (SAT) gaps plus bisection.
- Constants: eta, the axis strip, the tubes, and the binomial and Burnside counts.
- The waste identity, the Gabriel lemma and the capacity-one ceiling lemma, re-derived by hand.
- probe-profile-charging's unfinished runs (read from disk) and arch-relaxation's polish2 code and outputs.

## scores
- {"architecture": "arch-skeptic (gated local-first portfolio)", "soundness": 8, "sharpness_at_U": 5, "feasibility": 8, "milestone_value": 7, "overall": 7, "justification": "The most defensible plan. Its cost arithmetic is internally consistent and I re-checked it: 7.9e12 to 1.3e14 nodes at 4-6e-3 core-s per node gives 8.8e6 to 2.1e8 core-h, and one 16-core year is about 1.3e11 nodes. Its gating and kill rules are well posed. It correctly locates the binding obstacle: Layer 2, the full-square near-profile region, where margins run from 1e-5 to 2e-3 and the valley along theta7+ stays below the Burns level out to 0.08 rad. Factual slips: (1) 'rattler 9 rotates by at most about 1e-3 rad' is false. With every other square frozen, I find that 9 rotates by about -2 deg (clearance +3.5e-4) and by +1 deg (clearance +3.9e-3), and repo exports show about 7.4 deg under coupled motions. (2) The 'full system kappa_u = 0.00135' is unverifiable and conceptually suspect, because the slides of 4 and 13 are exact zero-cost motions; see the errors. Its pilot M3(a) has in effect now been run by probe-profile-charging: negative as a far-region engine, positive only for extreme classes. It is not a proof architecture, so its sharpness at U is limited to LOCAL-E1."}
- {"architecture": "arch-computer-assisted (two-phase certified B&B: profile counting + joint angle/centre/SAT tree + LIN2 + exact LOC-E1)", "soundness": 7, "sharpness_at_U": 8, "feasibility": 2, "milestone_value": 8, "overall": 6, "justification": "The best-engineered complete proof skeleton. Its sound parts:\n- the rational U_hi normal form with LOC-E1 as the only irrational component;\n- monotonicity by embedding;\n- per-square quarter turns with one global reflection (it avoids MacIver's trap);\n- D4-invariant charges before angles are folded to unsigned tilts;\n- the corner geometry of the CORE lemma, which I checked: corners at (s/2)(1,1) with s = 1/(cos a + sin a);\n- the Taylor remainder of LIN2;\n- the shelf rows for square 2, which remove its slide and give a zero first-order cone, consistent with probe-local-e1.\n\nDefects:\n- Layer 1 (R <= 1e5 root boxes from separable profile counting) is contradicted by probe-profile-charging, which shows at most about 1% of band profiles are excludable at U. Its own M3 kill criterion therefore probably fires.\n- 'C(61,17) = 5.4e14 at 2 deg' is mislabelled. For unsigned tilts at 2 deg the count is C(39,17) = 5.1e10.\n- An 'exact DP' with 1e2-1e3 simultaneous knapsack constraints is not a polynomial DP.\n- The committed 'octagon facet' disjunction is linear with windowed cores only if it ranges over the fixed core polygons' own edge normals.\n- The slider range 'at most about 0.024' ignores coupled motion: 13 moves in [-0.024, +0.047].\n- The full-chart kappa_u = 9.77e-4 conflicts with the exact slides.\n\nIt honestly prices the near region 5-7 orders of magnitude beyond cluster budgets."}
- {"architecture": "arch-relaxation / RCB-17 (relaxation-guided conditional B&B at L=U)", "soundness": 7, "sharpness_at_U": 6, "feasibility": 3, "milestone_value": 7, "overall": 6, "justification": "Correct and useful theory:\n- THRESHOLD-IS-CLIQUE (pigeonhole);\n- DUAL-CELL weak duality with class rows;\n- the LP duality behind reduced-cost fixing;\n- the soundness of the cell-graph theta relaxation (cells are cliques, and edges require that every pose pair conflicts);\n- exact finite convergence of Sherali-Adams/Lasserre at level alpha;\n- the correct insight that relaxations can only prune conditioned nodes whose margin exceeds the coarseness loss.\n\nThe raster-exploitation warning is important and validated elsewhere: the maxle3 run of probe-profile-charging shows 'maxcov' of 1.10-1.12.\n\nDefects:\n- The headline POINT-CEILING-17 witness (valid mass 17.0046 at 4.645) is not persisted. polish2.py only prints; polished_17_4.645_00.json has mass 16.326. Its depth check is a float 8-direction eps-probe ('Exact(-ish)') with a 0.03% margin, so it repeats the legacy lost-witness failure mode.\n- 'Dual checked on 4e7 random poses, so s5 >= 2.70' is not a certificate.\n- The R2 cap '12' has no proven small-n source.\n- The Stage A+B window [4.65-4.665, U) is optimistic.\n\nThe Stage B level-1 capture map at U is the most informative new far-region measurement proposed by any agent. The overall cost is 1e5-1e6 CPU-h."}
- {"architecture": "arch-structural (Frame-Chain-Pocket normal form)", "soundness": 5, "sharpness_at_U": 7, "feasibility": 2, "milestone_value": 6, "overall": 5, "justification": "Its genuine structural insight is verified. The chain identity is exact: L = (t+1)(t+5)/(1+2t-t^2) is literally f(theta) in E1's parametrisation, where t is the tangent of half the block angle. f has its minimum at 31.367 deg (4.56155), f(45) = 4.62132 and f' = 0.698 per rad, and Burns satisfies the same chain. The count of 14 ring words is correct: D4 acts freely on the 8 non-corner slots, giving 1/6/7 words by Burnside. The KKT normal form (N-STRESS) is a legitimate reduction.\n\nSoundness problems:\n- Every forcing lemma (TILT-DICHOTOMY, HOLE-COUNT, CORNER-AXIS, TOKEN-RING beyond 1/64) is as hard as the problem. Its 'margins' are catalogue upper bounds on class minima from a biased search: 46 of 96 low basins come from cons-sym and 14 are E1-seeded.\n- FULL-RING is labelled 'human-provable'. The slot-intrusion bound of g/2 is correct, but notches of total width about 2.7 change the container, so reducing to Goebel's s(5) argument is not immediate.\n- The LOCAL-E1-V cost of 1e5-1e7 LPs ignores the cluster effect of first-order angle-box lifting. The loss is about 3.7w against soft slopes of 0.0135-0.016 per rad; sibling estimates are 6.5e7 to 5e12 boxes per shell.\n- Its angle boxes must be signed angles in a fixed D4 normal form. E1's block (50.195 deg) and square 7 (36.62 deg) have opposite signs, and the unsigned block tilt of M2 (40.50) falls inside [39.5, 41.2]."}
- {"architecture": "arch-scoring (WAWS wall-anchored waste scoring as a cut + E1 stress)", "soundness": 8, "sharpness_at_U": 2, "feasibility": 5, "milestone_value": 3, "overall": 4, "justification": "The mathematics is careful and checks out:\n- the waste identity L^2 - 17 = sum(Delta - 1/2) + sum_hull (l - 1)/2 + |C\\K| + (P(C) - P(K))/2, which I verified algebraically (32 - b triangles);\n- the E1 split 4.8606 = 2.5095 + 2.3511;\n- the ladder values 4.486, 4.548 and 4.6285, which I verified from (L-1)^2 = 11 + certified;\n- the Gabriel lemma, a correct and useful locality statement;\n- the Burns slack of 0.0198 in waste units;\n- the degree argument, since [Q(U):Q((U-1)^2)] <= 2 forces (U-1)^2 to have degree >= 9.\n\nIts negative verdict, that no universal Hales-style scoring is sharp at E1, is well supported numerically but proved only for constant per-type bounds. As an architecture it contributes a cut whose idealised ceiling at E1's type (about 4.63) sits at the counting frontier, plus E1's stress as a local score, which the LOCAL-E1 work already covers. Low marginal value."}

## errors_found
- arch-skeptic (E1-FAMILY) says rattler 9 'rotates by at most about 1e-3 rad'. This is FALSE. My computation froze every other square at the 80-digit E1 and maximised clearance over square 9's centre: 9 admits rotation of about -2 deg (clearance +3.5e-4) and +1 deg (clearance +3.9e-3). It also translates +0.0376 in x, +0.031 in y and +0.024 along (1,1)/sqrt2. probe-structure reports rattler tilts up to 7.41 deg in repo exports under coupled motions. Any chart or cover must admit the whole pocket, including rotation.
- arch-computer-assisted says the slider range is 'at most about 0.024'. That is a one-sided range with the neighbours frozen. The actual equality family is a coupled polytope. With others frozen, square 4 slides along u in [-0.024, +0.0232] and square 13 in [-0.024, +0.024] (my bisection). When 4 first slides +0.0232, 13 reaches +0.047, a total of 0.0712 for 13. This exactly reproduces jlevy's atlas slide of 0.0712, so the 'jlevy 2 movable squares vs repo 2/4/9/13' discrepancy is resolved as coupled 4-13 motion. The STRUT-SHELF hypotheses and probe-local-e1's N3 (r_f = 0.05) must be verified over this coupled 2-4-9-13 family. The feet stay interior (offset -0.196 +/- 0.047), so this is fixable, not fatal.
- Both arch-computer-assisted and arch-skeptic report a positive fixed-side modulus for the 'full labelled chart' (kappa_u = 9.77e-4 and 0.00135 respectively). This is incompatible with the exact zero-cost slides of 4 and 13 and the free rattler, unless those coordinates were quotiented, and the two numbers disagree with each other. The scratch files are lost, so these numbers should not be quoted. Only the strut/shelf-reduced chart has a verified zero cone.
- arch-computer-assisted Layer 1 premise (the far region closed by separable profile inequalities, R <= 1e5 root boxes) is contradicted by probe-profile-charging. At U, point-weight profile LPs keep E1-, Burns- and near-E1 profiles at lambda 1.003-1.011 and spread profiles at 1.017-1.021. The excludable classes cover under about 1% of the 3,124,550 ten-band profiles. Its '5.4e14 multisets at 2 deg' is C(61,17), i.e. 45 bins; unsigned tilts at 2 deg give C(39,17) = 5.1e10. An 'exact DP' enumeration under 1e2-1e3 simultaneous knapsack constraints is not polynomial.
- arch-computer-assisted D(i) commits each pair to 'one of the 8 facets of the octagonal Minkowski sum' while the squares are replaced by windowed rotational cores. The square's facet normals rotate with theta inside the window, so this is not linear. A sound linear disjunction must range over the edge normals of the fixed core polygons, which is more than 8 per pair when arc chords are used (jlevy avoids this by using midpoint-square cores). This is a latent soundness trap, not a fatal flaw.
- arch-relaxation POINT-CEILING-17 has two problems:
- The claimed valid fractional mass of 17.0046 at L = 4.645 was never saved. polish2.py prints but writes no file, and the only persisted polish (polished_17_4.645_00.json) has mass 16.326. The step 'freeze the 4.645 packing' therefore needs a rerun. This repeats the legacy lost-4.64-witness failure.
- The depth check (vsep.py, self-described 'Exact(-ish)') is a float probe in 8 eps-directions around arrangement vertices, with a margin of only 0.0046 (0.03%).
Until exact rational verification, the proven point cap stays 149/32 = 4.65625.
- arch-relaxation calibration wording: 'dual checked on 4e7 random poses, so s5 >= 2.70' treats a sampled dual as a certificate. The 'caps 1, 4, 5, 9, 10, 12' for R2 include a 12 with no proven small-n source: s(13) is unproven, and the proven statement is at most 13 below side 4, from s(14) = 4. The Stage A+B window claim [4.65-4.665, U) is conjectural and optimistic.
- probe-profile-charging: the survivor values (lambda* > 1) are restricted-master estimates with depth rows capped at 6000 sites. The finished maxle3 run shows maxcov 1.10-1.12, i.e. 10-12% depth violations at newly separated sites, which is the raster artefact arch-relaxation measured. Every certified lower bound is below 1 (0.96-0.997). So 'spread profiles survive by 1.7-2.1%' is uncertified, though directionally plausible, since lambda*(n) <= nu*(U)/17 = 1.019-1.021 and spread profiles sit at that cap. On the dual side, 17@40-45 has a robust bound of 1.067 (> 1), so its 'exclusion' (sampled 0.991) is not rigorous.
- arch-structural LOCAL-E1-V underestimates its cost (1e5-1e7 LPs):
- First-order lifting of robust duals over angle boxes (|d vertex/d theta| <= 1/sqrt2) loses about sum(lambda) w/sqrt2, roughly 3.7w, against soft slopes of 0.0135-0.016 per rad. Boxes must therefore be about 1/300 of their distance from E1 in the soft directions.
- The +/-0.5 deg windows on the 10 axis squares cost 1.01*a = 0.009, far above the margins.
- Sibling estimates are 6.5e7 (X-046 product) to 5.2e12 boxes per dyadic shell.
- Beyond delta = 0.018 the contact branches change (SAT validity radius).
It needs LIN2 (angles as LP variables) plus branch enumeration.
- arch-structural: the angle boxes of LOCAL-E1-V ('block tilt in [39.5, 41.2] deg, theta7 in [36.0, 41.5]') must be signed, in one fixed D4 normal form. E1's block at 50.195 deg mod 90 and square 7 at 36.624 deg have opposite tilt signs, and folding per square is the MacIver trap. The sign-flipped competitor M2 has unsigned block tilt 40.50, inside the stated range.
- arch-structural: FULL-RING is called human-provable. The slot-intrusion lemma (a right-angle corner in a slot of width g reaches depth <= g/2) is correct. But total slot width 4(L-4) of about 2.7 changes the container substantially, and no reduction to Goebel's argument is given. The unconditional consequence (at most 11 near-axis squares) also requires TOKEN-RING and exact flushness, which fail for tilts of 1-9 deg. Separately, the forcing-lemma 'margins' (0.0129, 0.0064, 0.0062) are catalogue upper bounds on class minima, not margins.
- verify-external AXIS-STRIP-17 is stated for 'a common frame angle', but the proof (rotate to the frame and use s_axis(17) = 5) only works when the common frame is the container frame. For an arbitrary common angle the container is tilted relative to the squares, and the grid bound does not apply directly. The lemma is valid as jlevy uses it: strips around the axes, d = 4.1284 deg, which I recomputed.
- probe-local-e1: the CONJECTURE 'L - U >= 0.0135 delta for all packings with delta <= 0.1' rests on coordinate slices and 60 random restarts per radius. Beyond delta of about 0.018 other SAT disjuncts enter, and SLOT-CONFINEMENT is unproven, so no theorem-level statement is available beyond the bootstrap radius. Also, its correction '14 squares, not 13' and arch-computer-assisted's 13-square R13 are both right: the count is 13 once square 2 is replaced by shelf rows.
- probe-structure: the fit 'load-bearing axis square tilts about 80 deg * sqrt(L - U)' cannot extend to L - U -> 0. The first-order modulus theta1+ = 0.01443 per rad forces |theta1| <= (L-U)/0.0144 rad, and the square-root law exceeds this for L - U < 4e-4. It is a fit valid only on [1e-3, 2.45e-2].
- Cross-agent inconsistency, not an error: the LOC-E1 radius estimates range from 6.1e-4 to 1.03e-3 (BC-240 face-LP style) up to 8e-3 (probe-local-e1 per-certificate bootstrap), all in floats. The hand-off margin c*rho therefore spans about 8e-6 to 1.1e-4, a factor that changes every downstream cost model.

## probe_evidence_assessment
- probe-local-e1: the most valuable input, and I rate it reliable on its verified parts.
- I reused its e1.py read-only. At 80 digits I find a min pair gap of -2e-16 and wall gaps of 0, and I verified symbolically that U = (t+1)(t+5)/(1+2t-t^2) satisfies the chain identity.
- The contact inventory (22 pairs, 29 wall zeros, 8192/512 branches) agrees with four other agents.
- Strut reduction gives a critical cone of {+x slide of square 2} with c = 0.013482 at 60 digits. The shelf elimination in arch-computer-assisted then gives a zero cone, which is consistent.
- The radius claims are float only. The bootstrap reaches 8e-3 on 46 of 256 selections, with an unverified third-derivative constant; the crude Taylor radius is 8e-4.
- Its E1 family description must be extended to the coupled 4-13 slide (13 moves in [-0.024, +0.047]) and to the rattler's rotation of about 2 deg.
- probe-structure: a credible float census (1,657 KKT points, 194 basins). The headline pattern holds throughout the census: 6-10 squares tilted >= 34 deg and 7-11 squares <= 2 deg in every basin below 4+1/sqrt2. However, the catalogue is biased (cons-sym plus E1-seeded searches), and its own E1-blind multi-start basin hopping (~800 local optimisations) never got below 4.7071, which shows the search is weak. SIX-TILT and SEVEN-TILT are conjectures with no search-independence. The class-constrained minima are heuristic upper bounds from about 2 trials per class and seed. Its corner counts measure squares touching both walls, not the rho2 disc, so they are not directly comparable with arch-structural's CORNER-AXIS.
- verify-external-and-jlevy-template: the primary-source facts are credible (R052 replayed at V4/C3 on an unmerged jlevy PR; Kleddamag; Burns side U + 0.0021182; MacIver's CAL). I recomputed:
- eta = 0.978318 and 1 + 4 eta = 4.91327 (WALL4-17 is correct);
- the axis strip, 4.1284 deg;
- the tubes, 0.02596 deg (Burns) and 0.05634 deg (Cantrell);
- the rung-0 extrapolation, 7.9e12 to 1.3e14 nodes.
I re-derived jlevy's CAP1-CEILING (BC-387): squares triggering one capacity-one atom pairwise overlap, so a triangle-free 34-family forces 34*Gamma <= 2M. It is correct and gives a cheap, rigorous way to price all capacity-one counting. The AXIS-STRIP statement must be restricted to the container frame.
- probe-profile-charging: methodologically sound duality. lambda*(n) < 1 if and only if a point-weight profile certificate exists (I re-derived the LP dual with free Gamma_b). The E1 profile correctly stays >= 1, and the {<=1 deg, 1-5 deg} capacity of exactly 16.000 matches the 4x4 grid argument, a good sanity check. But the survivor values are uncertified: rows are capped at 6000, maxcov reaches 1.12 and the certified bounds are < 1. The final state of the unfinished jobs, read from disk:
- maxle3 plateaued at 15.36-15.45, noisy;
- maxb0 = 14.09 after one iteration;
- CGF 12+5@10-15 has a sampled bound of 0.967 but a robust bound of 1.84;
- CGF 17@40-45 has a sampled bound of 0.991 but a robust bound of 1.067.
The no-go verdict for profile-only charging as a far-region engine is directionally convincing, since spread profiles sit at the nu*(U)/17 cap. LOWTILT-15 (about 4% margin) is the one cheap, certifiable positive.
- arch-relaxation computed items:
- The 0.01-raster overestimate (17.22 dropping to 16.33 with exact rows at 4.645) is an important methodological finding. It also casts doubt on any lattice-row LP value elsewhere, including probe-profile-charging's.
- The central-anchor residual of 14.00 (axis) / 14.84 (45 deg), against 16 needed, is geometrically plausible: a central unit square leaves a ring of width 1.838 < 2, which holds roughly 12-13 squares. It is float with sampled duals.
- I confirmed square 8 is the most central square of E1 (offset 0.462, 50.195 deg mod 90).
- The 17.0046 ceiling witness is not persisted.
- arch-skeptic and arch-computer-assisted valley and cluster numbers: theta7+ at 0.0136 per rad, crossing the Burns level near 0.08 rad, agrees with probe-local-e1's slice fit phi = 0.013482 rho + 0.152 rho^2. The core loss of 1.71 per unit half-window equals 0.86 per radian of full window, so the two agents' constants agree. Their shell counts (6.5e7 vs 5.2e12) differ only by modelling choices. All of this is float, and the scratch files are lost.

## recommended_program
GUIDING PRINCIPLES
- Only exact local analysis at E1 can be sharp at U. Every other component must carry a strictly positive margin.
- Before building on a method, measure its ceiling with a persisted, exactly verified witness.
- Never quote a float number as a bound.
- Every PROVED, INFEASIBLE or VERIFIED verdict needs an independent reader, integer leaf counts, exit codes and negative controls.
- Honest end state: a full proof of s17 = U within 3 years is at most 1-3% likely. The program is designed so that each phase leaves publishable theorems even if the final goal fails.

PHASE 0: FOUNDATIONS (week 1)
(a) Build one exact E1 in K = Q[t]/(P_t). Record that U = (t+1)(t+5)/(1+2t-t^2) is exactly the diagonal chain identity; this explains why the degree of U is carried by t, which is fixed by the pocket.
(b) Write down the exact equality family as a coupled semialgebraic set in (s2, s4, s13, pose of 9):
- square 4 slides in [-0.024, +0.0232];
- square 13 slides in [-0.024, +0.047], and s13 - s4 is bounded by the 4-13 gap;
- square 2's +x slide (up to 0.0376) is gated by square 9;
- square 9 moves anywhere in its pocket; it rotates about 2 deg with the others frozen, more under coupled moves.
Reconcile this set with jlevy's atlas: 0.0712 is the coupled slide of 13, and 0.0715 is the rattler's translation.
(c) Hygiene rules: persist every witness with a hash, and set up a second-language reader.
(d) Restore the Lean/mathlib build.

PHASE 1: LOCAL-E1, THE CRITICAL PATH (weeks 1-6)
Graft these pieces:
- from probe-local-e1: strut elimination of 4 and 13, the SAT-BRANCH-VALIDITY lemma (radius 0.0179), and the per-certificate bootstrap (target radius 8e-3);
- from arch-computer-assisted: shelf rows for square 2, which give a zero first-order cone on all branches, and the BC-240 face-LP modulus as a guaranteed fallback (radius about 6e-4 to 1e-3);
- an equality clause and SLOT-CONFINEMENT (a 9-dimensional branch-and-bound over squares 4, 13 and 9 in the fixed complement).
Certificates: stresses exact in K; interval Hessians; bootstrap chains replayed from stored multipliers.
Calibration: reproduce Trump's n=11 radius of 4.04e-3 to within a factor of 2 with the same code.
Kill criteria:
- If an exact branch has a nonzero cone beyond the family, allow 4 more weeks for a second-order argument.
- If the certified radius is below 1e-4, publish the local theorem and formally retire every global cell-tree plan.
Phase 1b: extend to LOCAL-E1+, reaching delta of about 0.05-0.08 in the five soft modes (theta7; theta1/x1/y1; the block rotation; x8/y8).
- Use LIN2 boxes (angles as LP variables with rigorous remainders), not first-order box lifting.
- Enumerate contact branches beyond 0.018.
- Target: a certified boundary margin of at least 1e-3 (Burns level), which removes the valley problem that dominates every downstream cost model. Include the E1-M2 barrier region, since M2 is at delta of about 0.17 and U+0.0034.

PHASE 1' (PARALLEL CPU, WEEKS 0-4): FALSIFICATION SEARCH
Run an E1-blind search (arch-skeptic M2):
- Budget 1000-3000 CPU-h, with a descent filter and exact admission (dilation, rational reconstruction, Sturm comparison with U).
- Calibrate the hit rate on the n=11, 18, 19 and 28 records, then run at least 30/p starts.
- Deliverables: the kill-switch for G, plus an admitted catalogue of near-U basins (Burns, M2, Cantrell and others), which later layers need as negative controls.
- If a packing below U appears, stop everything else and admit it with two independent checkers.

PHASE 2: CEILING-FIRST MEASUREMENTS (weeks 3-10, one week each, witnesses persisted)
(a) Re-run arch-relaxation's polish2 at 4.645 and at 4.65, save the support, and verify depth <= 1 exactly over rational arrangement vertices. The theorem 'no point certificate reaches 4.645' would sharpen 149/32.
(b) Search for a CAP1-CEILING family (34 squares with a triangle-free overlap graph) at 4.63 and 4.64. Such a family rigorously caps all point and capacity-one counting.
(c) Compute the R1 point-clique ceiling (QSTAB over point-defined cliques) with exact row separation.
(d) Compute the orientation-fixed fractional packing number at U for the exact orientation multisets of E1 and of Burns.
Decisions:
- If (a)-(c) cap universal counting at or below 4.64, never work on universal counting again, and import R052/Kleddamag as a black box.
- If (d) is >= 17 for Burns's orientations, fixed-orientation counting cannot see the 0.0021 Burns gap. The per-node hybrid bound of Phase 4 then loses its main mechanism near U, so lower its prior accordingly.

PHASE 3: CERTIFIABLE FAR-REGION STRUCTURE AT L = U, AS CUTS NOT CLOSURE (months 2-5)
Theorems:
- LOWTILT-15 (some tilt > 15 deg; about 4% LP margin) via exact arrangement sweeps (reuse the Kleddamag/indep_sweep kernel);
- extreme-class exclusions (at least 14 near-axis squares; all steep);
- CENTRAL-ANCHOR at U (residual about 14.0-14.8 against 16 needed, a large margin);
- WALL4-17 (already done);
- an attempted human proof of FULL-RING, from arch-structural.
Decisive measurement: arch-relaxation's float Stage-B level-1 capture map at U. Cross the tilt-count vectors with cells for the most central anchor (the canonical D4 fundamental triangle), and check whether the survivors concentrate around E1's square-8 pose (offset 0.46, 39.8 deg) and the Burns analogue. Use arch-structural's ring words and chain/pocket picture only to predict where the survivors should be.
Kill criterion: if more than 30% of anchor cells survive at resolution 0.05 x 1 deg, declare the far region unpriced, stop global ambitions and publish the structure theorems. Do NOT use profile-only charging as the far-region engine; probe-profile-charging shows it excludes under 1% of profiles.

PHASE 4: TECHNOLOGY GATE ON n = 11 (months 3-9, only if Phases 1-3 pass)
Build a per-node bound that prices all pairs at once, and use Stromquist's 0/45 theorem as a profile-layer positive control. Ingredients:
- fixed-orientation counting or threshold atoms restricted to the node's cells, whose capture regions are exact rectangles per frame;
- capacity cuts from proven values: s(2) = 2, s(5), s(6) = 3, s(10), s(11) > 31/8, s(14) = 4;
- nogood learning;
- LIN2 near the optimum.
Benchmarks:
- jlevy's rung-0 box, 1.7e8 nodes today;
- the ladder 'n-m axis squares + m at a common tilt' for n = 5..11.
Go criteria: at least a 1e3x node reduction AND fitted growth of at most 4 per added square. Otherwise shelve all n=17 global branch-and-bound. The best contribution then is to n=11 itself, in collaboration with jlevy's BC-384 rather than duplicating it.

PHASE 5 (CONDITIONAL, 6-18 MONTHS)
Steps, in order:
1. n=17 rung 0 at E1's angles, closed by LOCAL-E1 leaves.
2. Rung 0 at Burns's angles; TUBE-17 then removes a band of 0.026 deg around Burns's pattern.
3. Restricted families around E1's word (10 axis squares + 7 tilted, with block and theta7 free).
Techniques:
- Use arch-structural's DIAGONAL-CHAIN inequality L(c+s) >= 3 + 2c + 3s and the pocket inequalities as cheap linear cuts once a combinatorial type is fixed.
- Assemble with arch-computer-assisted's COVER meta-theorem at a rational U_hi, and replay everything with an independent reader.
Formalization: Lean for the exact upper bound (about 816 sign certificates in K) and for LOCAL-E1 only. Never try to formalize the trees.

WHAT TO DROP
- Pushing universal counting past 4.62; R052 is saturated.
- Hales-style scoring as a proof route (arch-scoring shows a ceiling of about 4.63 at E1's type).
- Further small-k class closures.
- Relaxations that trim corners near E1 (non-packing witnesses at 4.674).
- Coordination overhead.

EXPECTED DELIVERABLES
- LOCAL-E1 with an explicit radius, the first isolation theorem at n=17 (p about 0.7 for radius >= 3e-4; about 0.4-0.5 for >= 1e-3).
- An exact point-ceiling theorem.
- LOWTILT-15 and CENTRAL-ANCHOR at U.
- A calibrated search null (or a new record).
- A formal exact upper bound in Lean.
- A decisive go/no-go measurement on per-node bounds.

## top_open_mathematical_questions
- What is the exact equality set of E1 (a coupled semialgebraic family in the slides of 2, 4 and 13 and the pose of 9)? Does its quotient admit an isolation theorem with certified radius >= 1e-2? That would need the first-order growth L - U >= c*delta (c = 0.01348, weakest mode theta7+) to survive across all SAT branches beyond delta = 0.018, together with a proof of SLOT-CONFINEMENT.
- Is there a per-node lower bound for separating-axis cell trees that prices all pairs at once? For example, fixed-orientation counting restricted to cells. Could it cut jlevy's n=11 rung-0 tree (1.7e8 nodes) by >= 1e3 with growth <= 4 per added square? Without it every n=17 global plan is 5-9 orders of magnitude over budget.
- Where exactly do the ceilings of pure-point and capacity-one (clique) counting lie at n=17? Does nu*_point(4.645) >= 17 hold exactly? Is there a 34-square family with a triangle-free overlap graph at 4.63 or 4.64 (the BC-387 cap)? Is the coincidence between the counting frontier (4.620) and the pocket-free chain value f(45 deg) = 4.62132 structural?
- Can position-conditioned relaxations (one or two anchors plus tilt-class rows) exclude everything outside small neighbourhoods of the E1, Burns and M2 structures at L = U? Equivalently: do the float capture maps concentrate, and is SIX-TILT (every packing below 4 + 1/sqrt2 has >= 6 squares tilted > 20 deg) provable with its 0.0316 margin?
- Is Burns's packing optimal within its own orientation class (11 axis + 6 at a common tilt)? Is E1 optimal at its own angles (n=17 rung 0)? For chain-tight configurations, can MAX-TILT be proved: the pocket forces block tilt <= 39.8049589798 deg, so that f(t) = (3+2cos t+3sin t)/(cos t+sin t) >= U?
- Does fixed-orientation fractional packing at side U detect the 0.0021 Burns gap, i.e. is nu_frac(Burns orientations, U) < 17? This decides whether counting inside cells can ever separate the near-U basins.
- Is there any packing of 17 unit squares with side below U? A calibrated E1-blind search of about 1e3 CPU-h, run with exact admission, is the cheapest test of conjecture G.
