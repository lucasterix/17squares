# AUDIT — rotarc-audit: non-author audit of ROTATION_ARCS.tex (B-20260924-010 rev 1)

- **Object:** `research/master/spatial-structure-20260924/` at master commit `5b7ff746`
  (queue revision 17). The auditor did not author it. Committed bytes (sha256 prefix):
  ROTATION_ARCS.tex `bcaef021`, exact_rotation.py `d7385538`, run_exact.py `e4facf2a`,
  replay_geometry.py `ee2fb727`, check_quartic.py `03355079`, SIX_PROBES.json `4547a09f`,
  EXACT_ROTATION_RESULTS.json `8718b3f8`, QUARTIC_CHECKS.json `09a1c304`, REPORT.md `8ae80633`,
  TEAM_B_NEXT.md `a435bd71`, inputs/SAC17_POSES.json `d8223b64`, inputs/e1v.json `80517f41`.
  Copies are in `inputs/` (made with `git show`).
- **Scope:** Sections 1–6 of the TeX, the kernel and the controls. Team A's SAC/ATC audits are
  not repeated. No git mutation was made and no external source was used, so there is no SOURCES.md.
- **Evidence level:** an analytic reading of every proof, plus Team B partial exact checks.
  This is not a master acceptance.

## Verdicts

| # | Item | Verdict |
|---|---|---|
| 1 | Rotation-arc theorem (Thm 1): unequal sides; empty, full or point sets; endpoints; both axis owners | SOUND |
| 2 | Six-probe continuum inference (Cor 3, Lemma 6, Thm 7) | SOUND |
| 3 | exact_rotation.py: root equality, endpoint/contact retention, witness | SOUND (fixed-centre scope) |
| 4 | Planarity, strict √2, sparsity, independent set, union-graph caution | SOUND (caution now proved by example) |
| 5 | FREE-SQUARE-Q4 (Thm 8) as a finite procedure | SOUND (no implementation exists) |
| 6 | FF/RR/FR cancellation to degree 4 | SOUND (verified by generic symbolic identity) |
| 7 | Field-degree witness; polynomial count versus complexity | SOUND-WITH-REPAIR (one sentence) |
| 8 | Scope | SOUND (one scope observation) |

**No load-bearing objection.** There is one wording repair (item 7) and seven notes that bear no load (N1–N7).

## Checks performed

All checks use exact Fractions, explicit raises, no `-O`, and LF output.

- `audit_probes.py` → `PART A PASS`.
  - Recomputes the constants from the TeX text: a equals the SAC17 square-15 centre, squares 3 and 7 match, and ρ is the SAC17 box radius.
  - Recomputes the six margins with its own vertex-projection SAT, not the TeX support formula. The signs are −,−,+ / −,−,+. Both displayed negatives match exactly, and all six equal SIX_PROBES.json.
  - Width arithmetic and the Lemma 6 identity.
  - cos 3γ = −9/16.
  - The E1V graph: 28 edges, maximum degree 6, no proper crossing, maximum independent set of size 8 (own exhaustive branching).
  - Union-graph examples K5 and K10.
- `audit_kernel.py` → `PART B PASS`. Compares exact_rotation.py with an independent SAT evaluator in Q(√d). Controls:
  - B1: two obstacles with exactly two isolated irrational feasible orientations q = (5∓√14)/11;
  - B2: a single-point set from a double root at q = 1/2;
  - B3 full, B4 empty, B5 wrap through q = 0 ≡ 1, B6 wall-contact points;
  - B7: 400 random rational instances (1–3 obstacles, unequal sides, arbitrary rational frames, containment in one third). Every event point and cell sample was checked, including 100 irrational endpoints. All agree.
- `audit_quartic_algebra.py` → `PART C PASS`. Generic symbolic check: every coefficient is a symbol, reduced modulo C²+S²−1 (item 6).
- `replay/`: the master's run_exact.py, replay_geometry.py and check_quartic.py, rerun in an isolated copy. Their outputs are identical to the committed JSON. These are controls only.
- `screen_frozen.py`: an input-eligibility screen for the proposal, not an audit result (see the Proposal).

## Item 1 — ROTATION-ARC: SOUND

**Separating axes.** For convex bodies with interior, int A ∩ int B ≠ ∅ ⇔ 0 ∈ int(A−B). The interior of the polygon A−B is the intersection of its open facet half-planes, and its facet normals come from edges of A or B. So weak separation along some edge normal of either square is equivalent to compatibility, with contacts included.

**Moving-owned edges.** I = {n : ⟨n,z⟩ ≥ r for all vertices z of B−p}.
- Each constraint is empty if |z| < r, and otherwise a closed arc centred at z/|z| with half-width arccos(r/|z|) < π/2.
- If the intersection is nonempty, pick n₀ in it. An arc of length < π containing n₀ does not contain −n₀. So cutting at −n₀ turns every arc into an interval, and the intersection is an interval.
- The projection mod π/2 of a closed arc is compact and connected, so E_A is ∅, a point, an arc or all of 𝒞.
- E_A is exactly the set of θ at which some moving normal R_θ(±e₁), R_θ(±e₂) lies in I.

**Obstacle-owned edges.** ⟨u,R_θe₁⟩ = cos(θ−β) and ⟨u,R_θe₂⟩ = sin(β−θ), so the moving support at ±u, ±Ju is a·w(θ−β)/2. The union of the four directed branches is {D ≥ k/2 + a·w/2}.
- On 𝒞, w has a single minimum 1 at 0 and a single maximum √2 at π/4, and is strictly monotone between them.
- So E_O is ∅, 𝒞, or a closed arc containing β. It is a point exactly when (2D−k)/a = 1.
- If E_O ≠ ∅ then D ≥ (a+k)/2. At θ = β, the moving normal n* with ⟨n*,b−p⟩ = D sees every obstacle vertex at ≥ D − k/2 ≥ a/2, so β ∈ E_A.

**Other cases.** Unequal sides are never used as equal. At the endpoints, q = 0 and q = 1 are the same square: the corner set and the normal set are both quarter-turn invariant. The B1 and B2 controls realise a two-point intersection over two obstacles and a single-point set for one obstacle, as the theorem allows.

## Item 2 — six probes: SOUND

**Constants.** C²+S² = P²+Q² = 1 and SQ+CP > 0. The TeX's a is exactly the SAC17 square 15.

**Lemma 6.**
- After translation, the centre error is ≤ 2ρ in each coordinate. Along an actual unit axis f, this is ≤ 2ρ(|f₁|+|f₂|) ≤ 2√2ρ < 3ρ.
- |⟨e,Ju⟩| = |⟨e−u,Ju⟩| ≤ √2ρ < 3ρ/2, and |⟨e,u⟩| ≤ 1. The same bounds hold for Je, because ⟨Je,u⟩ = −⟨e,Ju⟩ and ⟨Je,Ju⟩ = ⟨e,u⟩.
- 3ρ + (1−9ρ)(1+3ρ)/2 = 1/2 − 27ρ²/2, checked exactly.
- The lemma uses the actual unit frames (genuine boxes on the unit circle). The direction is correct: compatibility with the actual obstacle implies compatibility with the inner square. So E_actual ⊆ E_inner.

**The probes.**
- The probes test the inner, fixed, exact-centre problem.
- q = 0 is incompatible for both obstacles, so Corollary 3 applies. It gives E₃ ⊂ (9/100, 1) and E₇ ⊂ (0, 3/4).
- The anchor q = 1/2 need only be compatible with the inner obstacle.
- A's angle is unrestricted because the chart covers all of 𝒞.

**Width.** The chart width is concave. The endpoint values are 11719/10081 and 31/25, and 11719/10081 − 29/25 = 626/252025. The left wall needs w ≤ 2x_A < 2(a_x+ρ) < 501/500.

**Scope observation N3.** Only the wall x ≥ 0 is used. So the exclusion holds in [0,L]² for every L, and the stated container is a special case.

## Item 3 — exact_rotation.py: SOUND for fixed centre and fixed obstacles

**Rows.**
- `trigrow(a,b,d) = (a+d, 2b, d−a)` is (1).
- Obstacle-owned rows are ⟨n,b−p⟩ − k/2 − ⟨n,R_θv⟩ ≥ 0.
- Moving-owned rows are ⟨R_θn,z⟩ − a/2 ≥ 0.
- The containment row margin − (a/2)(cos+sin) is valid on the chart, where cos, sin ≥ 0. The code only evaluates on [0,1].

**Root equality.**
- `primitive` removes the integer content and makes the leading coefficient positive.
- A `Root` exists only for a non-square D > 0, so its quadratic is irreducible. The primitive minimal polynomial is therefore unique, and equal keys hold exactly when the values are equal.
- So the refinement loop in `cmp` terminates for distinct values, and for rational-versus-irrational comparisons.
- Enclosures are strict, because bisection never hits √D.

**Sign at a root.** p ≡ r₀ + r₁x modulo the minimal polynomial. The sign is sign(r₁)·cmp(x, −r₀/r₁), or sign(r₀) when r₁ = 0. Correct.

**Decision.**
- The event list is 0, 1 and all real roots in [0,1] of every row. Signs are constant on the open cells.
- Each point and one rational sample per cell are evaluated, so isolated points and contacts are retained.
- The closedness assertion is a valid guard, and the wrap merge is correct.
- The witness is a feasible rational cell sample or an exact feasible root.

The independent Q(√d) evaluator agrees on all controls.

## Item 4 — spatial graph: SOUND

**Distances and the strict boundary.**
- Inscribed disks force distances ≥ 1. At distance ≥ √2 the circumscribed closed disks meet in at most one point, so the squares are compatible at every orientation.
- Strictness at √2 is necessary: the diagonals of a unit grid cross at distance exactly √2. The proof uses ℓ² < 2 in the right places.

**Planarity.**
- For a point x in the diametral disk, |x−pᵢ|² + |x−pⱼ|² = 2|x−m|² + ℓ²/2 ≤ ℓ² < 2. So no third centre lies in that disk.
- A proper crossing would give a convex quadrilateral with four acute angles. This uses all pairwise distances ≥ 1, including non-edges.

**Sparsity.** Euler's formula, e ≤ 3n−6 and 5-degeneracy are standard. They are hereditary, because induced subgraphs of a straight-line plane graph are plane (N5).

**Degree at most eight.**
- ∂/∂r of (r²+s²−1)/(2rs) equals (r²−s²+1)/(2r²s) ≥ 0 on [1,√2]², so the maximum is 3/4.
- cos 3γ = −9/16 < −1/2, so γ > 2π/9, and nine neighbours are impossible.

**Independent-set corollary.** Correct. It needs only the non-edge distance ≥ √2.

**Union graphs over boxes.** The TeX states the caution without proof. It is correct:
- five boxes [0,2]² give the union graph K5, which is not planar (every pair can be realised at distance 6/5, and a joint realisation exists);
- ten boxes [0,3]² give K10, with degree 9 > 8.

## Item 5 — FREE-SQUARE-Q4: SOUND as a finite exact procedure

1. **Sectors.** The moving support at a fixed obstacle normal, and the obstacle support at a rotating normal, both change sign only at θ ≡ β_j (mod π/2). Wall normals change sign only at chart endpoints. The splits q = s/(1+c) are rational.
2. **Lines.** In each open sector every branch is a half-plane n(θ)·x ≤ c(θ). Its normal is fixed and rational, or one of ±u(θ), ±v(θ), and c lies in span_Q{1, cos, sin}. There are ≤ 8m+4 lines.
3. **Pairs suffice.** At a feasible (x*,θ), take one satisfied half-plane per obstacle, plus the four walls. The walls make the polygon bounded, and it is nonempty. Every nonempty compact polygon, including a point or a segment, has an extreme point. There the active normals span ℝ², because a common orthogonal direction would allow a ±ε move that keeps finitely many strict inequalities. The extreme point satisfies every obstacle's chosen half-plane, so the enumeration never selects branches. The converse holds by SAT.
4. **Determinants.** Fixed–fixed pairs have a constant determinant. Rotating–rotating pairs are parallel or perpendicular. A fixed normal and a rotating normal are parallel only at θ ≡ β_j or at the chart endpoints. So D ≠ 0 with constant sign on every open sector, and D = 0 happens only at sector endpoints.
5. **Endpoints.** Sector endpoints are decided by exact rational fixed-angle line-pair tests, using the same extreme-point argument.
6. **All disjunctions retained.** At each root and each rational cell sample, the complete predicate is evaluated: walls, and all eight half-planes of every obstacle. This is exact, because every row's comparison polynomial is in that pair's event list. Identically zero comparisons are treated as equalities.
7. **Degenerate feasible sets.** A θ-set that is half-open at a sector endpoint contains an open cell, so it is sampled.
8. **Support-line equalities.** Equalities on the extension of a supporting line are harmless. The test is separation, not contact.

The only ingredients not written out are standard: real root isolation for rational quartics (Sturm), and signs at algebraic points (remainder modulo the minimal factor, then refine the isolating interval). No computational claim may rest on Theorem 8 until an implementation has been audited.

## Item 6 — FF/RR/FR algebra: SOUND

`audit_quartic_algebra.py` verifies the following as polynomial identities modulo C²+S²−1, with n, h, m, f, g, c all generic:
- the FR intersection formula (n·x = f, u·x = g);
- (h·u)(n·v) − (n·u)(h·v) = det(h,n);
- identity (3);
- identity (4), for both signs;
- the ±u test as an affine comparison;
- all of the above with the rotating axis chosen as u and also as v.

The uncancelled term g·D·(h·u) has trigonometric degree 3, so the cancellation is real. FF tests have degree ≤ 2 (fixed tests ≤ 1). RR: x = f·u + g·v, fixed tests have degree ≤ 2, and rotating tests are affine. A degree-2 trigonometric polynomial times (1+q²)² has q-degree ≤ 4, and generically exactly 4.

Equivalently, the numerator is the 3×3 concurrency determinant of the three lines. check_quartic.py samples 598 integer instances and normalises by gcd(num, det), not by the TeX's (1+q²)². It is a control only, and the generic identity supersedes it.

## Item 7 — witness degree and counts: SOUND-WITH-REPAIR

**Witness.**
- Cell samples and sector endpoints give rational q.
- Otherwise q is a root of a polynomial of degree ≤ 4.
- The centre is a rational function of q whose nonzero denominator is D (FR), Δ (FF) or 1 (RR).
- So q, x, cos θ and sin θ lie in ℚ(q) ⊂ ℝ, of degree ≤ 4. **Sound.**

**Objection.** The O((m+1)⁴) polynomial count is correct. But TeX lines 400–402 label it "an arithmetic-operation count", and that does not fit the procedure as written:
- at each of the O(m) candidate angles per pair, the full predicate over O(m) rows is evaluated. That is O((m+1)⁵) exact sign evaluations at algebraic numbers of degree ≤ 4, plus O((m+1)⁴ log m) root comparisons;
- in rational arithmetic, the cost of one such comparison grows with the bit sizes, through root separation.

**Repair.** Replace the sentence with this text:

> "There are O((m+1)^4) event polynomials, each of degree at most four. As written, the procedure performs O((m+1)^5) exact sign evaluations of such polynomials at real algebraic numbers of degree at most four. An incremental sweep that updates per-obstacle counts of satisfied half-planes needs O((m+1)^4 log(m+2)). These are counts of unit exact real-algebraic operations, not rational-operation or bit-complexity bounds."

Finiteness and completeness are unaffected.

## Item 8 — scope: SOUND

Checked: abstract lines 28–29; lines 256–263, 374–380, 382–385, 531–538 and 540–554; and REPORT.md.
- There is no bound claim, no all-k claim, no uniqueness claim and no classification of sixteen-square families.
- "Enlarges a particular excluded domain" is correct. It uses the same ρ-boxes as SAC17, frees square 15's angle and the other fourteen squares, and remains a ρ-neighbourhood in 3 centres and 2 frames.
- It adds no global coverage, no tilt class and no k=7 closure.

## Notes (none bear load)

- **N1.** Line 72: "a vertex is zero" is one special case of |z| < r. It is covered by "impossible".
- **N2.** Corollary 3 reuses the letter b, which also names the obstacle centre.
- **N3.** The exclusion of Theorem 7 does not depend on L (see item 2).
- **N4.** Lemma 6's factor 1+3ρ/2 could be 1, by Cauchy–Schwarz.
- **N5.** Euler's formula needs the polygonal Jordan curve theorem. It is standard; cite it.
- **N6.** Theorem 2's proof should state why root equality reduces to comparing keys: a non-square discriminant makes the quadratic irreducible.
- **N7.** The union-graph caution now has the explicit K5/K10 examples from item 4.

## Relevance/design decision — PROPOSAL FSX-P1 (not run)

**Decision.** Propose a bounded prototype: an exact free-square extension solver, controls with known answers, and one E1V probe arm. **Do not open an L < U arm yet.**
- My exact eligibility screen (`screen_frozen.py`, input selection only) covered all 568 cons-obst FROZEN exact states at L_t = U − 10⁻⁴ (commit `e51c611d`).
- None of them becomes an admissible 16-family by deleting one square. Every state has ≥ 6 overlapping pairs and ≥ 3 wall violations, with a minimum total of 10.
- So the repository holds no OPT-relevant exact 16-family at L < U (near-miss or E1-derived) to feed the test. Trivial families such as the 4×4 grid exist and serve only as the control C4−.

**Target.** Input: rational L, a and obstacles (centres, sides, unit frames). Decide exactly whether a square of side a fits in [0,L]². Output one of:
- an exact witness (q, x) over a field of degree ≤ 4, verified by a separate module (arithmetic in ℚ[t]/(minpoly) with interval refinement, plus the audited fixed-centre kernel at the witness centre, which must contain the witness angle);
- an infeasibility certificate: per box, sector and pair, the sorted events and sign vectors.

Also output the exact angular projection of the feasible set.

**Method.** Theorem 8, plus the lemma L-CELL. L-CELL must be audited before use.

> **L-CELL.** For a closed box K, call B_j *far* if dist(b_j,K)² ≥ (a+k_j)²/2. If a feasible placement at θ has its centre in K, then some feasible placement at θ is the intersection of two independent lines taken from: the walls, the sides of K, and the eight lines of each near obstacle.
>
> *Proof.* Take the extreme point of walls ∩ K ∩ (the chosen near half-planes). Far obstacles are compatible, because the circumscribed disks have disjoint interiors. Conversely, a candidate in K that passes the near, wall and K rows is feasible.

Prefilter: feasible centres lie in [a/2, L−a/2]² and at distance ≥ a/2 from every obstacle. Skip a box if all its corners are within a/2 of one obstacle; this is an exact squared-distance test.

**Controls with a priori answers.** Throughout, β is given by (3/5,4/5), so q_β = 1/2.

| ID | Instance | Expected | Degeneracy exercised |
|---|---|---|---|
| C1+ | L = 4, a = 1; two side-20 obstacles with frame β, centres (2,2) ± (21/2)(3/5,4/5): a strip of width 1 | FEASIBLE only at q = 1/2, centre on a segment | sector endpoint; FR determinant zero; 1-dimensional set; two contacts |
| C1− | As C1+, centres ± (20999/2000)(3/5,4/5) | INFEASIBLE | width w ≥ 1 |
| C2 | As C1+, centres ± (211/20)(3/5,4/5): width 11/10 | Projection exactly [q₋,q₊], q± = (1/2 ± s)/(1 ∓ s/2), s = (10−√79)/21 | sign change at the split inside the feasible arc; irrational endpoints |
| C3 | 24 axis unit squares tiling [0,5]² minus [2,3]², L = 5 | FEASIBLE only at (5/2, 5/2), q = 0 | 0-dimensional set; four edge contacts; chart endpoint |
| C3− | As C3 with a = 1001/1000 | INFEASIBLE | near-contact negative |
| C4− | Grid tiling [0,4]², L = 4675/1000 | INFEASIBLE | inscribed disk: centre in [4, 4.175]² forces a point below-left of (4,4) |
| C5 | E1V minus r, r ∈ {0, 3, 15} (a tilted core square, SAC's tilted obstacle, a near-axis square) | FEASIBLE at the removed pose | real instance positive control |
| C6 | 60 random instances, m ≤ 3, L = 3 | Every witness verified; every INFEASIBLE answer must also be infeasible on a 21×21 rational centre grid in the fixed-centre kernel | differential check |
| C7 | C3 and C5 | Report support-line equalities separately from geometric contacts | no contact inference |

**Informative arm I1 (answers unknown).**
- For each r in C5: E1V minus r with a ∈ {1+10⁻⁶, 1+10⁻⁵, 1+10⁻⁴, 1+10⁻³}. This gives an exact bracket for the largest square insertable anywhere at any angle.
- Record whether a unit square fits at distance ≥ 1 from the removed centre (a spare hole).
- Full E1V with a ∈ {1/8, 1/4, 1/2, 3/4}: the largest empty square in E1V.
- These are 16 decisions in total.

**Added information.**
- Cons-frame places only axis-parallel, wall-flush frame squares, greedily. It excludes nothing, and it is exact only on exported complete configurations.
- SAC fixes the centres.
- FSX gives complete all-pose decisions for one body: "nowhere" certificates, and isolated algebraic placements that a float search misses.
- I1 yields exact slack and rattler data for the U-structure at V (for rigidity and contact analysis, and for construction). It does not yield coverage.
- Accepted exclusions and bounds are unchanged. k=7 is not touched.

**Pilot limit.** All limits are deterministic:
- ≤ 25 named instances (6 controls + 3 C5 + 16 I1), plus the 60 small C6 instances;
- boxes of side L/20;
- ≤ 3·10⁵ (box, sector, pair) triples per instance after the prefilters;
- ≤ 3·10⁶ polynomial sign evaluations per instance;
- ≤ 20 min wall-clock per instance, at most 2 processes, checkpointed.

Exceeding any cap means INCONCLUSIVE-CAP for that instance, with no retry at a larger cap.

**Stop gate.** STOP, with no I1, if:
- any control disagrees with its known answer, or the verifier rejects a witness; or
- C3 or two or more C5 instances hit a cap. That is a cost obstruction, and reopening needs a new proved localisation, not a bigger budget.

**Success.** All controls pass, a non-author code audit is complete, and the I1 brackets are exact. Only then is FSX an admitted consumer.

**Scale decision.** There is no automatic scaling. A later uniform mode would use inner obstacles Q(b_j,u_j,1−6ρ): a centre error along an axis of ≤ √2ρ < 3ρ/2 gives 3ρ/2 + (1−6ρ)(1+3ρ)/2 = 1/2 − 9ρ² < 1/2. That mode would turn "no extension" into an exclusion over all 16-families in ρ-boxes, with the 17th square completely free. It comes only after the audit and after a relevant 16-family exists.

**Reopening an L < U arm** requires an exact admissible 16-family at some L < U from a stated generator. For example: a construction state with a single culprit square, or a proved compression of an E1 leave-one-out family, with its admission replayed.

## Result review

**Validity stage.** Independently audited candidate: a Team B non-author audit with no load-bearing objection and one wording repair. It is not master-accepted.

**Conditional categories.** Each is a candidate; the check is still open.

| Result | Category |
|---|---|
| ROTATION-ARC + exact kernel | proof_ingredient |
| SPATIAL-ELIM | proof_ingredient |
| Six-probe theorem | partial_theorem on an explicit ρ-neighbourhood; it enlarges the SAC17 domain |
| FREE-SQUARE-Q4 | proof_ingredient: a justified mechanism, not yet implemented |
| This audit | verification |

**Gain.** Bounds are unchanged: 461300/99853 < s₁₇ ≤ U. The SAC17 excluded neighbourhood is enlarged; the global complement is unchanged.

**Remaining gap.**
- OPT and G are open.
- Theorem 8 has no audited implementation and no uniform enclosure of obstacle domains.
- No OPT-relevant exact 16-family at L < U is available in the repository (only trivial ones such as the grid of C4−).

**Proposed decision.** The master reads and admits the three proofs with the item-7 repair. FSX-P1 goes ahead only as gated above.
