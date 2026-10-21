# A-021 rev1 profile-research: sharp shared-angle chord profiles (Team A run 20260925-06)

Pinned: origin/main 7250a76 (queue rev 32). Registry control/claims.json@7250a76 decides status:
ATC, ATC-CROSS, SHARED-ANGLE, FREE-SQUARE-Q4, COREBAR-CEILING, UNIT-CHORD-FENCE, THREE-CORE-BUDGET, F15, CM9 =
accepted-master-audited; CORE-BUDGET-SCOPE (brief's "CHORD-BUDGET-SCOPE") = master-proof-audit-pending.
Bounds unchanged: 461300/99853 < s_17 <= U. Nothing here assumes E1 or U optimal. order-research NOT read.
Cap respected: one process, ~2.5 CPU-s total, no tree/LP/census/campaign.

Replay (from worktree root; expected last line `PASS`, ~3 s):
`/opt/homebrew/bin/python3 teams/team-a/runs/20260925-06/profile-research/profile_check.py`
Output stored in `profile_checks.json`. Input copy `COREBAR_WITNESS_7250a76.json` (sha256 316506e1...7e28 = SCOPE_INPUTS pin).

## Conventions
Unit square, centre (x_c,y_c), unsigned tilt t in [0,pi/4] (tilt mod 90 deg, reflected). c=cos t, z=sin t,
S=c+z in [1,sqrt2], cz=(S^2-1)/2. Near-axis: t<=eps=1/64, S_eps=cos eps+sin eps. Chords are INTERIOR chords
(tangent edge = 0). Offset of a vertical line X: u=|X-x_c| (horizontal lines: same with y). By the 90-degree
symmetry of the square and reflection, the interior chord on ANY axis line is the same function
  l(u,t) = max(0, min(1/c, (S/2-u)/(cz))) = max(0, min(1/c, 2(S-2u)/(2(S^2-1))))   (t>0),
  l(u,0) = 1 if u<1/2, 0 if u>=1/2.
Hence a joint profile of one square on several vertical AND horizontal lines depends only on the multiset
of offsets and the single common variable S (orientation elimination: sloped chords are rational in S).
Key monotonicity (M): for fixed u<1/2, h_u(S)=(S-2u)/(S^2-1) is strictly decreasing on (1,sqrt2]:
d/dS ∝ -(S-2u)^2+4u^2-1 < 0. More generally for a weighted mean offset ubar, (S-2ubar)/(S^2-1) is decreasing
if ubar<=1/2 and, on S>2ubar, increasing-then-decreasing (quasi-concave) if ubar>1/2 (derivative ∝ concave
quadratic -S^2+4ubar S-1, decreasing beyond its vertex 2ubar).
Exact constants (enclosures in profile_checks.json): u0=(c-z)/2=0.4921268 (eps), u*=S_eps/2-c z=0.4921287,
U1=S_eps/2=0.5077511, m_-=(S_eps-1)/(2cz)=0.4961542, kappa=2m_-=0.9923085, sec eps-1<1.23e-4; s/2=0.4921250<u0.

## T1 (PROVED): sharp one-line lower envelope, tangent case included
For every u>=0: m(u):=min_{0<=t<=eps} l(u,t) =
  1 for 0<=u<=u*;  (S_eps/2-u)/(cos eps sin eps) for u*<=u<1/2;  0 for u>=1/2.
Attained (min, not inf): at t=0 for u<=u* or u>=1/2, at t=eps for u*<=u<1/2.
Proof: u>=1/2: l(u,0)=0. u<1/2: l=min(1/c,h_u); 1/c increasing in t with value 1 at t=0; h_u strictly
decreasing by (M) (S increasing in t) and +inf as t->0; so min_t min(1/c,h_u)=min(1,h_u(eps)). QED.
Tangent discontinuity: m(1/2-)=m_-~0.49615>0 but m(1/2)=0, attained ONLY at t=0 (for every t in (0,eps]
l(1/2,t)=h_{1/2}(t)>=m_->0). So the jump is a genuine tilt-0 tangency, not an artefact.
Gain over the angle-free band g(u)=min(1,sqrt2-2u) used by CORE-BUDGET-SCOPE's b for near-axis non-owners:
for s/2<=u<1/2, m(u)-g(u) >= m_- -(sqrt2-1) > 0.0819 (m-g has slope <= -1/(cz)+2 < 0; exact Fraction check).
m(u)=1 even slightly outside the ATC core (s/2<u<=u*, width ~3.7e-6): negligible.

## T2 (PROVED): exact two-line common-angle profile; complete pair classification
Types (eps fixed): F: u<=u*; D: u*<u<1/2; Z: 1/2<=u<U1; N: u>=U1 (chord 0 for all t<=eps).
Separate minimizers: F,Z,N at t=0; D at t=eps.
(a) same-preference pairs (F/Z/N with F/Z/N, or D with D, or anything with N): common min = sum of
    separate minima (both at the same endpoint). Gap = 0.
(b) D+F, weights a,b>=0: 0 <= gap <= b(sec eps-1) < 1.23e-4 b (evaluate at t=eps).
(c) D+Z, u in [0,1/2), v in [1/2,U1), weights a,b>=0, ANY directions and ANY u+v:
    min_{0<=t<=eps} [a l(u,t)+b l(v,t)] = min( a,  2a(v-u)/(4v^2-1),  (a(S_eps-2u)+b(S_eps-2v))/(2 cos eps sin eps) ),
    (middle term omitted when v=1/2). Gap vs separate minima a*m(u):
    gap > 0  iff  a>0, b>0 and u>u*;  equal weights, u+v<=1: gap = min(1-m(u), l(v,eps)).
Proof of (c): let S_v=2v (Z line active iff S>S_v). For S<=S_v the sum is a l(u) >= a min(1,h_u(S_v)) by (M),
and h_u(S_v)=2(v-u)/(4v^2-1). For S>S_v the sum equals min(a/c+b h_v, a h_u+b h_v) >= min(a, K(S)),
K=(a+b)(S-2ubar)/(S^2-1), ubar=(au+bv)/(a+b)<v; on [S_v,S_eps] K is monotone or quasi-concave, so its
minimum is at an endpoint: K(S_v)=a h_u(S_v) or K(S_eps). Attainment: value a at t=0; value
a h_u(S_v) at S=S_v when h_u(S_v)<=1; value <=K(S_eps) at t=eps. Positivity: h_u(S_v)>h_u(S_eps) and
K(S_eps)>a h_u(S_eps) strictly. QED. (Discovery float grid, 60 random cases: |brute-formula|<=7.1e-6.)
Example (sharp, equal weights, lines at distance exactly 1 straddling the centre, u in (1-U1,1/2)):
common min = kappa ~0.99231, separate sum = m(u) -> m_- ~0.49615 as u->1/2-; at u=1/2 exactly both are 0
(tilt-0 double tangency) -> the gap is discontinuous there.

## T3 (PROVED): one D line plus n Z lines (three-line and more)
u<1/2, v_j in [1/2,U1), A = {j}, all weights 1, and u+sum_j v_j <= (n+1)/2:
min_t [l(u,t)+sum_j l(v_j,t)] = min(1, h_u(S_eps)+sum_j h_{v_j}(S_eps)); gap = min(1-m(u), sum_j l(v_j,eps)) for u>=u*.
Proof as T2 with K_A(S)=sum over active lines (inactive terms <=0 so K_{A(t)}>=K_A), decreasing by (M) under the
mean condition. (Float discovery: 40 cases, diff 0.)
Whether three lines add information beyond OPTIMALLY WEIGHT-SPLIT pairs: CONJECTURED no in this class (sketch:
split the D weight mu/(1-mu) against v_1/v_2; the two T2 formulas sum to the T3 value when a feasible mu
exists; the feasibility bookkeeping including the pairwise mean conditions is not completed). Unweighted pairs
are strictly weaker (e.g. m=1/2, l(v1,eps)=l(v2,eps)=1/4: triple gap 1/2 vs 1/4 per pair).

## Lemma W (PROVED): containment is a Z line of infinite weight
Any unit square (tilt unrestricted) contained in {x>=W} with centre offset v=x_c-W in (1/2,1) has interior
chord on the line x=W+1 at least min(1, 2/(2v+1)); sharp (square touching the wall at S=2v<=sqrt2).
Proof: containment gives S<=2v; offset u=1-v<1/2; t=0 gives 1; else chord=min(1/c,h_u(S)) and by (M)
h_u(S)>=h_u(min(2v,sqrt2)) = 2/(2v+1) (or >=sqrt2-2+2v>=2/(2v+1) if 2v>sqrt2). QED.
Tangent case: v=1/2 forces t=0 and u=1/2: chord 0. The bound jumps from ~1 (v->1/2+) to 0 at v=1/2.
Same for any wall/line direction by symmetry.

## Obstruction P (PROVED): position quantification near the tangent point
Let Phi*(u,v)=min_t[l(u,t)+l(v,t)] and Psi=m(u)+m(v). For ANY centre box whose offset box contains (1/2,1/2),
inf Phi* = inf Psi = 0 (both chords vanish at t=0, u=v=1/2). Likewise Lemma W's bound on any box containing v=1/2
has infimum 0. So a consumer using centre boxes gains nothing at boxes containing exact edge tangencies.
E1's axis-parallel stacks sit EXACTLY there (wall offsets 0.5, line x=1 through edges); see controls.

## Controls (validity controls, NOT new coverage)
C1 (COMPUTED_RIGOROUS, exact Fractions): COREBAR-CEILING witness (L0=2337/500, not a packing).
 - Single-line sharp envelope T1 in place of b for all ten near squares, all vertical/horizontal lines
   (complete event set, closed upper values, affine between events): max < L0-0.0244 (x), < L0-0.0129 (y).
   So per-line sharpness alone does NOT escape the CORE-BUDGET-SCOPE ceiling.
 - With the shared-angle coupling of Lemma W (wall x=0, line x=1: squares 1,2,6,15; wall y=L0, line y=1837/500:
   squares 1,10,14), valid for ALL near tilts in [0,1/64] (and in fact any tilt), exceptional chords at their
   pinned poses: sum > L0+1/125 on both lines (excess ~0.00803). The per-line separate envelopes on the same
   lines give ~L0-2.0 and ~L0-1.5. The escape is carried entirely by the common angle (containment + chord).
   This is NOT a new exclusion: the witness is already excluded by the full-chord control and by wall-adaptive
   accepted tests; it is only a test that the new inequality is non-vacuous and angle-quantified.
C2 (COMPUTED, 60-digit decimals read exactly; E1 is an actual packing at U<V): budgets with T1/Lemma W at
   x,y in {1, L_E-1}: sums <= V with margins >= 3.0; every wall square is at the tangent v=1/2 exactly, where
   Lemma W gives 0. No contradiction; E1 is not excluded (as required).

## Comparison with accepted scopes
- ATC (accepted): exact chord sec(tau)>=1 on lines meeting the open core (u<s/2). T1 is the sharp continuation
  outside the core (u in [s/2,1/2)) with the tangent jump; T2/T3/W are multi-line, ATC is per line.
- ATC-CROSS (accepted): all core-line chord constraints at zero slopes are satisfied on SAC17 while full squares
  cannot be packed; it says the omitted CORNER/off-core regions carry information. T2/W quantify exactly the
  off-core near-edge information of one square as a function of offsets only (no pose variables beyond S).
- SHARED-ANGLE (accepted): common-SINE relaxation of SUPPORT (separation) constraints. Containment on an axis
  normal is a support constraint (S<=2v); SHARED-ANGLE does not couple it with interior chord lengths.
  T2/W are chord-length statements in the common variable S, exact (not relaxed via c_*).
  Overlap with the accepted "wall-adaptive" tests mentioned in CHORD_BUDGET_SCOPE.tex: UNKNOWN (not compared).
- CORE-BUDGET-SCOPE (candidate, audit pending): its b(u)=g(u) on [s/2,1/2) is strictly improvable by >0.0819
  per near non-owner square (T1), but C1 shows this per-line improvement still passes its witness; the
  coupling (Lemma W / T2 with a hard Z constraint) is the information that escapes. Consistent with its
  statement that full chords escape; ours escapes with near tilts quantified over [0,1/64].
- FREE-SQUARE-Q4 not used.

## Remaining gap
No packing class is excluded. Every gain requires a near-axis square with an offset in the thin D band
(u*,1/2) (width ~0.0079) paired with a Z offset in [1/2,U1) or a wall at offset in (1/2,1); the gain vanishes
at exact tangency (Obstruction P), where E1-type stacks sit. A consumer would need a global lemma forcing, at
L<U in an unresolved class (k>=5, or k=4 beyond 13.5 deg), such near-tangent-but-not-tangent incidences on
chosen budget lines; that is a theorem-strength missing global lemma and is NOT assumed. T3's reduction to
weighted pairs is only conjectured.

## Relevance
- Validity stage: reported (author-checked); needs non-author adversary. T1,T2,T3 formula, Lemma W,
  Obstruction P: PROVED here; C1: COMPUTED_RIGOROUS; C2: COMPUTED (decimal E1); T3 pair reduction: CONJECTURED.
- Exact gain against ACCEPTED scopes: no change of bounds or excluded domains. New proof ingredients:
  exact one-square multi-line common-angle chord profile in a single rational variable S, the sharp
  near-axis envelope with the proved tangent jump, and the containment-chord coupling; novelty vs the
  accepted wall-adaptive tests unknown.
- Remaining gap: as above (global near-tangency availability lemma, not assumed).
- Proposed decision: proof_ingredient + method_obstruction (Obstruction P and C1 single-line ceiling).
  Assign a bounded non-author adversary to T2(c), Lemma W and C1; do NOT start a consumer or scan.
  Reopen only with a named unresolved domain plus a proved incidence lemma.
