# Result: arch-computer-assisted

## name
arch-computer-assisted: two-phase certified branch-and-bound. Separable profile counting for the far region; joint angle/centre/separating-axis trees with rotational-core LPs and Lagrangian counting at every node; second-order refinement of residual cells; an exact LOC-E1 theorem modulo the slider/rattler family

## one_paragraph_pitch
Prove s17 = U in two steps. The global step shows that every packing at a rational side U_hi (with 0 < U_hi − U < 1e−30) lies, after a D4 motion and a relabelling, in a ball of radius about 1e−3 around Bidwell's E1 family. The local step is an exact theorem in the degree-18 field that finishes the ball. Each cost driver gets the tool whose dimension fits it:
- The 34 centre coordinates are never bisected. They are handled by exact LP duality, with rational Farkas or dual certificates.
- The far part of the 17-dimensional angle space is closed by separable counting inequalities Σ_i Γ_W(τ_i) ≤ M_W. One certified sweep kills a whole profile family, and there is no cap at U for families that contain no near-U packing.
- The near part is closed by one adaptive branch-and-bound over angle windows, centre cells and separating-axis choices. Node bounds are LPs over rotational cores (valid for every angle in the window), plus conditioned counting, capacity cuts and nogood learning.
- Residual cells near every near-optimal arrangement are finished with second-order LPs (linearized angles). This removes the cluster effect. My float measurement at E1: first-order boxes would need about 5e12 boxes per dyadic shell, second-order boxes at most 15 up to f−U = 3e−3.
- Only E1 needs a local theorem. Burns (U+0.00212), Cantrell and the other catalogued minima are pruning obstacles closed by margin.
The design cuts the legacy estimate of about 7.9e45 leaves to about 1e16–1e19 nodes with today's best fixed-angle engine (jlevy's n=11 tree scaled to n=17). Reaching a budget a cluster can run, about 1e11–1e12 nodes, needs the per-box combinatorial enumeration to become 1e5–1e7 times cheaper. That is the single make-or-break question. It can be tested within weeks on the n=11 rung-0 benchmark, which takes 1.7e8 nodes today.

## architecture
A. TARGET IN NORMAL FORM
Fix a rational U_hi with 0 < U_hi − U < 1e−30, taken from U's isolating interval.

GLOBAL: every packing of 17 closed unit squares in [0,U_hi]^2 is, after a D4 motion and a relabelling, a point of N_ρ(F). This means:
- The 13 rigid squares R13 = {0,1,3,5,6,7,8,10,11,12,14,15,16} lie within sup-distance ρ of E1.
- Squares 2, 4 and 13 satisfy the shelf/strut hypotheses: 2 lies under 6; 4 lies between the face of 8 and the corner (L−1,2) of 16; 13 lies between the face of 3 and the corner (L−2,1) of 12; the feet are interior; relative tilts are at most ρ.
- Rattler 9 is unconstrained.

LOC-E1 is exact in K = Q[t]/(P_t): every packing in N_ρ(F) at side at most U has side exactly U and lies in F.

Hence s17 = U, and the equality set is the D4 × relabelling orbit of F. Here F is E1 with:
- square 2 slid right along the floor, with 9 displaced;
- 4 and 13 slid along their faces (range at most about 0.024);
- 9 anywhere in its cage.

All global components certify at the rational side U_hi. Only LOC-E1 touches the degree-18 field. Monotonicity (a packing at L < U_hi embeds at U_hi) means one side suffices.

B. COORDINATES AND SYMMETRY
Coordinates are z = (x_i, y_i, t_i) with t_i = tan(θ_i/2) and θ_i taken mod π/2. In these coordinates the octagon SAT rows, the containment rows and the rotational-core vertices are all rational.

Symmetry is broken only where it is sound:
- The per-square quarter turn is exact.
- The global reflection θ ↦ −θ is fixed by one canonical choice for the whole configuration, never per square (MacIver's trap).
- Z/4 acts only on positions and is fixed by a closed quadrant of a designated centroid.
- Labels are broken by sorted profiles and, inside the tree, by ordering squares with identical windows by x + y/4.

Counting layers may use unsigned tilts because their charges are D4-invariant. Geometric layers use signed angles.

C. LAYER 1: FAR REGION BY SEPARABLE PROFILE INEQUALITIES
Take a D4-invariant site/threshold measure W: points plus 2-of-3 and 3-of-5 atoms, a parent-angle catalogue and strict cores (Kleddamag/Guzhou technology). At side U_hi it yields a minimal parent charge Γ_W(τ) per angle row and a budget M_W. Every packing satisfies Σ_i Γ_W(τ_i) ≤ M_W.

A counting certificate can never exclude side U. A profile-conditioned certificate can, however, exclude every profile family that contains no genuine near-U packing.

The portfolio {W_k} is built by column generation. The LP over weights maximises Σ_c m_c γ_c − M for a target profile region, and its dual is a fractional packing that respects the profile. Each W_k is certified by an exact event-cell sweep.

The excluded set is a union of knapsack complements. The residual set R_1 = {τ : Σ_i Γ_k(τ_i) ≤ M_k for all k} is enumerated exactly by dynamic programming over sorted multisets at 1–2° bins; excluded profiles are never listed, which matters because there are C(61,17) ≈ 5.4e14 multisets at 2°.

Cheap analytic cuts feed the same DP: FC1-RANK, CM9, the H16W105 widths and corner capacity. A soundness self-test is built in: the profiles of E1 and Burns must satisfy every inequality.

Output: root boxes, meaning multisets of angle windows. I expect, but have not proved, that they concentrate around the families 10 axis + 7 tilted near 37–50°, 11 + 6, 9 + 8, and so on.

D. LAYER 2: NEAR REGION BY A JOINT DISJUNCTIVE/SPATIAL BRANCH-AND-BOUND
Each node records:
- a signed angle window per square;
- an optional centre cell per square;
- the separating option committed for each pair: one of the 8 facets of the octagonal Minkowski sum, restricted to the tight options near contacts.

The node bound applies four tests, cheapest first:

(i) Rotational-core LP. Square i is replaced by a rational polygon P_i that lies inside every R_θQ for θ in its window. P_i is the intersection of the endpoint squares, with the radius-1/2 arcs replaced by inscribed rational chords. For fixed polygons, containment and the committed separations are linear in the centres and L. A rational Farkas vector, or a dual bound above U_hi, is therefore valid for all angles in the window, with no interval arithmetic. Measured at E1 (floats): the side loss is 1.71·a for half-window a on all squares, 1.01·a on the axis squares only and 0.63·a on the tilted squares only, linear up to a = 0.01 rad.

(ii) Conditioned counting, which is the Lagrangian dual of the non-overlap constraints. If Σ_i γ_W(cell_i, window_i) > M_W, the node is pruned. The values γ are read from certified precomputed min-charge tables over a dyadic hierarchy of cells and windows. This catches pigeonhole-type crowding that the LP sees only after most pairs are committed.

(iii) Capacity cuts. The squares whose cells lie inside a region R cannot number more than cap(R). The capacities come from proved s(n) values:
- at most 1 square below side 2;
- at most 4 below side 2+1/√2;
- at most 5 below side 3;
- at most 9 below side 3+1/√2;
- at most 10 at side 3.875 or less;
- at most 13 below side 4.
Rectangle and strip capacities are certified by the same engine at small n.

(iv) Nogood learning. Minimal Farkas supports are generalised by widening cells and windows while the certificate stays valid. They are stored under a canonical relabelling and reused.

Branching is adaptive among three moves: pair options (fail-first), centre-cell bisection, and angle-window bisection. Angle windows are split only when the core loss c·a exceeds the node's LP margin; jlevy measured that cost is nearly insensitive to window width at n=11.

Leaf types are FARKAS, DUAL, CHARGE, CAPACITY, NOGOOD, and RESIDUAL. A RESIDUAL leaf has its contact type fixed and an LP value within the first-order loss of U_hi.

E. LAYER 3: SECOND-ORDER REFINEMENT OF RESIDUAL CELLS
In a residual leaf the angles become LP variables:
- Each active row is linearised at the box centre, with a rigorous per-row remainder (K_j/2)r².
- Centre boxes are tightened by optimisation-based bound tightening.
- Angle boxes are bisected.

The loss is second order: 14.8·r² at E1 (floats, crude K_j), against 1.71·a at first order. This kills the cluster effect. The fixed-angle optimum f has first-order rates at E1 between 0.0154/rad (θ7 counter-clockwise) and 0.71/rad. With those rates, first-order boxes need about 5e12 boxes per dyadic shell. Second-order boxes need at most 15 up to f−U = 3e−3, and about 1e3 at 1e−2 (product model).

A residual leaf either closes by margin (Burns-type arrangements) or is handed to LOC-E1 once the enclosure of R13 lies inside the ρ-ball of a matched labelled image.

F. LAYER 4: LOC-E1 (EXACT)
The reduction:
- Drop 9.
- Replace 2 by shelf rows: the two lower vertices of 6 have y ≥ 1.
- Replace 4 and 13 by strut rows n_8·(p_16 − c_8) ≥ 3/2 and n_3·(p_12 − c_3) ≥ 3/2. These are valid up to a −ψ²/2 remainder in the strut's relative tilt ψ, with feet at offsets 0.213 and −0.196.

Float results for the reduced chart:
- 128 raw branches, 64 derivative-distinct.
- Every branch cone is zero.
- Fixed-side modulus κ_u ≥ 2.77e−3; side-growth modulus 0.01348, weakest along θ7.
- Radius ρ_row ≈ 1.03e−3, ρ_uniform ≈ 6.1e−4.
Without strut elimination the hinge at square 4 drops the radius to 3.45e−4.

The theorem is proved in BC-240 style:
- exact stresses in K;
- exact face-LP moduli;
- interval curvature bounds;
- an inactive-gap cap (smallest non-contact gap 0.0232);
- a symmetry cap;
- the equality clause.

G. ASSEMBLY AND COST
GLOBAL follows from four pieces:
- a coverage meta-theorem: root boxes partition the canonical domain, children partition their parents, and disjunctions are complete;
- leaf validity;
- the symmetry lemma;
- LOC-E1.

Cost ≈ C_far + R·N_in + N_res·N_2 + C_loc, where:
- R is about 1e3–1e5 root boxes (unmeasured);
- N_res·N_2 is about 1e5–1e7 LPs;
- C_loc is about 1e4 exact LPs.

With the best existing fixed-angle engine (jlevy rung 0: 1.7e8 nodes at n=11, growing ×6.5–9.5 per added square), N_in ≈ 1.3e13–1.3e14 at n=17. So R·N_in ≈ 1e16–1e19. That is 26–30 orders of magnitude below the legacy 7.9e45, but 5–7 orders above a cluster budget of about 1e11–1e12 nodes.

The savings come from five sources:
1. The centres are never bisected. The legacy tree's median depth of 102 is mostly bisection of generic overlapping configurations.
2. Rotational cores make windows cheap, so the angle dimensions cost R root boxes rather than 2^depth.
3. Separable counting removes the far region in O(#W) sweeps.
4. Second-order bounds together with LOC-E1 remove the cluster factor (about 5e12 per shell).
5. Symmetry gives a factor of 17!·8 ≈ 2.8e15, most of which is already in the legacy estimate.

The dominant cost is N_in: the fixed-window enumeration of centres and separating axes. It is not the angles and not the local part. Closing the last 5–7 orders is the research core:
- Lagrangian counting and capacity cuts at every node;
- nogood learning;
- if needed, strip-separator decomposition.

## key_lemmas
- {"name": "SEP-ALG (octagon separating axes in rational half-tangent form)", "statement": "Two unit squares with centres a1, a2 and angles θ1, θ2 have disjoint interiors iff some edge normal m of either square satisfies m·(a_other − a_owner) ≥ (1+|cos δ|+|sin δ|)/2, where δ = θ1−θ2. With t = tan(θ/2) this becomes 8 integer-coefficient polynomial inequalities. Containment is w(θ)/2 ≤ x,y ≤ L − w(θ)/2.", "status": "known/accepted in repo (archive bnb-scope Lemma SEP/ALG/CONT, H-CORNER L0')", "proof_strategy": "Separating-axis theorem for convex polygons. The octagonal Minkowski sum has 8 facets at equal offset. Clear the rational denominators.", "risk": "Low mathematically. Implementation sign and tolerance errors have occurred in this project before, so the checker must regenerate rows from box data."}
- {"name": "CORE (rotational core and rational inner polygon)", "statement": "For a window W = [θ0−a, θ0+a] with a < π/4, K_W = ∩_{θ∈W} R_θQ is bounded by four radius-1/2 arcs over ±a around the face normals and by straight edges of the endpoint squares. Its corners lie at (s/2)(±1,±1) in the θ0 frame, with s = 1/(cos a + sin a). Every polygon with vertices in K_W is a valid core. If the squares are disjoint, their cores are disjoint, and so an LP or Farkas certificate for fixed cores is valid for every angle in the box.", "status": "new-plausible (jlevy uses a midpoint-square variant; the exact arc form is elementary)", "proof_strategy": "Support-function computation. Rational chords of the arcs use Pythagorean rational points. The inner polygon is verified by exact inequalities at the window endpoints. My float MILP at E1 gives side loss 1.71·a for all squares windowed.", "risk": "Low. The main risk is implementation of the rational chord construction; guard it with an exact containment self-check."}
- {"name": "MONO-DILATION and U_hi transfer", "statement": "If no packing exists at side U_hi in region R, none exists at any L ≤ U_hi in the dilation-closed version of R. A packing at L < U gives strictly slack margins at U_hi.", "status": "known", "proof_strategy": "Dilate the centres about the origin (Lemma RC1 / dilation in SOLUTION.tex).", "risk": "Only in how regions are defined: regions must be dilation-compatible, or the certificate must be stated at a fixed side with the embedding argument."}
- {"name": "SYM (sound symmetry reduction)", "statement": "Every packing has an image under D4 × S17 in which: the global reflection has been chosen canonically; the designated centroid lies in a closed canonical quadrant; the profile is sorted; and squares with identical windows are ordered by x + y/4. Per-square folding to [0, π/4] is allowed only for D4-invariant charges.", "status": "known in pieces (jlevy T-035 rows, MacIver's soundness note); needs a careful statement here", "proof_strategy": "Orbit argument with closed canonical domains; the boundary cases are covered twice.", "risk": "Medium. This is the classic place for silent unsoundness (the MacIver θ∈[0,π/4) trap). It needs a formal proof in Lean."}
- {"name": "PROFILE-CHARGE", "statement": "Let W be a D4-invariant measure of sites and k-of-m threshold atoms at side L, with budget M_W, and let Γ_W(τ) be the minimal parent charge at unsigned tilt τ. Then every packing satisfies Σ_i Γ_W(τ_i) ≤ M_W. The complement of this inequality is a separable exclusion region in profile space.", "status": "known principle (Kleddamag, Guzhou, Levy T-025); the profile-separable use is new-plausible", "proof_strategy": "Strict cores inside interior-disjoint parents are disjoint, and a k-of-m atom has capacity floor(m/k). Sum over the squares.", "risk": "Low for validity. The real risk is strength: a profile-respecting fractional packing at U may exist for many non-optimal profiles."}
- {"name": "NODE-CHARGE (conditioned counting at nodes)", "statement": "At any tree node, let γ_W(cell_i, window_i) be the minimum charge over poses in square i's cell and window. Then Σ_i γ_W(cell_i, window_i) ≤ M_W.", "status": "new-plausible (immediate corollary of PROFILE-CHARGE)", "proof_strategy": "Same as PROFILE-CHARGE, restricted to poses in the node. The tables of γ are certified by event-cell sweeps.", "risk": "Validity is low risk. Strength is the key unknown: this is the main hoped-for source of the 1e5–1e7 reduction in N_in."}
- {"name": "CAPACITY (regional capacities)", "statement": "If the cells of m squares force them entirely into an axis square of side a < s(m), the node is infeasible; the same holds for certified rectangle and strip capacities N(a,b).", "status": "known for square regions from proved s(n) (n ≤ 10, 13–15); rectangle capacities new, to be certified by the same engine", "proof_strategy": "Definition of s(n). Rectangle capacities come from small certified runs of the engine, a recursive use of the machinery.", "risk": "Medium. Useful capacities may need their own expensive certificates, and the gain in pruning is unmeasured."}
- {"name": "LIN2 (second-order linearized-angle relaxation)", "statement": "On a box of sup-radius r around z0, every active row satisfies g_j(z) ≥ g_j(z0) + ∇g_j(z0)(z−z0) − (K_j/2)r², with K_j an interval bound on the ℓ1 norm of the Hessian. The linear system is therefore a valid relaxation and its Farkas or dual certificate closes the box.", "status": "known technique (Taylor-model relaxations; jlevy X-046 'second-order convergent bound')", "proof_strategy": "Taylor's theorem with interval Hessians of the vertex-form SAT rows. The Hessian entries are bounded by 1/2, √2/2 and |n'| terms. My float bound gives K_j ≤ 9.1, and the E1 loss is 14.8r².", "risk": "Low. The loss constant can be tightened two to five times with per-direction second derivatives."}
- {"name": "STRUT-SHELF (implied constraints eliminating 2, 4 and 13)", "statement": "Near F: (a) if 4 is separated from 8 along 8's face normal and from 16's corner along its own face normal, with the foot interior and relative tilt ψ, then n_8·(p_16 − c_8) ≥ 1/2 + cos ψ + (1/2 − |offset|)|sin ψ| ≥ 3/2 − ψ²/2; the same holds for 13, 3 and 12. (b) If 2 lies under 6 with x-overlap and 2 touches the floor, then the lower vertices of 6 satisfy y ≥ 1 − O(θ2²).", "status": "new-plausible (standard strut elimination from rigidity theory)", "proof_strategy": "Add the two separation inequalities and bound the tilt terms. At E1 the foot offsets are 0.213 and −0.196 with half-length 0.5, and the slide range is at most about 0.024, so the feet stay interior.", "risk": "Medium. The hypotheses must be checkable from the cells of the tree leaves, and the second-order ψ terms must be folded into LOC-E1's remainder."}
- {"name": "LOC-E1 (exact local isolation and optimality modulo F)", "statement": "There are explicit rational ρ ≥ 5e−4 and C such that every labelled, anchored packing at side U+σ with σ ≤ 0, whose R13 coordinates lie within ρ of E1 and which satisfies the STRUT-SHELF hypotheses, has σ = 0 and R13 exactly at E1. In the ball the side satisfies σ ≥ −C‖v‖².", "status": "new-plausible. My float evidence: 64 derivative-distinct branches in the strut/shelf chart, all cones zero; κ_u = 2.77e−3; side-growth modulus 0.01348 (θ7); ρ_row ≈ 1.03e−3; ρ_u ≈ 6.1e−4. The legacy LOC (radius 6e−6) replays but lacks its closure chain.", "proof_strategy": "BC-240 template. Exact E1 in K. Exact stresses per branch in K. Face LPs of the sup-sphere with exact vertices give κ_b. Interval K_j on the declared box. Caps: inactive gaps (≥ 0.0232), declared box, symmetry separation. Equality clause from far-wall stress positivity.", "risk": "Low to medium. The radius could come out below about 3e−4 if the per-row remainders are pessimistic. A second-order-exact version (jlevy exp-227 lesson) is the fallback for enlarging it."}
- {"name": "COVER (tree coverage meta-theorem)", "statement": "The root boxes cover the canonical domain, children partition their parent (angles, cells, complete disjunction of the tight options), and every leaf carries a valid certificate type. Hence every packing at side ≤ U_hi lies in a LOCAL leaf.", "status": "new (standard in computer-assisted proofs)", "proof_strategy": "Induction on the tree, with the checker regenerating every row from box data. Leaves are counted as integers. Disjunctions are checked for completeness against all 8 facets, not only 'tight' ones, whenever the cell does not provably exclude a facet.", "risk": "Medium. Harness and verdict bugs are this project's historical failure mode."}
- {"name": "FAR (far-region closure)", "statement": "Every sorted profile outside the neighbourhoods of the catalogue families violates some certified PROFILE-CHARGE inequality or analytic cut at side U_hi. The residual root-box count R is at most 1e5.", "status": "new-speculative", "proof_strategy": "Column-generation portfolio of W_k at U_hi, exact sweeps, and a dynamic-programming enumeration of the residual set. The dual fractional packings show where counting is blind, and those regions go to Layer 2 with coarse windows.", "risk": "High. Fractional relaxations are weak (the pure point ceiling is 4.65625 universally), so profile duals may be feasible at U for broad families such as '≥ 10 near-axis squares plus 7 at 15–30°'."}
- {"name": "NEAR (near-region enumeration)", "statement": "For every residual root box, the joint tree closes at side U_hi except for LOCAL leaves, with at most about 1e6–1e7 nodes per box.", "status": "new-speculative", "proof_strategy": "Layer 2 bounds (core LP, conditioned counting, capacity, nogoods) plus Layer 3 second-order refinement.", "risk": "Very high. The existing engine extrapolates to 1.3e13–1.3e14 nodes per box at n=17, so success needs a 1e6–1e7 improvement."}
- {"name": "EQ (equality set)", "statement": "The packings at side U are exactly the D4 × relabelling orbit of F: the slides of 2 (with 9), 4 and 13, and the rattler 9.", "status": "new-plausible (follows from COVER and LOC-E1)", "proof_strategy": "LOC-E1's equality clause plus the matching of labelled images.", "risk": "Low, once the pieces it depends on hold."}

## sharpness_at_U
Only LOC-E1 is tight. Every other component certifies strict infeasibility at a rational side U_hi, with U_hi − U < 1e−30, on regions that avoid the D4/relabelling images of the ball N_ρ(F). Irrational numbers therefore never enter the tree; the degree-18 field K appears only in LOC-E1, as the legacy K-certificate and jlevy's T-035/T-036 did.

HOW E1 IS REACHED
Root boxes that contain E1's profile cannot close by relaxation, because E1 is feasible. Their tree leaves RESIDUAL cells whose contact type equals E1's: 22 contact pairs and 29 wall vertex contacts, with 8192 raw branches, of which 512 are derivative-distinct once 9 is dropped. These cells are refined in Layer 3 with linearized-angle LPs. The float loss is 14.8·r² for sup half-width r, while the fixed-angle optimum grows at first order at 0.0154/rad or more (square 7 counter-clockwise is the soft direction). The sublevel set f−U ≤ 3e−3 is therefore covered by at most about 15 boxes (product model). The cells are then driven until the LP enclosure of the 13 rigid squares lies inside the ρ-ball of a matched labelled image, with ρ ≈ 1.0e−3 (per-row) or 6.1e−4 (uniform), float, in the strut/shelf chart. At that point the leaf is closed by LOC-E1, not by a bound.

SLIDERS AND RATTLER
- Rattler 9 is simply dropped from LOC-E1; dropping a square is a relaxation. Its cell is never refined once the rigid squares are captured.
- Sliders 4 and 13 enter only through the STRUT rows n_8·(p_16 − c_8) ≥ 3/2 and n_3·(p_12 − c_3) ≥ 3/2. These are valid for every slide position whose foot stays interior: the offsets are 0.213 and −0.196 and the slide range is at most about 0.024, set by the gaps (4,5) = 0.0232, (4,13) = 0.024 and (9,13) = 0.024. The whole slide family is therefore handled uniformly. Without strut elimination, the rotation of 4 is a near-hinge: the fixed-side modulus drops to 9.8e−4 and ρ_row to 3.45e−4.
- Square 2's one-sided +x slide, which takes 9 with it, is removed by the SHELF rows for square 6 (lower vertices have y ≥ 1).
- The equality clause then identifies the equality set as the orbit of F.

D4 IMAGES
E1 is asymmetric, so it has 8 D4 images. The canonical domain (global reflection choice, closed centroid quadrant, class ordering) meets at least one image of every packing. The checker performs an exact labelled matching of each LOCAL leaf to one of the finitely many images, including the image pairs that sit on the closed boundaries of the canonical domain.

NEAR-OPTIMAL COMPETITORS
The competitors are Burns 4.677648 (U+0.00212, 11 axis + 6 at 39.63°), Cantrell 4.680125 (+0.0046), 4.678575 (+0.0030), 4.678926 (+0.0034) and 4.681690 (+0.0062). All are pruning obstacles and need no local theorem. Their residual cells close in Layer 3 once the relaxation loss drops below the margin:
- second-order boxes need r ≤ √(0.00212/14.8) ≈ 0.012 rad (about 0.7°) around Burns, so few boxes;
- first-order cores would need half-windows a ≤ 0.00212/1.71 ≈ 1.2e−3 rad, with a large cluster factor, so Layer 3 is mandatory there too.
The catalogue is used only for design, for negative controls (the engine must NOT close at 4.6778 near Burns or at U+1e−3 near E1) and for predicting residual cells. Its completeness is never assumed: the tree finds whatever exists.

FAILURE MODES THE ARCHITECTURE DETECTS
- An unknown arrangement at side exactly U would show up as residual cells that never close and that converge to a packing; it would need its own local theorem.
- An arrangement below U would show up as a leaf converging to a real packing. G would then be refuted and a new record found, which is also a valuable outcome.
- An unknown competitor within 1e−4 of U only raises the Layer-3 cost, which grows like margin^(−d_soft/2).

## computational_requirements
ALL NUMBERS BELOW ARE ESTIMATES. My own float measurements are marked [computed]. External measurements are marked [jlevy].

1. LOC-E1 (exact)
- 64 derivative-distinct branches × 78 sup-sphere faces ≈ 5e3 small LPs with exact vertices, exact stresses in K (degree 18) and interval curvature.
- My float version of all 64 branches, including the rates, ran in 83 s [computed]. The legacy exact K-certificate replays in about 9 s.
- Exact version: CPU-hours.
- Tools: FLINT/Arb for arithmetic in K and interval arithmetic, and SoPlex in exact-rational mode.

2. Layer 1 (far region)
- One weight system at Kleddamag/Guzhou scale is about 8e3–1.6e4 parent-angle rows and 1e7–1e8 event cells. The repo's EXT46198 replay took 73 CPU-minutes.
- A portfolio of 1e2–1e3 systems costs about 1e2–1e4 CPU-hours, plus the column-generation LPs.
- The dynamic-programming enumeration of residual sorted multisets is negligible.
- Output R, the number of root boxes: unknown. My guess is 1e3–1e5 at 1–2° windows, and it is the second most important number to measure.

3. Layer 2 (dominant cost)
- A node LP has at most 136 pair rows plus about 68 containment rows and about 52 variables, roughly 1–3 ms in HiGHS. Exact certificate rounding and checking add a similar cost.
- Baseline at n=11 [jlevy]: rung 0 took 1.7e8 nodes (1.2e8 leaves, 5.5 GB). Throughput was about 555 nodes/s per worker at about 5 LPs per node. The n=5 control closed in 229 nodes, and each added square multiplies the tree by 6.5–9.5.
- Boxes away from Trump's tilt are not cheaper [jlevy exp-234].
- Extrapolation to n=17: N_in ≈ 1.3e13–1.3e14 nodes per root box, which is 700–7000 core-years per box. Infeasible.
- Feasible budget: about 1e11–1e12 nodes in total, i.e. 6–60 core-years at 500 nodes/s, or a 1000-core cluster for 2–20 days.
- So with R ≈ 1e4 we need N_in ≤ 1e7–1e8, a 1e5–1e7 improvement.

4. Layer 3 (second order)
- About 1e2 near-U arrangement types, each needing 1e1–1e5 boxes (about 15 at 3e−3 and about 1e3 at 1e−2 near E1 [computed, product model]) and about 10 LPs per box.
- In total 1e4–1e7 LPs: CPU-hours to CPU-days.

5. Cluster effect avoided [computed]
- First-order core loss near E1 is 1.71·a (1.01·a axis-only, 0.63·a tilted-only).
- With rates of 0.0154–0.71/rad over 16 angles, first-order covering costs about 5.2e12 boxes per dyadic shell.
- Second-order loss is 14.8·r², which gives 1 box for ε ≤ 1e−5, 4 at 1e−3, 15 at 3e−3, 1e3 at 1e−2, 6e4 at 2e−2 and 9e7 at 5e−2.
- Consequence: residual cells must be handed from first-order to second-order bounds at f−U ≲ 1e−2.

6. Storage and checking
- jlevy stores about 46 bytes per leaf, so 1e11 leaves is about 5 TB. Plan for shard-level Merkle hashes, compressed certificates, and regenerate-on-check rows.
- The independent reader replayed 1e8 leaves in 3100 s on a multi-worker host [jlevy], so checking 1e11 leaves takes about 3e6 worker-seconds.

7. Precision
- Everything in the global part is rational: half-tangent angles, rational core vertices, and Farkas vectors rounded to about 2^−40 denominators and verified exactly.
- Comparisons are against the rational U_hi, with U_hi − U < 1e−30.
- jlevy's smallest certified margin was 6.3e−8, so double precision is adequate for proposals only, never for verdicts.

8. Comparison with the legacy estimate
- Legacy: 7.9e45 leaves at L = 4.65.
- This architecture: about 1e16–1e19 with today's per-box engine (26–30 orders better, still infeasible), and about 1e10–1e12 if N_in improves by 1e5–1e7 (feasible).

Scripts and logs are in /private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/2738d2bd-fe5d-4145-8fbd-47cb8c86561e/scratchpad/arch-computer-assisted/:
- e1.py, lin.py: E1 at 60 digits, 22 contacts, 8192 branches;
- modulus.py / modulus.log: full labelled chart, κ_u = 9.77e−4, ρ_row = 3.45e−4;
- strut.py / strut.log: strut/shelf chart, κ_u = 2.77e−3, ρ_row = 1.03e−3, growth modulus 0.01348;
- corelp.py / corelp.log: core-loss MILP;
- second.py: C2 = 14.83;
- rates.py: 16 angle rates and the box-count model.

## milestones
- {"milestone": "M0: Exact LOC-E1 in the strut/shelf chart. Deliverables: an exact version of strut.py with stresses in K for the 64 distinct branches, exact face-LP moduli, interval K_j, the STRUT-SHELF lemmas with remainders, the equality clause, and a replay by an independent reader.", "value": "The only sharp component. It fixes the hand-off radius ρ for every later layer, and repairs the legacy LOC (radius 6e−6, closure chain unwritten).", "effort": "2–4 weeks for one expert with an AI assistant; CPU-hours.", "kill_criterion": "An exact branch with a nonzero cone (E1 would then not be first-order isolated modulo F, so second-order local analysis is needed), or ρ < 1e−4 after strut elimination."}
- {"milestone": "M1: Engine v0 plus calibration. Deliverables: rational rotational cores, a disjunctive LP with exact Farkas and dual leaves, and a separate-language independent reader. Proofs end-to-end over the FULL angle space: s(2..4)=2, s(5)=2+1/√2, s(6)=3 (continuum of optima), s(10)=3+1/√2, and 17 axis-parallel squares need L ≥ 5.", "value": "Establishes soundness discipline and baseline node counts. It is the first computer proof covering all angles for these n by this method, and tests equality families (s(6)) and 45° optima.", "effort": "1–2 months.", "kill_criterion": "s(10) needs more than 1e8 nodes, reader and producer disagreements go unexplained, or the negative controls at s_n + 1e−3 close."}
- {"milestone": "M2: Node-bound upgrade on the n=11 rung-0 benchmark (Trump at its own angle; jlevy baseline 1.7e8 nodes). Add conditioned counting at nodes, capacity cuts and nogood learning, and measure the per-square growth on the ladder of 'n−m axis + m common tilt' families for n = 5..11.", "value": "Decides the dominant cost of the whole program with a cheap, external, already-solved benchmark.", "effort": "1–2 months of engineering plus CPU-days.", "kill_criterion": "Less than a 100× node reduction on rung 0, or a fitted growth factor above 4 per added square. Either implies more than 1e10 nodes per box at n=17, and the program is then infeasible."}
- {"milestone": "M3: Far-region pilot. Build a profile-charging portfolio at side U for n=17, compute Γ_W(τ), the profile-LP duals and the residual root-box count R. Built-in soundness test: the profiles of E1 and Burns satisfy every inequality.", "value": "Measures R, the second unknown of the cost model, and yields the first profile-class exclusions at L = U. These are not capped at U.", "effort": "1–2 months; 1e2–1e3 CPU-hours.", "kill_criterion": "R above 1e6 at 2° bins, or a far profile family with fractional value ≥ 17 at U that spans more than 1e5 root boxes."}
- {"milestone": "M4: n=17 rung 0. Prove E1 globally optimal at its own angles: windows of ±1e−6 around E1's 17 angles, all centres and contacts free, closed by the tree plus LOC-E1.", "value": "The first n=17 optimality statement with an equality case, analogous to jlevy's T-036. It prices every later n=17 rung.", "effort": "CPU-weeks after M2.", "kill_criterion": "More than 1e10 nodes, or unresolved non-E1 residual cells below U+1e−4."}
- {"milestone": "M5 (dress rehearsal): s(11) equals Trump's value using the full architecture (far region by profile counting, near region by trees, BC-240 local theorem).", "value": "It would settle a famous open case. It validates every layer at a scale where it is 1e3–1e5 times cheaper than n=17.", "effort": "3–6 months; CPU-years.", "kill_criterion": "If n=11 cannot be completed within about 10 core-years, n=17 by this route is not credible."}
- {"milestone": "M6: n=17 rungs 1–2. Rung 1 frees the block's common tilt and θ7 with the axis squares exact. Rung 2 covers 10 near-axis squares plus 7 tilted squares free in [20°, 60°], with axis windows of ±1°.", "value": "Restricted-family theorems covering the whole E1 pattern class, closing it at L < U.", "effort": "Months; 1–10 core-years.", "kill_criterion": "N_in grows more than 10× per doubling of window width, or residual cells from unknown near-U arrangements keep multiplying."}
- {"milestone": "M7: Full near region, Layer-1 closure, assembly of COVER, and complete independent replay.", "value": "The theorem s17 = U, with the equality set identified.", "effort": "6–18 months; 1e1–1e3 core-years; storage of 1–10 TB.", "kill_criterion": "Projected total above 1e12 nodes after M2, M3 and M6 measurements."}
- {"milestone": "M8: Formal layer. Rebuild the Square17 Lean model, formalise SEP, CORE, SYM, PROFILE-CHARGE, CAPACITY, LIN2, STRUT-SHELF, LOC-E1 and COVER semantics, and prove a leaf checker correct. Its compiled execution over the shards is a trusted step.", "value": "Removes correlated-error risk between AI-built producer and checker for the reduction logic and the local theorem.", "effort": "6–12 months, in parallel from M1.", "kill_criterion": "None for the mathematics, but without it the result stays at the 'independently replayed computation' level."}

## biggest_risks
- Dominant cost, the per-box combinatorial enumeration N_in. The best existing fixed-angle engine needs 1.7e8 nodes for a single n=11 box, and each added square multiplies that by 6.5–9.5, so n=17 needs about 1.3e13–1.3e14 nodes per box. We need a 1e5–1e7 improvement from counting-at-node, capacity cuts, nogoods and branching. No existing evidence shows gains of that size for LP-based disjunctive packing trees; conflict analysis in MILP typically buys only constant factors.
- Far-region weakness. Profile-conditioned counting may leave a huge residual set R, because fractional relaxations can smear mass even when the true fixed-angle optimum is far above U, for example for '10+ near-axis squares plus 7 at 15–30°'. The multiset count explodes: C(61,17) ≈ 5.4e14 at 2° bins.
- Cluster effect when switching layers. Near E1 the first-order core relaxation costs about 5e12 boxes per dyadic shell (loss 1.71·a against rates as low as 0.0154/rad). If residual cells cannot be handed to second-order bounds early, which needs a fixed contact type and a tight centre enclosure from bound tightening, the near-E1 cost is prohibitive. The same holds around every near-U arrangement, with margins of 0.002–0.006.
- Unknown near-U arrangements. An arrangement with side within 1e−4 of U, or exactly U, would require expensive Layer-3 work or a second local theorem. The near-U catalogue (U, 4.677648, 4.678575, 4.678926, 4.680125, 4.681690, …) is not known to be complete, and the repo's search budget was small (about 35 CPU-hours).
- Soundness at scale. With 1e10–1e11 leaves, one harness bug invalidates the proof. This project's history shows the pattern: the 'VERIFIED' substring bug, float underflow declaring a feasible packing INFEASIBLE, big-M sign errors, and forged resume records. Producer and checker built by the same model family have correlated errors. The disjunction-completeness and symmetry-canonicalization code is the most fragile part.
- The LOC-E1 radius and hypotheses. The per-row remainder bounds may cap ρ near 3e−4 to 1e−3, which forces deeper Layer-3 refinement. The strut/shelf hypotheses (feet interior, x-overlap of 2 and 6, small relative tilts) must be decidable from leaf cells. If they are not, sliders 4 and 13 bring back the hinge mode (fixed-side modulus 9.8e−4).
- Storage and replay. At about 46 bytes per leaf, 1e11 leaves is about 5 TB. Independent replay costs a similar order of compute. Kernel-level formal checking of the whole tree is impossible, so the formal story must rest on a verified checker run as trusted compiled code.
- Methodological drift. Spending effort on sub-cases that cannot be priced (the repo's small-k history) instead of first running the M2 and M3 measurements that decide feasibility.

## first_three_concrete_steps
- Make LOC-E1 exact. Port strut.py to exact arithmetic: 13 rigid squares, shelf rows for 6 (replacing 2), strut rows for 4 and 13, and the 64 derivative-distinct branches. Compute an exact stress per branch in K = Q[t]/(P_t), exact face-LP moduli κ_b (78 faces per branch) with rational vertices, and interval per-row K_j on a declared box of 1/64. Prove the STRUT-SHELF lemmas with explicit remainders. Output a rational ρ, expected near 1e−3 per-row from my floats, plus the equality clause. Have it replayed by a separately written reader. Script: /private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/2738d2bd-fe5d-4145-8fbd-47cb8c86561e/scratchpad/arch-computer-assisted/strut.py.
- Build engine v0 and baseline it. Components: rational rotational cores in half-tangent coordinates; a disjunctive LP over the 8 octagon facets per pair with fail-first branching; exact Farkas and dual leaves; integer leaf accounting; an independent reader in a second language that regenerates every row from box data. Run the calibration: s(5) and s(6) over the full angle space, 17 axis-parallel squares need L ≥ 5, a reproduction of jlevy's n=11 rung-0 box to confirm the roughly 1e8-node baseline on our engine, and the negative controls at s_n + 1e−3 and U + 1e−3.
- Run the M2 go/no-go experiment on the n=11 rung-0 box and on the 'n−m axis + m common tilt' ladder for n = 5..11. Add three node bounds: (a) conditioned counting from a site measure re-optimised at the benchmark side, read from certified per-cell and per-window min-charge tables; (b) capacity cuts from the proved s(n) values; (c) nogood learning with canonical relabelling. Report the node reduction factor and the fitted growth per added square. Proceed to n=17 (M4) only if the reduction is at least 100× and the growth is at most 4 per square; otherwise stop the program or redesign the inner problem, for example with strip-separator decomposition.

## probability_estimates
These are my honest subjective probabilities, assuming one expert, AI assistance and access to about 1e2–1e3 core-years.
- M0, exact LOC-E1 with ρ ≥ 3e−4: 0.9. All 64 float cones are zero and the float radius is about 1e−3.
- M1, engine and calibrations (s(5), s(6), s(10), axis-only n=17) with an independent reader: 0.8.
- M2, at least 100× node reduction on n=11 rung 0: 0.35. At least 1e4×: 0.10. The 1e5–1e7× needed at n=17 scale: 0.05–0.08. Different inner decompositions could shift this upward.
- M3, far-region residual R ≤ 1e5 at side U: 0.2.
- M4, n=17 rung 0 (E1 optimal at its own angles): 0.25 unconditionally, 0.5 given M2.
- M5, s(11) settled by this architecture: 0.08.
- M6, the E1 pattern class closed: 0.10.
- Full proof of s17 = U by this route: about 0.02–0.03 within 3 years, about 0.05 within 10 years.
- Background: P(G is true) ≈ 0.85, following the assessment digests. If G is false, running the architecture far enough would likely expose the better packing as an unclosable residual leaf (about 0.5).
- The components with lasting value regardless of the outcome are LOC-E1, the n=17 rung-0 theorem and the profile-class exclusions at L = U. Each is publishable or registrable even if the full proof fails.

## calibration_plan
The ladder runs from correctness to the cost measurements that decide feasibility. Every rung uses the same producer and independent reader, requires integer leaf counts and exit-code discipline, and has mandatory negative controls: the side at s_n + 1e−3 must NOT close, and a single-bit mutation of a certificate must be rejected.

(1) Engine correctness over the FULL angle space, including Layer 1 and the symmetry reduction:
- s(2) = s(3) = s(4) = 2.
- s(5) = 2+1/√2 (Göbel): a 45° optimum, with a local theorem at a trivial scale.
- s(6) = 3: the optimum is a continuum. This tests the equality-family handling that E1's slider/rattler family needs.
- s(7) and s(8) = 3, which involve rattlers.
- s(10) = 3+1/√2 (Stromquist).
- Target node counts: s(5) ≤ 1e4 and s(10) ≤ 1e7.

(2) Restricted-family and profile benchmarks at n=11 with external baselines:
- Stromquist's theorem that 0°/45°-only packings of 11 squares need side ≥ 2+4√2/3 = 3.8856, as a pure Layer-1/Layer-2 profile run.
- jlevy T-035 rung 0 (Trump at its own angle, 1.7e8-node baseline, 1.2e8 leaves) as the per-box cost benchmark.
- jlevy exp-234's boxes away from Trump, which were not cheaper and closed only 2/3 after 4e6 nodes each, as the width-sensitivity benchmark.
- H-112 rung 1 at n=11 as the first new result.

(3) Scaling ladder. Families of n−m axis squares plus m at a common tilt, at their record configurations for n = 5..11. Fit the node growth per added square with and without the new node bounds (baseline 6.5–9.5). Extrapolate to n=17 with an explicit confidence band. The go/no-go threshold is at most 4 per square.

(4) n=17-specific controls:
- Reproduce the repo's accepted class exclusions at L ≤ V as far-region cross-checks: k ≤ 2 impossible (H16W105), CM9 (some tilt above 9°), C13-T135.
- Reproduce Kleddamag's 461300/99853 sweep, then check at side U that the E1 and Burns profiles satisfy every profile inequality. This is a soundness test that must pass.
- n=17 axis-only: L ≥ 5 in O(1) nodes via counting at nodes.
- Local-theorem checks: LOC-E1 recomputed exactly and compared with my floats (ρ_row ≈ 1.03e−3, κ_u = 2.77e−3, growth 0.01348 along θ7, core loss 1.71·a, second-order loss 14.8·r²).
- Negative controls: at U+1e−3 the E1-containing box must not close without LOC-E1, and at 4.6778 the Burns-containing box must not close.

(5) Pricing runs before any n=17 campaign: M2 (node-bound gain) and M3 (residual R). Budgets are frozen in advance, and the kill criteria are registered before the runs.
