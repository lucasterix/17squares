# Result: arch-relaxation

## name
RCB-17: relaxation-guided conditional branch-and-bound. Point and clique LPs prune the far region at L = U, exact fixed-angle leaves handle the rest, and exact local lemmas finish at E1 and the near-U basins.

## one_paragraph_pitch
Convex relaxations of the pose conflict graph cannot prove s17 = U on their own. A packing exists at U, and every finite outer-cell certificate has a coarseness loss. Their static reach at n=17 is about 4.62-4.645. This run's numbers (float): the unshrunk point LP has nu*(4.645) >= 17.005 from an exact-depth primal, so no point-weight certificate reaches 4.645. Box capacities taken from small-n facts never bind on fractional optima. Reduced-cost fixing with the global dual at U removes only 1% of pose space. What relaxations do well is conditional pruning. At L=U, fixing one square at the container centre cuts the residual point-LP bound to 14.00 (axis-parallel) or 14.84 (45 deg), against the 16 needed. So the proposal uses them as the node-bound engine of a D4-reduced spatial branch-and-bound run directly at L=U. It branches first on tilt-class counts, then on the most central square (the anchor), then on further squares that the LP spreads fractionally. Each pruned node is certified by an exact rational dual (point weights, clique/threshold groups and class multipliers) checked over an outer cover of the node. When all tilts are pinned, the node switches to exact fixed-angle disjunctive LPs. It stops at exact local lemmas around the E1 family (8 D4 images, rattler 9, sliders 4 and 13) and around each basin just above U (Burns +0.0021, Cantrell +0.0046, ...). A single researcher can realistically push the rigorous window to about [4.625-4.635, U) statically. With conditioning, perhaps [4.65-4.665, U) (conjecture). The last ~0.01 needs exact 3-body geometry and the local lemmas.

## architecture
0. FORMULATION. P_L is the set of poses (c, theta mod pi/2) whose unit square lies in [0,L]^2. A packing is an independent 17-set in the conflict graph G_L. The exact pair oracle is the octagon test: the squares are disjoint iff max over the 4 edge normals n of |<c2-c1,n>| >= (1+|cos d|+|sin d|)/2. D4 acts on P_L. Every relaxation below bounds alpha(G_L) or a conditioned version of it.

1. RELAXATION LADDER: reach, rigor and cost. COMPUTED items are from this run; all are float numerics.
R0 point LP. The primal is a fractional packing with pointwise depth <= 1; the dual is point weights.
- Calibration n=5 (exact vertex separation): nu*(2.70) = 4, dual checked on 4e7 random poses, so s5 >= 2.70 against s5 = 2.7071.
- Calibration n=6: nu*(2.95) in [5.6, 5.835], so s6 > 2.95 against 3.
- n=11 (jlevy): point ceiling 3.8288 against best packing 3.8771.
- n=17 COMPUTED: warm-started column generation with exact vertex-probe depth rows gives valid fractional masses 17.005 at L=4.645 and 17.080 at L=4.66. So nu*_pt(4.645) > 17, and the point-weight cap drops from Team B's 149/32 = 4.65625 to 4.645.
- Lower bounds at 4.625 and 4.635 were still below 17 when the runs stopped (16.90 and 16.96, not converged). The ceiling therefore lies in about [4.594, 4.645]; I estimate 4.62-4.64.
- Methodological warning (COMPUTED): 0.01-raster row separation is exploited by column generation. On the 4.645 support the exact depth was 2.22, and the value fell from 17.22 to 16.33 once exact rows were imposed. Exact separation is mandatory.

R1 clique/threshold LP (QSTAB restricted to generated cliques).
- Key observation: a k-of-m point group with 2k > m defines a clique of G_L, because two open squares that each contain k of the m points share one of them. So every 2-of-3 and 3-of-5 threshold atom (Kleddamag 4.61979, Guzhou 4.62002) is a clique inequality. QSTAB dominates all threshold certificates, and theta dominates QSTAB.
- Team B's witness violates 2-of-3 cuts by up to 11.8% (40 triples), so R1 strictly improves on R0.
- At n=11, R1-type certificates gained +0.046 over R0 and came within 0.0021 of optimal. At n=17 they currently sit only about 0-0.02 above the R0 ceiling.
- The R1 ceiling at n=17 has never been computed. My heuristic triple separation never fired because it was gated behind raster rows, so that run measured nothing. Estimated reach: 4.62-4.65.

R2 regional capacities from small-n facts (<= 4 squares in a box of side < s5, and so on).
- COMPUTED on Team B's W1192 witness: maximum box masses are 1.00, 3.30, 3.88, 8.32, 8.83 and 9.79 against caps 1, 4, 5, 9, 10 and 12. None binds.
- Fractional optima do not overload regions; they interleave. Keep R2 only as a cheap node pre-filter.

R3 Lovász theta / de Laat-Vallentin 2-point SDP on a sound cell graph.
- Construction: cells are vertices, an edge means every pose pair conflicts, and cells are small enough to hold at most one square.
- It is rigorous with rational LDL^T, but globally impossible. jlevy measured 44% edge density and about 1.4e7 cells per D4 class at n=11. At n=17 a coarseness loss <= 0.01 needs about 3e7 cells per class.
- Use it only at deep nodes whose residual has at most about 2000 cells, where an odd-hole-type fractional value (2.5 instead of 2) blocks R0/R1.

R4 Sherali-Adams / Lasserre.
- The hierarchy is exact at level alpha (finite convergence for packing graphs), but pair variables on 1e5-1e7 cells are infeasible.
- SA level 1 amounts to conditioning on one square's pose. Branching realises it adaptively, which is Stage B.

2. STAGE A: static window shrink.
- Map the R0 and R1 ceilings by primal column generation with exact rows (and exact clique separation for R1).
- Then produce a rigorous R1 certificate at L0 in the Kleddamag/Guzhou style: about 1e4 angle intervals, about 2e4 points, about 5e3 groups, inner cores and exact rationals.
- Realistic L0 is 4.625-4.635. The capture at U does not logically need this stage, but it calibrates the tools, seeds the node duals, and supplies L in [L0, U] for any jammed-packing (KKT) variant.

3. STAGE B: conditional branch-and-bound at L = U (the far-region engine).
Node definition:
- a range of tilt-class counts n_b over the classes T0 = [0, 1/64 rad], T1 = (1/64 rad, 9 deg], T2 = (9, 21], T3 = (21, 33], T4 = (33, 45];
- a list of anchored squares, each with a pose cell (centre box x tilt interval).

Node bound:
- The residual R1 LP is taken over the poses that avoid every anchor's certainly-occupied core (the intersection of all poses in the anchor cell).
- It includes class rows: sum over poses Q in class b of x_Q = n_b minus the anchors in b.
- Prune the node if the bound is < 17 - #anchors.
- Certificate: a rational dual verified over an outer cover of the residual pose space.
- Reduced-cost fixing with the parent's dual is applied at every node.

Branching order. It follows X-026 neutrality: condition where the LP is fractional, never where it is integral (corners, flush wall squares).
- B1: the tilt-count vector, C(21,4) = 5985 vectors, pre-pruned by the accepted k <= 2, k = 4 / tilts <= 13.5 deg and FC1-RANK lemmas.
- B2: the most central square. Branch on its centre offset and tilt bin, plus a complementary branch 'no centre within R*' that restricts every centre. COMPUTED at L=U (float, sampled duals): an exact central axis anchor gives residual <= 14.00, a central 45-deg anchor gives <= 14.84, and 16 is needed. A 45-deg anchor at offset 0.46 did not converge (raster value 15.87, no valid bound). E1's own most central square is square 8 at offset 0.46 and tilt 39.8 deg, so B2 must keep a neighbourhood of that pose (and the Burns analogue) and prune the rest.
- B3: next anchors at the slots of largest fractional mass spread. The LP optimum carries about 4.4 mass at tilts 30-45 deg, against 7 tilted squares in E1.
- B4: the wall and ring pattern, last.
- COMPUTED reduced-cost fixing at U with an unconverged global dual (W' = 17.72, gap 0.72): 1.0% of pose space is eliminated, 27% has r > gap/2, and 62% has r > gap/4. The minimum reduced cost is about 0 at every tilt from 0 to 45 deg, so no tilt class is excluded. E1's 17 reduced costs sum to 0.704, which nearly saturates the gap. Fixing only pays after conditioning.

4. STAGE C: exact leaves.
- Once every square has a small cell and tilt bin, replace R1 with the fixed-angle disjunctive LP. For each close pair, choose one of the 8 octagon facets as separator; the minimum of L over centres is then an LP.
- Tilt bins enter through interval Taylor coefficients.
- Branch on the most violated facet choice or the widest tilt bin; prune when LP min L > U with an interval-safe margin.
- Because it uses exact full-square geometry, it contains E1's 9 vertex-edge corner contacts. The non-packing witnesses at 4.674 do not apply to it.

5. STAGE D: local lemmas at the survivors.
- LOCAL-E1 in K = Q(U), degree 18. Replace sliders 4 and 13 by point-to-face struts and drop rattler 9. Numerically E1 is then first-order sharp except for the one-sided +x slide of square 2, with modulus about 0.0135; the stress has 43 positive multipliers.
- The lemma should give L >= U throughout a sup-norm ρ-neighbourhood of the E1 family: 8 D4 images x slider intervals x rattler cage.
- A LOCAL-BASIN lemma is needed for each catalogued basin with L_b - U below the Stage C resolution.
- A surviving leaf outside every chart is a new basin: either a counterexample to G or a new lemma.

6. COMPLETENESS.
- Canonical labels come from the anchor order. D4 is removed by placing the central anchor in the fundamental triangle, with explicit branching on ties.
- Cells are explicit rational boxes, and an independent verifier checks both the cover and every certificate.

7. WINDOW (single researcher).
- Stage A: [4.625-4.635, U) rigorous.
- Stage A+B evaluated at L0 < U: [4.65-4.665, U) plausible (conjecture), since conditioning margins are large away from E1-like structure.
- Left for other methods: roughly [4.665, U). There 2-body/core relaxations provably fail (witnesses at 4.674), and only Stages C+D can work.

## key_lemmas
- {"name": "DUAL-CELL (weak duality over outer cells)", "statement": "Suppose y >= 0 on points, z >= 0 on clique groups (k-of-m with 2k > m) and multipliers mu_b on the class rows satisfy: for every pose Q in the residual pose domain of a node, charge(Q) = sum_p y_p[p in int Q] + sum_g z_g[|g ∩ int Q| >= k_g] + mu_class(Q) >= 1. Then every packing in the node has at most sum y + sum z + sum_b mu_b n_b free squares.", "status": "known/accepted in repo (point and 2-of-3 cases: Kleddamag, Guzhou, WP147); class rows are new-plausible", "proof_strategy": "LP weak duality, plus the fact that disjoint open squares share no interior point. Verify charge >= 1 over angle-interval x centre-box cells using inner cores and exact rationals.", "risk": "Low for validity. The real risk is certificate size and the coarseness loss of the cells."}
- {"name": "THRESHOLD-IS-CLIQUE", "statement": "For any finite point set S and any k > |S|/2, the poses Q with |int Q ∩ S| >= k are pairwise conflicting. Hence all threshold certificates are clique inequalities, and QSTAB and theta dominate every point+threshold certificate.", "status": "new-plausible (elementary)", "proof_strategy": "Pigeonhole: two k-subsets of S with 2k > |S| intersect, and an interior point shared by two open unit squares means they overlap.", "risk": "None as a statement. Its value is methodological: the ceiling of all threshold methods equals the QSTAB value restricted to point-defined cliques."}
- {"name": "POINT-CEILING-17", "statement": "nu*_pt(L) > 17 for L >= 4.645 (unshrunk squares, all orientations), so no point-weight certificate reaches 4.645. COMPUTED float value: 17.0046 at 4.645 and 17.080 at 4.66, with exact vertex-probe depth <= 1.", "status": "new-plausible (float; exact polish pending). The known exact cap is 149/32 = 4.65625 (Team B W1192, mass 17.087).", "proof_strategy": "Freeze the support of polished_17_4.645 / polish2 runs, re-solve the fixed-support LP in rationals, and verify depth <= 1 exactly over the arrangement vertices, as with nu_depth_check.py for W1192.", "risk": "Low-moderate. The margin is only 0.0046, and rounding the rationals may cost that much, in which case retry at 4.65."}
- {"name": "CENTRAL-ANCHOR", "statement": "At L = U, no packing has an axis-parallel or 45-degree square centred within distance r0 of the container centre, for some explicit r0 > 0. COMPUTED float with sampled dual: an exact central anchor gives residual nu* <= 14.00 (axis) or <= 14.84 (45 deg), against 16 needed.", "status": "new-plausible", "proof_strategy": "Use the certainly-occupied core of the anchor cell (centre box of radius r0, tilt bin). Solve the D4- or C4-symmetric residual LP and verify its rational dual over the residual cells. Then sweep over tilts using the C4 symmetry of a centred square.", "risk": "Moderate: the margin shrinks as the anchor cell grows. Offset anchors near E1's square-8 pose (offset 0.46, tilt 39.8 deg) cannot be pruned at U, by construction."}
- {"name": "CLASS-COUNT LP", "statement": "For every packing with tilt-class count vector n, the multicommodity point/clique LP with class rows x(T_b) = n_b has value >= 17. Vectors whose LP value is < 17 are excluded.", "status": "new-plausible", "proof_strategy": "Each packing yields an integral solution with those counts. Certify with DUAL-CELL including class multipliers.", "risk": "Low for validity. It may prune only extreme profiles, because the LP slack at U is 0.3-0.7."}
- {"name": "REDUCED-COST FIXING", "statement": "If a dual has value W and charges >= 1 on all poses, then every packing satisfies sum_k (charge(Q_k) - 1) <= W - 17. So at most j squares have reduced cost > (W-17)/j.", "status": "known (integer-programming technique), new application", "proof_strategy": "Direct consequence of weak duality applied to the 17 poses of a packing.", "risk": "COMPUTED: weak without conditioning (1% of pose space eliminated at U with W' = 17.72). Useful only at conditioned nodes with small gaps."}
- {"name": "FIXED-ANGLE DISJUNCTIVE LP (leaf)", "statement": "For fixed tilts (or tilt bins with interval coefficients) and one chosen separating octagon facet per close pair, min L over centres is an LP whose value lower-bounds L for every packing in the leaf. Taking the union over facet choices is exact.", "status": "accepted idea in repo (ideas.txt) and in X-045; not implemented", "proof_strategy": "The octagon (Minkowski-sum) separation is exact for two squares. Handle tilt bins with first-order Taylor and a Lipschitz remainder. Branch on the facet choices of violated pairs.", "risk": "Combinatorial explosion of facet choices near E1/Burns (about 40 close pairs) and fine tilt bins (1e-2 to 1e-3 deg)."}
- {"name": "LOCAL-E1", "statement": "There is an explicit rho > 0 such that every packing whose poses lie within sup-distance rho of some D4 image of the E1 family (sliders 4 and 13 on their strut ranges, rattler 9 anywhere in its cage) needs L >= U, with equality only inside the family.", "status": "new-plausible (numerics: first-order sharp with modulus about 0.0135 except the +x slide of square 2; 43 positive multipliers)", "proof_strategy": "Exact Farkas/KKT certificates in Q(U) for each of the 32 strut branches. Add a second-order or one-dimensional argument for the square-2 slide, and a Lipschitz remainder for the radius.", "risk": "High impact: rho sets the leaf resolution (margin about 0.0135*rho in L). The legacy certificate only reached rho = 6e-6."}
- {"name": "LOCAL-BASIN (Burns and other near-U basins)", "statement": "Each catalogued local minimum with L_b in (U, U + delta_C) has a neighbourhood where L >= L_b - O(rho_b^2) > U. Examples: Burns 4.677648, Cantrell 4.680125, others at 4.6777-4.682.", "status": "new-speculative", "proof_strategy": "Same machinery as LOCAL-E1, in each basin's algebraic field or with interval Newton.", "risk": "An unknown number of basins, some possibly not rigid. Each costs a separate lemma."}
- {"name": "CAPTURE COVER", "statement": "The union of pruned nodes, Stage C leaves and Stage D charts covers the whole configuration space modulo D4 and labels.", "status": "design requirement", "proof_strategy": "Canonical anchor labelling, explicit rational cells, and an independent cover verifier.", "risk": "Label and D4 tie handling, and the rattler cage (infinitely many survivors), must be quotiented correctly."}

## sharpness_at_U
None of the relaxations R0-R4 is ever tight at U. A packing exists at U, so every relaxation value there is >= 17 (COMPUTED point-LP objective about 17.36 at U). Finite outer-cell certificates also lose c*h in L. Relaxations are therefore used only where a node's infeasibility margin at L = U exceeds that loss; exact sharpness comes solely from LOCAL-E1.

Margins near E1:
- Local growth is L >= U + 0.0135*dist to first order, except along the one-sided +x slide of square 2, which is second order.
- A local radius rho = 0.004 (the n=11 analogue) leaves a margin of about 5e-5 in L at the tube boundary; rho = 0.03 gives about 4e-4.
- Stage C must resolve that margin, so the tilt bins of the 7 tilted squares need about 0.01 deg and centre cells about 1e-4 near the tube. rho is the single most important parameter of the proof.

The E1 family:
- The capture target is a tube around a family, not a point: rattler 9 moves in its cage (3 dof), and sliders 4 and 13 move along their struts. Their feet stay interior (offsets 0.213 and -0.196).
- Stage B/C cannot prune inside the family (value >= 17 there), so such nodes go to the lemma. At leaves, square 9 is dropped (a 16-square exact LP) and sliders are replaced by struts.
- The 8 D4 images are handled by putting the central anchor in the fundamental triangle, with explicit tie branches.
- E1's most central square is 8 (offset 0.46, tilt 39.8 deg), which is what B2 must preserve. COMPUTED: a centred anchor at U is pruned by at least 1.16 units, so pruning power is large away from E1's anchor.
- COMPUTED: E1's reduced costs sum to 0.704 of the 0.722 gap under the global point dual. E1 saturates the dual, so no global-dual fixing can ever separate it; only geometry can.

Near-optimal competitors:
- Burns (11 axis + 6 at 39.63 deg) is infeasible at U by 0.00212 in L. That corresponds to about 0.286*dL = 6e-4 of overlap in the legacy probe metric, so Stage C would need tilt bins of about 0.02 deg. A Burns local lemma is preferable.
- Cantrell at 4.680125 (margin 0.0046) and the others at 4.6777-4.682 (margins 0.002-0.0065) are expected to fall to Stage C with moderate refinement, or to basin lemmas.
- Unknown basins in (U, U+0.01) will surface as surviving leaves.

Relaxations using cores, bars, pairwise S1/S2 conditions or orientation distance have non-packing witnesses at 4.674 and 4.6743. They drop E1's 9 vertex-edge corner contacts. So any node within about 0.0015 of U in its E1-like part must be decided by full-square geometry, which Stage C has because the octagon facets encode vertex-edge contacts exactly.

## computational_requirements
MEASURED in this run (shared Apple-silicon machine, load 10-65, numba plus HiGHS, 1-2 threads):
- D4 point LP at n=17 (24x24 initial sites, 1-deg/0.12 pose grid, random and local pricing): plateau in 10-25 minutes. Reaching about 1e-3 stationarity takes more than 1.5 h.
- Exact vertex-probe depth separation on about 3000 weighted squares: 0.1-1 s per round. It is mandatory: raster rows overstated the value by up to 0.9.
- Warm-started exact-row column generation: valid masses 17.005 at 4.645 in 900 s and 17.08 at 4.66 in 1020 s. The 4.625 and 4.635 runs stopped still below 17 (16.90 and 16.96).
- Conditional D4 LP with a central anchor: about 20 minutes. A group of order 2 is about 4x slower. No symmetry (ring conditioning) ran more than 70 minutes without converging.
- n=5 and n=6 LPs with exact rows: 1-13 minutes per L.

ESTIMATES:
- Stage A rigorous certificate at one L, at Kleddamag/Guzhou scale (7.9e3-1.6e4 angle intervals, about 1.9e4 points, about 4.5e3 groups, denominators 1e9-1e12): days to generate, 1-10 CPU-h to verify exactly.
- Stage B level 1: 5985 tilt vectors, most closed cheaply. Central-anchor cells at 0.05 x 1 deg within R* = 1.0: about 7e3 cells per surviving profile. At 5-20 CPU-min per float LP and 0.5-5 CPU-h per rigorous node, and 1e4-1e5 nodes, this is 1e4-5e5 CPU-h. Levels 2-3 multiply the survivors by 10-100 unless pruning concentrates near E1 and Burns.
- Stage C: each leaf LP is about 52 variables and <= 150 rows, about 1 ms. The tubes need 1e8-1e11 leaves, i.e. 30-3e4 CPU-h in interval or double-double arithmetic.
- Stage D: exact algebra in Q(U) (degree 18) takes minutes to hours; radius control is the real cost.
- Precision: floats for search, exact rationals for node duals, intervals for leaves, the number field for the lemmas.
- Total: about 1e5-1e6 CPU-h. That needs a cluster, not a single workstation.

UNFINISHED or partial runs (all under /Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/arch-relaxation/code/):
- polish2_4625.out and polish2_4635.out were at 16.90 and 16.96 at their 720 s limit, not converged.
- cond2_U_046_45.out (45-deg anchor at offset 0.46) did not converge; its raster value 15.87 is not valid.
- Earlier ring-conditioned run: ring.out, residual in [5.23, 8.46] against the 7 needed, inconclusive; the 4.6655 case was killed.
- n=6 at 2.99 was killed.
- The '+2-of-3' runs (r17_466_01.out, r17_4635_01.out) never added any group rows, because separation was gated behind raster rows. They measure the point LP only.
- Solution supports: sol_17_*.json. Reduced-cost results: rc_U_0.json and rc_profile_U_0.json.

## milestones
- {"milestone": "M1 Exact point-ceiling cap: polish the 4.645 fractional packing to exact rationals with mass >= 17", "value": "Proves that no point-weight certificate reaches 4.645, sharpening the 4.65625 cap. It also fixes the method lesson that raster separation is unsafe.", "effort": "1-3 days", "kill_criterion": "The exact polish falls below 17 at 4.645. Then retry at 4.65 and report 4.65 as the cap."}
- {"milestone": "M2 R1/QSTAB ceiling map at 4.625, 4.635 and 4.65, using exact clique separation (2-of-3, 3-of-5, general point-defined cliques) and exact depth rows", "value": "Says whether any global threshold certificate can exceed about 4.63. That decides how much Stage A is worth.", "effort": "1-2 weeks", "kill_criterion": "The R1 fractional value is >= 17 at 4.625. Global counting is then capped below 4.625, so stop Stage A beyond replicating the records."}
- {"milestone": "M3 Rigorous global R1 certificate above 4.62002, e.g. 4.625-4.63", "value": "A new record lower bound and a calibrated verifier for node certificates.", "effort": "3-8 weeks", "kill_criterion": "M2 ceiling below the target, or the certificate margin below 1e-6 relative after 3 re-optimisations."}
- {"milestone": "M4 Float Stage B level-1 capture map at L=U (tilt-count vectors plus central-anchor cells)", "value": "The first quantitative map of which structures survive at U. It shows whether survivors concentrate near E1's square-8 pose and Burns analogues.", "effort": "3-6 weeks, about 1e3-1e4 CPU-h", "kill_criterion": "More than 30% of anchor cells survive at 0.05 x 1 deg resolution (no concentration), or the residual-LP margin at 0.1 from E1's anchor is < 0.05."}
- {"milestone": "M5 Rigorous conditional theorem: every packing with L <= L0 is excluded for L0 in 4.65-4.665, via Stage A+B certificates evaluated at L0", "value": "Shrinks the window by 0.02-0.04 beyond static methods and yields structural theorems (anchor pose, tilt profile).", "effort": "3-6 months", "kill_criterion": "Node counts grow by more than 100x per level beyond level 2, or rigorous node certificates lose more than 50% of the float margins."}
- {"milestone": "M6 LOCAL-E1 with explicit radius rho >= 1e-3, plus LOCAL-BASIN for Burns", "value": "Sets the target resolution of the capture. It is indispensable for any proof of G.", "effort": "1-3 months (likely shared with the local-analysis track)", "kill_criterion": "A non-rigid flex of E1 beyond the square-2 slide, or rho < 1e-5 forced by the second-order direction."}
- {"milestone": "M7 Full capture at U: Stages B+C cover everything outside the local charts", "value": "A proof of s17 = U, or a counterexample basin.", "effort": "12-36 months with cluster compute", "kill_criterion": "Stage C leaf counts above 1e12 near any tube, or unbounded survivor growth near unknown basins."}

## biggest_risks
- The fractional slack persists under conditioning. The point-LP value exceeds 17 even at 4.645, and at U it is about 17.36 raw. Near E1-like structures the conditional LP may keep 0.2-0.5 units of slack until almost every square is anchored, forcing depth 8-17 and combinatorial blow-up.
- Pruning power decays when anchors are cells rather than exact poses. The certainly-occupied core of a cell shrinks roughly like 1 - sqrt2*h - |tilt bin|. The COMPUTED margins of 1.2-2 units for exact central anchors may fall quickly for cells of size 0.05.
- The E1 local radius may be tiny. With a first-order modulus of only about 0.0135 and a second-order slide direction, rho < 1e-3 would force Stage C resolutions of 1e-5 near the tube.
- Near-U basins: Burns is only 0.0021 above U, and there are 5-20 others within 0.01 plus unknown ones. Each needs a local lemma or very fine leaves, and non-rigid basins may not admit clean lemmas.
- Float evidence can mislead. This run found that raster separation overstated LP values by up to 0.9 units, and the sampled duals were loose (17.2-19.5). All ceilings reported here are float, and only the exact-depth primal lower bounds are trustworthy.
- Theta, SDP and Sherali-Adams are computationally infeasible globally (1e7-scale dense cell graphs). Their benefit is confined to small residual pockets and may be marginal.
- Rattler and sliders make the survivor set infinite. The cover bookkeeping must quotient these families exactly, or the tree never terminates near E1.
- Engineering scale: exact verification of 1e5-1e6 node certificates plus 1e8-1e11 leaves is beyond a single researcher's audit capacity without an independent verifier.

## first_three_concrete_steps
- Freeze the 4.645 fractional packing (valid mass 17.0046, exact vertex-probe depth) produced by polish2.py from sol_17_4.645_00.json. Re-solve its fixed-support LP in exact rationals, verify depth <= 1 over all arrangement vertices exactly, and publish 'no point-weight certificate reaches 4.645'. Then rerun polish2 at 4.625 and 4.635 with longer limits (3600 s) to locate the point ceiling.
- Implement exact clique separation for point-defined cliques (2-of-3, 3-of-5, and small general cliques found by maximum-weight clique search on the support's conflict graph). Call it every round, not gated behind raster rows. Run R1 column generation with exact depth rows at 4.625, 4.635 and 4.65 to map the threshold/clique ceiling and decide how far Stage A can go.
- Build the Stage B level-1 prototype at L=U. Enumerate D4-reduced tilt-count vectors, and for surviving vectors solve C4- or D4-symmetric residual LPs for central-anchor cells (offset <= 1.0 in steps of 0.05, tilt in 1-deg bins, using the certainly-occupied core). Record the residual bounds against 16 and check that the survivors concentrate around E1's square-8 pose (offset 0.46, 39.8 deg) and the Burns analogue. This calibrates the cell resolution needed for rigorous node certificates.

## probability_estimates
These are honest subjective estimates:
- Full proof of s17 = U via this route by a single researcher within 12 months: about 2-3%.
- The same with a small team and about 1e6 CPU-h over 2-3 years: about 10-15%, dominated by LOCAL-E1's radius and the near-U basins.
- G itself (s17 = U) is true: about 0.85, consistent with the assessment.

Milestones:
- M1 (exact point cap at 4.645): 85%.
- M2 (R1 ceiling mapped, float): 75%. The R1 ceiling is above 4.63: 50%. It is above 4.65: 15%.
- M3 (rigorous record > 4.62002): 35%.
- M4 (float level-1 capture map showing concentration near E1/Burns): 55%.
- M5 (rigorous conditional L0 >= 4.65): 20%. L0 >= 4.665: 8%.
- M6 (LOCAL-E1 with rho >= 1e-3): 50%. Burns lemma: 40%.
- M7 (full capture): 3-5% for a single researcher.

## calibration_plan
Run each layer on cases with known answers before n=17.

1. R0 point LP with exact vertex separation:
- n=5: this run gave nu*(2.70) = 4, with the dual checked on 4e7 random poses. Push to 2.705-2.707 and confirm the gap to s5 = 2+1/sqrt2 is < 0.007. Then close [2.70, 2.7071) with Stage B/C/D as a full pipeline test; it is small enough to finish.
- n=6: this run gave nu*(2.95) <= 5.835. Bracket the ceiling between 2.95 and 3, then close the remainder to s6 = 3 with anchors and leaves.
- n=10 (s10 = 3+1/sqrt2, Stromquist): check that the LP-plus-conditioning pipeline reproduces the known value with a 45-degree structure.

2. n=11 (31/8 < s11 <= 3.8770836, gap 0.0021):
- Reproduce jlevy's point ceiling of 3.8288 with exact rows, and Kleddamag's threshold reach of 3.875 with R1 column generation. The R1 value at 3.875 should come out < 11. If it does not, the n=17 R1 estimates are unreliable.
- Then attempt a Stage B level-1 map at L = 3.8771 around Trump's packing, using jlevy's local radius rho = 0.004 as the Stage D chart. This is the closest analogue to the n=17 endgame.

3. n=17 internal checks:
- Every LP must return >= 17 at U on E1-containing nodes (E1 feasibility).
- E1's reduced costs must never exceed the gap under any dual (this run: 0.704 <= 0.722).
- Team B's W1192 must stay depth-one feasible at 149/32.
- Rerun exact-row LPs to check that the raster-induced overestimates (17.22 on the 4.645 support vs 16.33 with exact rows) are gone.

4. Cross-check any rigorous node certificate with an independent verifier (separate code path: rational charge evaluation over cells) before it counts.
