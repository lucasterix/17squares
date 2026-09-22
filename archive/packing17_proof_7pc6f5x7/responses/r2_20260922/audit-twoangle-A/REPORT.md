# Independent adversarial audit: thm:twoparameter and cor:thirteen (phase-length / combinatorial / genericity lens)

Auditor: audit-twoangle-A, 2026-09-22.
Object: final section of `responses/master-parallel-20260922/TOKEN_STRUCTURE.tex` (sha256 f98aa115...) and its in-file
dependency chain thm:tokens, cor:packing, lem:gaps, cor:pin, lem:overlap, cor:connected, thm:anisotropic, cor:unique,
plus lem:chord of `reviews/master_20260922/RESEARCH_LEMMAS.tex`. Constants file `check_tilt_exclusion.py` replayed with
own Fraction code (`replay_constants.py`, nothing imported).

Rules followed: R1 (no outside sources), R2 (all decisions in Fraction; floats printed for the eye only),
R3/R4/R6 checked explicitly below, R7 (wrote only in this directory), R9 (labels on every statement).

## VERDICT SUMMARY

All nine items SOUND. No REFUTED item, no GAP requiring repair. No tenth error-catalogue instance found in the
audited section or its dependency chain. The corollary is correctly labelled CONDITIONAL (hypothesis: fifteen tilts
<= 1/64 at L <= 11689/2500); it does not and does not claim to change the certified global bound 4.5625.
The corollary is numerically razor-thin (second alternative excluded by 152221/3025000000 ~ 5.03e-5 in inf-norm centre
distance; first by 437863/6250000 ~ 0.070), but every inequality is exact and replays.

Files: `replay_constants.py` (EXACT), `check_tokens.py` + `tokens_check.log` (exhaustive, small boards),
`check_item9.py` (EXACT), `check_chord_numeric.py` (COMPUTED, eye), `search_same_cell.py` (COMPUTED, eye).

## Exact constants (own replay, all Fraction) -- COMPUTED_RIGOROUS
V=11689/2500, s=3937/4000, d=V-4s=3693/5000, gamma=V-4=1689/2500, D=s+d=34457/20000, h=s-d=4913/20000, W=121/100.
 gamma+d = 7071/5000, (gamma+d)^2 < 2  (so sqrt2-gamma > d; margin ~1.356e-5, float for eye).
 2d^2 > 1 (d > 1/sqrt2). 4s < V < 5s, 4 < V < 5.
 ell_lower = 1-1/64-1/(2*64^2)-1/(6*64^3) = 1548095/1572864; ell_lower - s = 451/196608000 > 0.
   (Taylor bounds used: cos x >= 1-x^2/2 all x; sin x >= x-x^3/6 and sin 2x <= 2x for x >= 0. All standard.)
 f0 = W - gamma(W^2-1) = 22411351/25000000; d < f0 < s < 1.
 2 f0 - D = 437863/6250000 > 0.       1/W - (D-f0) = 152221/3025000000 > 0.
All values match `tilt_exclusion_constants.json` exactly.

## Setting (re-derived from PROBLEM.tex, nothing on authority)
Fifteen selected squares of tilt t <= 1/64 have centred open axis-parallel cores of side s <= ell(1/64) <= ell(t)
(ell nonincreasing: ell' = (cos t - sin t)(1-2w) <= 0). Core lies in int Q_sel because s*w(t) <= ell(t)w(t) = 1-(w-1)^2(w+1) <= 1
(identity verified: w+w^2-w^3 = 1-(w-1)^2(w+1)). The core's horizontal interval is a sub-interval of the centred open
ell(t)-interval, on which the vertical chord has length >= 1 and which is strictly inside the projection (lem:chord;
for t=0 the OPEN projection; for t>0 the superlevel interval's endpoints are at distance g sin t cos t > 0 inside).
DEFINITION OF GENERIC (as used by cor:packing and inherited by thm:twoparameter): a in I=(d,s) is generic iff no
endpoint of any of the 15 horizontal core intervals lies in a + sZ; b generic iff the same for vertical intervals.
At most 30 phases are excluded per direction (I has length h < s, so each endpoint excludes <= 1 phase).
For generic a: a+sZ cap (0,V) = {a, a+s, a+2s, a+3s} (a+3s < 4s < V, a+4s > d+4s = V, a-s < 0), each open core
interval of length s contains exactly one of them, n_k := #cores containing a+ks satisfies n_k <= 4 (four disjoint
open chords of length >= 1 on {a+ks} x [0,V], V < 5) and sum n_k = 15, so exactly one k has n_k = 3: kappa(a).
k_i(a) (index of the probe in core i) is nonincreasing in a (index k on a in (p_i-ks, p_i-ks+s)), and
sum_i k_i(a) = 24 - kappa(a), so kappa is nondecreasing on generic phases. Same for lambda. (Agrees with HOLE.)

## Item-by-item

### (1) "Every generic probe in A_i must be in the missing column" -- SOUND (PROVED)
A_i := centred open interval where Q_i's vertical chord c(x) > gamma. By lem:chord (re-derived: chord profile of a
tilted unit square is the trapezoid with plateau height 1/cos t on |x-x0| <= (cos t - sin t)/2 and tails of slope
1/(sin t cos t) to zero at |x-x0| = w/2; verified numerically against direct half-plane clipping, 2000 random (t,g),
0 mismatches, `check_chord_numeric.py`, COMPUTED), A_i = (x0 - f_i/2, x0 + f_i/2) with f_i = w - gamma sin 2t
= w - gamma(w^2-1), since gamma < 1 <= 1/cos t. For t > 0 both endpoints are strictly inside the projection
(distance gamma sin t cos t > 0); for t = 0, A_i is the open projection. So every x in A_i is in the RELATIVE INTERIOR
of proj(Q_i) and the vertical chord there is an interior chord: its open segment lies in int Q_i (R4 satisfied).
Phases excluded: exactly the generic set above (core-endpoint coincidences). NO further exclusion is needed for Q_i:
A_i is open, so a probe a+ks in A_i is never an edge line of Q_i; probes outside A_i carry no claim.
Counting: if k != kappa(a), column k is full: the four cores containing a+ks give four pairwise disjoint open vertical
chords of length >= 1 (each at an abscissa strictly inside its selected square's projection, hence in the interior),
all disjoint from Q_i's open chord of length > gamma (interior-disjointness of the squares). Five pairwise disjoint
open sub-intervals of {a+ks} x [0,V] with total length > 4 + gamma = V: contradiction. Hence kappa(a) = k.
Only relative interiors are used; no closed edge chord is counted (catalogue #6/#9 do not recur).

### (2) "A_i meets J" -- SOUND (PROVED)
f_i = w - gamma(w^2-1) is concave in w on [1, sqrt2] (leading coefficient -gamma < 0), so min over w is
min(f(1), f(sqrt2)) = min(1, sqrt2 - gamma) = sqrt2 - gamma (since gamma > sqrt2 - 1). Checked at the endpoints:
t = 0: w = 1, f = 1 > d.  t = pi/4: w = sqrt2, f = sqrt2 - gamma > d iff gamma + d < sqrt2 iff 7071^2 < 2*5000^2
(49999041 < 50000000, EXACT). So f_i > d for EVERY tilt, strictly (strictness is needed: an open interval of length
exactly d could sit inside a closed gap of length d). A_i is a subset of (0, V) (strictly inside proj(Q_i) which
lies in [0,V]); the complement of J in (0,V) is (0,d] u [s,s+d] u [2s,2s+d] u [3s,3s+d] u [4s,V), five intervals of
length <= d; the connected open A_i of length > d cannot lie in any of them, so A_i meets J.

### (3) "A_i meets exactly one band" -- SOUND (PROVED)
Suppose A_i meets two bands; being an interval it meets consecutive C_k, C_{k+1}: it contains x1 in C_k (x1 < (k+1)s)
and x2 in C_{k+1} (x2 > (k+1)s + d), hence the open interval ((k+1)s - e, (k+1)s + d + e) for
e = min((k+1)s - x1, x2 - (k+1)s - d, h/2) > 0. For generic a in (s-e, s): a + ks in A_i => kappa(a) = k (item 1).
For generic a in (d, d+e): a + (k+1)s in A_i => kappa(a) = k+1. Since d + e < s - e and generic phases are dense
(cofinite in I), pick generic a1 < a2 with kappa(a1) = k+1 > k = kappa(a2), contradicting kappa nondecreasing.
Direction check: an A_i spanning the gap between C_k and C_{k+1} would force kappa to DEcrease -- the contradiction is
with the correct monotonicity. Tangency cases: A_i is open, C_k are open. If sup A_i = (k+1)s + d (left end of
C_{k+1}) then A_i does not meet C_{k+1}; if inf A_i = (k+1)s then A_i does not meet C_k; in both cases A_i meets
exactly one band and the inclusion of (4) holds with the tangent endpoint on the closed cell boundary. If A_i lies in
one gap plus one band, e.g. A_i subset [ks, (k+1)s), it meets C_k only (it cannot lie in the gap alone, f_i > d).

### (4) A_i subset [k_i s, (k_i+1)s + d] -- SOUND (PROVED)
Left end: if A_i contains a point x1 < k_i s, then with k_i >= 1 and a point x2 in C_{k_i} (x2 > k_i s + d), either
x1 in C_{k_i-1} or [x1,x2] contains C_{k_i-1}; either way A_i meets C_{k_i-1}, contradicting (3). If k_i = 0,
A_i subset (0,V) gives inf A_i >= 0 = k_i s. Right end symmetric: for k_i <= 2 a point > (k_i+1)s + d forces a meeting
with C_{k_i+1}; for k_i = 3, sup A_i <= V = 4s + d. Both ends verified.

### (5) |T_i| >= min(h, f_i - d) -- SOUND (PROVED)
Write A_i = (alpha, beta), beta - alpha = f_i, k_i s <= alpha, beta <= (k_i+1)s + d. T_i = (A_i cap C_{k_i}) - k_i s
= (max(alpha, k_i s + d), min(beta, (k_i+1)s)) - k_i s, a sub-interval of I. Four cases:
 alpha <= k_i s + d, beta >= (k_i+1)s: length h.
 alpha >  k_i s + d, beta >= (k_i+1)s: length (k_i+1)s - alpha >= beta - d - alpha = f_i - d (beta <= (k_i+1)s + d).
 alpha <= k_i s + d, beta <  (k_i+1)s: length beta - k_i s - d >= beta - alpha - d = f_i - d (alpha >= k_i s).
 alpha >  k_i s + d, beta <  (k_i+1)s: length f_i >= f_i - d.
So the part of A_i outside the band has length <= d whenever A_i does not contain all of C_{k_i}: the "at most one
adjacent gap" claim is correct as used (the both-gaps case is the first case, length h). Rational-grid replay 0/3240
violations (COMPUTED, `replay_constants.py`). T_i is nonempty since f_i - d > 0 and h > 0.

### (6) Disjointness, ordering, total length, strictness -- SOUND (PROVED)
For generic a in T_i, a + k_i s in A_i, so kappa(a) = k_i (item 1). If k_1 < k_2: T_1 cap T_2 is open; if nonempty it
contains a generic a with kappa(a) = k_1 and = k_2, impossible. For generic a1 in T_1, a2 in T_2: kappa(a1) < kappa(a2)
and kappa nondecreasing force a1 < a2; density of generic phases gives sup T_1 <= inf T_2. Two disjoint open
sub-intervals of I: |T_1| + |T_2| <= |I| = h. Strictness: if f_1 - d >= h, sum = h + min(h, f_2 - d) > h because
h > 0 and f_2 > d; symmetric; else sum = f_1 + f_2 - 2d > D - 2d = h. (Grid replay 0/1681 violations.)
Hence f_1 + f_2 > D forces k_1 = k_2 = k, and A_i subset [ks, (k+1)s+d] gives x_i in [ks + f_i/2, (k+1)s + d - f_i/2],
|x_1 - x_2| <= D - (f_1 + f_2)/2.

### (7) Transposition step -- SOUND (PROVED)
thm:tokens (item 8) on A x B (generic phase sets) yields kappa or lambda constant. If lambda is constant, no transposition;
if only kappa is constant, reflect in the diagonal: tilts, w, f_i unchanged (theta -> -theta), p_12 unchanged, the roles of
kappa and lambda swap, and the new kappa is nondecreasing on the new generic set. The column argument (items 1-6) uses
ONLY: kappa nondecreasing, generic column counting, f_i > d. Nothing assumes lambda non-constant (if both are constant,
the argument still runs). Row direction: A'_i (horizontal chords > gamma) has length f_i by the 90-degree symmetry of
the square's chord profile; every generic probe b + ls in A'_i has l = lambda(b) = r (row l full otherwise, same five-chord
count); A'_i meets J (f_i > d), and any band C_l it meets yields a generic b in (A'_i cap C_l) - ls with l = r; so BOTH
A'_1, A'_2 meet only C_r, and by the argument of (4) A'_i subset [rs, (r+1)s + d], giving |y_1 - y_2| <= D - (f_1+f_2)/2
without any hypothesis on f_1 + f_2. The disjunction over separating axes (R3) is handled correctly: every branch
(an edge normal n of either square) gives |n.(z1-z2)| >= (1 + |cos Delta| + |sin Delta|)/2 and |n.(z1-z2)| <= w(t_n)
||z1-z2||_inf, so ||z1-z2||_inf >= p_12 is a NECESSARY condition valid on every branch (sound; other auditor's lens).

### (8) thm:tokens -- SOUND (PROVED); exhaustive small-case confirmation
Sum identity: for fixed b the occupied cells are all n^2 cells but (kappa(a), lambda(b)), so sum_i k_i(a) =
n * n(n-1)/2 - kappa(a); LHS nonincreasing => kappa nondecreasing (same for lambda). If kappa(a1) < kappa(a2) with a1 < a2
the sum strictly drops, so some token has k_i(a2) < k_i(a1). Fix any b: rows depend on b only, so the token set of each
row is the same at a1 and a2. A full row rho != lambda(b) has n tokens in n distinct cells, columns a permutation, sum
n(n-1)/2 at both phases; no summand increases, so none decreases: the strictly decreasing token is in row lambda(b).
This holds for every b, so l_i(b) = lambda(b) for all b; l_i nonincreasing and lambda nondecreasing => constant. Hence
lambda is constant whenever kappa is not. If lambda = r is constant: sum_i l_i(b) is constant, each l_i nonincreasing =>
each constant; full rows have fixed token sets with column sum n(n-1)/2 and nonincreasing summands => constant columns.
The hypothesis needed from the packing: for every (a,b) in A x B (A, B the generic phase sets, a product), cells
distinct (cores are disjoint open sets) and the missing cell is (kappa(a), lambda(b)) with product structure (the
deficient column is defined by the 1-D horizontal count, independent of b; likewise the row). What is proved is
constancy ON THE GENERIC PHASE SET, and every downstream use (cor:pin, cor:unique, thm:twoparameter) is at generic
phases only -- consistent. n = 4, 15 tokens: `check_tokens.py` enumerates ALL instances (modulo token relabelling) for
|A| = |B| in {2,3}: 104 and 240 instances, 0 violations of any conclusion (also n = 2,3 and |A|=|B| up to 4/3).
COMPUTED_RIGOROUS for those sizes; the general proof above is PROVED.

### (9) cor:packing index-interval equivalence -- SOUND (PROVED)
Index j at phase a means p < a + js < p + s, i.e. a in (p - js, p - js + s). Holding at every generic a in (d, s)
(dense in I) iff (d, s) subset [p - js, p - js + s] iff p - js <= d and p - js >= 0 iff p in [js, js + d].
Necessity by the two limits a -> d+ (needs p - js <= d) and a -> s- (needs p - js >= 0); sufficiency immediate.
Exact Fraction replay over 14768 (p, j) pairs: 0 mismatches (`check_item9.py`).

## Closed vs half-open (R6)
Bands C_k, phase interval I, fat intervals A_i, chords, cores: all OPEN. Cells [k s, (k+1)s + d]: CLOSED, used only as a
container for open A_i and to bound centres; no touching/contact issue arises (the near-miss of the gap-band cell
theorem does not recur here because no two objects are asserted disjoint inside a closed cell -- the disjointness used
is that of the two squares' interiors, via SAT).

## cor:thirteen -- SOUND (PROVED, CONDITIONAL on fifteen tilts <= 1/64 and L <= 11689/2500)
Enlarging the container to V keeps admissibility. s = 3937/4000 <= ell(1/64) by the exact Taylor bound. Both w(t_i) <= W
=> f_i >= f0 (concavity on [1, W], f(1) = 1 > f0) => f_1 + f_2 >= 2 f0 > D (first alternative fails, margin 437863/6250000)
and p_12 >= 1/W (numerator >= 2) => f_1 + f_2 + 2 p_12 >= 2 f0 + 2/W > 2D (second alternative fails, margin
2 * 152221/3025000000 in the sum, 5.03e-5 in inf-distance). Angle conversion w = sqrt2 sin(t + pi/4) on [0, pi/4] is
monotone, threshold arcsin(121/(100 sqrt2)) - pi/4 ~ 13.825995567 deg (float, eye only).
Tightness (COMPUTED, eye): the extreme configuration is two squares of tilt exactly t_W, same orientation, placed at
opposite corners of the D-cell; `search_same_cell.py` (400000/400000 samples) found best SAT margin -6.1e-5 (always
overlapping), consistent with the analytic margin. The theorem survives by ~5e-5; any future change of s, gamma or W by
1e-4 must be re-verified exactly.

## Tenth error instance hunt
None found in the audited section or chain. Specifically checked: (i) no closed edge chord counted (all five chords in
the column count are at abscissae strictly inside projections); (ii) "generic" is defined (cor:packing) and used
consistently; (iii) no disjunction treated as conjunction (SAT bound is per-branch necessary); (iv) no endpoint-only sign
test; (v) no float in any decision; (vi) scope statement in master REPORT.md lines 216-224 is honest (no global-bound
claim). Minor presentational nit (not an error): thm:twoparameter's proof text says the fat interval "can extend outside
that band into at most one adjacent gap"; strictly, it may extend into both gaps, but then it contains all of C_{k_i}
(the first case), which the proof treats separately -- the case split is complete.

## Labels
All items (1)-(9): PROVED (re-derived). Constants: COMPUTED_RIGOROUS (exact Fraction replay). thm:tokens small cases:
COMPUTED_RIGOROUS (exhaustive). Chord-profile numeric and same-cell search: COMPUTED (eye only, no proof weight).
Global lower bound: UNCHANGED at 4.5625; obligation G remains open.
