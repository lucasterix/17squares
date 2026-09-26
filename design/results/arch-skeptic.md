# Result: arch-skeptic

## name
Arch-skeptic: a gated, local-first portfolio (measure the cost before building, and run the falsification test early)

## one_paragraph_pitch
One researcher with AI help and a workstation cannot deliver a complete proof of s17 = U on any horizon I can defend, and a Lean-checked proof is further out still. My estimate is at most 1% within 3 years, and at most 0.3% with a full Lean formalization. The reason is a measured cost, not a shortage of ideas.

- **The one worked precedent is expensive.** The only architecture that has handled a generic algebraic optimum is jlevy's n=11 program. Its exact cell tree needed 1.7e8 nodes (5.5 GB) to settle ONE measure-zero family with the angles fixed at Trump's values.
- **The n=17 analogue is out of reach.** jlevy measured tree growth of about 6-7x per added square; the n=5 to n=11 geometric mean is 9.5x. That puts E1's fixed-angle family at 8e12-1.3e14 nodes: 60-1500 workstation-years and 0.3-4 PB of certificates, before a single angle box is added.
- **Counting has run out.** It saturates at 4.62: 14,986 of R052's 15,721 rows are within 1e-3 of binding.
- **Weaker relaxations fail near E1.** Every relaxation weaker than full-square geometry has non-packing witnesses within 0.04 of E1.
- **The E1 valley is wide.** My own float probes find it very flat. Along theta7+ the fixed-angle optimum rises only 0.0136 per radian, and it stays below the Burns level U+0.0021 out to about 0.08 rad.

The rational plan is a gated portfolio of milestones that nobody else is pursuing and that can each be published on their own, with stop rules:
1. An exact local optimality theorem for the E1 family with an explicit radius, about 1e-3. This is the first such theorem at n=17, it is needed by any eventual proof, and it takes about 1 month.
2. In parallel, a calibrated E1-blind search. It is the only item that could overturn the whole question.
3. Three one-week pilots that each measure a method's ceiling before anything is built on it:
   - an angle-profile LP at side U;
   - the fractional packing number with orientations fixed to E1's and to Burns's;
   - a search for 34 squares with no pairwise-overlapping triple, which caps capacity-one certificates.
4. Lean formalization of the exact upper bound s17 <= U, then of the local theorem.
5. One high-risk technology bet, tested first on n=11: a per-node bound in the cell tree that prices all pairs at once. It must cut jlevy's 1.7e8-node tree by at least 1000x, or every global n=17 plan is shelved.

## architecture
This section describes what any complete proof would have to look like, what each layer would cost, and why the full proof is not buildable now. X is the configuration space (R^2 x S^1)^17 modulo S17 x D4, of dimension 51. Angles are taken mod pi/2, and tilt tau is in [0, pi/4]. By compactness, s17 is a minimum. The upper bound s17 <= U is settled: E1 is verified in exact arithmetic in K = Q[t]/(P_t), degree 18, and the certificate replays. The whole task is to prove that no packing exists with L < U. The only architecture with a worked precedent for a generic algebraic optimum is jlevy's n=11 program (Kleddamag's bound, the BC-240 isolation ball, the T-035/T-036 rung-0 tree). Transplanted to n=17 it has six layers.

LAYER 0: universal counting (imported).
- s17 > L0, with L0 = 461300/99853 = 4.61979 (replayed) or 231001/50000 = 4.62002 (R052, V4/C3 at jlevy, surplus 2e-12).
- It cannot be sharpened much. In R052, 14,986 of 15,721 rows are within a relative 1e-3 of the binding charge, so re-weighting buys at most about +0.0014. Pure point weights are capped at 4.65625. Every counting certificate excludes only sides strictly below U.
- Realistic L0: 4.62-4.645. The window [L0, U) is at least 0.03 wide.

LAYER 1: far-region profile theorems.
- Split tilt multisets into classes. At every L < U, exclude all classes outside a neighbourhood N of the profiles of the near-U basins:
  - E1: ten at 0°, six at 39.80°, one at 36.62°;
  - Burns: eleven at 0°, six at 39.63°, at U+0.00212;
  - the catalogued minima at U+0.0030, U+0.0034, U+0.0046 (Cantrell) and U+0.0062;
  - about 73 more distinct values below 4.70 in one sub-search.
- In hand at L <= V = 4.6756:
  - k <= 2 impossible;
  - tau(1) > 9°, tau(2) > 5.79°, tau(3) > 2.94°;
  - at least three widths above 21/20;
  - FC1-RANK;
  - k = 4 with all tilts <= 13.5° excluded.
- Every engine has a ceiling below the relevant angles:
  - H16 grids stop at 5.8°;
  - C13 pinning at 17°;
  - band-lattice counting is blind from 28.2°.
  E1 and Burns live at 36-40°.
- The only candidate tool that reaches that regime is class-conditioned counting at side U (an angle-profile LP, jlevy candidate H-a). It is untested at n=17. At n=11 a first probe refuted no 1° tilt band between 6° and 44°; this was inconclusive by construction.

LAYER 2: near-profile exact geometry. This is the hard core.
- Inside N, a full-square branch-and-bound:
  - Outer: angle boxes. Rotational cores turn each box into a fixed-shape polygon packing.
  - Inner: a separating-axis cell tree over centres, with exact rational Farkas or dual leaf certificates and an independent reader.
  - Every leaf must close with a bound >= U, or its enclosure must fall inside Layer 3's ball after exact labelled matching to one of E1's 8 D4 images.
- Full-square geometry is mandatory here. The COREBAR, JOINT and CENTRE-STAR relaxations have exact non-packing witnesses at 4.674 and 4.6743. All their centres lie within 0.037 of E1, and 14 of 17 lie within 0.0045. So near E1 any relaxation that drops E1's 9 corner vertex-edge contacts fails.
- Measured cost at n=11:
  - One box (6 axis squares + 5 at Trump's tilt ± 1e-6 in half-tangent) took 1.70e8 nodes, 8.6e8 exact LPs, about 95 core-hours and 5.5 GB.
  - 18 boxes away from the optimum, 1e-4 to 1e-2 wide, made the same progress per node. The cost sits in the centre enumeration, not in the angle box.
  - The separating-axis LP ignores unbranched pairs.
  - Growth: about 6-7x per added square (jlevy), 9.5x by the n=5 to n=11 geometric mean (229 to 1.7e8 nodes).
- Extrapolation to n=17:
  - The single fixed-angle box is 7.9e12 to 1.3e14 nodes. At 4-6e-3 core-seconds per node that is 8.8e6 to 2.1e8 core-hours: 60 to 1500 workstation-years on 16 cores, with a 0.26 to 4 PB certificate.
  - One 16-core workstation-year buys about 1.3e11 nodes.
  - Covering N multiplies this further.
- Covering N:
  - With first-order bounds, the X-046 shell-cost formula gives prod_i(c/kappa_i) = 6.5e7 angle boxes per shell. This uses c ≈ 0.86 side lost per radian of box width (sibling float core-LP) and the 13 measured angular rates at E1, the flattest being 0.0136 per rad for theta7+.
  - Second-order bounds would cut this sharply. At n=11, however, per-row second-order certificates were proven capped (exp-227).
- Net: Layer 2 is short by at least 6 orders of magnitude. The missing mathematics is a per-node bound that prices all pairs at once: fixed-orientation counting inside the tree, where capture regions are exact rectangles in each orientation frame. It does not exist yet.

LAYER 3: local theorem (LOCAL-E1).
- Statement: in an anchored, labelled sup-norm chart around the E1 family, L >= U, with equality only on the family.
  - The E1 family is the rigid 13-square core, plus slider segments for squares 4 and 13, plus the one-sided slide of square 2, plus the region of rattler 9.
  - The statement repeats for each of the 8 D4 images, since E1 has trivial symmetry.
- Ingredients:
  - Exact stresses in K for every reduced branch.
  - Branch completeness at E1: 22 contact pairs, 8192 separating-line selections, 512 distinct linearisations, reducing to 32/64 after eliminating the two struts.
  - Strut elimination: squares 4 and 13 are replaced by point-to-face-segment distance constraints. These are valid because the perpendicular feet are interior, at offsets 0.213 and -0.196.
  - Explicit second-order remainders.
- Float estimates from sibling agents:
  - side-growth modulus 0.0135;
  - full system: kappa_u = 0.00135 and K = 9.08, giving rho of about 3e-4;
  - strut-reduced system: rho_u about 6e-4 and rho_row about 1e-3.
  For comparison, n=11 has rho = 4.04e-3. The legacy LOC certificate has rho = 6e-6 and its closure chain was never written.

LAYER 4: identification.
U is the unique root in [4.6755, 4.6756] of P_L. Done.

LAYER 5: formalization.
The Lean statement (Square17 Geometry.lean) is faithful, but the build is broken because mathlib was deleted. Only Layers 3 and 4, and perhaps Layer 0 through a verified checker, can be formalized at workstation scale. A Layer 2 certificate of 1e12 or more leaves cannot be.

How the layers fit. Every configuration with L < U lies in one of:
- [L < L0], handled by Layer 0;
- [profile not in N], handled by Layer 1;
- [profile in N, leaf bound >= U], handled by Layer 2;
- [captured leaves], contained in Ball(E1 family images), where Layer 3 gives L >= U.

Only Layer 3 is tight at U. Layer 2 faces the cluster problem: its required margins shrink to about kappa*rho ≈ 1.4e-5 at the ball boundary. My own probes show the region below the Burns level extends at least:
- 0.08 rad along theta7+;
- 0.032 rad along theta3-;
- 0.020 rad along the block angle.
That is 20-80x the ball radius.

Comparison with other programmes.
- Markót-Csendes circles: n = 31, 32, 33 took 26, 61 and 13 CPU-hours, and only after a 40-100x method improvement. Circles have 2 degrees of freedom, one smooth constraint per pair, and tile/pigeonhole reductions. Squares have 3 degrees of freedom, an 8-way nonsmooth disjunction per pair, and no tile method, so the analogy is far too optimistic.
- Flyspeck succeeded because a scoring function tight at FCC localized the problem into about 1e5 small verified pieces, and even then formalization took about 11 years and 20+ people. The n=17 analogue, Delaunay accounting, proves at most about 0.08 excess per face against the 2.51 total that E1 needs; 98% of that excess sits in 16 mixed tilted/axis faces.
- n=11 (2 orientations, degree 8, 33 dimensions) is still open after 47 years. It has rung 0 of about 5 rungs done, rung 1 priced out of reach, and the far region unpriced. n=17 is harder on every axis: 3 orientation classes, degree 18, 51 dimensions, plus a rattler and sliders.

What to build instead: the portfolio in the milestones below. The order is:
1. LOCAL-E1 first.
2. The search as a kill-switch, in parallel.
3. Ceiling measurements before any campaign.
4. Lean only for small, stable statements.
5. One high-risk per-node-bound bet, gated on n=11 before any n=17 B&B.

Scratch evidence for my own numbers:
- /private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/2738d2bd-fe5d-4145-8fbd-47cb8c86561e/scratchpad/arch-skeptic/valley.py
- valley2.py and the *.log files in the same directory
- jlevy sources copied in scratchpad/verify-external: X-046, exp-232, exp-234, plan-after-r052, isolation-theorem.md

## key_lemmas
- {"name": "EXT-LB (Layer 0)", "statement": "s17 > 461300/99853 (Kleddamag v1.0.0, replayed); claimed s17 > 231001/50000 (Guzhou R052).", "status": "external (accepted in repo for 461300/99853; R052 claimed/V4-C3 at jlevy)", "proof_strategy": "Import as a black box. Do not re-derive. If a better L0 is needed, measure the ceiling first (milestone M3c/M6).", "risk": "Low for validity. High for relevance: it cannot approach U, and the 2e-12 surplus of R052 makes it brittle."}
- {"name": "LOCAL-E1 (quantitative isolation)", "statement": "There are explicit rational rho > 0 and C: in the labelled, anchored sup-norm chart of the 13-square rigid core plus strut constraints for squares 4 and 13, with square 9 excluded, every packing within rho of the E1 family (or of one of its 8 D4 images) has L >= U, with equality only on the family; also sigma >= -C*||v||^2. Target rho >= 1e-3; float estimates give rho_u about 6e-4 and rho_row about 1e-3.", "status": "new-plausible (float first-order data confirmed three times; legacy LOC at 6e-6 lacks its closure chain)", "proof_strategy": "Four steps: (1) eliminate the struts, exact in K; (2) run branch completeness over 22 contacts (8192 selections, 512 distinct linearisations, 32/64 reduced) with gap guards; (3) find positive stresses by an exact rational/K linear solve per branch, following the BC-240 template; (4) bound the second-order remainder with interval arithmetic on ||v|| <= 1/64. Calibrate on Trump n=11, where rho = 4.04e-3 is reproducible.", "risk": "The square-2 +x slide is one-sided and may need a family statement with a second-order argument. A second-order remainder dominated by the flat theta7+ mode (0.0136/rad) may shrink rho below 1e-4. There is a labelled-matching burden."}
- {"name": "E1-FAMILY description", "statement": "Near E1, the set of packings at side U is exactly the E1 family: the rigid core, slider 4 and slider 13 segments, the square-2 slide, and the rattler-9 region, which translates about 0.07 and rotates about 1e-3. It is an explicit semialgebraic set of dimension about 5-6.", "status": "new-plausible", "proof_strategy": "Follows from LOCAL-E1's equality clause plus explicit parametrisation of the free motions. The rattler region is a polygonal pocket bounded by squares 2, 6, 13, 12 and the bottom wall.", "risk": "Missing a free motion creates false rigidity. The repo has already confused 24 and 22 contacts through non-contact zero lines (1,9) and (12,14)."}
- {"name": "NO-RELAXATION-BELOW-FULL-GEOMETRY (negative lemma)", "statement": "Any relaxation built from cores, bars, pairwise S1/S2, orientation-distance or incircles admits non-packing witnesses at 4.674 < U within 0.037 of E1. Hence Layer 2 must use full-square separating-axis geometry in a neighbourhood of radius about 0.04 around E1.", "status": "accepted in repo (COREBAR/JOINT/CENTRE-STAR ceilings)", "proof_strategy": "Already proved by exact rational witnesses. Use it as a design constraint, not as a result.", "risk": "None for validity. The risk is misreading these witnesses as stop signs for global use."}
- {"name": "PER-NODE HYBRID BOUND", "statement": "There is a node bound for the separating-axis cell tree that prices all pairs at once. Candidate: fixed-orientation counting/threshold atoms, whose capture regions are exact rectangles in each orientation frame, combined with the branched-pair LP. It should cut jlevy's n=11 rung-0 tree (1.7e8 nodes) by at least 1e3.", "status": "new-speculative (jlevy BC-384 is looking for the same thing)", "proof_strategy": "Prototype on the n=5 control (229 nodes) and then on the n=11 rung-0 box. At each node, add a covering-LP lower bound restricted to the node's centre boxes and fixed orientations. Measure node counts. Only then consider n=17.", "risk": "Very high. The jlevy analysis says the needed bound is effectively a counting bound, and counting relaxations are brittle: 68% of charge is lost at the axis angle when the container grows by 1e-3 at n=11. It may give only constant factors."}
- {"name": "FAR-REGION PROFILE THEOREM", "statement": "Every packing with L < U has at least m squares with tilt >= alpha. Now m=3 for small alpha; targets are (m=4, alpha >= 10°) and (m=5, alpha >= 20°).", "status": "new-speculative", "proof_strategy": "Angle-profile LP at side U: maximise a profile-separating charge, and read the dual as a fractional packing supported on B-oriented poses. Combine with H16/FC1-RANK/CM9 for the near-axis squares.", "risk": "The fractional relaxation may admit dual witnesses for every useful B. The n=11 analogue probe refuted no 1° band between 6° and 44°."}
- {"name": "BURNS-CLASS EXCLUSION", "statement": "No packing with L <= U has an orientation profile within delta of Burns's (11 at 0°, 6 at a common angle near 39.63°); the class optimum is U+0.00212.", "status": "new-speculative", "proof_strategy": "Either orientation-fixed counting with transfer tubes f(theta) >= f(alpha)/(cos delta + sin delta), or a cell tree once PER-NODE HYBRID exists.", "risk": "A 0.0021 margin in side needs counting that is 0.045% sharp, which is unprecedented at n=17. A cell tree is of rung-0 size (1e13+ nodes)."}
- {"name": "CAPTURE (Layer 2 closure)", "statement": "Every leaf of the near-profile full-square tree either certifies L >= U or has an enclosure inside the LOCAL-E1 ball of a matched E1 image.", "status": "new-speculative; currently infeasible by at least 6 orders of magnitude", "proof_strategy": "Rotational cores on angle boxes; second-order-convergent (centre-dual) bounds near E1; box widths of at most about 0.016*d along theta7.", "risk": "The cluster problem: the flat theta7+ valley stays below the Burns level to about 0.08 rad, and there are 6.5e7 boxes per shell with first-order bounds."}
- {"name": "EXACT-U (upper bound, formalizable)", "statement": "E1 is a packing in [0,U]^2, with U the unique root of P_L in [4.6755, 4.6756].", "status": "known/accepted (exact K certificate replayed)", "proof_strategy": "Lean: represent K elements as polynomials mod P_t, determine signs by verified interval Horner on an isolating interval, and prove irreducibility and root uniqueness by a Sturm sequence. That covers 272 containment signs and 544 pair signs.", "risk": "Performance of kernel evaluation on degree-18 arithmetic with big rationals, and rebuilding mathlib."}

## sharpness_at_U
Only Layer 3 (LOCAL-E1) is tight at U, and only on the E1 family. Every other layer needs strictly positive margins, and those margins shrink to zero toward the family.

1) The equality set. The E1 family consists of:
- the rigid 13-square core (10 axis-parallel squares with all 4 corners occupied, the 2x3 tilted block at 50.195°, and square 7 at 36.624°);
- the two sliders 4 and 13. Near E1 they act as struts: point-to-face-segment constraints dist >= 1, from corner (L-1, 2) of square 16 to a face of square 8, and from corner (L-2, 1) of square 12 to a face of square 3. The feet sit at offsets 0.213 and -0.196 inside faces of half-length 0.5;
- the one-sided +x slide of corner square 2, which also needs square 9 to make way;
- rattler 9, which translates about 0.07 and rotates by at most about 1e-3 rad.
So the equality set is a semialgebraic family of dimension about 5-6, not a point.

Consequences for the chart and the cover:
- The local chart must drop square 9's coordinates.
- The cover must accept leaves whose centre enclosure for square 9 is the whole pocket.
- D4 acts freely on E1, so there are 8 labelled images plus relabellings. Each leaf that contains E1 must be matched exactly to one image, following jlevy's matching guard (images more than 1/8 apart).

2) The margin profile outside the ball.
- With strut-reduced first-order moduli (side-growth 0.0135, sibling float), the margin at the ball boundary is about 0.0135*rho, roughly 1e-5 for rho = 1e-3.
- My own probes (float SLSQP with branch reselection; every output checked as a genuine packing by a separating-axis test to 1e-15; each is an upper bound on the true fixed-angle optimum):
  - theta7+ rises 0.0136/rad at 1e-3, and by 1.35e-3 at 0.06 rad and 2.85e-3 at 0.1 rad. It crosses the Burns level U+0.00212 at about 0.080 rad (4.6°).
  - theta7- is steep: 0.286/rad.
  - theta3- rises 0.055/rad; Burns level at 0.032 rad.
  - The block angle (six squares together, negative direction) rises 0.10/rad; Burns level at 0.020 rad.
  - Block plus square 7 together rise 0.34/rad.
- So a region far larger than any achievable ball (20-80x rho) needs exact full-square certificates at margins between 1e-5 and 2e-3.
- A rotational-core relaxation loses about 0.86 in side per radian of box width. Near E1, angle-box widths along theta7 must therefore stay below about 0.016*d.

3) Corner contacts. 9 of E1's 10 axis-tilted contacts are corner vertex-edge contacts. Any relaxation that trims corners loses about 0.0015 in side (non-packing witnesses at 4.674). Layer 2 must therefore use exact full-square separating-axis geometry within about 0.04 of E1.

4) Near-optimal competitors. They are not local-theorem problems, but they are the sharpness test for Layers 1-2:
- Burns, 4.677648294965 = U+0.00212: 11 axis-parallel squares plus 6 at 39.63°. Its sign pattern differs, with square 7 joining the cluster. It lies in k=6, adjacent to E1's k=7 profile.
- Then 4.678575 (U+0.0030), 4.678926 (U+0.0034), Cantrell's symmetric 4.680125 (U+0.0046), and 4.681690 (U+0.0062).
- One sub-search found about 73 distinct values below 4.70.
Every profile class and every angle box containing these must close with a certified bound of at least U. That is achievable in principle, since the margin is at least 0.002, but it needs about 0.045% relative sharpness: unprecedented at n=17 for counting, and rung-0-sized (1e13+ nodes) for cell trees.

5) Exactness. U is irrational of degree 18, so rational leaf bounds compare strictly through U's isolating interval, as at n=11. The only place where no rational slack exists is the stress certificate, which must be exact in K.

## computational_requirements
Numbers below are either computed or re-derived by me, or cited, and are labelled as such.

(a) LOCAL-E1:
- Exact K-arithmetic (degree 18) linear solves for 32-512 branches, plus an interval second-order remainder bound over a 48-coordinate box.
- Minutes to hours of CPU; sympy or flint is enough. Replaying the legacy LOC certificate takes 3 s.
- Engineering effort dominates: 3-6 weeks.

(b) Calibrated E1-blind search:
- 1000-3000 CPU-hours, i.e. 4-12 days of wall time on 10 cores.
- It needs a descent filter, because jlevy found that quench "local minima" are often stalls.
- Precision: float64 search, then exact admission: dilation, rational reconstruction, and a Sturm comparison with U (the repo pipeline already exists).

(c) Ceiling-first pilots:
- Angle-profile LP: column generation over poses on public Kleddamag/R052 atoms, 10-50 CPU-hours.
- Orientation-fixed covering LP for E1's and Burns's orientation sets at side U: under 10 CPU-hours.
- Search for 34 squares with no pairwise-overlapping triple at S = 4.63 and 4.64: 50-200 CPU-hours.
- A full native certification of R052 is about 15 CPU-hours (jlevy estimate).

(d) Lean:
- Restoring mathlib: hours.
- Exact upper bound: about 816 sign certificates in K via verified interval Horner. Kernel evaluation may take hours; a compiled checker with documented trust takes minutes.
- Formal LOCAL-E1: similar scale, plus the rational stress data.

(e) The full proof by the only known architecture (arithmetic mine, inputs cited from jlevy exp-232/exp-234/X-046):
- n=11 rung 0: 1.70e8 nodes, 8.6e8 LPs, about 95 core-hours, i.e. 2.0e-3 core-seconds per node; 5.5 GB for 1.2e8 leaves.
- Growth per added square: 6-7x (jlevy), or 9.52x as the geometric mean from 229 nodes at n=5 to 1.7e8 at n=11.
- n=17 fixed-angle analogue: 7.9e12 to 1.3e14 nodes. At 4-6e-3 core-seconds per node that is 8.8e6 to 2.1e8 core-hours: 60-1500 workstation-years on 16 cores, with 0.26-4 PB of certificate.
- One 16-core workstation-year is about 1.3e11 nodes.
- Covering the angle neighbourhood N with first-order bounds costs about 6.5e7 boxes per shell (my product over 13 measured angular rates, with the sibling core-loss c = 0.86/rad).
- Total: at least 1e16-1e20 nodes, versus the roughly 1e11 per year a workstation can run: short by 5-9 orders of magnitude.
- Full proof conclusion: infeasible at workstation scale without a per-node bound improvement of at least 1e6. For comparison, Markót's decisive circle-packing improvement was 40-100x.

(f) Tools: python/numpy/scipy/HiGHS for proposals; exact rationals and K arithmetic (sympy or python-flint) for certificates; an independent reader for every tree; Lean 4 with mathlib. Adopt jlevy's exact_lp, fixed_angle_tree and reader, and the Kleddamag/Guzhou sweepers, rather than rebuilding them.

(g) My own probe:
- Scripts: /private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/2738d2bd-fe5d-4145-8fbd-47cb8c86561e/scratchpad/arch-skeptic/valley.py and valley2.py.
- Outputs: th7pos.log, th7neg.log, th3neg.log, blockneg.log and block7neg.log in the same directory.
- Cost: under 3 CPU-minutes in total.

## milestones
- {"milestone": "M1 LOCAL-E1: exact quantitative local optimality and isolation of the E1 family (rigid core, sliders as struts, square-2 slide, rattler 9) and its 8 D4 images, with an explicit radius; target rho >= 1e-3, fallback >= 3e-4.", "value": "Highest value per unit of effort. It would be the first rigorous local-optimality theorem at n=17, and the first for a record packing with a rattler and sliders. Every future proof needs it. It fixes the ball that any global cover must reach, and it can be published as a short note beside jlevy's BC-240. Nobody else is working on it. P(rho >= 3e-4) = 0.7; P(rho >= 1e-3) = 0.4.", "effort": "3-6 weeks solo with AI; CPU minutes to hours; exact arithmetic in K (degree 18).", "kill_criterion": "If an exact stress fails on any reduced branch (a genuine extra first-order flat mode), allow at most 4 more weeks for a second-order argument. If the final rho is below 1e-4, publish it as a local theorem and formally declare the global cell-tree route dead at current relaxations."}
- {"milestone": "M2 Calibrated, E1-blind search campaign (test of conjecture G). Calibrate first on the n=11/18/19 records and on the Dec-2025 n=28 record; add a descent filter; measure the E1 hit rate p; then run at least 30/p E1-blind starts with exact admission.", "value": "The only milestone that can overturn the whole question. A packing below U would be a headline record and would make OPT moot. Otherwise it yields a replicable null with hit-rate statistics, which replaces the unarchived legacy claim of 36,905 minima and a 0.56% hit rate. P(finds L < U) = 0.03-0.07. P(a clean, publishable null) = 0.9.", "effort": "2-3 weeks of engineering plus 1000-3000 CPU-hours; runs in parallel with M1.", "kill_criterion": "Stop at 30/p starts or 3000 CPU-hours with no improvement. If a candidate below U appears, stop everything else and admit it with two independent exact checkers."}
- {"milestone": "M3 Three one-week pilots that measure a method's ceiling before anything is built on it: (a) an angle-profile LP at side U on public atoms (does any tilt set B away from the E1/Burns profiles carry excess?); (b) the orientation-fixed fractional packing number at side U for Burns's exact orientations {0°x11, 39.63°x6} and for E1's; (c) a search for 34 squares in [0,S]^2 with no pairwise-overlapping triple at S = 4.63 and 4.64. Such a family refutes every capacity-one counting certificate at S (jlevy's derived ceiling lemma).", "value": "Decides, cheaply, whether counting can act as a bridge into the heavy-tilt regime (M8, Burns exclusion) and whether a new universal-bound campaign (M6) is worth running. Each outcome can be a short ceiling note. P(at least one positive, i.e. some non-trivial class excludable by counting at U) = 0.35.", "effort": "About 1 week each; 10-200 CPU-hours each.", "kill_criterion": "If a dual fractional witness at U exists for every tested B and for Burns's orientation set, retire counting as a bridge and drop M8. If (c) finds a 34-family at 4.63, drop M6."}
- {"milestone": "M4 Lean: exact s17 <= U (Bidwell's packing at U itself, replacing the current U + 1e-5), then a formal LOCAL-E1. Restore the mathlib build first.", "value": "The first formal exact upper bound with a degree-18 algebraic side, and a novel formal local-optimality theorem. Both are stable, small, high-signal artifacts. P(upper bound) = 0.7; P(formal local theorem) = 0.3.", "effort": "1 week to restore the build; 3-6 weeks for the upper bound; 2-4 more months for the local theorem.", "kill_criterion": "If kernel evaluation of the roughly 816 K-sign certificates cannot finish in about a day, switch to a verified compiled checker with documented trust. Never attempt to formalize Layer-2 trees."}
- {"milestone": "M5 Technology gate: a per-node hybrid bound that prices all pairs at once, via fixed-orientation counting or threshold atoms inside the separating-axis cell tree. Test on the n=5 control (229 nodes) and then on jlevy's n=11 rung-0 box (1.7e8 nodes).", "value": "The only item that could reopen a global proof. It also helps settle n=11, which is the right first target for any generic-optimum method; collaborate with jlevy's BC-384 rather than duplicate it. P(>= 1e3x fewer nodes) = 0.15-0.2; P(>= 1e6x) <= 0.05.", "effort": "2-4 months; tens to hundreds of CPU-hours for pilots.", "kill_criterion": "If after 2 months the reduction on the n=11 rung-0 box is below 1e3x (the tree does not drop below 1.7e5 nodes), shelve every n=17 global branch-and-bound plan (M7 and the full proof)."}
- {"milestone": "M6 Universal lower bound >= 4.63 via a genuinely new mechanism: regional capacity from proven small-n values (e.g. at most 4 squares in any box of side < 2+1/sqrt2); conditional covering values after branching on 1-2 poses; Sherali-Adams level 2 or Lovász theta on a sound pose-cell conflict graph.", "value": "Moderate. It would be the frontier headline in a crowded race (Guzhou, Kleddamag). It shrinks the window [L0, U) but does not touch the E1/Burns class. P(>= 4.625) = 0.3; P(>= 4.63) = 0.2; P(>= 4.64) = 0.07; P(>= 4.65) = 0.02.", "effort": "2-4 months; 100-1000 CPU-hours.", "kill_criterion": "Compute the enriched relaxation's dual ceiling first. If it is below 4.63, or M3(c) caps it, stop. Never pursue gains under +0.005."}
- {"milestone": "M7 n=17 rung 0: E1 is globally optimal at its own angles (10 squares at 0°, 6 at theta*, 1 at theta7*, each within 1e-6 in half-tangent; centres free). This is the analogue of jlevy's T-035/T-036.", "value": "The first optimality statement with an equality case for a family containing E1. P = 0.05-0.1 unconditionally within 18 months; about 0.35 conditional on M5 achieving at least 1e4x.", "effort": "Infeasible before M5: 7.9e12 to 1.3e14 nodes, i.e. 60-1500 workstation-years. With M5 at 1e4x: 3-6 months.", "kill_criterion": "Stop if M5 fails, or if a pilot over 1/256 of the subtrees extrapolates to more than 1e11 nodes."}
- {"milestone": "M8 Far-region profile theorem: every packing with L < U has at least m squares with tilt >= alpha. Targets: (4, 10°), then (5, 20°). Currently m = 3 with small alpha.", "value": "High. It would be the first profile theorem reaching the heavy-tilt regime and the missing far-region ingredient that jlevy identified. It still leaves the E1/Burns class untouched. P(4, 10°) = 0.3; P(5, 20°) = 0.1-0.15.", "effort": "2-4 months, only after M3(a) comes back positive.", "kill_criterion": "Stop if M3(a) is negative, or if the dual witnesses persist after adding threshold and capacity atoms."}
- {"milestone": "M9 Complete s17 = U, with Lean.", "value": "Would settle the problem; it would be the first proven square-packing optimum with a generic algebraic side. P <= 0.01 within 3 years; <= 0.003 with full Lean; about 0.03 within 10 years, conditional on G being true.", "effort": "Unbounded at present. It requires M1 + M5 (at least 1e6x) + M8 + Burns exclusion + capture.", "kill_criterion": "Do not start until M5 has passed and n=11 is settled by some party."}

## biggest_risks
- G could be false: P(s17 < U) is about 0.10-0.15 in my estimate; I have not verified the Manifold figure of 41% or its resolution criteria. Every proof effort would then be wasted, which is why M2 runs first and in parallel.
- The fixed-angle cell tree explodes, and this is measured, not hypothetical. At n=11 one measure-zero box took 1.7e8 nodes. Growth is 6-9.5x per added square, so the n=17 analogue is 8e12-1.3e14 nodes. Without a per-node bound that prices all pairs at once, there is no global proof at workstation scale.
- E1's valley is flat (theta7+ at 0.0136/rad; below the Burns level out to about 0.08 rad). The achievable local ball (about 1e-3) is 20-80x smaller than the region where counting provably cannot help and full-square certificates with margins of 1e-5 to 2e-3 are required. This is the cluster problem, and the n=11 per-row second-order route is already proven capped.
- LOCAL-E1 may come out much smaller than hoped. Risks include the one-sided square-2 slide, curvature from the slider/rattler interplay, and the full-system modulus of only 0.00135 before strut elimination. A radius below 1e-4 would make any capture step hopeless.
- Correlated errors and harness-level unsoundness. The repo history includes a 'VERIFIED' substring bug, float underflow producing false INFEASIBLE results, an OR-as-AND stress error, and bounds rounded upward. Any new PROVED or INFEASIBLE needs an independent reader, integer leaf counts, exit codes, and negative controls. Audits by agents of the same model are not independent.
- A crowded field. Guzhou and Kleddamag dominate counting, and jlevy is ahead on method at n=11. The scooping risk is high for M6 and M5 but low for M1, M4 and M8. Duplicating public infrastructure wastes months.
- Process overhead and tiny increments, which are the repo's documented failure mode: about half of the commits were dispatch/record, audits were admitted for tautological ceilings, and effort went to a +8.9e-6 bound harvest and to easy small-k classes far from E1.
- Lean infrastructure fragility (mathlib was deleted in place) and kernel-evaluation cost for degree-18 arithmetic. Formalizing anything beyond Layers 3-4 at workstation scale is unrealistic.

## first_three_concrete_steps
- Weeks 0-4, LOCAL-E1 exact. Rebuild E1 in K from the tex formulas. Implement strut elimination for squares 4 and 13, with point-to-face-segment constraints whose feet are at offsets 0.213 and -0.196. Drop rattler 9 from the chart and parametrise the square-2 slide. Enumerate all reduced branches with gap and branch-completeness guards (22 contacts, 512 distinct linearisations, then 32/64). Solve exact positive stresses in K. Bound the second-order remainder by interval arithmetic on the box of radius 1/64, and output (rho, C) as in BC-240. Controls: reproduce Trump's rho = 4.04e-3 at n=11 with the same code, and replay the legacy LOC certificate (rho = 6e-6) as a lower anchor. Give the closure chain a written review by a separate reviewer, not a same-model rubber stamp.
- Weeks 0-3, in parallel on the CPU: a calibrated E1-blind search. Build a basin-hopping/SLP search with a descent filter and exact admission (dilation, rational reconstruction, Sturm comparison with U). Calibrate the hit rates on the n=11, 18 and 19 records and on the Dec-2025 n=28 record. Then run 1000-3000 CPU-hours from uniform, E1-blind starts, and log every distinct descent-stable minimum below 4.70 together with its orientation-class structure. This is the kill-switch for the whole program.
- Weeks 1-4: three ceiling-first pilots of about a week each. (a) Angle-profile LP at side U on the public Kleddamag/R052 atoms, reading the dual support as a function of the excluded tilt set B. (b) Orientation-fixed covering LP at side U for Burns's orientations {0°x11, 39.63°x6} and for E1's. (c) A search for 34 squares with no pairwise-overlapping triple at S = 4.63 and 4.64. The outcomes decide go/no-go for M6 and M8 and set the sharpness any Burns exclusion needs. After these three, decide whether to open M5 on n=11. Do nothing at n=17 scale until M5 shows at least a 1e3x node reduction on jlevy's rung-0 box.

## probability_estimates
Honest estimates for one researcher with AI assistance and a workstation (10-16 cores). These are my judgements, informed by the measured costs above.

Conjecture and full proof:
- G true (s17 = U): 0.85-0.90.
- Complete proof of s17 = U:
  - within 3 years: <= 0.01;
  - within 10 years: about 0.03 (conditional on G);
  - with full Lean formalization: <= 0.003 within 3 years.
- For comparison, n=11 (strictly easier on every axis) settled by anyone within 2 years: about 0.2-0.3.

Milestones:

| Milestone | Outcome | Probability |
|---|---|---|
| M1 LOCAL-E1 | explicit rho >= 3e-4 | 0.7 |
| M1 LOCAL-E1 | rho >= 1e-3 | 0.4 |
| M1 LOCAL-E1 | rho >= 4e-3 (n=11 level) | 0.1 |
| M2 search | finds a packing with L < U | 0.03-0.07 |
| M2 search | clean, calibrated null | about 0.9 |
| M3 pilots | at least one positive (some non-trivial class excludable by counting at U) | 0.35 |
| M3 pilots | Burns orientation class excluded by orientation-fixed counting at U | 0.1 |
| M4 Lean | exact s17 <= U | 0.7 |
| M4 Lean | formal LOCAL-E1 | 0.3 |
| M5 per-node bound | >= 1e3x node reduction at n=11 | 0.15-0.2 |
| M5 per-node bound | >= 1e6x (what n=17 needs) | <= 0.05 |
| M6 new universal bound | >= 4.625 | 0.3 |
| M6 new universal bound | >= 4.63 | 0.2 |
| M6 new universal bound | >= 4.64 | 0.07 |
| M6 new universal bound | >= 4.65 | 0.02 |
| M7 n=17 rung 0, E1 optimal at its own angles, within 18 months | unconditional | 0.05-0.1 |
| M7 n=17 rung 0 | conditional on M5 >= 1e4x | 0.35 |
| M8 profile theorem | (m=4, alpha=10°) | 0.3 |
| M8 profile theorem | (m=5, alpha=20°) | 0.1-0.15 |
| Profile exclusion of all classes except E1/Burns neighbourhoods at L = U | — | < 0.02 |
| Restricted optimality with varying angles in the class "10 axis + 7 tilted" | — | < 0.03 |

Hardest single obstacle, rated as the binding constraint with confidence about 0.8: Layer 2. This is the exact full-square exclusion of the heavy-tilt near-profile region around E1 and Burns (6-7 squares at 36-40°), with margins of 1e-5 to 2e-3. No known per-node bound makes the separating-axis tree tractable; the extrapolated 8e12-1.3e14 nodes are for a single fixed-angle box.

## calibration_plan
Every instrument is validated on known cases before it touches n=17. The plan also records concrete pass/fail numbers.

1) Local-theorem pipeline (M1).
- Reproduce jlevy's BC-240 for Trump n=11: rho_row = 808514697/2e11 ≈ 4.04e-3 and C_row ≈ 12.87, with all 128 derivative-distinct cones zero. Our code must match to within a factor of 2.
- Run it on s(5) = 2+1/sqrt2 (central 45° square) and on s(10) = 3+1/sqrt2 (Stromquist). The latter tests slider handling, because its optimum has sliding freedom.
- Replay the legacy E1 LOC (132 identities, rho = 6e-6) as a negative/anchor control.
- Adversarial check: seed perturbed E1 poses inside the claimed ball and confirm by local optimization that none has L < U. Use my valley scripts as a starting point.

2) Cell-tree and per-node-bound pipeline (M5, M7).
- The n=5 control ("four axis + one at theta" around 45°) must close; jlevy needs 229 nodes.
- The n=11 rung-0 box (1.7e8 nodes) is the benchmark. A new bound counts only if it closes that box in at most 1.7e5 nodes, with an independent reader accepting every leaf.
- Negative controls: boxes whose target lies above a known feasible side must stay open, and deliberately tampered certificates must be refused. The jlevy preset already has both: 27/10 closes and 3001/1000 stays open.

3) Counting and profile pilots (M3, M6, M8).
- Positive controls:
  - reproduce Stromquist's 0°/45° theorem for n=11 (side >= 2+4sqrt2/3 = 3.8856);
  - reproduce the repo's CM9 (tau(1) > 9° at V) and k <= 2 exclusions;
  - reproduce the point-weight ceiling nu*(149/32) >= 17.087.
- Negative controls:
  - the E1 profile and Burns's profile at side U+0.003 must NOT be excluded;
  - every accepted certificate must fail when the container is enlarged beyond its claimed side.

4) Search (M2).
- Calibrate hit rates on the Dec-2025 n=28 record (the repo's RETRO found it in 1 of 300 starts, and got 0 hits at n=29), on Trump n=11, and on the known n=18/19 records.
- Require E1 to be rediscovered from E1-blind starts at a measured rate p. Only then is a null over at least 30/p starts informative.

5) Lean (M4).
- First formalize s(5) <= 2+1/sqrt2 and a degree-8 Trump upper bound as dry runs of the algebraic-sign infrastructure.
- Then do E1. Record kernel times to decide between kernel checking and a verified compiled checker.
