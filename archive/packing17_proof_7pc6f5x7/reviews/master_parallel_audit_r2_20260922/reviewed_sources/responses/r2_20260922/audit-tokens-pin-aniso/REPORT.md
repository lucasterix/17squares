# Adversarial audit: TOKEN_STRUCTURE.tex objects (a)-(f)

Auditor directory: `responses/r2_20260922/audit-tokens-pin-aniso`. Date 2026-09-22.
Files: `replay_e_f.py` (own Fraction code, no import from the master), `replay_certificate.json`.
Rules honoured: R1 (no web), R2 (all decisions in `fractions.Fraction`), R3 (SAT = exhibit one axis; a
failed SAT is never treated as overlap, an interior rational point is exhibited instead), R4/R6 (open vs
closed stated at each step), R5 (done/total printed), R9 (labels).

Scale: V=11689/2500, s=3937/4000, d=3693/5000, gamma=1689/2500, D=s+d, I=(d,s), C_k=(ks+d,(k+1)s) OPEN,
B_j=(j+gamma,j+1) OPEN. Exact: gamma+d=7071/5000<sqrt2 (7071^2=49999041<5*10^7).

"Generic" (defined once, used throughout): a phase a in I is x-generic iff a+ks is not an endpoint of any
of the 15 core x-intervals (k=0..3); y-generic likewise. x-genericity is a condition on a alone and
y-genericity on b alone, so the generic pairs form a PRODUCT A x B (needed by thm:tokens). Edges of the two
remaining squares need NOT be excluded: at such an abscissa the remaining square's interior chord is empty.

## Summary table

| obj | verdict | HOLE-dependence |
|---|---|---|
| (a) thm:tokens | SOUND (PROVED, bare combinatorics) | none |
| (b) cor:packing | SOUND (PROVED) | = HOLE (re-proved inline) + tokens |
| (c) lem:gaps | GAP in statement (E subset [0,L] omitted), proof+use SOUND | none (bare 1-D geometry) |
| (c) cor:pin | SOUND (PROVED) | HOLE + tokens (via cor:packing) |
| (d) lem:overlap | SOUND (PROVED, bare) | none |
| (d) cor:connected | SOUND (one unstated line supplied) | none |
| (d) thm:anisotropic | SOUND (PROVED, bare) at t=0 and t=pi/4 too | none |
| (d) cor:unique | SOUND, wording: "every phase" means "every generic phase" | HOLE + tokens + bare (d) |
| (e) thm:negative | CONFIRMED by own code 16/16, 24/24, 6/6, 5/5 | bare |
| (f) two-square witness | CONFIRMED 32/32, 8/8 budgets, rejection point; Q2 also rejected | rejection uses cor:pin |

Nothing here changes the certified global bound 4.5625. Obligation G remains open.

## (a) thm:tokens  -- SOUND, bare combinatorics

Setting: A,B linearly ordered; n^2-1 tokens, token i at (k_i(a),l_i(b)), k_i,l_i nonincreasing; for every
(a,b) in AxB occupied cells distinct and the unique hole is (kappa(a),lambda(b)) [product form is a HYPOTHESIS
of the theorem; cor:packing supplies it].
1. Sum identity: sum_i k_i(a) = n*n(n-1)/2 - kappa(a) (all cells minus the hole). LHS nonincreasing, so
   kappa nondecreasing. Same for lambda. Coincident jumps: if kappa jumps by m between a1<a2 the LHS drops
   by m in total; the proof only needs ONE token with k_i(a2)<k_i(a1), which exists. No per-token
   single-step assumption is used anywhere.
2. Exclusion: fix any b. Rows rho != lambda(b) are full: the set {i: l_i(b)=rho} has n tokens with distinct
   columns, sum n(n-1)/2 at a1 and at a2; each summand nonincreasing, so every summand in a full row is
   constant between a1,a2. Hence the strictly decreasing token i has l_i(b)=lambda(b) for EVERY b. l_i
   nonincreasing, lambda nondecreasing, equal => both constant. So kappa non-constant => lambda constant.
3. lambda=r constant: sum_i l_i(b) = n*n(n-1)/2 - r constant with nonincreasing summands => each l_i constant.
   Each full row rho != r: constant token set, column sum constant, summands nonincreasing => constant. Row r
   has n-1 tokens (n cells minus the hole). All counts check.
Trap answer: "nonincreasing" for cores is proved only at generic phases (k_i undefined elsewhere), and the
theorem is applied with A = x-generic phases, B = y-generic phases, which is a product set (see definition
above), so the hypothesis "for every (a,b) in AxB" is met. Survives coincident jumps (step 1).

## (b) cor:packing  -- SOUND; this IS the HOLE mechanism plus (a)

Checked identities: w*ell = -w^3+w^2+w = 1-(w-1)^2(w+1) <= 1, so s*w(t) <= ell(delta)w(t) <= ell(t)w(t) <= 1
(ell nonincreasing: ell' = (cos t - sin t)(1-2w) <= 0 on [0,pi/4]). A point with |x-x0|,|y-y0|<s/2 has
|u.(z-z0)| < (cos t+sin t)s/2 <= 1/2, same for v: open core in int Q.
Chord profile (verified from the two edge inequalities): plateau 1/cos t on |x-x0|<=(cos t-sin t)/2, tails
(w/2-|x-x0|)/(sin t cos t); {chord > z} = open interval of length f_z=w-z sin2t=w-z(w^2-1) for z<1<=1/cos t;
at t=0 it is the open projection (length 1 = f_z(0)). So for x in the open core x-interval (length s <= ell(t))
the interior vertical chord has length >= 1.
Lattice: for a in (d,s), a+ks in (0,L) exactly for k=0..3 (a+4s>=L, a-s<0). An open interval of length s
contains at most one point of a+sZ, and exactly one unless an endpoint lies on the lattice (= non-generic).
Column count <= 4: the cores containing probe x give pairwise disjoint open chords of length >=1 in (0,L),
and L<5. Counts sum to 15 => exactly one column has 3: that is kappa(a); rows likewise lambda(b).
Distinctness: cores are disjoint open sets. Hole = (kappa(a),lambda(b)): the hole's column has count 3,
so it is kappa(a); same for the row. Product form established.
Monotonicity: index k(a) = the k with (p-a)/s < k < (p+s-a)/s, nonincreasing in a.
Coordinate restriction: index j at ALL generic a in (d,s) <=> p in (a+(j-1)s, a+js) for all such a <=>
p >= js (a -> s) and p <= js+d (a -> d): closed [js, js+d], both endpoints attained (checked directly).
Contains C_j: (q,q+s) with q<=js+d, q+s>=(j+1)s contains (js+d,(j+1)s).
Nothing beyond the inline proof is used; so (b) depends on HOLE in the sense that its proof re-derives HOLE
(same statement, same mechanism), then applies (a).

## (c) lem:gaps  -- statement GAP (trivial), proof SOUND; cor:pin SOUND

lem:gaps as printed: "Any nonempty open interval E whose relative interior is disjoint from all four is
contained in one of H_j". As written E is not required to lie in [0,L]: E=(10,11) with L=4.5 satisfies
the hypotheses and the conclusion fails (j=4 case needs sup E <= L, j=0 case needs inf E >= 0).
REPAIR: add "E subset [0,L]". With that: D_i ordered by disjoint relative interiors; E open and disjoint from
D_i (an open interval disjoint from an interval lies entirely on one side of it) => j intervals lie in
[0,inf E] with total length >= j (disjoint relative interiors => measure adds) => inf E >= j; 4-j lie in
[sup E, L] => sup E <= L-(4-j) = j+gamma. So E subset [j,j+gamma] (indeed subset (j,j+gamma) as E is open),
and [j,j+gamma] misses every B_j' (checked j'<j, j'=j, j'>j). In every application E subset (0,L).
R4 question: E is the OPEN interior chord {y:(x,y) in int Q_j}. If the probe line is an edge line of Q_j
then E is EMPTY and the conclusion int Q_j ∩ ({x} x B) = ∅ is trivially true; nothing is counted. The four
D_i are interior chords of selected squares at an abscissa STRICTLY inside their open core x-intervals
(genericity), hence genuinely open of length >= 1 and pairwise disjoint (interiors disjoint). No closed edge
chord enters the count. R4 satisfied; "generic" is defined above.
cor:pin: full column k != kappa(a) at generic a has four cores with index k => four disjoint interior chords
of length >= 1 at x=a+ks; lemma => remaining square's interior chord misses B. Rows identical. Last claim:
y in C_l <=> b=y-ls in I; for generic b and l != r=lambda(b) the line B x {y} misses int Q_j; an interior
point of int Q_j ∩ (B x C_l) would have an open neighbourhood, which contains generic y. SOUND.
Also verified: js+d = j+gamma+(4-j)(1-s) > j+gamma and (j+1)s < j+1, so C_j is a proper subinterval of B_j.

## (d) lem:overlap, cor:connected, thm:anisotropic, cor:unique

lem:overlap SOUND. Segment [z-(0,h/2), z+(0,h/2)] in closed Q <=> |u.(z-z0)| + (h/2)|u_y| <= 1/2 and same
for v. Half-widths (1-h|u_y|)/2, (1-h|v_y|)/2 are POSITIVE because h<1 and |u_y|,|v_y|<=1: the rectangle
cannot degenerate (trap answered; the extreme cases t=0: widths 1/2,(1-h)/2; t=pi/4: both (1-h/sqrt2)/2).
Vertical projection length = |u_y|(1-h|u_y|)+|v_y|(1-h|v_y|) = |u_y|+|v_y|-h using u_y^2+v_y^2=1, centred
at z0_y: the open projection of int Q trimmed by h/2 per end. Lines y1<y2 in the open projection with
y2-y1=h have midpoint m strictly inside the trimmed interval; a convex body's interior projects onto the
open interval, so an open interval of x with (x,m) in int R_h exists; for those, strict inequalities give
(x,y1),(x,y2) in int Q. SOUND.
cor:connected SOUND. Nonempty: open projection P has length w>=1>gamma, cannot sit in one closed complement
component of B (all of length gamma inside [0,L]). Open: projection of an open set. Interval: "bands met are
consecutive" is not argued in the text but is one line: P is an interval, so if it meets B_k and B_{k+2}
it contains [sup B_k, inf B_{k+2}] ⊃ B_{k+1}. For consecutive k,k+1, P ⊃ [k+1,k+1+gamma], so choose
y1=k+1-e, y2=k+1+gamma+e with 2e+gamma<1 and e small; lem:overlap => the band projections E_k, E_{k+1}
overlap; union of a chain of pairwise-overlapping open intervals is an open interval.
thm:anisotropic SOUND. Avoid B x J. For x in B the open chord misses J so lies in one closed component of
(0,L)\J, each of length d (needs d<s): chord <= d. So {c_Q > d} ∩ B = ∅. {c_Q > d} is the open interval of
length f_d (concave profile => superlevel set is an interval; explicit length from the profile, valid since
d<1<=1/cos t), lies in one component of (0,L)\B of length gamma: f_d <= gamma. For y in J the horizontal
open chord misses B, length <= gamma; {horizontal chord > gamma} has length f_gamma (same profile by the
diagonal reflection) and lies in one component of (0,L)\J: f_gamma <= d. Sum: 2w-(gamma+d)(w^2-1) <= gamma+d
=> gamma+d >= 2/w >= sqrt2. Contradiction. Trap cases: t=0: interior chord =1 on the OPEN projection and 0 at
the two edge abscissae (interior chord empty), so {c>d}={c>gamma}=open projection, length 1=f_d(0)=f_gamma(0),
connected; f_d=1<=gamma is already absurd. t=pi/4: tent profile, {c>d} = |x-x0|<(sqrt2-d)/2, length sqrt2-d;
both inequalities read sqrt2 <= gamma+d. Both correct. Also note that {c_Q>d} is connected for ANY convex
body (chord length is concave: upper envelope minus lower envelope), independent of the explicit profile.
cor:unique SOUND. F_x meets J (anisotropic: int Q meets J x B). If F_x met C_k and C_{k+1} it contains the
gap [(k+1)s,(k+1)s+d]; pinned condition contrapositive: int Q ∩ ({a+ks} x B) != ∅ at generic a => kappa(a)=k;
open sets contain generic phases; so kappa=k on generic a near s^- and kappa=k+1 near d^+, contradiction with
nondecreasing kappa since d<s. Rows: same with lambda; when lambda=r constant this forces r(Q)=r. Wording:
"for every phase in S(Q)" must read "every generic phase in S(Q)" (the text says so in its last sentence).

## (e) thm:negative replay  -- CONFIRMED with own code

Square centre (67/50,67/50), u=(21/29,-20/29), v=(20/29,21/29). Own SAT (axes (1,0),(0,1),u,v; non-strict
comparison certifies disjoint interiors, R3): grid C_k x C_l 16/16 separated; pinned rectangles for hole
(0,0): C_k x B_l (k=1,2,3) 12/12 and B_k x C_l (l=1,2,3) 12/12 => 24/24. Chord budgets by the edge-inequality
method (not the master's tail formula), exact sup on CLOSED C_1,C_2,C_3 in both directions: 6/6 all <= gamma;
max chord 29/21 < 1+gamma. Analytic constants reproduced exactly 5/5: (c+a)(p-s)=58343/116000>1/2; fat interval
(102024/105125,179711/105125) with 0<left<s<right<s+d; chord on C_1 within [406797/400000,11661/7000] subset
[1,1+gamma] with monotone bounds. Cross argument re-derived: in each corner quadrant one outward normal has
both signs toward it and its product with the displacement exceeds (c+a)(p-s)>1/2. thm:anisotropic instance
checked: (98/100,999/1000) in int Q ∩ (C_0 x B_0) and its transpose in B_0 x C_0. Statement (e) PROVED: no
universal single-square JxJ hitting lemma exists at this scale.

## (f) two-square witness replay  -- CONFIRMED; rejection valid (and Q2 is rejected too)

Frame (4/5,3/5), centres (679981/500000,.) and (582847/250000,.) reproduced from s+fat/2, 2s+d-fat/2.
Containment 8/8 vertices; pair separation axis (4/5,3/5). Grid separations 32/32. Budgets (exact sup on closed
C_k of the sum of the two interior chords, knots = vertex abscissae + endpoints): columns 0..3 maxima
1689/2500, 71429/80000, 1689/2500, 0 against bounds gamma, gamma+1, gamma, gamma: 4/4; rows 4/4 (identical
profile, verified separately). Column 0 attains the bound exactly at x=s, an endpoint outside the open C_0.
Rejection point (42/25,49/50) in B_1 x C_0 with local coordinates (70133/2500000,-1239981/2500000) strictly
inside (-1/2,1/2)^2: CONFIRMED. Pinned tally for hole (1,1), 48/48 rectangles tested: SAT fails for
Q1:C0xB1, Q1:B1xC0, Q2:B1xC2, Q2:C2xB1, and each failure has an exhibited rational interior point
(Q1: (1225449/1280000,268907/160000), (268907/160000,625007/640000); Q2: (3470001/1280000,319189/160000),
(399999/200000,541421/200000) -- the last lies in a sliver of height 2707847/1000000-27071/10000 = 7.47e-4).
So cor:pin rejects BOTH squares of the witness, not only Q1.

## HOLE-dependence (exact)
Bare (no packing, no HOLE): thm:tokens (combinatorics), lem:gaps, lem:overlap, cor:connected,
thm:anisotropic, thm:negative, all SAT/budget computations in (e),(f).
HOLE-dependent: cor:packing (its proof IS a re-proof of HOLE: one probe per core at generic product phases,
column counts 4,4,4,3, hole (kappa(a),lambda(b)); then (a)); cor:pin (needs "full column has four cores"
and, for the last claim, lambda constant); cor:unique (needs cor:pin and monotone kappa,lambda); the
REJECTION in (f) (uses cor:pin). thm:twoparameter / cor:thirteen (not in my scope) inherit the same.

## Tenth-error hunt: no catalogue-grade instance in (a)-(f). Near-misses recorded:
N1. lem:gaps omits E subset [0,L] (statement literally false for E outside the container; harmless in use).
N2. witness_certificate.json "full_row_regression_cases": 287 = 2^2+3^3+4^4 counts every tuple enumerated,
    not the cases that satisfy the tested predicate (exactly one per n, the identity). Mislabel in a
    regression that bears no claim.
N3. cor:unique's "for every phase in S(Q)" is only true at generic phases (the text's own caveat).
None is an exact-witness error of the kind in #1-#9; none enters a proved claim.

## Cursory remark (NOT an audit; outside assigned scope): thm:twoparameter / cor:thirteen
Read once. The steps (f_i >= sqrt2-gamma > d with exact margin sqrt2-7071/5000; A_i meets exactly one C_k;
|T_i| >= min(h,f_i-d); ordered disjoint T_i in I of length h; centre bound D-(f_1+f_2)/2 in both coordinates
using constant lambda for rows; SAT bound p_12 via Hoelder with ||n||_1 = w(t_1)) look correct to me, and
the two rational margins 437863/6250000 and 152221/3025000000 are positive. This deserves its own full
audit; I do not certify it here.
