# A-JX: joint budgets plus full-square insets — definitions, proofs, coverage

Worker `joint-x-decide`, Team A run 20260923-01. Inputs read at commit `70ac1e4`
(unchanged in the worktree). Nothing here is a packing; nothing changes the
certified global bound 4.5625; G stays open (section 9).

Direction convention: every statement below is of the form
"actual admissible packing in the class ⟹ condition". A relaxation witness is
never a packing. An infeasible relaxation excludes the class only through that
implication.

## 0. Setting, conventions, dependencies

Constants (exact): `V = 11689/2500`, `gamma = V-4 = 1689/2500`, `s = 3937/4000`,
`d = V-4s = 3693/5000`, `D = s+d`, `h = s-d`, `I = (d,s)`, bands `C_k = (ks+d,(k+1)s)`
(open), windows `H_m = [m, m+gamma]` (closed), `iota = (1-s)/2 = 63/8000`,
`sigma_0 = 1-d/64`, `delta_0 = sigma_0 - s = 1347/320000 > 0`.
Alternate scale `s' = 12303/12500` (same `V`, `gamma`): `iota' = 197/25000`,
`delta_0' = 27/6400`.

Fifteen-core class: admissible packings of seventeen unit squares in `[0,L]^2`,
`L <= V` (enlarged to `[0,V]^2`), at least fifteen of which have unsigned tilt
`<= 1/64`. Squares are closed, interiors pairwise disjoint, boundary contact
allowed. Chords are OPEN interior chords; a supporting edge line has an empty
chord. The two remaining squares are `Q_1, Q_2` (centres `z_j = (x_j,y_j)`,
orientation `theta_j`, unsigned tilt `t_j`, `w_j = cos t_j + sin t_j`,
`f_j = w_j - gamma (w_j^2 - 1)`), with fat intervals `A_j = (x_j - f_j/2, x_j + f_j/2)`
(vertical chords `> gamma`) and `A'_j` (horizontal chords `> gamma`).

Dependencies, named explicitly:

| id | statement used | status |
|---|---|---|
| A1 | cor:packing (TOKEN_STRUCTURE.tex): cores of side `s`, missing row `r` constant after transposition, full-row cores `p in [ks, ks+d]`, `q in [ls, ls+d]`, row-`r` cores `q in [rs, rs+d]`, probe rule with `kappa` nondecreasing | audited (TKPG) |
| A2 | lem:gaps with the repair `E ⊂ [0,L]`, cor:pin; chords `>= 1` on lines through an open core | audited (TKPG) |
| A3 | TA1 proof / cor:unique: `A_j` meets exactly one band `C_{k_j}`, `kappa = k_j` on `T_j = (A_j ∩ C_{k_j}) - k_j s`; `A'_j` meets `C_r` only and `A'_j ⊂ [rs, (r+1)s+d]` | audited (TA1) |
| A4 | family C's relaxation `R` is derivable from A1-A3 (xaudit-C §1) | audited SOUND |
| A5 | family C type reduction T1 (component length argument) | audited PROVED (xaudit-C C-T) |
| S  | TEAM-A-R01-STRUCT Lemma W1-W5 (re-derived below as used) | CANDIDATE — every X-mode result is CONDITIONAL on it |

NOT used: SC1 in X-mode (no `F <= D` filter; R-mode uses SC1 only for 920 LP-open
leaves lying entirely in `F > D`), RP3, RP4, MP6, MP7, TEAM-A-R01-RP4O1, Corollary K,
STRUCT's case list for Prop G.

## 1. Lemma W as used (own re-derivation; CONDITIONAL on S)

**W1.** Near-axis square with core `(p,p+s)x(q,q+s)`: `p >= (w-s)/2 >= iota`,
`p + s <= V - iota`; same for `q`. *Proof.* `c_x - w/2 >= 0` and `p = c_x - s/2`, `w >= 1`.

**W2.** Two near-axis squares with disjoint interiors and `|Δc_y| <= d` have
`|Δc_x| >= sigma_0`. *Proof.* A separating axis parallel to an edge normal `n`
of one square gives `|n·Δc| >= 1/2 + (|cos φ|+|sin φ|)/2 >= 1`. If
`n = ±(cos θ, sin θ)`, `|θ| <= 1/64`: `1 <= |Δc_x| + d sin(1/64)` so
`|Δc_x| >= 1 - d/64`. If `n = ±(-sin θ, cos θ)`: `1 <= d + |Δc_x|/64`, so
`|Δc_x| >= 64(1-d) > 16 > V`, impossible. ∎

**W3.** For every full row `l` and column `k`: `P^-_k := ks + iota + k delta_0 <= p_{k,l}
<= P^+_k := ks + d - iota - (3-k) delta_0`; all three full-row column-`k` cores
contain `G_k := (P^+_k, P^-_k + s)`. *Proof.* Same row: `|Δq| <= d`, so W2 gives
consecutive `p` gaps `>= sigma_0`; chain from W1 at both walls. ∎

**W4.** Row-`r` cores ordered `p^(1) < p^(2) < p^(3)` (their `y`-ranges all contain
`C_r`, so disjoint interiors force disjoint `x`-ranges). (i) At a generic phase `a`,
core `i` contains the probe `k_i(a) s + a`, `k_i(a)` = the `i`-th smallest element of
`{0,1,2,3} \ {kappa(a)}` (disjoint intervals, ordered probes). (ii) Closure over
generic phases of a `kappa`-piece `(lo, hi)` on which core `i` has constant index `k`:
`p^(i) <= ks + lo`, `p^(i) + s >= ks + hi`. (iii) W1/W2: `p^(1) >= iota`,
`p^(i+1) - p^(i) >= sigma_0`, `p^(3) <= V - s - iota`; hence
`p^(i) >= iota + (i-1) sigma_0 = (i-1)s + iota + (i-1) delta_0` and
`p^(i) <= V - s - iota - (3-i) sigma_0 = is + d - iota - (3-i) delta_0`.

**Pin (from W4(ii)).** If core `i` has index `k+1` on a piece `(lo, b)` and index `k`
on the next piece `(b, hi)`, then `p^(i) = ks + b` (from `p^(i)+s >= (k+1)s + b` and
`p^(i) <= ks + b`), so core `i` is `(ks + b, (k+1)s + b)`.

**W5.** For full rows `l` below `r` (chain from the bottom wall, unbroken since `r`
is the only missing row): `q_{k,l} >= ls + iota + l delta_0`; for full rows above
`r`: `q_{k,l} <= ls + d - iota - (3-l) delta_0`. *Proof.* Same column, consecutive
full rows: both `p` in `[ks, ks+d]`, so `|Δc_x| <= d` and W2 (transposed) gives
`|Δq| >= sigma_0`; W1 at the walls. ∎

**X-lines (Theorem X (1),(3),(4) as used).** Let `x` be a point such that the three
full-row cores of some column `k` and one row-`r` core all contain `x` in their open
`x`-ranges. The vertical line at `x` meets four distinct near-axis squares in open
chords of length `>= 1` (A2), pairwise disjoint and disjoint from the open chords of
`Q_1, Q_2`. Hence (lem:gaps) each chord of `Q_j` on this line lies in one closed
window `H_m`, and the two chords of `Q_1, Q_2` have total length `<= V - 4 = gamma`;
in particular `A_j` does not contain `x`. `X_4` denotes the set of such `x`
guaranteed by W3/W4 for the given `(r, kappa)`. Horizontally, `Y_4` is the set of `y`
contained in the `y`-ranges of all four cores of one full row (guaranteed by W5).

## 2. Proposition G — independent proof (CONDITIONAL on W1-W4)

**Proposition G'.** Fix `k in {1,2,3}`.
(a) If `kappa(s^-) >= k`, then `X_4 ⊇ (ks, ks + iota + (k-1) delta_0) ⊇ (ks, ks + iota)`.
(b) If `kappa(s^-) <= k-1`, then `X_4 ⊇ (ks + d - iota - (3-k) delta_0, ks + d) ⊇ (ks + d - iota, ks + d)`.
Hence in every case `X_4` contains an end interval of length `>= iota` of the gap
`[ks, ks+d]`, every component of `[0,V] \ X_4` inside a gap has length `<= d - iota`,
and no fat interval lies in a gap (margin `f - (d - iota) >= (sqrt2 - gamma - d) + iota > iota`).

*Proof.* (a) Let `(lo, s)` be the last `kappa`-piece. Since `kappa > k-1` there, the
elements `0..k-1` of `{0..3} \ {kappa}` are all present, so core `k` has index `k-1`
on `(lo, s)`. W4(ii): `p^(k) <= (k-1)s + lo < ks`. W4(iii):
`p^(k) + s >= ks + iota + (k-1) delta_0`. So core `k` contains
`(ks, ks + iota + (k-1) delta_0)`. W3: `G_{k-1} = (P^+_{k-1}, ks + iota + (k-1)delta_0)`
with `P^+_{k-1} < ks`; so the three full-row column-`(k-1)` cores contain this interval
too. Hence it lies in `X_4`.
(b) `kappa` is nondecreasing, so `kappa <= k-1` everywhere; let `(d, hi)` be the first
piece. The elements `< k` of `{0..3} \ {kappa}` number `k-1`, so core `k` has index
`k` on `(d, hi)`. W4(ii): `p^(k) + s >= ks + hi > ks + d`. W4(iii):
`p^(k) <= 3s + d - iota - (3-k) sigma_0 = ks + d - iota - (3-k) delta_0`. W3:
`G_k = (ks + d - iota - (3-k) delta_0, ...)` with right end `P^-_k + s > ks + d`. ∎

Neither Corollary K nor STRUCT's case list is used. The two cases are exhaustive.
Comparison with STRUCT §3: same conclusion; G' also identifies WHICH end is covered
(`kappa(s^-) >= k` versus `<= k-1`), and the covered length is
`iota + (k-1) delta_0` resp. `iota + (3-k) delta_0`. I found no failing case (the
recursion code in `jx_geom.py` agrees: `jx_propG.py` re-checks G' exactly on every
admissible breakpoint triple of a rational grid — a consistency check, not the proof).

**Remark (typing without `gamma + d < sqrt2`).** G' gives the type reduction from W
alone: a fat interval (length `>= sqrt2 - gamma`) can neither lie in a gap
component (length `<= d - iota < sqrt2 - gamma` at both scales `s` and `s'`) nor meet
two bands (the gap between them contains a point of `X_4`). This is why the typed
class list of section 3 remains complete at `s'` in X-mode, whereas family C's `R`
has an untyped exact witness at `s'`.

## 3. Types, components and their adjacent full sets

**3.1 Segment lemma (A5).** `{kappa = k_j}` is an interval containing `T_j`. If it were
`(a_k, a_{k+1})` with `d < a_k`, `a_{k+1} < s`, the probes just below `ks + a_k` and just
above `ks + a_{k+1}` are full (R: chord `<= gamma`), so `A_j ⊂ [ks + a_k, ks + a_{k+1}]`,
length `< h < d < sqrt2 - gamma <= f_j`, contradiction. So `{kappa = k_j}` is
`(d, b)` (initial), `(b, s)` (final) or `I`.

**3.2 Boundary columns.** If `k_j = 0` then `kappa == 0`. Otherwise `kappa = 0` exactly on
`(d, b)`, `b < s`, the probes `ks + a`, `a in (b, s)`, of column 0 are full and
`A_j ⊂ [0, b]`; with `x_j >= w_j/2`: `(w_j + f_j)/2 <= b < s < 1`, but
`w + f = 2w - gamma(w^2-1) >= 2` on `[1, sqrt2]` (concave, endpoint values `2` and
`2 sqrt2 - gamma > 2`). Mirror for `k_j = 3`.

**3.3 Type list.** Relabel so `k_1 <= k_2`.
* `k_1 < k_2`: `{kappa = k_1}` is initial and `{kappa = k_2}` final; by 3.2
  `k_1 >= 1`, `k_2 <= 2`; so `kappa = 1` on `(d, b)`, `2` on `(b, s)`: type **SW**.
* `k_1 = k_2 = k`: **Ck const** (`kappa == k`, `k = 0..3`), **Cki** (`kappa = k` on
  `(d, b)`, `kappa > k` after, `k in {1,2}`), **Ckf** (`kappa = k` on `(b, s)`,
  `kappa < k` before, `k in {1,2}`).
Nine column types, times `r in {0,1,2,3}`: 36 classes. Corollary K is not needed:
a skipped value never changes the cores used below (checked in 3.4). Consequently no
class "vanishes" by Corollary K in this formulation: the `kappa` functions that K
excludes (skips, jumps closer than `delta_0`) are merged into Cki/Ckf/SW, whose
component bounds hold for them too; K could only shrink the admissible range of `b`,
which the tiling does not need. (The exact evaluator `jx_geom.evaluate_RX` does include
K's atoms, W4 feasibility `L_i <= U_i`, `X_3` budgets `<= gamma + 1`, `X_4`/`Y_4` windows
and sums, and the row-`r` sum `<= gamma + 1`: it is the full `R ∧ X` used for the controls.)

**3.4 Components (X-mode).** With `E_L(k) := ks + iota + (k-1) delta_0` (`k >= 1`) and
`E_R(k) := (k+1)s + d - iota - (2-k) delta_0` (`k <= 2`):

| type | component of `A_j` | left adjacent part of `X_4` | right adjacent part of `X_4` |
|---|---|---|---|
| Ck const | `[E_L(k), E_R(k)]` (wall at `0` for `k=0`, at `V` for `k=3`) | `((k-1)s+d, E_L(k))` | `(E_R(k), (k+2)s)` |
| Cki | `[E_L(k), ks + b]` | `((k-1)s+d, E_L(k))` | `(ks + b, (k+1)s)` |
| Ckf | `[ks + b, E_R(k)]` | `(max((k-1)s+b, P^+_k), ks + b)` | `(E_R(k), (k+2)s)` |
| SW | `Q_1: [E_L(1), s+b]`, `Q_2: [2s+b, E_R(2)]` | as C1i / C2f | as C1i / C2f |

*Proofs.* Left end, `kappa >= k` everywhere (const, Cki, SW-`Q_1`): core `k` has
constant index `k-1` (all of `0..k-1` present), so W4(ii) `p^(k) <= (k-1)s + d`,
`p^(k) + s >= ks`, and W4(iii) `p^(k) >= (k-1)s + iota + (k-1) delta_0`; core `k`
contains `((k-1)s + d, E_L(k))`; so does `G_{k-1}` (its right end is exactly `E_L(k)`,
its left end `P^+_{k-1} < (k-1)s + d`).
Right end, `kappa <= k` everywhere (const, Ckf, SW-`Q_2`): core `k+1` has constant index
`k+1`, W4(ii) `p^(k+1) + s >= (k+2)s`, W4(iii) `p^(k+1) <= E_R(k)`; `G_{k+1}` has left end
exactly `E_R(k)` and right end `> (k+2)s`.
Right end of Cki (and SW-`Q_1`): core `k+1` has index `k+1` on the `kappa = k` piece
`(d, b)` and index `k` on the next piece (value `> k`, whatever it is — a skip changes
nothing); Pin gives core `k+1 = (ks + b, (k+1)s + b)`; `G_k ⊇ (ks + b, (k+1)s)` since
`P^+_k < ks + d < ks + b`.
Left end of Ckf (and SW-`Q_2`): core `k` has index `k` on the previous piece (value
`< k`) and `k-1` on `(b, s)`; Pin gives core `k = ((k-1)s + b, ks + b)`; `G_k` has left
end `P^+_k < ks + b`.
Containment: `A_j` contains `ks + a` for some `a in T_j ⊂ {kappa = k}`, a point strictly
between the two ends; `A_j` is an interval disjoint from `X_4`, which contains open
intervals abutting both ends from outside; hence `A_j ⊂ [left end, right end]`. ∎

Rows (W5, `r` fixed): `A'_j ⊂ [E_L(r), E_R(r)]` (wall at `0` if `r = 0`, at `V` if `r = 3`),
with `Y_4 ⊇ ((r-1)s + d, E_L(r))` and `Y_4 ⊇ (E_R(r), (r+2)s)` (the chains below and
above row `r` are unbroken). Same numbers as the columns.

**3.5 R-mode components (no STRUCT).** Family C's `R` alone gives the same table with
`iota = delta_0 = 0`: Ck const `[ks, (k+1)s + d]`, Cki `[ks, ks + b]`, Ckf `[ks + b, (k+1)s + d]`,
rows `[rs, (r+1)s + d]`; the adjacent full sets are full pieces of `R`
(`C_{k-1}` when `kappa >= k`; `(ks + b, (k+1)s)` when `kappa != k` on `(b, s)`; etc.).
Every step uses only A1-A5.

## 4. The linear relaxation on a tilt box

Tilt parametrisation: `theta_j = sigma_j t_j`, `t_j in [0, pi/4]`, `m_j = tan(t_j/2) in
[0, sqrt2 - 1] ⊂ [0, MMAX]`, `MMAX = 41422/100000`. `c = (1-m^2)/(1+m^2)`,
`a = 2m/(1+m^2)`, frame `u = (c, sigma a)`, `v = (-sigma a, c)`. Values of `m` in
`(sqrt2-1, MMAX]` describe tilts slightly above 45 degrees; all formulas below hold
for every `t in [0, pi/2)` (over-coverage is harmless).

**4.1 Enclosures on `m in [m0, m1]`.** `c` decreasing, `a` increasing (on `[0,1]`);
`w = (1+2m-m^2)/(1+m^2)` with `w' = 2(1-2m-m^2)/(1+m^2)^2`, unimodal with maximum
`sqrt2` at `m = sqrt2-1`: `w_lo = min(w(m0), w(m1))`, `w_hi = w(m1)` if `m1 <= 4142/10000`
else `141421357/10^8`; `f` is decreasing in `w` (`f'(w) = 1 - 2 gamma w < 0`):
`f in [f(w_hi), f(w_lo)]`; `K := a c = (w^2-1)/2 in [(w_lo^2-1)/2, (w_hi^2-1)/2]`.
(Correction to the inherited run-01 code: it used `w_lo = w(m0)`, false on boxes that
straddle `sqrt2 - 1`.)

**4.2 Rows (each: actual packing in the class ⟹ inequality).** Sides of square `j`:
`L, R` (column component ends `X_L, X_R`, each a constant, `off + b` with the jump `b`,
or a wall) and `B, T` (row component ends).
* `cont` container: `x - w/2 >= 0`, `x + w/2 <= V`, same in `y`. (Admissibility.)
* `fat`: `x - f/2 >= X_L`, `x + f/2 <= X_R` (non-wall sides), same in `y`. (Section 3.)
* side disjunction, for each non-wall side, e.g. `L`: either `np`: `x - w/2 >= X_L`,
  or, for some `m in {0..4}`, `pe`: `x - w/2 <= X_L` and `pw`: the points `(X_L, m)` and
  `(X_L, m + gamma)` lie on or beyond the supporting lines of the lower and upper
  edges adjacent to the leftmost vertex (`n·(P - z) >= 1/2` for the respective outward
  unit normals `n`). *Proof.* If `x - w/2 < X_L` (strict poke), `fat` gives poke
  `p = X_L - (x - w/2) <= (w-f)/2 = gamma K < min(a, c)`, so the line `x = X_L` crosses
  exactly the two edges at the leftmost vertex and the chord there is
  `(ℓ_lo(X_L), ℓ_hi(X_L))`, of length `p/K`. Points `x' < X_L` close to `X_L` lie in the
  adjacent full set (section 3), where the chord lies in one window (X-lines); windows
  are closed and pairwise separated, the chord moves continuously, so the limit chord
  at `X_L` lies in one `H_m`, i.e. `m <= ℓ_lo(X_L)` and `ℓ_hi(X_L) <= m + gamma`, which are
  exactly the two `pw` rows. Otherwise `np` holds. The five windows `H_0..H_4` are all
  windows of lem:gaps. Same for `R`, `B`, `T` (for `B/T` the chord is horizontal and the
  edges are ordered left/right).
* `psum` for a non-wall side shared by both squares (same component end, same `b`):
  `p_1 K_2 + p_2 K_1 <= gamma K_1 K_2`, `p_j` the signed poke. *Proof.* If both pokes are
  strict, near the end both chords lie on the same full line with four near-axis chords
  `>= 1`, so `p_1/K_1 + p_2/K_2 <= gamma`; multiply by `K_1 K_2 >= 0`. If `p_j <= 0`, its
  term is `<= 0` and the other term is `<= gamma K_1 K_2` because a single chord in a
  window has length `<= gamma`; `K_j = 0` forces `p_j <= 0` by `fat`.
* `sat` disjunction (8 options): `sigma n·(z_2 - z_1) >= 1/2 + (|n·u_o| + |n·v_o|)/2` for
  an edge normal `n in {u_1, v_1, u_2, v_2}`, sign `sigma = ±1` (separating axis theorem
  for convex polygons with disjoint interiors; touching allowed).
The rows depend on `b` only through `X_L, X_R` (`b in [d, s]`).

**4.3 Linearisation (direction proved).** Variables `z = (x_1, y_1, x_2, y_2[, b])`
range over the box `Z` given by `fat` with `f >= f_lo` (and `b in [d,s]`); centre `z_c`,
`delta = z - z_c`. Each row is written `sum_i c_i(theta) delta_i <= rho(theta)` with
`c_i(theta)` in an interval `C_i` and `rho(theta)` in `R` (interval arithmetic on the
enclosures of 4.1; valid because interval arithmetic encloses ranges). It is relaxed to
`sum_i mid(C_i) delta_i <= R_hi + sum_i rad(C_i) max|delta_i|`, which is implied by the
exact row for every parameter in the box and every `delta in Z - z_c`.

**4.4 Certificates.** For a tilt-box pair the case tree branches on a disjunction
(listing ALL its options) until every leaf LP is infeasible; each leaf carries
multipliers `y >= 0` on its active rows. The independent check (`jx_verify.py`) does
not trust the linearisation: with its own interval rows it verifies
`min_{delta in Z - z_c, c_j in sum_i y_i C_ij} sum_j c_j delta_j > (sum_i y_i R_i)_hi`,
which contradicts `sum_i y_i (row_i)` for every actual configuration. A complete tree
of such leaves proves: no configuration of the class with tilts in the box satisfies
the rows, hence no packing. Degenerate case: if the variable box `Z` itself is empty
(e.g. a nearly axis-parallel square, `f_lo > s`, in a component of length `<= s`), the
`fat` rows alone are contradictory (`X_L,min + f_lo/2 > X_R,max - f_lo/2`); the verifier
recognises this directly ("empty box") instead of evaluating a Farkas sum on an empty box.

**4.5 Coverage.** Per class and sign pair, the initial `8 x 8` grid of `m`-cells is
refined by quadrisection; the verifier checks that the leaves of every initial cell
pair form a complete quadtree. For the 32 same-component classes (all but SW) only
cell pairs with `(sigma_1, i_1) <= (sigma_2, i_2)` are processed: the class is invariant
under relabelling `Q_1 <-> Q_2`, and the relabelled packing has its tilts in the mirror
cell pair. SW is processed on the full grid.

## 5. Results (replay and counts in REPORT.md)

* **JX (X-mode, CONDITIONAL on S = STRUCT W1-W5), COMPUTED_RIGOROUS certificates:** all 36 classes, whole tilt domain,
  no `F <= D` filter, depth <= 6: 20,844 leaf box pairs (128 of them empty-box leaves in SW), 755,924 Farkas leaves, 0 open; `jx_verify.py` PASS.
  Hence (conditional on S, and on the proofs of sections 1-4) **no packing of the fifteen-core class exists at
  `L <= V`**, in both regimes `F <= D` and `F > D`.
* **Same at `s'`** (conditional on S): 36/36 classes closed, `VERIFY PASS`. `R ∧ X` is infeasible at `s'` too.
* **JR (R-mode, depends only on A1-A5 and, for LP-open leaves in `F > D`, on SC1):** all 36 classes verified
  (`--sc1`): 60,358 LP-infeasible leaf pairs, 2,494,612 Farkas leaves, 920 LP-open leaves all entirely in `F > D`.
  The R-mode LP leaves thin slivers open where one remaining square is essentially axis-parallel (`m <= 2e-4`) and
  `F > D`; refinement to depth 9 does not remove them (degenerate poke-sum rows as `K -> 0`); SC1 covers them. So the
  fifteen-core class is excluded WITHOUT STRUCT as well (pending audit).

## 6. Controls
See REPORT.md: s' witness accepted by the R-mode LP (class Q_1 column 1, Q_2 in the gap
`[3s', 3s'+d']`); PAIR-WITNESS rejected by the R-mode LP through exactly the poke-sum
row at `y = 3s` (its unique violated R atom is the row-`C_2` sum at `y -> 3s`); random
per-row soundness test; E1 outside the class (10 near-axis squares).

## 7. Why no eps-level boxes are needed

Family C's near-misses (N1, NCORE_r1, gap-hiding at 45 degrees) have a fat interval
inside a gap or meeting two bands: they are UNTYPED. The type reduction (section 3.1,
A3) removes them exactly, through the closed-form inequality `f >= sqrt2 - gamma > d`,
before any LP is solved; no box ever has to resolve `eps = sqrt2 - gamma - d`. Inside
the typed classes family C's own heuristic infimum was `3.1e-2`. The `eps` barrier is a
property of excess-minimisation over untyped configurations, not of the typed
decision problem. At scale `s'` the typing of `R` fails (the exact `R` witness is
untyped) — which is precisely why `R` distinguishes `s` from `s'`; under STRUCT the
typing survives at `s'` (Prop G', remark).

## 8. What `R ∧ X` and the LP forget

The LP keeps only: container, fat containment in the component, the chord at each
crossed component end inside a window, poke sums at shared ends, separation of
`Q_1, Q_2`. It forgets chord budgets in the interiors of full sets, the row-`r` sum
`<= gamma + 1`, `X_3` budgets, every relation between the fifteen near-axis squares
beyond W1-W5, their full extents, and all squares' mutual positions except through
the component ends. Infeasibility of this weaker system is therefore a stronger
statement than infeasibility of `R ∧ X`.

## 9. Remaining gap

Everything outside the fifteen-core class (at most fourteen tilts `<= 1/64`,
e.g. E1 with ten), and the final Lean objective. G remains unresolved.
