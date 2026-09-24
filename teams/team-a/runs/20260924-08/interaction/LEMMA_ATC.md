# Lemma ATC (anchored token chords) and its three corollaries

Worker `interaction`, Team A run 20260924-08 (task A-20260924-014 part 2). Plain text mathematics. No TeX
engine or Lean was run. Candidate, not master-accepted. Bounds unchanged: 461300/99853 < s_17 <= U. G is
unresolved.

## 0. Setting and conventions

- Constants: V = 11689/2500, s = 3937/4000, d = V - 4s = 3693/5000, eps = 1/64, I = (d, s),
  bands C_k = (ks + d, (k+1)s) (open), gaps G_k = [ks, ks + d].
- An admissible packing consists of seventeen closed unit squares with pairwise disjoint interiors in
  [0, L]^2, L <= V. Only containment is used, so the packing lies in [0, V]^2. Boundary contact is allowed.
- A square is *near-axis* if its unsigned tilt is at most eps. Equivalently it is c + R_tau [-1/2,1/2]^2 with
  |tau| <= eps for a suitable representative tau of its angle mod pi/2. Its *open core* K is the centred open
  axis-parallel square of side s.
- A *chord* of a square Q on an axis-parallel line l is the open interval l ∩ int Q, possibly empty.
- Dependencies: only elementary geometry and the exact inequalities F1-F5 (`ts_proofcheck.py`). The
  range corollary (Section 2) additionally uses the accepted C14-FOUND token ranges: Fix p in [ks, ks+d] for
  fixed tokens, and the closed band [ks+d, (k+1)s] for sliders. They come from MASTER_LEMMAS.tex at
  f2ed548: "a constant column index k is equivalent to p in [ks, ks+d]", the slider statement, and the
  constant-pattern sum argument. That argument is count-independent and gives Fix for constant hole
  patterns with any number of near-axis squares. The probe corollary (Section 3) uses only the probe
  facts: at a generic phase each open core contains exactly one probe per direction.
- NOT used: RP3/RP4, MP6/MP7, CM9, WP147, F15, RC1, H16-R3, H16W105, EXT461, S1, S2, CPL, TEAM-A-R01-STRUCT,
  RP4O1, any certificate.

## 1. Lemma ATC

**Lemma ATC.** Let A be a near-axis square of an admissible packing at L <= V, with centre (C_x, C_y) and
signed tilt tau, |tau| <= eps. For every vertical line l_t = {x = t} with |t - C_x| < s/2, i.e. every
vertical line meeting K:

- (i) **Anchor.** The chord J(t) = l_t ∩ int A contains the closed core chord [C_y - s/2, C_y + s/2].
- (ii) **Unit length.** J(t) = (y_B(t), y_T(t)) with y_T(t) - y_B(t) = 1/cos tau >= 1.
- (iii) **Container.** The closure of J(t) lies in [0, V].
- (iv) **Packing.** J(t) is disjoint from the chord on l_t of every other square of the packing.
- (v) **Rigidity.** y_B(t) = C_y + (t - C_x) tan tau - 1/(2 cos tau) and y_T(t) = y_B(t) + 1/cos tau.
  Hence for two such lines t, t':
  |y_B(t) - y_B(t')| = |y_T(t) - y_T(t')| = |t - t'| |tan tau| <= |t - t'|/63.

The transposed statements hold for horizontal lines.

*Proof.*
- (i) By F3, s (cos tau + |sin tau|) <= s (1 + eps) < 1. So the support half-width of the closed core along
  either edge normal of A, which is (s/2)(|cos tau| + |sin tau|), is < 1/2. The closed core therefore lies
  in int A, and its intersection with l_t lies in J(t).
- (ii) and (v): The two near-horizontal edges of A are C + R_tau(u, -/+1/2), |u| <= 1/2. Their
  x-projections both contain [C_x - (cos tau - |sin tau|)/2, C_x + (cos tau - |sin tau|)/2]. By F1,
  cos tau - |sin tau| >= 1 - eps^2/2 - eps = 8063/8192 > s, so every vertical line with
  |t - C_x| < s/2 meets both near-horizontal edges at interior points of their projections. It meets no
  other boundary point except possibly a vertex shared with them; the vertices have
  |x - C_x| >= (cos tau - |sin tau|)/2. So the chord is the open segment between the two edges.
  Eliminating u gives the bottom edge as the line y = C_y + (x - C_x) tan tau - 1/(2 cos tau), and the top
  edge is its translate by 1/cos tau. Finally |tan tau| <= tan eps <= eps/(1 - eps^2/2) = 128/8191 < 1/63
  (F2).
- (iii) A lies in [0, V]^2.
- (iv) Chords are subsets of interiors, and the interiors are pairwise disjoint. ∎

These are elementary facts. The content of this worker's result is Sections 2-5: which consequences of
them the current relaxations drop, and that every committed witness violates one.

## 2. Corollary ATC(a): anchored line packing, T-only range form

Let 𝒜 be a set of near-axis squares ("tokens"). Each τ in 𝒜 has a known box of core corners
p in [P0, P1], q in [Q0, Q1], with P1 < P0 + s and Q1 < Q0 + s. For a vertical line l_t define

- 𝒜(t) = {τ : P1 < t < P0 + s}, the tokens whose open core meets l_t for every admissible p;
- the anchor G_τ = [Q1, Q0 + s], which lies in [q, q + s] for every admissible q.

Let 𝒯 be any set of further squares whose chords on l_t are known.

**Corollary ATC(a).** In every admissible packing at L <= V with these data there are closed intervals
J_τ (τ in 𝒜(t)) with:

- pairwise disjoint interiors;
- |J_τ| >= 1;
- G_τ ⊂ J_τ ⊂ [0, V];
- int J_τ disjoint from every chord of 𝒯 on l_t.

*Proof.* Take J_τ to be the closure of the actual chord of τ and apply (i)-(iv). ∎

**Exact decision.** Let [f, e] be a closed free component of [0, V] minus the union of the open 𝒯-chords.
Let τ_1 < ... < τ_r be consecutive (in anchor order) tokens whose anchors [g_i, h_i] lie in [f, e]. Each
J_{τ_i} lies in [f, e]: a closed interval containing G whose interior misses the open chords lies in the
closure of the free component containing G. The intervals are ordered as their anchors. Put
B = max(f, h_1 - 1). Then the right end of J_{τ_1} is at least B + 1, and inductively the right end of
J_{τ_i} is at least B + i. Hence ATC(a) implies

    B + r <= e   and   B + r - 1 <= g_r.                    (count)

A violation of (count) for one line, one component and one run is a complete, human-checkable
certificate (`apl_cert.py`, checked by `check_certificate`). The greedy leftmost placement (`apl_line`)
decides feasibility exactly.

**Special cases.**
- 𝒯 = ∅ gives the accepted W+ insets. Its proof in MASTER_LEMMAS is this line packing, but it records only
  the core corner, q >= b.
- ATC(a) records the *chord*. Suppose b tokens are stacked on the line between the floor and a T chord. Then
  ATC(a) forces the T chord's bottom to be >= b. W+ (a core-corner bound) together with core-level
  separation forces only >= (b - 1) + s. The difference 1 - s ≈ 0.0157 is the scale of the coupled
  witnesses' deficits below.
- With anchors dropped and only counts kept, ATC(a) is Theorem X14 part 1 (windows [j, j + V - c_g]) on the
  line.

## 3. Corollary ATC(b): probe form, for any number of near-axis squares

Let (a, b) in I^2 be generic, meaning no core edge lies on a probe line. Every near-axis square A whose open
core meets the probe line x = a + ks contains exactly one probe (a + ks, b + ls) of that line in its core,
because the core has side s and the probes are s apart. Its chord therefore contains the point b + ls.

**Corollary ATC(b).** On every probe line, the near-axis squares crossing it through their cores have
pairwise disjoint unit chords, each containing its probe point, inside [0, V] and disjoint from all other
chords. The transposed statement holds for horizontal probe lines.

No hole classification, pattern or token range is needed. This is the anchored strengthening of the line
packing rows (R5)/(R6) of R2M (C13_RESIDUAL2 Section 2). Those rows use only the floors of the free
components, and their author lists the missing anchoring as lost data.

## 4. Corollary TS2: rigid token sandwich

**Corollary TS2.** Let A be near-axis and let l_t, l_t' be vertical lines meeting its open core. Let T and
T' be two other squares of the packing. Suppose

- T's chord on l_t contains a point y1 < sup(l_t ∩ K), and
- T''s chord on l_t' contains a point y2 > inf(l_t' ∩ K).

Then

    inf(T' ∩ l_t') - sup(T ∩ l_t) >= 1/cos tau - |t - t'| |tan tau| >= 1 - |t - t'|/63.

*Proof.* The chord of T on l_t is connected and disjoint from J(t) by (iv). It contains a point below
sup J(t), because sup(l_t ∩ K) <= y_T(t). So it lies below J(t): sup(T ∩ l_t) <= y_B(t). Symmetrically
inf(T' ∩ l_t') >= y_T(t'). Now y_T(t') - y_B(t) = 1/cos tau + (y_B(t') - y_B(t)). Apply (ii) and (v). ∎

**Range form.** It suffices that t, t' lie in (P1, P0 + s), y1 < Q0 + s and y2 > Q1. With t = t' this is
the single-line sandwich, a special case of ATC(a). The cross-line term is new: it couples one physical
token to two different lines, which a per-line relaxation cannot see.

## 5. What the current models drop (exact, `apl_cert.py`, `ts_witnesses.py`)

C14X Section 3 encodes X14 only as follows:

- typing on 4-covered lines (X4);
- poke windows at the non-wall ends of the live components;
- core-level separation (TC) with cores of side s and W2 chains with sigma0 = 1 - d/64.

On 3-covered band lines neither the unit chords nor the stacking from the walls appear. R2M (C13) uses line
floors without anchoring.

Every one of the 23 committed C14 witnesses (the c14r2-merge witness controls) and the C13 HOME witness W-H
violates ATC(a) on at least one band line. The table gives the deepest certificate found; the deficit is
the violation of (count).

| witness | line | run (tokens) | free component | deficit |
|---|---|---|---|---|
| si 12 coupled 0102-0102 mm | x = 245469/125000 (in C_1) | (1,0),(1,1) | [0, 1.98913...] (below T0) | 0.010869 |
| si 20 H1H1 pp coupled | y = 432493/250000 (in C_1) | (2,1),(3,1) | [2.68854..., V] (right of T1) | 0.012939 |
| si 111 tri_01 decoupled | x = 432493/250000 (in C_1) | (1,1),(1,2) | [1.67405..., 2.98478...] (between T0 and T1) | 0.689265 |
| C13 W-H (HOME, level A) | x = 245469/250000 (in C_0) | (0,1) | [1.27857..., 2.13062...] (between two T's) | 0.147954 |

The minimum deficit over all coupled witnesses is 0.0069. That is about 40 times the relaxations' own
option slacks, which are about 1.5e-4 to 6.3e-4 (e.g. 16906932060127/116581687071897936 for the si-12
witness). So the cut is robust. The chord endpoints on a fixed line are Lipschitz in the T centre with
constant at most 1 + cot t (t = the T tilt). Moves of the T centres well below deficit/(1 + cot t)
therefore keep the same certificate line violated. This is a qualitative statement; no neighbourhood certificate was computed.

Mutation M1 (`atc_controls.py`) replaces the unit chord by the core length s on the si-12 certificate line.
The line then becomes feasible, so the full chord (1 versus s), stacked from the wall, is exactly the
operative datum.

TS2 alone cuts 7 of the 23 C14 witnesses (si 111 x2, si 120 tri_01, si 155 x4), with margins from -0.0041
to -0.726. It also cuts W-H with margin -0.2413 (lines x = d + (s-d)/64000 and x = s - (s-d)/64000; token
(0,1) between the 13.9-degree and the 3.67-degree squares). TS2 is not applicable to the constant coupled
witnesses: no token lies between two of their T chords. Their defect is the wall-side stacking of ATC(a).

## 5b. Beyond witness points: T-only tilt-point exclusions (COMPUTED_RIGOROUS, CONDITIONAL)

**Proposition TP.** Consider a constant hole set H and two T squares typed in the same hole cell, with
pinned tilts and signs. The T-only model consists of:

- the typing box (C14X B1-B3 with the live component endpoints; recomputed by my own code in
  `w14_check.py`);
- ATC(a) for each T square separately on 41 rational lines per band and axis;
- exact separating-axis disjointness of the two T squares.

This model is empty for the following instances (`tp_point.py`, `tp_general.py`):

| instance | tilts m = tan(t/2) | signs | result |
|---|---|---|---|
| si 12, cell 0102 twice (committed coupled witness tilt point) | 497689/1280000 twice | (-,-), (+,+), (+,-) [(-,+) by label exchange] | excluded |
| si 20, cell 0101 twice | (8490713/25600000, 1828193/5120000) | (+,+), (-,-) | excluded |
| si 20, cell 0101 twice | 2163319/6400000 twice | (+,-) [(-,+) by label exchange] | excluded |
| si 20, cell 0202 twice | the same three tilt/sign classes | | excluded |

*Proof.*

1. **Soundness of box refutation.**
   - Every typed centre lies in the typing box Z.
   - A box B is refuted on a line l only if the chord exists on l for every centre in B.
   - Over B, the chord's lower endpoint is at most a_max and its upper endpoint at least b_min. This holds
     because the lower boundary function of a convex polygon is convex and the upper one concave, so their
     extremes over an offset interval are at its ends.
   - For a single chord, ATC(a) is feasible iff some slot i has a >= E_i and b <= S_i. Here E_i is the
     minimal top of the first i anchored tokens stacked from 0, and S_i the maximal bottom of the others
     stacked from V. The tokens under the chord form an initial segment in anchor order. The other T square
     is omitted, which only weakens the test.
   - So a refuted box contains no centre that satisfies typing and ATC(a).
2. **Pair test.** The kept boxes cover all such centres. Disjoint interiors require some edge normal n of
   either square with |n . (z1 - z0)| >= 1/2 + h_other(n). The maximum over a difference box is attained at
   a corner.
3. **Termination.** Conflict-driven refinement ended with no pair of kept boxes admitting separation.
   Hence no admissible pair exists. ∎

**Checks.**
- `tp_check.py` (independent per-point greedy and exact separating-axis routine on random rational
  centres): TP CHECK PASS.
- `tp_negcontrol.py` (the actual T centres of the nine 16-square cross-pair packings are never in refuted
  boxes): result in REPORT.

**Comparison with the accepted C14-O20-POINT.** That theorem excludes the same eight si-20 point instances
in the 32-variable strengthened coupled relaxation, using S1 on the diagonal core pair 12:21 or W+ boxes.
ORBIT20 recorded that W+ alone does not exclude pm/mp there. The T-only model here has four centre variables
and no core variables, and excludes all eight. So ATC(a) carries the needed information at these points
without the 2D token-pair interaction. Since the committed si-12 coupled witness is a point of the coupled
R14 ∧ X14 at its tilt point, the T-only ATC model is strictly stronger than that relaxation there.

**Scope.** These are pinned tilt POINTS (measure zero in the tilt domain), exactly as for C14-O20-POINT. Tilt
boxes need inner/outer enclosures of the chords over tilt intervals (e.g. Lemma K2 inner rectangles for
refutation, interval normals for the pair test). That is the proposed pilot.

## 6. Scope and remaining gap

- ATC is a necessary condition. It is not an exclusion of any class. Cutting a witness *point* does not show
  that the relaxation *job* containing it becomes infeasible when ATC(a) rows are added. Whether ATC(a) rows
  close the C14 residuals (si 12, si 4, si 138) or the C13 HOME class is UNKNOWN (pilot proposal in
  REPORT.md).
- Pair-level limit: the nine actual 16-square cross-pair packings satisfy ATC (they are actual packings, and
  this was checked), so no ATC consequence closes cross pairs. The seventeenth square is still needed there.
- k >= 5: ATC and ATC(b) hold verbatim. E1 at V satisfies every form, which was checked exactly on grids.
  ATC is active in E1: 24 TS2 instances, including token-between-two-tilted-squares sandwiches, with minimum
  margin 0.0062 on a 40-line grid. So it belongs to E1's contact structure, but it cannot exclude E1 or by
  itself its k = 7 neighbourhood.
