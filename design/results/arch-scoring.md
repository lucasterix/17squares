# Result: arch-scoring

## name
WAWS: Wall-Anchored Waste Scoring (Delaunay faces + wall-row pieces) as a certified pruning cut, with E1's own stress certificate as the only exactly tight "scoring". Verdict: Hales-style local scoring cannot reach U.

## one_paragraph_pitch
Waste is written exactly as a sum of local terms: L^2 - 17 = Σ_T(Δ_T - 1/2) + Σ_hull edges (ℓ_e - 1)/2 + |C\K| + (P(C) - P(K))/2. Each term gets an interval-certified lower bound in at most 9 parameters. Wall pieces are linked through exact wall-row identities (the gaps on a wall sum to L - k_w), so they see L.

On E1 I computed the waste of 4.8606 as face excess 2.5095 plus hull gaps 2.3511. How much of the required 2.5095 each accounting certifies:

| Accounting | Share of 2.5095 | Resulting bound |
|---|---|---|
| Sharp per-face orientation minima (numerical) | 46% | L ≥ 4.486 |
| Wall-gap faces conditioned on wall-row parameters | 63% | L ≥ 4.548 |
| Two corner-diagonal faces also conditioned | 86% | L ≥ 4.6285, about the counting frontier |

The remaining 0.343 (about 0.047 in L) sits in 14 interior interface and block faces. Their E1 values are fixed only by global rigidity (sliders, 0.024 gaps in the block's lower row).

Exact tightness would also need all of the following:
- zero slack along the rattler and slider families, where face excess changes at rates of ±0.06 to 0.64 per unit;
- continuity across hull flips, where the face/boundary split jumps by ±1/2;
- total slack of at most 0.0198 on Burns's packing (waste units);
- constants tuned to E1, of degree at least 9 over Q.

So no universal Hales-style scoring reaches U. The only first-order-exact scoring is E1's own stress (virtual work: multiplier sum 5.2364, wall thrusts 0.534 and 0.466), valid in a radius of about 1e-3. WAWS should therefore be built as a cut inside class-conditioned branch-and-bound, and paired with exact local isolation of E1 and certificates at the Burns-type basins.

## architecture
0. SCOPE AND VERDICT

I treat "Hales-style scoring" as follows:
- a rule that cuts every packing into pieces of at most 4 squares, plus walls;
- scores s_X that sum exactly to a function of L;
- transfer ("fudge") terms that cancel in the global sum;
- certified local inequalities s_X ≥ m_X in at most 12 parameters;
- a closing step over combinatorial types.

My conclusion is that such a scheme can be a strong certified cut but cannot be exactly tight at E1. Sections 1–5 give the computations behind this, section 6 gives the only exact "score", and section 7 the recommended integration.

Scripts and data are in /private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/2738d2bd-fe5d-4145-8fbd-47cb8c86561e/scratchpad/arch-scoring/:
- geo.py, acct.py, walls.py, stress.py, facemin.py (+ facemin.json), flat.py, catalog.py;
- a venv with numpy, scipy and shapely.

E1 data come from archive/legacy_workspace/candidate_data.json (60 digits). All numbers below are float64 unless stated otherwise.

1. EXACT IDENTITY AND E1 ACCOUNTING (computed)

Setup: C = [1/2, L−1/2]^2, K = the hull of the centres, 𝒯 = the Delaunay triangulation, and b = the number of centres on ∂K.

  L^2 − 17 = Σ_T (Δ_T − 1/2) + Σ_{hull edges} (ℓ_e − 1)/2 + |C\K| + (P(C) − P(K))/2.

All terms except the first are ≥ 0, because centre distances are ≥ 1.

On E1:
- 4.86058 = 2.50952 + 2.35110 + 0 + 0.
- b = 10, 22 faces, and K = C.
- Hull-gap terms (ℓ − 1)/2:

| Hull edge | Wall | (ℓ − 1)/2 |
|---|---|---|
| (14,16) | right | 0.8378 |
| (10,14) | top | 0.4237 |
| (1,10) | top | 0.4141 |
| (9,12) | bottom | 0.3378 |
| (1,15) | left | 0.2810 |
| (6,15) | left | 0.0567 |

- The clipped-cotangent split reproduces the repo's figures: E = 6.2707, I = 0.3909, B = −4.1520. The cap (5,14,16) has q − 1/2 = 3.552 against B_e = −4.084, i.e. −0.531 combined.

Face excess by orientation type:

| Type | Faces | Total excess |
|---|---|---|
| AAA | 2 | 0 |
| BBB | 4 | 0.054 |
| BBS | 1 | 0.041 |
| AAB | 6 | 1.099 |
| ABB | 5 | 0.543 |
| AAS | 2 | 0.461 |
| ABS | 2 | 0.312 |

The 16 mixed faces carry 2.455 (98%). The cap has raw excess −0.227.

Wall strips of depth 1 hold 3.261 of the waste (67%); the core [1, L−1]^2 holds 1.600.
- Per strip: S 0.576, W 0.597, N 1.335, E 0.754.
- Each strip's waste equals (L − k_w) minus the area of tilted squares intruding. With k_w = (4, 4, 3, 3), the intrusions are 0.100 (S), 0.079 (W), 0.341 (N) and 0.921 (E).
- The wall-row identities are exact:
  - bottom 2|9|12|11: gaps sum to L − 4;
  - left 2|6|15|1: 0.1135 + 0.562 = L − 4;
  - top 1|10|14: 0.828 + 0.847 = L − 3;
  - right 11|16|14: a single gap of L − 3, holding square 5, which touches the wall.

2. PIECES WITH NO CONFIGURATION-LEVEL LOSS

Gabriel lemma (proved here). If every Delaunay-edge pair is interior-disjoint, then every pair is.
- The closest pair is always a Gabriel edge, which forces all centre distances ≥ 1.
- An overlapping pair has centre distance d < √2.
- Any centre inside the closed diametral disk would be within distance < 1 of one endpoint, so the disk is empty and the pair is a Delaunay edge.
- All 22 contact pairs of E1 are Delaunay edges (checked).

So full-square 3-square face pieces do not suffer the core/bar ceilings (4.674). Any loss comes only from how the local bounds and transfers are designed.

Piece families:
- P1: all-short faces, bounded by a sharp orientation-cost table m(θa, θb, θc).
- P2: long-edge faces, with clipped q plus Delaunay transfers I ≥ 0.
- P3: wall pieces, i.e. a hull edge on a wall line together with its face, parametrised by the gap g and the apex tilt and wall distance. They are merged across hull flips.
- P4: merged caps (q_cap + B_e) for a tilted apex touching a wall.
- P5: corner occupancy (corner capacity 0.873).

Transfer layer. For a fixed combinatorial type, standard LP (Lagrangian) duality shows the best edge-transfer scoring equals the local-marginal (Sherali–Adams on the face hypergraph) relaxation. The ceiling of any transfer scheme is therefore a duality-gap question. At the configuration level there is no gap (Gabriel lemma). A gap can only come from pseudo-distributions around the frustrated wall-to-wall cycles.

3. LOCALITY LADDER AT E1 (the decisive computation)

Local minima of q at E1's fixed orientations were found with multi-start SLSQP over all 512 separating half-plane branches. They are numerical upper bounds on the true minima:

| Type | Minimum of q − 1/2 |
|---|---|
| AAA | 0 |
| BBB | 0 |
| AAB | 0.0690 |
| ABB | 0.0690 |
| AAS | 0.0660 |
| ABS | 0.1164 |
| BBS | 0.0289 |
| AAB at 45° | 0.0723 |

Ladder (bound from (L−1)^2 ≥ 11 + certified):
- (C) Pure per-face bounds: 1.152 of 2.5095 (46%), giving L ≥ 4.486. This is optimistic, since B is charged at 0.
- (B) Faces on gapped hull edges exactly tight given wall-row parameters: 1.591 (63%), giving L ≥ 4.548. I checked with apex-only local moves: (0;10,14), (7;1,10), (7;1,15) and (3;6,15) are locally tight, the cap (5;14,16) is flat, and (13;9,12) has slack 0.016.
- (A) The corner-diagonal faces (3,6,9) and (4,12,16) also tight: 2.166 (86%), giving L ≥ 4.6285.

The remaining 0.343 sits in 14 interior faces:
- 0.054 in the BBB faces, due to the 0.024 gaps in the block's lower row;
- 0.012 in the BBS face (3,7,8);
- the rest in interface faces whose three squares are not mutually touching.

This remainder is about 0.047 in L, 22 times the gap between U and Burns. Every extra rung adds shared global parameters. The last rung is E1's full contact system (22 pairs plus 29 wall zeros).

Only 2 of E1's 22 faces are at their natural local minima (the two AAA corner faces). In Kepler, by contrast, FCC's pieces are themselves local optima.

4. OTHER NECESSARY CONDITIONS FOR TIGHTNESS

a) Free motions (flat.py). Moving rattler 9 by +x changes face excess at these rates, summing to zero:
- (2,6,9): +0.500
- (3,6,9): +0.305
- (3,9,13): −0.360
- (9,12,13): −0.445

The sliders give rates up to ±0.602 (square 4) and ±0.644 (square 13). Lifting 9 off the wall changes b from 10 to 9, with jumps of −1/2 in face excess and +1/2 in the boundary term. A tight scoring needs transfers exactly linear in these displacements, chained around each star, and pieces that stay continuous across flips.

b) Competitors. Total slack must be at most L^2 − U^2 (waste units) on each:

| Packing | Allowed total slack |
|---|---|
| Burns 4.677648 | 0.0198 |
| 4.678575 | 0.0285 |
| 4.678926 | 0.0318 |
| Cantrell 4.680125 | 0.0430 |
| 4.681690 | 0.0576 |

These packings have very different waste mixes. For example, the Team B representative of Burns's basin gives b = 7 and boundary term 3.85 against E1's 2.35, although its loose, not-quite-flush wall squares make this split representative-dependent (catalog.py).

c) Algebra. With constant type bounds and closing (L−1)^2 ≥ 16 − b/2 + Σ m_τ n_τ, tightness forces (U−1)^2 ∈ Q(m_τ). Since [Q(U):Q] = 18, [Q((U−1)^2):Q] ≥ 9. The constants must therefore be E1-tuned. With parametric bounds, the closing step instead re-solves E1's rigidity system.

d) CAP-LINEAR. E1's cap has Δ + A_o = 0.27317 + 0.25417 = 0.52734, which is not deficient.
- The CAP-LINEAR family still packs at spread 39.8°, with shortfall 0.0112 (ratio 0.016).
- So any cap lemma in the (Δ, A_o) currency, even with the minimal linear repair, leaves at least 0.027 + 0.011 ≈ 0.038 slack at E1 (≈ 0.004 in L).
- A tight cap must be a wall piece that is parametrised by the gap (on the right wall the gap is exactly L − 3) and flat along the wall.

e) Closing size. Brown's formula gives about 1.8e8 to 3.3e11 unrooted disk triangulations for each b = 14…6, times at least 2^17 orientation labellings. Hales-type tame pruning needs strong local costs, but at E1's type those costs cover at most 46–86%.

5. BEST ARCHITECTURE (what to build)

Layer 1 (universal, rational data): certified lemmas P1–P5, plus the exact identity, plus the wall-row identities.

Layer 2: use them as a linear cut, "Σ lower bounds ≤ L^2 − 17", inside a class-conditioned branch-and-bound. Branch on:
- ring pattern (k_w per wall, corner occupancy);
- orientation-class boxes for the tilted squares;
- Delaunay type only where needed.

At each node the gap variables g_e satisfy the row identities, so the cut is a small LP.

Layer 3 (exact, E1-tailored): the stress certificate (section 6) around E1's family and its 8 D4 images, plus local certificates at Burns and the catalogue basins (margins 0.002 to 0.006 in L).

Layer 4: the imported universal lower bound (Kleddamag 4.6198, or Guzhou 4.62002 once replayed) and the k-class exclusions for low-tilt regimes. The Delaunay route cannot reproduce translate or stabbing bounds.

6. THE ONLY EXACTLY TIGHT SCORE: E1'S STRESS

I solved an LP for one separating-line branch (62 rows, rank 50). The minimum-sum stress has:
- total 5.23637 (matches the legacy value) and 46 positive multipliers;
- wall thrusts of 0.5343 horizontally and 0.4657 vertically;
- largest pair loads (0,10) 0.313, (0,5) 0.313, (7,15) 0.306, (7,10) 0.300, and 0.285 on each of (3,13), (3,15) and (12,13).

Let Φ(z) = L − Σ λ_k g_k(z). This function has no L term, is a sum of per-square and per-contact terms, satisfies Φ(E1) = U, and has zero gradient at E1. It follows that L − U = [Φ(z) − U] + Σ λ_k g_k(z), with the bracket O(|δz|^2).

This is a local scoring whose weights are E1's forces. With the repo's strut reduction (sliders replaced by point-to-segment constraints, rattler 9 dropped), it is first-order sharp with modulus about 0.0135. That gives a radius r ≈ 0.0135/C, about 1e-3. Hales-style global validity is exactly what it lacks.

## key_lemmas
- {"name": "GABRIEL-LOCALITY", "statement": "For any placement of 17 unit squares, if every pair whose centres are joined by a Delaunay edge of the centre set is interior-disjoint, then all pairs are interior-disjoint. So 3-square Delaunay face pieces with full-square geometry lose nothing at the configuration level. All 22 E1 contacts are Delaunay edges.", "status": "new-plausible (elementary proof given; E1 check computed)", "proof_strategy": "The closest pair is Gabriel, so it is disjoint and all centre distances are ≥ 1. Overlapping squares have centre distance < √2. A centre c in the closed diametral disk of ab would satisfy |ca|^2 + |cb|^2 ≤ |ab|^2 < 2, putting it within distance < 1 of a or b, which is a contradiction. So ab is in every Delaunay triangulation.", "risk": "Low. Collinear and cocircular degeneracies need a tie-breaking convention."}
- {"name": "WASTE-IDENTITY", "statement": "L^2 − 17 = Σ_T(Δ_T − 1/2) + Σ_hull(ℓ_e − 1)/2 + |C\\K| + (P(C) − P(K))/2, with every term except the first ≥ 0. Wall-row identity: when the corners are occupied and the wall squares are flush, the gaps along wall w sum to L − k_w. On E1: 4.8606 = 2.5095 + 2.3511.", "status": "known (the repo's BOUNDARY-TRANSFER / Pick–Oler form); wall-row coupling is new packaging", "proof_strategy": "Euler's formula, the hull area, and the perimeter bookkeeping. Pieces are merged across hull flips so the split is continuous (a flip jumps the face and boundary terms by ±1/2).", "risk": "Low for the identity itself. Handling non-flush and tilted corner patterns multiplies the cases."}
- {"name": "TRANSFER-DUALITY", "statement": "Fix a combinatorial triangulation type and compact local configuration spaces. The best bound obtainable from face scores Δ_T minus antisymmetric edge transfers τ(e,·), where the transfers are arbitrary functions of the edge's two poses, equals the minimum of Σ_T E_{μ_T}[Δ_T] over locally consistent pseudo-marginals μ_T. In other words, the Sherali–Adams relaxation on the face hypergraph is the exact ceiling of Hales-style fudging.", "status": "new-plausible (standard Lagrangian/LP duality applied here)", "proof_strategy": "Infinite-dimensional LP duality with compactness. The boundary shoelace identity is linear in edge marginals, so it survives for pseudo-marginals.", "risk": "Medium. Varying combinatorics, and the need to also control winding and signed areas, complicate the statement. The size of the gap is unknown."}
- {"name": "ORIENTATION-COST-TABLE", "statement": "For an all-short face of three disjoint unit squares with orientation types, q − 1/2 ≥ m. Numerical minima (upper bounds on m) at E1's fixed orientations: AAA 0, BBB 0, AAB 0.0690, ABB 0.0690, AAS 0.0660, ABS 0.1164, BBS 0.0289, and AAB at 45° 0.0723. The sum over E1's faces is 1.152, i.e. 46% of 2.5095.", "status": "new-plausible (numerical here; repo ANGLE-COST gives only 0.049 to 0.079 at π/4)", "proof_strategy": "Interval branch-and-bound in 4 position parameters times orientation boxes, disjunctive over the 8^3 separating half-plane choices. Mark each branch as linear, and handle the equality family by Taylor models.", "risk": "The true minima could be lower than my SLSQP values, which would weaken the ladder further. Cost is roughly 10–100 CPU-hours."}
- {"name": "WALL-GAP-PIECE", "statement": "Take a hull edge on a wall line with gap g between flush axis squares, and an apex square of tilt t. Then (ℓ − 1)/2 + (Δ_T − 1/2) ≥ w(g, t, apex wall-contact), and at E1's (g, t) the bound is attained with equality for faces (0;10,14), (7;1,10), (7;1,15) and (3;6,15). The cap (5;14,16) is attained along a flat family. Face (13;9,12) has slack 0.016.", "status": "new-speculative (tightness checked numerically with apex-only moves; lemma not formulated in closed form)", "proof_strategy": "Treat it as a 3-to-5 parameter problem: the apex pose, g, and the wall line. Use exact support-function geometry (the apex rests on the corners of the flanking squares or on the wall) and interval verification.", "risk": "The bound is a function of the global gap parameters. Its value in a proof depends on the closing LP over the gaps, which may give back most of the gain."}
- {"name": "CAP-CURRENCY-OBSTRUCTION", "statement": "E1's cap (5,14,16) has Δ + A_o = 0.52734, i.e. 1/2 + 0.0273. The CAP-LINEAR family (axis apex, tilted bases at ±δ) still packs at spread 39.8° with shortfall 1/2 − Δ − A_o = 0.0112. So any cap lemma of the form Δ + A_o ≥ 1/2 − S(ε) that holds on that family leaves at least 0.038 slack at E1 (about 0.004 in L, twice the gap between U and Burns).", "status": "new (computed)", "proof_strategy": "Direct evaluation (walls.py, and the family formula from NEW_GEOMETRY_SECTION.tex extended to t = 0.1756).", "risk": "The comparison is across orientation patterns (E1 has a tilted apex over axis bases), so it applies to spread-parametrised cap lemmas only."}
- {"name": "E1-STRESS-ISOLATION", "statement": "There exist multipliers λ ≥ 0 with Σλ = 5.2364, wall thrusts 0.534 and 0.466, and 43 to 46 positive entries, such that Φ(z) = L − Σ λ_k g_k(z) is L-free, local, stationary at E1 and equal to U there. After strut reduction of sliders 4 and 13 and dropping rattler 9, L − U ≥ c·dist(z, E1-family) − C·dist^2, with c ≈ 0.0135, for dist ≤ r ≈ 1e-3. The same holds for the 8 D4 images.", "status": "known in part (legacy stress and LOC with radius 6e-6); strut reduction is from the assessment (float LP); explicit radius is new", "proof_strategy": "Exact Farkas certificates in K = Q(t0) (degree 18) for all 32 reduced branches. Bound the Hessians of g_k with interval Taylor estimates, and handle the one-sided slide of square 2 as part of the optimal family.", "risk": "If r is much smaller than 1e-3, no branch-and-bound can close the E1 neighbourhood."}
- {"name": "SCORING-NONTIGHTNESS", "statement": "Suppose a scoring uses constant per-type local bounds and a closing step (L−1)^2 ≥ 16 − b/2 + Σ m_τ n_τ. If it is tight at E1, its constants must generate (U−1)^2, a number of degree ≥ 9 over Q, so the constants must be E1-tuned. If instead the bounds are parametric, tightness also requires conditioning on at least the shared parameters of E1's contact system, because 14 interior faces carry 0.343 of slack under any local bound conditioned only on orientations and wall rows.", "status": "new-plausible (algebra is rigorous; the 0.343 figure is numerical)", "proof_strategy": "Degree argument: [Q(U):Q((U−1)^2)] ≤ 2. For the ladder, use the computed face slacks and the certified orientation table.", "risk": "This does not exclude clever tuned transfers. It only shows that exact tightness requires E1-specific data, which makes the scoring equivalent in difficulty to local rigidity analysis."}

## sharpness_at_U
No scoring layer is sharp. Exact tightness has to come from Layer 3, E1's stress certificate. The requirements a scoring would have to meet, and how each is handled in the proposed architecture:

(i) Zero slack on all E1 pieces, which means all 22 faces plus 10 hull edges, with the cap (5,14,16) merged with the right-wall edge (14,16).
- Measured slack of the best local bounds conditioned only on orientation (numerical local minima): 1.357 in total.
- The largest shares: (3,6,9) 0.263, (4,12,16) 0.225, (0,10,14) 0.215, (1,7,10) 0.212, (9,12,13) 0.165, (1,7,15) 0.141.
- Conditioning on the wall rows makes (0;10,14), (7;1,10), (7;1,15) and (3;6,15) tight. What is left is 0.343 on interior interface and block faces, plus the (3,6,9) and (4,12,16) corner-diagonal faces.
- The only zero-slack faces are the two AAA corner faces.

(ii) The free family: rattler 9, sliders 4 and 13, and the one-sided +x slide of square 2.
- A scoring would need exactly linear transfers with the measured coefficients (for 9 moving in +x: +0.500, +0.305, −0.360, −0.445 around 9's star), and would need to stay continuous when 9 lifts off the wall (b from 10 to 9, split jump of ±1/2).
- In the architecture, the stress certificate handles this by quotienting. The rattler carries zero stress and is removed. The sliders are replaced by point-to-segment strut constraints, which are locally valid (feet at offsets 0.213 and −0.196). The slide of 2 is part of the optimal family.

(iii) D4 images: the pieces are D4-invariant, and the local certificate is replicated eight times or quotiented by the container symmetry.

(iv) Competitors.
- A scoring tight at E1 would have to leave total slack of at most:

| Packing | Waste units (L^2 − U^2) | (L−1)^2 units |
|---|---|---|
| Burns 4.677648 | 0.0198 | 0.0156 |
| 4.678575 | 0.0285 | — |
| 4.678926 | 0.0318 | — |
| Cantrell 4.680125 | 0.0430 | — |
| 4.681690 | 0.0576 | — |

- This is 1–4% of E1's natural slack. Since the orientation-only local bounds already leave 1.357 of slack at E1, transfers would have to remove about 99% of it at E1 while keeping Burns's residual below 0.02. I consider that infeasible for universal transfers.
- In the architecture the WAWS cut is inactive in these basins: at E1's type it certifies only up to L ≈ 4.49 (orientation-only) or 4.55–4.63 (wall-conditioned).
- The Burns basin (margin 0.0021 in L) and the other basins (0.003 to 0.006) are closed by their own local stress certificates, or by branch-and-bound with that margin.

(v) Algebra. U is degree 18. Only the E1-tuned stress, with multipliers in K = Q(t0), meets the equality exactly. Its form is L − U = [Φ(z) − U] + Σλ g(z), with Φ local and L-free, and the growth is first-order sharp (c ≈ 0.0135 per unit coordinate after strut reduction; weakest mode is the rotation of square 7). That gives a radius of about 1e-3.

(vi) CAP-LINEAR and the wall-gap cap. The cap must not be priced in the (Δ, A_o) currency, which leaves at least 0.038 slack. It must be a wall piece whose gap is fixed by the row identity (exactly L − 3 on the right wall), and it must be flat along the wall. On E1 that version is tight.

## computational_requirements
Measured today (all in the scratch dir):
- The E1 accounting, stress LP, free-motion rates and catalogue decomposition took seconds.
- The orientation-cost minima took about 5 CPU-minutes: 7 types × 512 branches × 2 starts, SLSQP.

Projected:

(a) Certified orientation-cost table (P1/P2).
- 4 position parameters plus 2 relative angles per type. A 1°–0.25° orientation grid gives about 10^3–10^4 orientation boxes.
- Each box needs about 10^4–10^6 interval sub-boxes, disjunctive over 8^3 half-plane branches with most pruned early.
- Total about 10^9–10^10 box evaluations, i.e. 20–200 CPU-hours in C++ with double-precision outward-rounded intervals. Equality families (aligned sliding) need Taylor models.

(b) Wall-gap and cap pieces (P3/P4): 3–6 parameters. Cheap, about 1–10 CPU-hours.

(c) Closing. Hales-style type enumeration is infeasible: about 10^11–10^12 disk triangulations × at least 2^17 labellings, and pruning at E1's type is weak. So WAWS runs as a cut inside a class branch-and-bound over ring patterns and tilt boxes.
- Each node is an LP with about 50–150 variables: gaps, positions under a fixed separating-axis choice, and L.
- Node count is unknown. Previous B&B estimates in the repo were about 1e45 for naive schemes; with class splitting plus cuts, 1e8–1e10 nodes seems plausible, i.e. CPU-years.
- Before committing, measure pruning rates on a pilot class ("10-ring + 7 tilted", L ∈ [4.62, 4.67]).

(d) E1 local isolation.
- 32 strut-reduced branches, each needing an exact Farkas certificate in K of degree 18 (sympy/PARI, or 120-digit intervals with a rational rounding check): minutes to hours.
- The radius needs Hessian bounds of every g_k over the box by interval Taylor: hours.
- Repeat for 8 D4 images, or quotient.

(e) Burns and catalogue certificates: the same machinery at algebraic points of unknown degree. Use exact rational representatives plus interval Newton: hours each.

Precision: double intervals suffice for the cuts, which carry margins of at least 1e-6. The endgame needs exact algebraic arithmetic in K, or ≥ 60-digit balls.

Tools: Arb/FLINT or a Boost interval C++ B&B, HiGHS or SoPlex (exact rational mode), and python-flint/sympy.

## milestones
- {"milestone": "M0 (done in this analysis): E1 locality ladder and diagnostics", "value": "Shows where any scoring loses: 46% of the required excess at E1's type with orientation-only local bounds (L ≥ 4.486), 63% when wall-gap faces are conditioned (4.548), 86% when corner-diagonal faces are also conditioned (4.6285). The remaining 0.343 is in 14 interior faces. Also delivered: the stress's force network, free-motion rates, and the CAP-currency obstruction.", "effort": "done (about 1 CPU-hour including exploration)", "kill_criterion": "n/a"}
- {"milestone": "M1: interval-certify the orientation-cost table and the Gabriel lemma write-up", "value": "Turns the ladder into rigorous method ceilings and a reusable certified cut for all-short faces. It is about 1.4 to 2.3 times stronger than the repo's ANGLE-COST at 40°.", "effort": "1–2 weeks, 20–200 CPU-hours", "kill_criterion": "Certified minima come out more than 20% below the numerical ones, so rung C falls below 40%."}
- {"milestone": "M2: calibration on s(5) and s(10)", "value": "Proves the piece and transfer system can be exactly sharp in the simplest tilted optima. For s(5), face-local bounds certify only 0.289 of 0.914 (32%); wall-anchored corner pieces must close it exactly.", "effort": "2–4 weeks", "kill_criterion": "s(5) = 2 + 1/√2 cannot be proved exactly with pieces of at most 4 squares plus wall rows. Then drop any ambition of sharpness and keep WAWS only as a cut."}
- {"milestone": "M3: parametric wall-gap and cap lemmas (P3/P4) plus the closing LP over gap variables for the E1 class", "value": "Measures the true rung-A/B ceiling after minimising over the gap distribution and tilts (optimistic value 4.6285).", "effort": "3–6 weeks", "kill_criterion": "The E1-class minimum of the cut is below 4.62. The cut then adds nothing over the counting frontier in the E1 class."}
- {"milestone": "M4: E1-STRESS-ISOLATION in exact arithmetic with explicit radius", "value": "The only exactly tight component. It replaces the legacy LOC certificate (radius 6e-6) and sets the target for the global cover.", "effort": "4–8 weeks", "kill_criterion": "Certified radius below 1e-5 in sup-norm over the reduced coordinates."}
- {"milestone": "M5: pilot class branch-and-bound with the WAWS cut (10-ring + 7 tilted, L ∈ [4.62, U − r])", "value": "Measures real pruning power and the node count, and tells whether a full proof is computationally conceivable.", "effort": "1–3 months, CPU-weeks", "kill_criterion": "The cut prunes less than 50% of nodes that the separation LP alone does not prune, or the extrapolated node count exceeds 1e12."}
- {"milestone": "M6: local certificates for Burns 4.677648 and the catalogue basins below 4.69", "value": "Required because the cut cannot separate them from E1.", "effort": "1–2 months", "kill_criterion": "A basin whose local certificate radius cannot be matched by the branch-and-bound resolution."}
- {"milestone": "M7: full closure (all classes, the global bridge to 4.62, local pieces)", "value": "s17 = U", "effort": "years; CPU-years", "kill_criterion": "Any M2, M4 or M5 kill."}

## biggest_risks
- Structural. A universal Hales-style scoring cannot be exactly tight at E1: only 2 of 22 faces sit at natural local minima, 0.343 of slack remains even after conditioning on wall rows, and constants of degree ≥ 9 would be needed. Effort spent trying to make it tight is likely wasted; it should be scoped as a cut from the start.
- The transfer ceiling (the Sherali–Adams gap on the face hypergraph) is unknown and practically uncomputable. Transfers may buy much less than the 14% between rung A and U.
- The closing step explodes combinatorially (about 1e11–1e12 disk triangulations × 2^17 labellings). With 46–86% local certification at E1's type, tame-style pruning is weak, so the cut must live inside a class branch-and-bound whose node count is unknown (possibly more than 1e12).
- Competitor basins sit within 0.0021–0.006 in L (Burns, 4.678575, 4.678926, Cantrell, 4.681690) and are indistinguishable from E1 for any cut. Each needs its own local certificate, and the catalogue may be incomplete.
- The E1 isolation radius may be far below 1e-3 because of the weak mode (rotation of square 7, about 0.015 per rad) and the one-sided slide of 2, leaving a gap between what the cut can exclude and the local theorem.
- My numerics are not certified: SLSQP minima are upper bounds on the true minima, and all accounting is in floats, although the identities check to 1e-15. The ladder could be even less favourable.
- Piece-design traps: hull flips cause ±1/2 jumps, wall-row identities assume flush walls and occupied corners, and tilted squares in corners, non-flush wall squares and rattlers multiply piece types.
- Process risk seen in the repo's history: harness and verdict bugs, and correlated AI audits. Every certificate needs independent replay with leaf-count and exit-code checks.

## first_three_concrete_steps
- Certify the ladder. Implement an interval branch-and-bound (C++ or Arb) for min q over three disjoint unit squares with orientations in boxes, disjunctive over separating half-planes. Reproduce the E1 table (AAB/ABB 0.0690, AAS 0.0660, ABS 0.1164, BBS 0.0289) as certified lower bounds, and re-derive rung C (46%, L ≥ 4.486) rigorously. Write up the Gabriel lemma and the transfer-duality statement at the same time. Starting point: scratchpad/arch-scoring/facemin.py.
- Run the calibration gate on s(5). Build the wall-anchored piece system for Göbel's packing (4 corner squares, 45° centre; required excess 0.9142, face-local bounds certify 0.2892) and try to prove s(5) = 2 + 1/√2 exactly using wall rows plus at most one transfer layer. In parallel, compute the same ladder for the Burns and Cantrell representatives, after snapping their loose wall squares so the waste split is well defined, to measure how far their slack distribution differs from E1's.
- Build the only tight component. Redo E1's stress certificate exactly in K = Q(t0) for all 32 strut-reduced branches, starting from scratchpad/arch-scoring/stress.py (min-sum stress 5.23637, thrusts 0.5343 and 0.4657). Derive Hessian bounds for Φ(z) = L − Σλ g(z) and an explicit isolation radius. That radius is the target that any combination of the WAWS cut, class branch-and-bound and imported counting must cover.

## probability_estimates
These are my honest estimates.

| Event | Probability |
|---|---|
| A universal Hales-style local scoring alone (pieces of at most 4 squares plus walls, finite type list, transfers, finite closing) proves s17 = U | ≤ 1% |
| Such a scoring gives a rigorous standalone global lower bound above 4.62 | 5–10% (its idealised ceiling at E1's type is about 4.63, and aligned or low-tilt regimes need imported stabbing arguments) |
| M1: the orientation table certifies within 10% of the numerical values | 80% |
| M2: s(5) proved exactly by wall-anchored pieces | 55% |
| M2: s(10) proved exactly the same way | 25% |
| M3: the E1-class closing of the wall-parametric cut exceeds 4.62 | 35% |
| M4: exact E1 isolation with radius ≥ 1e-3 | 50% |
| M4: radius ≥ 1e-4 | 75% |
| M5: the cut prunes at least 50% of residual nodes in the pilot class | 40% |
| M6: Burns and catalogue certificates, given M4 machinery | 70% |
| Full proof of s17 = U by the hybrid (cut + class branch-and-bound + local certificates + imported counting) within about 2 years of focused work | 3–6% |
| s17 = U is true | about 0.85 (agreeing with the assessment prior) |

## calibration_plan
Validate every mechanism on known cases before investing at n = 17. Each test returns the fraction of the exact required excess that the mechanism certifies.

(1) E1 (done). The required face excess is 2.5095 (b = 10).
- Orientation-only rung: 46%. Wall-row rung: 63%. Corner-diagonal rung: 86%. Remainder: 0.343.
- Any new lemma must report its E1 fraction, and its value on the E1 cap (Δ + A_o = 0.5273).

(2) s(5) = 2 + 1/√2 (Göbel). The required excess is (L−1)^2 − 2 = 0.9142. Face-local bounds certify 0.2892 (32%; AAB at 45° gives 0.0723 per face).
- Must-pass: with wall rows (corner squares tie the gap to L − 1) and the central square shared by all four faces, the system must prove s(5) exactly.
- Failing this means the architecture cannot be sharp even in the simplest tilted optimum.

(3) s(10) = 3 + 1/√2 (Stromquist). This is a known exact tilted optimum. Test wall pieces plus interior transfers; report the fraction and the residual slack location.

(4) s(6) = s(7) = s(8) = 3, and 17 translates (L ≥ 5). Aligned faces carry no orientation cost, so the mechanism must import a grid/stabbing lemma. This checks that the aligned regime is correctly delegated (a known gap of the Delaunay route).

(5) n = 11. Build the Gensane–Ryckelynck packing (3.877084) and compute the ladder. If even rung A lands below the published lower bound 3.875, the route is non-competitive for this problem family.

(6) Near-U catalogue at n = 17 (Team B exact files under research/master/state-review-20260923/inputs/b/candidates/). Snap loose wall squares, compute the ladder, and check that any proposed tight-at-E1 transfer scheme leaves total slack of at most L^2 − U^2 there:

| Packing | Allowed slack |
|---|---|
| Burns | 0.0198 |
| 4.678575 | 0.0285 |
| 4.678926 | 0.0318 |
| Cantrell | 0.0430 |
| 4.681690 | 0.0576 |

(7) Negative controls for every certified run:
- tolerance monotonicity;
- a known feasible packing at L slightly above U must never be "excluded";
- leaf and exit-code counts replayed by an independent checker.
