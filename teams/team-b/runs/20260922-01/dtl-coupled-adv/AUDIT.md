# Adversarial audit of TEAM-B-R01-DTLC (worker `dtl-coupled-adv`)

- Target: `teams/team-b/runs/20260922-01/dtl-coupled/` at commit `f01df2d` (COUPLED.tex, REPORT.md,
  claim.json, witness_E1class_L465.json, witness_E1class_anchored.json). Producer `dtl-coupled`,
  base `c91f22d`. The audited working copies equal the committed bytes up to CRLF (checked).
  SHA-256 of committed bytes (`git show f01df2d:<path> | sha256sum`): COUPLED.tex
  `b5a3389fe353088e061d72fbd03b4d61cc320d4901dfc336acd01889a8f11d87`, witness_E1class_L465.json
  `2d3b734a06dbc5d2e9239e03fa686f134bc01fe7bbf5f61777dce7157ce22415`, witness_E1class_anchored.json
  `2982ab713e46ac0345aea9152448fd9c57c47054c9f4d020b2064c9a38304ad3`.
  Auditor did not author the claim and imports none of the producer's code.
- Master sources read: `research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex`
  (RP3/RP4), `git show 4973931:research/master/adjacent-chord-budgets-20260922/ADJACENT_CHORD_THEOREM.tex`
  (MP6/MP7, read-only), `archive/.../r2_20260922/family-D/FIVE_CHAIN.tex` (FC1), the r4 DTL draft
  (`archive/.../r4_20260922/family-E2/lemma.md`) and `m5-flow/M5_THEOREM.tex` (Team B Hall/flow).
- Status of this audit: complete. Nothing here removes configurations; nothing changes
  `4.5625 <= s_17 <= U`.

## Verdict summary

| Item | Verdict |
|---|---|
| L1 witness 1 (L = 93/20): R1, R2 (continuum), R3; tilts; not a packing (128 signs) | SOUND |
| L1 witness 2 (L = 233/50): R1-R4 (continuum); not a packing | SOUND (R4 read with the repair below) |
| L1 witness 1 fails R4 (slack -0.1002) | confirmed by a third kernel |
| Def. of (R4) "pairwise disjoint closed intervals" | SOUND-WITH-REPAIR: "closed intervals with pairwise disjoint interiors" (literal version is not implied by packings) |
| Thm 6 coupled counting | SOUND |
| Thm 8 decoupling as stated (P_H and P_V separate predicates, fixed signed tilts) | SOUND |
| Thm 8 paraphrase in claim.json/REPORT ("any constraint system built from H and V chord lengths with shared identities") | OVERSTATED/FALSE (counterexample below) |
| Thm 9 octagon principle (concurrent crossing probes) | SOUND; FALSE for non-concurrent two-line certification (exact counterexample on the witness) |
| Thm 10 sign-blind rules | SOUND (extends to non-concurrent sign-blind rules) |
| Lemma 11 oblique pairs | SOUND-WITH-REPAIR (wording: "no nonempty core is valid"); extends to non-concurrent oblique rules |
| Thm 12 four concurrent sign-aware directions | SOUND (case analysis re-derived) |
| Prop 16 octagon facts | SOUND-WITH-REPAIR ("at most 17%" -> 3-2*sqrt2 ~ 17.16%) |
| Prop 15 total unimodularity | SOUND as stated; its gloss (typed/multi-threshold DTL "equals" the depth relaxation) holds only fractionally |
| Prop 17(a),(c) | SOUND (with the R4 repair) |
| Prop 17(b) | SOUND as stated (Def. 5 crossing probes are concurrent) |
| Corollary "cannot prove L >= 93/20" | SOUND-WITH-REPAIR: "cannot prove any bound L_* > 93/20" (resp. > 233/50) |
| REPORT.md "R_perp is implied by FC1's boxes, ..." | FALSE as worded (direction reversed); COUPLED.tex has the correct direction |
| Scope: FC1, RP3, RP4, MP6/MP7, M5, DTL in the four directions | SOUND (every inference step of these proofs is valid for all R_perp configurations) |
| Scope: "every H/V or diagonal (k,l)-cell Hall/flow bound using the cross lemma" | OVERSTATED unless the cross lemma certifies the crossing point itself (or is sign-blind); exact counterexample |
| claim.json "the 2-D information of perpendicular crossings is exactly the octagon core" | OVERSTATED (same counterexample) |

## Replay (from `teams/team-b/runs/20260922-01/dtl-coupled-adv/`, stdlib, no -O)

    python adv_check.py ../dtl-coupled/witness_E1class_L465.json --anchored --signs
      -> R1 True, R2 True, R3 True, R4 False (min slack -0.1002131978984903 at n=(0,1), t=3.044805),
         128 sign variants all overlapping; ADV VERDICT: FAIL (only because --anchored was requested)
    python adv_check.py ../dtl-coupled/witness_E1class_L465.json --signs       -> ADV VERDICT: PASS
    python adv_check.py ../dtl-coupled/witness_E1class_anchored.json --anchored --signs -> ADV VERDICT: PASS
    python adv_controls.py     -> negative controls rejected (a,b,c); E1 decimal data satisfies R2 to 2e-60
                                  and R3 to area 2e-61 (consistency only); max |theta_W - theta_E1| < 0.018604 deg
    python overlaps.py ../dtl-coupled/witness_E1class_L465.json      -> 11 overlapping pairs at E1's signs
    python offset_rule.py      -> OFFSET-RULE COUNTEREXAMPLE: VERIFIED (both witnesses)
    python adv_theorems.py 1500 -> 0 failures (randomised exact sanity for Remark 1 and Thm 12; not a proof;
                                   enlarging a window by 1/10 makes 85/400 instances fail, so the test has teeth)

Each run takes a few seconds. Producer replay (`check_witness.py ... --signs`, both files) also
re-run: `VERDICT: WITNESS VALID`.

## Layer 1: witness validity

**Data.** Both witnesses list 17 squares in E1's index order with rational centres and
(cos, sin) in {(1,0), (2436/3805, 2923/3805), (15051/18749, 11180/18749)}; cos^2+sin^2 = 1 is
asserted exactly. 2436/3805, 2923/3805 = cos, sin of 2 atan(37/79) and 15051/18749,
11180/18749 = cos, sin of 2 atan(43/130) (half-angle formulas). Per index, with E1's 60-digit
data, |sin(theta_W - theta_E1)| is computed in rationals; with cos(diff) > 0.99 and
|x| <= |sin x|/(1 - x^2/6) for |x| < 0.15 and pi > 3.14159, max |theta_W - theta_E1| < 0.018604 deg.
Claim "within 0.02 deg of E1's signed tilts": confirmed (E1 has all seven tilted squares with the
same signs as the stored witness).

**Octagon.** O(Q) = Q cap sigma(Q), sigma the mirror in the horizontal line through the centre,
i.e. the square of tilt -theta with the same centre. (The task phrase "Q reflected through its
centre" must be read as this mirror; the point reflection maps Q to itself and would make R3
the packing condition.) Mirrors in the vertical or either diagonal line through the centre give
the same octagon. My checker builds O exactly by clipping the square with its mirror image
(8 vertices for fold in (0, pi/4), 4 otherwise; asserted).

**Continuum argument for (R2) (my own).** Fix an integer normal n in {(1,0),(0,1),(1,1),(1,-1)},
lines l(t) = {<p,n> = t}; measure lengths by the parameter u = <p,d>, d = (-n2, n1) (true length =
u-extent/|n|, a common factor). For a closed convex polygon P with support [a_P, b_P] let f_P(t)
be the closed chord; f_P is continuous on [a_P, b_P] and affine between consecutive vertex
projections (upper and lower boundary chains are linear there). The interior chord is
chi_P(t) = f_P(t) for a_P < t < b_P and 0 otherwise (Correction 9: it vanishes on supporting
lines even when f_P > 0 there). Let T be the sorted set of vertex projections of all 17 squares
and of B. On an open interval (t_k, t_{k+1}) each square is either active on the whole closed
interval ([t_k, t_{k+1}] inside [a_i, b_i]) or has chi = 0, so G = sum chi_i - S is affine there
and G <= 0 on it iff its one-sided limits G(t_k+) = sum_active f_i(t_k) - f_B(t_k) and
G(t_{k+1}-) = sum_active f_i(t_{k+1}) - f_B(t_{k+1}) are <= 0. At a breakpoint t_k inside
(a_B, b_B): for every square chi_i(t_k) <= chi_i(t_k+) (equality if t_k is interior to its support,
0 <= f_i(a_i) if t_k = a_i, 0 = 0 otherwise), and S(t_k) = S(t_k+) by continuity; hence
G(t_k) <= G(t_k+) <= 0. At t_k in {a_B, b_B} or outside, the line misses int B, so every chi_i = 0 = S.
Hence (R2) holds for every real t. `adv_check.check_R2` evaluates exactly these one-sided limits.
Results: both witnesses satisfy (R2); the supremum 0 is approached only at container-corner
diagonal lines; the tightest nontrivial limit is -4.2e-5 (witness 1, line x = 1.0005) and
-5.8e-4 (witness 2). A sampled check at 4000 random rational and vertex offsets agrees.

**(R1)** vertex test, min wall clearance 0.000356 (w1) and 0.000314 (w2). **(R3)** for all 136
pairs the exact Sutherland-Hodgman intersection of the two octagons has area 0 (for convex
bodies: zero-area intersection iff disjoint interiors). Negative controls: pushing square 0 by
1/20 of the way toward square 8 gives positive octagon overlap; shrinking L by 1/1000 breaks R1;
duplicating an axis square in a row breaks R2.

**(R4).** Definition 14 says "pairwise disjoint closed intervals". Literally this is NOT implied by
packings: five axis squares in a row along the bottom of [0,5]^2 fill the line y = 1/2 and
closed disjoint intervals of total length 5 cannot fit in [0,5]. Repair: closed intervals with
pairwise disjoint interiors (this is what the producer's non-strict inequalities encode and what
my checker tests). The producer's list of per-line inequalities omits
s0 + sum_j l_j <= s1 (e.g. one item with anchor [0.4,0.6], length 2, section [0,1] satisfies the
listed ones); harmless because it follows from (R2). My test: on each open breakpoint interval
(breakpoints now include octagon vertex projections) the item set (octagon interior meets the
line) and the anchor order are constant (anchors are disjoint open intervals; order read at the
midpoint and adjacency asserted); feasibility is a finite set of linear inequalities in quantities
affine in t (difference constraints along the order), so it holds on the interval iff it holds at
both one-sided limits, where I run the exact greedy leftmost placement. At a breakpoint the item
set is a subset of the one-sided item set with the same (continuous) data, and deleting items
preserves feasibility. Witness 2: R4 holds (min slack 0, attained by axis squares whose anchor
equals their chord). Witness 1: R4 fails, slack -0.1002132 on y = 3.044805 (matches the producer).

**Not a packing.** For each of the 128 sign patterns of the seven tilted squares, an exact rational
point strictly inside two squares (vertex average of their positive-area intersection, then
strict inequalities re-checked). At E1's signs witness 1 has 11 overlapping pairs, e.g. (0,8),
(0,14), (1,7), (3,7), (4,5); witness 2 has 9. Verdict Layer 1: SOUND.

## Layer 2: the theorems

**Thm 6** (coupled counting): line probes by the budget lemma, crossing probes by uniqueness of the
interior containing a point. SOUND.

**Thm 8** (decoupling). As stated, for a FIXED signed tilt vector and predicates P_H (on the indexed
horizontal chord functions) and P_V (vertical) that are separate conjuncts: horizontal chords of
Q_i depend only on (fold theta_i, y_i), vertical ones on (fold theta_i, x_i), containment is
x_i, y_i in [w_i/2, L - w_i/2]; product structure follows, and x := y in the symmetric case. SOUND.
The paraphrase in claim.json/REPORT ("any constraint system built from horizontal and vertical
chord-length data with shared identities is feasible iff its one-direction restriction is") is
FALSE: crossing constraints are built from H and V chord lengths with shared identities and couple.
Exact counterexample: two tilt-0 squares, L = 3/2, system = containment plus "no point p at which
both squares have chord 1 on x = p_x and on y = p_y". Its one-direction restriction (containment)
is feasible (y_1 = y_2 = 3/4); the joint system is infeasible (x_i, y_i in [1/2,1] puts
(3/4,3/4) in both open squares). Repair: "any system that is a conjunction of a predicate on the
horizontal chord data and a predicate on the vertical chord data".

**Thm 9** (perpendicular crossing, concurrent). The core K is a product of windows symmetric about 0
(this holds for any chord predicate, not only thresholds, since chi depends on |r|), hence invariant
under the reflection rho_0 in R u_phi; validity K in int R_theta Q gives K in int R_{2phi-theta} Q,
and for phi in (pi/4)Z this is R_{-theta}Q. SOUND. It is essential that the certified point is the
crossing point: see the counterexample in Layer 3 (a two-line H/V rule certifying a point outside O).

**Remark 1 / Thm 10.** Chord profiles in the four directions are sign-blind: the mirrors of
c + R_theta Q in the horizontal, vertical or diagonal line through c are c + R_{-theta}Q; a family of
parallel lines is mapped to itself (lines perpendicular to the mirror axis fixed, parallel ones
reflected about c, where evenness in r applies). Exact random test: 6000/6000 equalities. Thm 10
SOUND. Extension (proved here): if a rule in these directions is valid for both signs and certifies
p from lines through q (not necessarily p = q), its certification set q + K has K = -K sign-independent,
and validity for both signs gives (p - q) - K in int R_theta Q cap int R_{-theta} Q = int O; so
non-concurrent sign-blind rules also certify only octagon points.

**Lemma 11** (oblique). Re-derived: in the reduced frame the minimal core contains the vertex
V_1 = (-(c+s)/2, (c-s)/2) of R_theta Q (sigma-family) resp. the point ((c+s)/2,(c-s)/2) with
<v,(c,s)> = 1/2 + s(c-s) > 1/2 (delta-family). SOUND; wording: thresholds with empty windows
(h > 1/cos a) are vacuously "valid" but certify nothing. Extension (proved here): a non-concurrent
oblique rule is also useless, because its certification set P is centrally symmetric and
z - P in int Q, Q = -Q imply P = ((z-P) + (-z-P))/2 in int Q, contradicting the lemma.

**Thm 12** (four concurrent directions). I re-derived all 16 sub-cases of M and N (both signs of
eta, using F1-F3, cs <= 1/2 and the three identities) and found no gap; the window half-lengths
X, H in [(c-s)/2, (c+s)/2) and Sigma, Delta in [s, c) are achievable by Cor. 7. Exact random
test 1500/1500. SOUND.

**Prop 16.** Correct except "at most 17%": the maximal loss is 1 - 2/(1+sqrt2) = 3 - 2 sqrt2 ~ 0.1716.

**Prop 15** (TU). Cells refine window endpoints; kappa is minimised per cell (finitely many values);
columns are consecutive-ones, so TU; integral primal and 0/1 dual; hitting-set duality. SOUND as an
identity for ONE window family and ONE capacity function. The gloss "DTL with the best probe set is
exactly the one-direction depth relaxation" holds for untyped single-threshold counting only; with
several tilt types (count rows per type) or several thresholds per line, the matrix is no longer an
interval matrix, and the correct statement is LP duality with the fractional depth relaxation.
Not load-bearing for the obstruction.

**Prop 17.** (a) SOUND with the R4 repair. (b) SOUND as stated because Definition 5 crossing probes
are concurrent. (c) SOUND (box of side 1/w inside O; long-chord windows and per-line budgets from
R1, R2). **Corollary**: a witness AT L = 93/20 does not block a proof of "L >= 93/20"; it blocks
every bound L_* > 93/20 (R_perp feasibility is monotone in L: same centres, larger container,
sections only grow). Repair accordingly (233/50 for the anchored version).

## Layer 3: scope, method by method

Criterion: a method is blocked on a domain D containing theta* iff every inequality it asserts
(and every case split it declares exhaustive) holds for every configuration satisfying R1-R3
(R1-R4); then it cannot exclude the witness, hence cannot prove any L_* > 93/20 (> 233/50).

| Method (source) | Ingredients | In R_perp? |
|---|---|---|
| FC1 five-chain (FIVE_CHAIN.tex) | centred axis boxes of side 1/w, containment, interval-graph colouring | YES: box inside O, R3 gives box disjointness, R1 containment |
| RP3 (CHORD_CORE Thm main) | five-chain pins; long-chord windows K from the square's own profile; wall bound from containment; generic phase lattice on axis lines; sum of chords <= V per line | YES (R1, R2 on axis lines, R3) |
| RP4 (reflected probes) | as RP3 plus the unique extra Q_*, and reflection x -> V - x of the SAME configuration | YES: R_perp is invariant under the container's symmetries (the mirror commutes with the octagon construction), identities are kept, and the final width contradiction uses only Q_*'s own chord windows |
| MP6/MP7 (ADJACENT_CHORD, 4973931) | pins, packing-dependent midpoint probes q_1 = (u_1+u_2)/2, both wall bounds, per-line budgets | YES |
| M5 (m5-flow, Team B Hall/flow) | two reflected grids on lines of ONE axis direction, path matching, wall-limited chord (containment + profile) | YES |
| DTL in the four directions (r4 draft, repaired) | windows, per-line floor(S/h), any probes/thresholds/weights/types | YES (R2) |
| DTL in other directions (e.g. tilt-matched frame at 50.19 deg) | per-line budgets on lines not in the four directions | NO (not claimed; R2 only in four directions) |
| "(k,l)-cell" Hall/flow with a cross lemma certifying the CROSSING POINT (H/V or diagonal grid) | per-line capacities + at most one square per certified crossing point | YES (Thm 9, R3) |
| Cell rules certifying a point OTHER than the crossing (sign-aware) | two lines, sign-specific windows, point uniqueness | NO: exact counterexample below |
| Centre-separation / cell-occupancy constraints "|c_i - c_j| >= 1" | disc of radius 1/2 inside O | YES (R3) |
| Chord positions: anchoring at certified (octagon) points | per-line existential placement | YES with R4 (witness 2) |
| Chord positions in general (actual chord intervals determined by the centres) | disjointness of actual chords on every line of one direction is equivalent to packing | NO |
| Pairwise SAT, corner-triangle content, >= 3 concurrent sign-aware directions, area/void or weighted-point arguments | 2-D information beyond O | NO |

So the scope claim is correct for FC1, the chord-core method as written (the whole of RP3/RP4, not
only its "long-chord/budget ingredients"), MP6/MP7, M5 and four-direction DTL, all on any tilt domain
containing theta* (the witness works for all 128 sign variants, so also on sign-symmetric,
fold-defined domains). These master results claim only max tilt <= ~8.28 deg; the statement is
that no extension built from the same ingredient types can reach theta*'s class above 93/20.

**Exact counterexample to the broad "(k,l)-cell" scope** (`offset_rule.py`). Let theta_B have
(cos, sin) = (2436/3805, 2923/3805); relative to the axis lines its fold a has cos a = 2923/3805,
sin a = 2436/3805, plateau chord h = 3805/2923, plateau half-width X = 487/7610. Rule A: a square
of signed tilt theta_B whose chords on x = q_x and y = q_y are both >= h (equivalently
|c'_x - q_x| <= X and |c'_y - q_y| <= X, profile lemma; checked exactly at +-X and just outside)
contains p in its interior, where for witness 1
q = (10959251415499/3336832800000, 13742269884199/4003925400000),
p = (26733175649/7308000000, 16010595343/4384500000) ~ (3.658070, 3.651635).
Validity for EVERY centre: {c' : p in int(c' + R_theta Q)} = p - int R_theta Q is convex and contains
the four corners of q + [-X,X]^2 (exact check). Rule B (ordinary concurrent cross rule): a tilt-0
square with chord 1 on x = p_x and y = p_y contains p. In every admissible packing at most one
square satisfies A or B at p. In the witness (which satisfies R1-R3, and witness 2 also R4 with the
analogous p ~ (3.663290, 3.660768)) square 0 satisfies A (c_0 - q in the box) and axis square 14
satisfies B; and p is NOT in O(Q_0). Rule A is sign-aware (for -theta_B one corner of the box fails),
two-directional and non-concurrent. Hence R_perp and R4 do not imply H/V two-line certification
bounds in general, and "the 2-D information of perpendicular crossings is exactly the octagon core"
is true only for concurrent (or sign-blind) use. This does not contradict Prop 17(b) as formally
stated (Definition 5), but the "Not dominated" list must add it.

**REPORT.md direction error.** "R_perp is implied by FC1's boxes, ..." is reversed: FC1's boxes do not
imply R3 (FC1's 20-box witness W1 satisfies the boxes and violates octagon disjointness, as
COUPLED.tex's own remark shows). Correct direction: each method's constraints are implied by R_perp.

**Corrected scope statement (proposed wording).** Let theta* be the signed tilt vector of the
witnesses (or any of its 128 sign variants). No certificate all of whose inequalities and case
distinctions are valid for every configuration of 17 unit squares satisfying (R1) containment,
(R2) sum of interior chords <= section on every line with normal in {(1,0),(0,1),(1,1),(1,-1)} and
(R3) pairwise interior-disjoint octagons Q cap mirror(Q), can prove a lower bound L_* > 93/20 on any
tilt domain containing theta*; adding (R4) (per-line placements, with pairwise disjoint interiors,
of the chords containing the closed octagon chords) the same holds for L_* > 233/50. This class
contains: FC1; the complete arguments of RP3, RP4, MP6/MP7 and Team B's M5 as written; every DTL
count (any probes, thresholds, weights, types) in the four directions; every Hall/flow/b-matching
bound whose incidence constraints are per-line capacities floor(S/h) (or other consequences of
sum chi <= S) on lines of the four directions and "at most one square per certified point",
where each certification is concurrent in two perpendicular directions (crossing point of the two
probe lines), oblique, or valid for both signs of the tilt (in any number of the four directions,
concurrent or not); centre separation >= 1; and anchoring at such certified points (R4 version).
It does NOT contain: sign-aware certification that is non-concurrent (exact counterexample above)
or concurrent with >= 3 directions (Thm 12); probe lines outside the four directions; actual chord
positions; pairwise SAT; area, void or weighted-point arguments. "The master results do not reach
theta*" remains true independently: they assume max tilt <= 8.28 deg.

## Remaining gaps and where to push

- Cross-team use should cite `f01df2d` plus this audit's commit.
- The obstruction is for one signed tilt vector (and its sign variants), not for a neighbourhood;
  "domains containing theta*" is the correct quantifier.
- The offset counterexample shows the cheapest way beyond R_perp: sign-aware two-line cell rules
  already see corner triangles (any point of Q whose axis box of half-side X fits in Q). A test of
  whether they add anything quantitatively would be an R_perp + offset-uniqueness search; I did not
  run one.
