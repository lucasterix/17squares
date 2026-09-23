# C13_RESIDUAL — family A-13, the remaining part of regime R-C

Team A, run 20260923-01, wave 5, worker `c13-residual`.  Immutable inputs: commit `7bac6d4`.
Plain-text mathematics (no TeX engine and no Lean are available; nothing here is compiled).

**Scope.** Nothing here proves G, changes the recorded unrestricted bound 73/16, or excludes all of
R-C.  Every statement is (i) a necessary condition for an R-C packing, (ii) an exclusion of an
explicitly described set of (hole pattern, tilt profile) pairs, or (iii) an exact configuration
showing that a stated relaxation is nonempty.  Labels: PROVED, COMPUTED_RIGOROUS (finite exact
computation with a written soundness argument), CONDITIONAL (names its dependency), HEURISTIC
(floating point discovery, never evidence).

Summary of new results (details below):

| id | statement | label |
|---|---|---|
| RS | line sums: on every line the T chords sum to at most `V - N(c)` | PROVED |
| RS-CONST | constant `Lambda` with row profile `m`: caps `gamma + m_l` on band `C_l` | PROVED |
| RS-CERT | `RS(m; B12)` empty for the 8 non-hard profile classes | COMPUTED_RIGOROUS |
| NO-ORTH | no orthogonal pair in any `S(T)` implies `t1 > 28` (pattern-free) | PROVED from candidates BGA, HOME (CONDITIONAL on them) |
| BARRIER | orthogonal pair in row `l` implies at most 2 row-constant tokens in row `l` | PROVED |
| AH-CONST | area-Hall relaxation for constant patterns; types H, c, d reduced | COMPUTED_RIGOROUS from candidates BGA-CURVE, HOME, LINE (CONDITIONAL on them) |
| T12 | `t1 <= 12`: constant `Lambda` has a hard row profile; constant `K` a hard column profile; constant pattern = central L-tromino | PROVED from the above and C13-AREA-RC (CONDITIONAL on the candidates) |
| C2D | central L-tromino with all four tilts in `[11.18, 12]`: impossible | COMPUTED_RIGOROUS (core lemma only) |
| C2D-B12 | central L-tromino on all of `B12` (every rank-ordered profile with `t1 <= 12`): impossible | COMPUTED_RIGOROUS (core lemma only) |
| T12-C | every R-C packing with `t1 <= 12 deg` has a NON-constant hole pattern | PROVED from T12 and C2D-B12 (CONDITIONAL on the candidates of T12) |
| WIT | exact witnesses: RS nonempty for the four hard profiles; level-A cover+hide for the HOME class | COMPUTED_RIGOROUS (exact) |
| PW / MRS | pattern-free phase-wise sums: proved necessary; no exclusion obtained | PROVED; HEURISTIC for "no exclusion" |

---------------------------------------------------------------------------------------------------
## 0. Setting, conventions, dependencies

Constants (exact): `V = 11689/2500`, `s = 3937/4000`, `d = V - 4s = 3693/5000`,
`h = s - d = 4913/20000`, `gamma = V - 4 = 1689/2500`.  Bands `C_k = (ks+d, (k+1)s)` (open), gaps
`G_k = [ks, ks+d]`; probes `a + ks`, `a in I = (d, s)`; band grid `G = union C_k x C_l`
(sixteen open band boxes of side `h`).

Packing: seventeen closed unit squares with pairwise disjoint interiors in `[0,L]^2`, `L <= V`;
only containment in `[0,V]^2` is used.  Boundary contact is allowed.  Unsigned tilt
`t in [0, 45 deg]`, width `w(t) = cos t + sin t`.  A chord is the OPEN intersection of a line with
the open square; chords of squares with disjoint interiors are disjoint.  Generic phases avoid the
finitely many phases at which a probe is an endpoint of a core projection.

Regime R-C: exactly four unsigned tilts exceed `1/64` rad (the T squares, `t1 >= t2 >= t3 >= t4`,
labelled by tilt rank); the thirteen A squares carry open cores `(p_i, p_i+s) x (q_i, q_i+s)`.
Tokens, hole cells, `K(a)`, `Lambda(b)` as in C13-TOK.  Pattern types: **C** (K and Lambda
constant: every token fixed, three fixed hole cells), **X** (Lambda constant, K varies), **Y**
(transpose), **XY** (both vary).  Row profile of a constant `Lambda`: `m = (m_0..m_3)`,
`m_l` = multiplicity of `l` (number of hole cells in row `l`); column profile `m'` likewise.
Hard profiles: `0111`, `1110`, `0120`, `0210`.

Dependencies (status):
* Core lemma and chord profile (TKPG; THIRTEEN Lemmas 0.1, 0.2; inherited-audited).  Re-derived
  where used (Lemma CHORD).
* C13-TOK (e), (g): re-derived below (Lemma TOK-eg), so RS, RS-CONST, RS-CERT, BARRIER and C2D
  depend only on the inherited core lemma.  C13-TOK (a) (candidate, adversary SOUND) is used only by
  the pattern-free Lemma MRS, which excludes nothing.
* Candidate dependencies (adversary SOUND, not master-accepted), used by NO-ORTH, AH-CONST and T12
  only: see the next two items.  Statements using them are CONDITIONAL on them in the strict sense.
* C13-AREA-RC: `t1 > 11.18 deg`, and `t1 <= 12 => t2 > 8.7, t3 > 6.2`
  (TEAM-A-R03-C13-AREA-RC, candidate; adversary SOUND).
* BGA, BGA-CURVE `M`, Lemma HOME, Lemma LINE (TEAM-A-R03-C14P-BGA / -PAT, candidates;
  xaudit-c14-hole-placement: BGA, BGA-CURVE and the HOME-LINE lemmas SOUND with an independent
  kernel).  Only these lemmas are used, never the C14 pattern theorems.  Their certified step
  functions are read from `../c14-hole-placement/{bga_curve,line_cert,home_cert}.json` as data
  (degree bins with status PASS; the degree statements are what the auditor replayed).
* Lemma INNER (the inner-square construction of BGA-CURVE's soundness proof), re-derived in 4.1.
* NOT used anywhere: RP3/RP4 (Team-A-audited SOUND, not master-accepted), MP6/MP7 (unaudited),
  TEAM-A-R01-STRUCT and TEAM-A-R01-RP4O1 (candidates), NURP (conditional), T15NU, NUFF1, FC1
  (FC1 appears only when checking that witness tilts lie in the R-C residual).

---------------------------------------------------------------------------------------------------
## 1. One-dimensional line sums

**Lemma CHORD (PROVED).**  For `0 < t <= 45 deg` the open chord of a unit square of unsigned tilt
`t` on a line parallel to a coordinate axis at distance `u` from its centre has length
`ch_t(u) = min(1/cos t, (w/2 - |u|)/(sin t cos t))` for `|u| <= w/2` and `0` otherwise.
Consequently, if `0 < t0 <= t <= t1 <= 45 deg` and `|u| <= U`:
`ch_t(u) >= max(0, min(1/cos t0, (w(t0)/2 - U)/(sin t1 cos t1)))`.

*Proof.* THIRTEEN Lemma 0.1: the chord is `1/cos t` for `|u| <= (cos t - sin t)/2` and
`(w/2-|u|)/(sin t cos t)` for `(cos t - sin t)/2 <= |u| <= w/2`.  At `|u| = (cos t - sin t)/2`
the second expression equals `sin t/(sin t cos t) = 1/cos t`, and it decreases in `|u|`; hence the
minimum formula.  On `[0,45 deg]`, `1/cos`, `w` and `sin t cos t = sin(2t)/2` are increasing; so
`1/cos t >= 1/cos t0` and, if `w(t0)/2 - U >= 0`, `(w(t)/2 - |u|)/(sin t cos t) >=
(w(t0)/2 - U)/(sin t1 cos t1)`; otherwise the bound `0` is trivial.  QED

*Implementation (`c13r_kernel.py`).*  A degree interval `[a,b]` is enclosed by `t0 = 2 atan tau_lo`,
`t1 = 2 atan tau_hi` with rationals `tau_lo <= tan(a/2)`, `tau_hi >= tan(b/2)` (pi from Machin's
formula with bracketing partial sums, sin/cos by alternating Taylor series, outward rounding to
`1e-15`); then `cos t0, sin t0, cos t1, sin t1` are exact rationals.  If `t1 > 45 deg` (only when
`b = 45`) the global bounds `sin t cos t <= 1/2`, `w <= 1.41422` are used.  `TiltSet` splits
`[a,b]` into sub-intervals of width `<= 1/4` degree and uses the minimum of the sub-interval bounds
(every `t` lies in some sub-interval).  The minimum of the affine parts is evaluated through its
exact lower envelope (loop invariant asserted in code: the current line is the steepest line
attaining the minimum, so every steeper line crosses strictly later); `selftest_c13r.py` T1
compares with the direct minimum and T2 compares the bound with exact chords of exact squares.

**Lemma RS (row sums; PROVED; all packings at `L <= V`).**  On every horizontal line `y = c`,
`0 < c < V`: `sum over the squares of tilt > 1/64 rad of ch(c) <= V - N(c)`, where `N(c)` is the
number of A cores (near-axis squares) whose open `y`-range contains `c`.  Same for vertical lines.

*Proof.* The open chords of the seventeen squares on the line are pairwise disjoint and lie in
`(0,V)`.  Each A square counted by `N(c)` has a chord of length `>= 1` (core lemma: every
coordinate line through the core has chord `>= 1` in the A square).  QED
*Relation to LP.*  RS is the length-sum consequence of the line packing LP of c14-hole-placement
(`n` disjoint unit segments fit into `[0,V]` minus the T chords); the floors of LP depend on the
positions of the chords along the line and are not used by the one-dimensional certificates (the
two-dimensional certificate of Section 4 uses positions through inner bodies instead).  The brief's
task 2 is carried out in this sum form on every three-hole row/column profile.

**Lemma TOK-eg (re-derivation of C13-TOK (e), (g); PROVED, used so that RS-CONST, BARRIER and
C2D depend only on the core lemma).**  (e) Core `i` contains the probe `a + ks` for every `a in I`
iff `p_i in [ks, ks+d]` (let `a -> d+` and `a -> s-`); otherwise `p_i` lies in a band `C_k`,
`k <= 2`, and the column index is `k+1` for `a < p_i - ks` and `k` for `a > p_i - ks`.  In every
case the column index `k_i(a)` is nonincreasing in `a`.  (g) At generic `a` the thirteen occupied
cells are all cells minus the holes, so `sum_i k_i(a) = 4(0+1+2+3) - sum K(a) = 24 - sum K(a)`.  If
`K` is constant the sum is constant; a constant sum of nonincreasing functions has constant
summands, so every token has a constant column index, i.e. `p_i in [k_i s, k_i s + d]` by (e).
Transposed for rows and `Lambda`.  QED

**Corollary RS-CONST (PROVED).**  In R-C, if `Lambda` is constant with row profile `m` (types C
and X) then for every `c in C_l`: `sum_T ch_T(c) <= gamma + m_l`.  Symmetrically for constant `K`
(types C and Y) with the column profile.

*Proof.* Lemma TOK-eg (transposed): `Lambda` constant implies every token has a constant row index
`l_i` and `q_i in [l_i s, l_i s + d]`.  So the core's `y`-range
`(q_i, q_i+s)` contains `C_{l_i}` (`q_i <= l_i s + d`, `q_i + s >= (l_i+1)s`) and misses every
other band (`q_i >= l_i s`, `q_i + s <= (l_i+1)s + d`).  Row `l` holds `4 - m_l` tokens (four cells,
tokens in distinct cells, holes are the empty cells).  Hence `N(c) = 4 - m_l` for every `c` in
`C_l` (no genericity needed).  QED

**Relaxation RS(m; B).**  Tilts `t_i in B_i = [a_i,b_i]`, heights `y_i in [w_i/2, V - w_i/2]`
(container), and `sum_i ch_{t_i}(c - y_i) <= gamma + m_l` for every `c in C_l`, `l = 0..3`.  By
RS-CONST the T squares of every R-C packing of type C or X with row profile `m` and tilts in `B`
give a point of `RS(m; B)`; for types C and Y the abscissae give a point of `RS(m'; B)` (the
relaxation is the same in both coordinates).  Reversal `y -> V - y` maps `C_l` onto `C_{3-l}` and
preserves chord lengths, so `RS(m;B)` and `RS(rev m; B)` are empty together; ten profile classes.

**Lemma PW and Lemma MRS (pattern-free; PROVED; no exclusion obtained).**  At every phase
`b in (d,s)` the four lines `b + ls` carry `4 - mult_l(Lambda(b-))` cores, `Lambda(b-)` the left
limit (on `(b - eps, b)` the multiset is constant because there are finitely many breakpoints, and
chord sums are continuous in the line).  Hence `sum_l ceil(sum_T ch_T(b+ls) - gamma)^+ <= 3`
(PW), and the multisets can be chosen with sorted entries nondecreasing in `b` (MRS, C13-TOK (a)).
Exact branch-and-bound (`pwrs_cert.py`, `mrs_cert.py`) finds unrefuted cells at resolution
`2^-12` for the boxes `[18,18.25] x [7,7.25]^3`, `[16,16.25] x [8,8.25]^3`,
`[20,20.25] x [6,6.25]^3`, `[11,11.25]^4`; no exclusion is claimed.  Every constant hard profile is a
special case of MRS, so MRS is nonempty wherever `RS(hard)` is (Section 5 witnesses).  With
finitely many sample phases a breakpoint just below `s` is invisible, so no finite-phase
certificate of this kind can separate a varying `Lambda` from a constant one.

---------------------------------------------------------------------------------------------------
## 2. Band-grid area by hole pattern

`S(T)` denotes the set of band boxes met by `T` in positive area.  `T` has diameter `sqrt2 < s + d`
and band boxes two columns (rows) apart are `s + d` apart, so `S(T)` is a king-clique (inside a
2x2 block of boxes).  `T subset [0,V]^2`, so the periodic grid of the lemmas meets `T` only in
boxes of `G`.

**Theorem NO-ORTH (PROVED from BGA and Lemma HOME; pattern-free).**  In R-C at most three T
squares of tilt `<= 28 deg` have `S(T)` free of orthogonally adjacent boxes.  In particular, if no
T square meets two orthogonally adjacent band boxes, then `t1 > 28 deg`.

*Proof.* A king-clique without orthogonal pair is empty, one box or a diagonal pair.  Lemma HOME
(signed tilt `|t| <= 28`; its hypothesis includes the empty set, so it also shows `S(T) != empty`)
gives a box `B` with `area(T cap B) >= 603/10000`.  BGA with thirteen near-axis squares:
`sum_T area(T cap G) <= 3h^2 = 0.181031...` while `4 * 603/10000 = 0.2412`.  QED

**Lemma BARRIER (PROVED; all patterns).**  If a T square meets `C_k x C_l` and `C_{k+1} x C_l` in
positive area, at most two tokens have constant row index `l`.  Transposed for columns.

*Proof.* Take `P, P'` in `int T` inside the two open boxes.  The segment `PP'` lies in `int T` and
in the strip `R x C_l`.  A token of constant row index `l` has `q in [ls, ls+d]` (Lemma TOK-eg (e)), so
its open core contains `(p, p+s) x C_l`, which the segment avoids; hence `[P_x, P'_x]` misses every
such `(p, p+s)` and lies in one component `Phi` of their complement in `[0,V]`, with
`P_x < (k+1)s` and `P'_x > (k+1)s + d`.  Cores left of `Phi` are disjoint intervals of length `s`
in `[0, P_x]`: at most `k`.  Cores right of `Phi` lie in `[P'_x, V]` of length `< (3-k)s`: at most
`2-k`.  QED

**Corollary (PROVED).**  An R-C packing with `t1 <= 28 deg` has a row with at most two row-constant
tokens or a column with at most two column-constant tokens; for a constant pattern, some row or
some column contains at least two holes.

**Theorem AH-CONST (area-Hall; PROVED + COMPUTED_RIGOROUS from the candidate lemmas BGA-CURVE,
HOME, LINE).**  For a constant pattern with hole cells `H` every token is fixed (Lemma TOK-eg); a
fixed core `(p,p+s) x (q,q+s)` with
`p in [ks, ks+d]`, `q in [ls, ls+d]` contains its band box and meets no other band box, so the
three hole boxes are exactly the uncovered part of `G` and `S(T) subset H`.  For each T square with
tilt in `[a_i,b_i]` choose `Q_i = S(T_i)` (a king-clique of `H`) and the demand
* `Q_i` one box or a diagonal pair, `b_i <= 28`: `603/10000` from one box of `Q_i` (HOME);
* `Q_i` an orthogonal pair: `ML([a_i,b_i])` from `Q_i` (LINE: `S(T)` in one row or column);
* `Q_i` three boxes: `M([a_i,b_i])` from `Q_i` (BGA-CURVE);
* `b_i > 28`: no demand (`Q_i` arbitrary, possibly empty).
Every hole box supplies `h^2` (interiors disjoint).  If no choice satisfies Hall's condition
`sum_{i in S} demand_i <= h^2 |union_{i in S} Q_i|` for all sets `S` of T squares, no packing with
this pattern and these tilts exists (supply-demand criterion = feasibility of the per-box capacity
system).  `ML`, `M` over an interval are the minima over the interval of the certified step
functions (`curve_lb`), so orthants `{t_i <= b_i}` are monotone.

*Classification* (`hall_const.py`, `ah_tables.py`, exact): the 77 D4-orbits of three-hole sets are
H (no two holes orthogonally adjacent) 40; d (domino + cell not king-adjacent to it) 23;
c (domino + cell diagonal to one end) 6; b (straight tromino) 2; a (L-tromino) 6.
* H: every orthant with all `b_i <= 28` is excluded: **t1 > 28 deg** (also NO-ORTH).
* c and d: identical tables (`ah_tables.json`, 201 rows each); all tilts `<= 12.5` excluded; e.g.
  `(t2,t3,t4) <= (12,12,7) => t1 > 13.5`; `(10,7,7) => t1 > 18`; `(7,7,1) => t1 > 20.5`;
  `(4,1,1) => t1 > 26`.
* a and b: the uniform orthants `{all t_i <= b}` are NOT excluded for `b = 11.18, 11.5, 12, 12.5,
  13` (the L-tromino has a triple clique whose demand is the global `M`; the straight tromino
  allows four orthogonal-pair squares); some non-uniform orthants are excluded (e.g.
  `(12, 9, 9, 9)` for both types, `(12, 12, 12, 6)` for b only); these are not tabulated.

---------------------------------------------------------------------------------------------------
## 3. Line-sum certificates and the classification for `t1 <= 12 deg`

**Theorem RS-CERT (COMPUTED_RIGOROUS; `rslp_cert.py`, `batch_rs.py`, `rs_T12.json`,
`replay_rs.py`).**  Let `B12 = [559/50, 12] x [87/10, 12] x [31/5, 12] x [89/100, 12]` (degrees;
T squares by tilt rank).  For every row profile class `m in {0003, 0012, 0021, 0030, 0102, 0201,
1002, 1011}` (and reversals) `B12` is the union of the boxes listed for `m` in `rs_T12.json`
(1, 13, 13, 1, 1, 3, 1, 13 boxes; binary splits; `replay_rs.py` checks inclusion, disjoint
interiors and full volume exactly) and `RS(m; B)` is empty for every listed box.

*Soundness of one certificate.*  The tree splits the product of the four height ranges
`[w_lo/2, V - w_lo/2]` into exact dyadic halves; its leaves cover the product.  A leaf is refuted
by a line `c` strictly inside a band `C_l` (47 interior lines per band) on which the sum of the
Lemma-CHORD lower bounds, with `U_i` the largest distance from `c` to the `i`-th cell, exceeds
`gamma + m_l`; every point of the leaf then violates that line.  Leaves with some pair of
equal-interval squares out of height order are vacuous by relabelling (only used when two tilt
intervals coincide).  Fractions throughout.  Leaf counts per profile: 2660; 825773; 1633586;
113444; 189337; 667147; 8522; 2181291.

**Theorem C13R-T12 (PROVED from C13-AREA-RC, RS-CONST, RS-CERT, AH-CONST).**  Every R-C packing
with `t1 <= 12 deg` satisfies:
1. if `Lambda` is constant (types C, X), its row profile is hard (`0111, 1110, 0120, 0210`);
2. if `K` is constant (types C, Y), its column profile is hard;
3. if the pattern is constant (type C), the holes are three of the four central cells
   `{1,2} x {1,2}` (the central L-tromino; one D4-orbit).

*Proof.* C13-AREA-RC gives `t1 > 11.18`, `t2 > 8.7`, `t3 > 6.2`; also `t4 > 1/64 rad > 0.89 deg`;
so the rank-labelled tilts lie in `B12`.  (1), (2): RS-CERT with RS-CONST.  (3): all tilts are
`<= 12`, so AH-CONST excludes H, c and d (checked on all 77 orbits in `hall_const.py` and
`ah_tables.py`).  A straight
tromino has a 3 in its row or column profile (not hard).  An L-tromino occupies two adjacent rows
with `2 + 1` holes and two adjacent columns likewise; the profiles are hard only for rows `{1,2}` and
columns `{1,2}`.  QED

---------------------------------------------------------------------------------------------------
## 4. The central L-tromino: a two-dimensional relaxation

Let `P` be the constant pattern with holes `(1,1), (1,2), (2,2)` (occupied central cell `(2,1)`;
row profile `0120`, column profile `0210`).  Every image under D4 is handled by symmetry.

**Relaxation R2D(P; B) (necessary, PROVED).**  Four unit squares with signed tilts
`sigma_i t_i`, `t_i in B_i`, centres `(x_i, y_i)`, such that (i) interiors pairwise disjoint;
(ii) no interior meets an occupied band box (each lies in a fixed core, Section 2); (iii) RS rows
with caps `gamma + m_l` and RS columns with caps `gamma + m'_k` (RS-CONST); (iv) container.

**Lemma INNER (PROVED).**  Let `phi in [a,b]` be a rational rotation (`tan(phi/2)` rational),
`TD >= max_{t in [a,b]} |tan(t - phi)|`, `lam = 1/(1+TD)`, `sigma = +-1`.  Then for every
`t in [a,b]`, `R_{sigma phi}(lam Q) subset R_{sigma t} Q`, and for a centre box
`Z = [x0 - rx, x0 + rx] x [y0 - ry, y0 + ry]` the rectangle
`K = (x0,y0) + {u n1 + v n2 : |u| <= lam/2 - rx|n1_x| - ry|n1_y|, |v| <= lam/2 - rx|n2_x| - ry|n2_y|}`
(`n1 = (cos phi, sigma sin phi)`, `n2 = (-sigma sin phi, cos phi)`) lies in every square with centre
in `Z` and tilt in `sigma[a,b]`.
*Proof.* With `Delta = sigma(t - phi)`, a point with coordinates `(alpha, beta)`,
`|alpha|,|beta| <= lam/2`, in the frame of `R_{sigma phi}` has coordinates in the frame of
`R_{sigma t}` bounded by `(lam/2)(|cos Delta| + |sin Delta|) = (lam/2)|cos Delta|(1 + |tan Delta|)
<= (lam/2)(1 + TD) = 1/2`.  `K` is the intersection over `z in Z` of `z + R_{sigma phi}(lam Q)`
(support of `Z` in direction `n` is `rx|n_x| + ry|n_y|`).  `TD` is computed from rational bounds
`tan a >= TA`, `tan b <= TB` as `max((TB - T)/(1 + TB T), (T - TA)/(1 + T TA))`, `T = tan phi`
(both monotone in the argument).  QED

**Theorem C2D (COMPUTED_RIGOROUS; `c2d_prod.py`).**  `R2D(P; [559/50, 12]^4)` is empty.  Hence no
R-C packing has a constant central L-tromino pattern with all four tilts in `[11.18, 12] deg`.

*Certificate.*  Step 1 (`rs_collect.py`): the RS row branch-and-bound for `0120` with the four
squares sorted by height collects all unrefuted leaves at resolution `1/16` (485 leaves; every
RS-feasible sorted height vector lies in one); the same for the columns (`0210`, 485 leaves;
abscissae sorted).  Step 2: every configuration has sorted heights in a Y-leaf, sorted abscissae in
an X-leaf, a permutation `pi` (height rank `j` has abscissa rank `pi(j)`) and signs; for each of the
`485 x 485` leaf pairs a depth-first search over `(pi, sigma)` refutes every partial choice whose new
inner body meets an occupied band box or an earlier inner body in positive area (exact clipping).
Result: 4 504 002 checks, **0** unrefuted tuples (so no refinement was needed); 175 s.
`selftest_c13r.py` T4 checks 1920 exact instances of `K subset T`.

**Diagonal extensions (COMPUTED_RIGOROUS).**  The same certificate gives `R2D(P; [12, 49/4]^4)` and
`R2D(P; [49/4, 25/2]^4)` empty (`c2d_prod_diag_extra.log`: 485 x 485 leaves, 4 381 134 checks,
0 unrefuted, each).

**Corollary DIAG (PROVED from RS-CERT / uniform RS certificates, AH-CONST and C2D).**  For each of
the boxes `D1 = [11.18, 12]^4`, `D2 = [12, 12.25]^4`, `D3 = [12.25, 12.5]^4`: no R-C packing with a
constant hole pattern has all four tilts in that box.  *Proof.* AH-CONST excludes types H, c, d on
the orthant `{t_i <= 12.5}` (`hall_const.py` checks all 77 orbits); the straight trominoes and the
non-central L-trominoes have a non-hard row or column profile, and `RS(m; D_j)` is empty for all
eight non-hard classes (`D1` inside `B12`: RS-CERT; `D2`, `D3`: `rs_uniform_12.log`,
`rs_uniform_1225.log`, all PASS); the central L-tromino is excluded by C2D and its extensions.  QED
(These are statements about the three diagonal boxes only.  A mixed profile such as
`(12.4, 11.5, 11.5, 11.5)` lies in none of them and is not covered; mixed profiles with
`t1 <= 12` lie in `B12` and are reduced by T12 to the central L-tromino, which is covered on all
of `B12` by Theorem C2D-B12.)

**Theorem C2D-B12 (COMPUTED_RIGOROUS; `c2d_gen.py`, log `c2d_gen_centralL_B12.log`, record
`c2d_gen_centralL_B12.json`).**  `R2D(P; B12)` is empty, the squares labelled by tilt rank
(`t1 in [11.18,12]`, `t2 in [8.7,12]`, `t3 in [6.2,12]`, `t4 in [0.89,12]`, no symmetry used).
*Certificate.*  Step 1: RS rows (`0120`) and RS columns (`0210`) with the four labelled tilt
intervals, all unrefuted leaves collected at resolution `1/16`: 11400 Y-leaves and 11400 X-leaves
(labels fixed, so no permutation is needed: square `i` takes the `i`-th cell of each leaf).  Step 2:
a joint depth-first search through the two tries (square by square: height cell, abscissa cell,
sign) with the inner-body tests (each square with its own `TiltRot`): 22 365 624 checks, 5952
complete tuples unrefuted.  Step 3: every one of the 5952 tuples refined by exact bisection until
refuted (by RS rows/columns on the sub-cells, band boxes or pairs): 62 762 refinement nodes, none
reached the minimal width `2^-11`.  Result `PASS`, 2278 s.

**Corollary T12-C (PROVED from T12 (3) and C2D-B12; CONDITIONAL on the candidates used by T12).**
No R-C packing with `t1 <= 12 deg` has a constant hole pattern: at least one of `K`, `Lambda`
varies.

---------------------------------------------------------------------------------------------------
## 5. Witnesses and the information each relaxation lacks

**W-RS (exact; `rs_witness.py`, `rs_witnesses.json`).**  For each hard profile, four unit squares
with rotation `tan(t/2) = 1/10` (`t = 11.42 deg`, inside `(11.18, 12)`) and rational heights satisfy
`RS(m)` on the whole CLOSED bands with minimal slack `> 0.1013` (chord sums are piecewise linear
with breaks at vertex heights; every break and both band ends are checked).  Heights:
`0111`: 3.2093, 1.4630, 2.3358, 3.5527; `1110`: 0.8891, 1.4663, 2.3397, 3.2129;
`0120`: 1.4619, 2.3349, 2.5933, 3.2121; `0210`: 1.7893, 1.4624, 2.3400, 3.2127.
So Theorem T12 is sharp at the level of row sums: the hard profiles cannot be removed by RS.
*Lost information:* the pairing of heights with abscissae (two-dimensional disjointness), the
cores and their positions, and the line-packing floors (only sums are used).  For the constant
central L-tromino, restoring the pairing and the occupied band boxes (R2D) already excludes it on
all of `B12` (Theorems C2D, C2D-B12).  For X and Y patterns the other coordinate direction has a varying
multiset and only the pattern-free MRS applies (nonempty).

**W-H (exact, level A; `witness_H_levelA.json`, `w2d_check.py`).**  HOME-class pattern holes
`(0,0), (1,1), (2,2)`: four squares with centres (16643/5000, 2081/625), (9571/10000, 481/625),
(14823/10000, 107/50), (24851/10000, 24621/10000) and half-angle tangents 183/500, 61/500, 4/125,
3/200 with signs -, -, +, + (unsigned tilts 40.21, 13.91, 3.67, 1.72 deg) are pairwise
interior-disjoint, inside `[0,V]^2` and avoid all thirteen occupied band boxes (exact).  The tilt
profile is not excluded by any certified R-C criterion: uniform area `sum M <= 0 + 0.4 + 0.97 +
0.97 < 3`; edge-weighted area `<= 1.51 < 3`; FC1 cost `4.4770 < V`; T16 needs `t2 <= 3.1`;
T15NU needs `ell(t3) > V/5` but `ell(3.67 deg) = 0.93428 < 0.93512`; NUFF1 needs
`2 + 1/w(t4) + 1/w(t1) + 1/w(t2) > V` but the left side is `4.5066`; M1+ holds.  So the area
results (BGA, AH-CONST, NO-ORTH) cannot exclude the HOME class beyond `t1 > 28`.
*Lost information:* this configuration violates the footprint labels (full-band row sums) by
`0.0199` and the full RS by `0.0326`.  HEURISTIC: a float search with RS on closed bands reaches
residual penalty `1.7e-5` but not `0`; the hider next to the full row/column is the `eps`
phenomenon of TIP-45 (`eps = sqrt2 - gamma - d ~ 1.36e-5`), so whether R2D excludes the HOME class
for `t1 > 28` is an `eps`-level question that this worker does not decide.

**Level W (HEURISTIC).**  Adding the thirteen actual cores (side `s`, positions in their cells) and
the anchored line packing (every core chord extends to a unit A-chord) to the central L-tromino
search (`flt_witness_W.py`, `flt_witness_W2.py`) leaves positive residual penalty (`0.027`); with
labels only instead of RS the four squares fit (penalty `0`, `flt_centralL.py`).

---------------------------------------------------------------------------------------------------
## 6. What remains of R-C after this work

At `t1 <= 12`: patterns of type XY (both multisets vary), patterns of type X with a hard row profile
and of type Y with a hard column profile; constant patterns are excluded (Corollary T12-C).  At `t1 > 12`: the residual of C13 minus the
AH-CONST orthants for constant patterns of types H (`t1 > 28` needed), c, d; the uniform RS boxes of
Section 7 give further pattern-specific exclusions (not a region theorem).
Negative controls: E1 at `U` and Team B's rational E1 at `V` satisfy Lemma RS (min slack 0.0748)
and Lemma PW in its general form `<= 16 - N` (`N = 10`, maximal need 6: tight), `controls_c13r.py`.
E1 has ten near-axis squares, so it is not an R-C packing and the R-C specialisations do not apply.

---------------------------------------------------------------------------------------------------
## 7. Uniform-box data (the entries `th = 12, 12.25` are used by Corollary DIAG; the rest is information)

Uniform boxes `[th, th + 1/4]^4` certified empty by `rslp_cert.py` (all four tilts in the box):
`0003`: 11, 12, 12.25, 13, 14; `1002`: 11, 12, 12.25, 13, 14; `0030`: 11, 12, 12.25, 13;
`0012, 0021, 0102, 0201`: 11, 12, 12.25; `1011`: 11, 12, 12.25 (13, 14 not recorded).
Unrefuted (likely feasible) at `th = 13` for `0012, 0021, 0102, 0201`, at 14 for `0030`; hard
profiles unrefuted from 11 on.  Replay:
`python3 rslp_cert.py m0,m1,m2,m3 a:b,a:b,a:b,a:b 48 13 400000` (logs `rs_uniform_12.log`,
`rs_uniform_1225.log` for `th = 12, 12.25`; the other entries were produced during discovery with the
same program and are reported for information).

---------------------------------------------------------------------------------------------------
## 8. Vulnerable steps (for the adversary)

1. RS-CONST: `Lambda` constant implies every token row-constant (Lemma TOK-eg, transposed) and the
   core covers exactly its own band row; `N(c) = 4 - m_l` on the whole open band.
2. Lemma CHORD enclosure directions: `tau_lo <= tan(a/2)`, `tau_hi >= tan(b/2)`; monotonicity on
   `[0,45]`; the `b = 45` clamp; the lower-envelope loop of `TiltSet`.
3. RS certificate: cell distances `U_i`, strict inequality, interior lines, the vacuous-order
   rule (identical intervals only), coverage of `B12` (replay_rs.py), the labelling by tilt rank.
4. AH-CONST: fixed cores meet only their own band box; HOME's empty-set case; LINE applies to
   an exact orthogonal pair; Hall's condition as the exact feasibility criterion; orthant monotonicity.
5. BARRIER: counting cores left/right of the component.
6. C2D: completeness of the leaf collection (only refuted or vacuous cells are discarded), the
   permutation/sign enumeration, Lemma INNER (TD from rational tan bounds; erosion), exact clipping.
   C2D-B12: labels by tilt rank (no vacuous rule: `cls = range(4)`), the joint trie search reaching
   every (Y-leaf, X-leaf, signs) combination, refinement re-checking RS on sub-cells, per-square
   `TiltRot` for the wide intervals (e.g. `t4 in [0.89, 12]`: `TD ~ tan 5.6 deg`).
7. T12 proof: the region `B12` from C13-AREA-RC; types b and a disposed of by profiles.
