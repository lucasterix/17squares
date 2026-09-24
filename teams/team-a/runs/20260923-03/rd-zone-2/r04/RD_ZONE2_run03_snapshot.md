# RD_ZONE2 — the area/zone route past 9 degrees (Team A, run 20260923-03, worker rd-zone-2)

Status of this file: final for this run (worker report: REPORT.txt). Labels: PROVED, COMPUTED_RIGOROUS
(finite exact computation with a written soundness argument), HEURISTIC (floating point discovery,
never evidence), CONDITIONAL (names its dependency).

Inputs (read-only): `teams/team-a/runs/20260923-01/rd-area/` at commit `061367e` (RD_AREA.txt:
Theorem WB, Lemma CH, Lemma Z, Lemma C, Theorem ZC; TEAM-A-R03-RD-ZONE / -RD-EMPTY / -RD-EXT,
adversary-SOUND in `xaudit-rd-area/`, not master-accepted). Team B CM9X at `5ad22aa`.
Nothing here depends on CM9, RP3/RP4, MP6/MP7, STRUCT, RP4O1, FC1, BGA or C13-AREA.

## 0. Results at a glance

- **Theorem PC (PROVED).** The zone count has an exact POINTWISE form: at every probe phase the nine
  zone squares must jointly miss the probe lattice (Section 2); in phase coordinates each zone square
  contributes a "pinwheel" (a tilted hole of side `s w(t) - 1` plus thin double-cover strips) and the
  pinwheels must sum to `>= 1` on the band cell (Section 3). Theorem ZC is its one-weight relaxation.
- **Z95 (COMPUTED_RIGOROUS).** No packing with `L <= V` has all unsigned tilts `<= 9.5` deg (RD-EXT had 9).
- **Count-refined (per k = number of tilts > 1/64 rad).** `k <= 3`: some tilt `> 17.46` deg (Theorem K3,
  PROVED, corner phases + hole lemma); `k <= 4`: `> 12.5`; `k <= 5`: `> 11.18`; `k <= 6`: `> 10.4`;
  `k <= 7`: `> 10`; `k <= 8`: `> 9.75` (Theorem KW + exact certificates). R-B' lower edge 11.18 -> 17.46,
  R-C' 11.18 -> 12.5, R-E' k = 5..8 raised (Section 7).
- **Exact obstructions (Section 8).** (a) Theorem PC is satisfiable at 10.25 deg (exact C4-symmetric
  witness): no refinement of the zone count built from probe counts alone can pass 10.25 deg for all k;
  the all-k milestones 10 (not certified), 11.05 and 11.18 are not reached. (b) R45: an unrestricted
  exceptional square defeats every count-refined statement of this route.
- **CM9X.** All six CM9X witnesses violate Theorem WB with the uniform weight; the area route rests on a
  point capacity that line capacities do not imply (Section 8.4).
- E1 is outside every statement; G is unresolved.

## 1. Setting (as in RD_AREA.txt)

Packing: 17 closed unit squares `Q_i = c_i + R_{theta_i} Q0`, `Q0 = [-1/2,1/2]^2`, in `[0,L]^2`,
`L <= V = 11689/2500`, pairwise disjoint interiors, boundary contact allowed. Unsigned tilt
`t in [0,45]` deg, `w(t) = cos t + sin t`. Constants (exact): `s = 3937/4000`, `d = V - 4s = 3693/5000`,
`h = s - d = 4913/20000`, `o = d + h/2`. Phase cell `Pi = [d,s]^2`. For `p in Pi` the probe set is
`Lambda_p = p + s{0,1,2,3}^2` (16 points). `l_s(w) = w - s(w^2-1)`, zone `Z(t)` (mod s) `=
(l/2 - h, s - l/2)`, `w* = (1 + sqrt(1-s^2))/s` (about 12.7 deg), zone cells
`C_kl(T) = (ks + l_T/2 - h, ks + s - l_T/2) x (ls + l_T/2 - h, ls + s - l_T/2)`, `sigma_T = s + h - l_T`.
Chords are open. For a square `Q` and `p in Pi`: `N_p(Q) = #(Lambda_p n int Q)`.

Used from RD_AREA.txt (re-checked here, adversary SOUND there):
- Lemma CH: the vertical line at offset `u` from the centre of a unit square of tilt `t` meets its
  interior in an open chord of length `>= H` (`0 < H <= 1`) iff `|u| <= l_H(w)/2`, `l_H(w) = w - H(w^2-1)`.
- Lemma Z: if `w(t) <= w*` and the centre coordinate `c_x` (mod s) is outside `Z(t)`, a whole band
  column `[k's + d, (k'+1)s]` lies within `[c_x - l_s/2, c_x + l_s/2]`, so every vertical chord over it has
  length `>= s` (uses `l_s >= 2h`, true for `w <= w*`).
- Lemma C: if `w(t) <= w*`, a contained square has no centre coordinate in a zone cell with index outside
  `{1,2,3}`, because `g(w) = w - s(w^2-1)/2 >= s` on `[1, w*]` (concave, `g(1) = 1`, `g(w*) = s`).

## 2. The pointwise form of the zone count (Theorem PC) — PROVED

**Lemma P0.** For every packing (L <= V) and every `p in Pi`: `sum_i N_p(Q_i) <= 16`. Moreover, for
every square `Q` contained in `[0,V]^2`, `N_p(Q) = #((p + sZ^2) n int Q)`.

*Proof.* The 16 points of `Lambda_p` have coordinates in `[d, 4s]`, inside `(0,V)` because `d > 0` and
`4s < V`. Each lies in the interior of at most one square. For the second claim: `p_x - s <= 0`
and `p_x + 4s >= d + 4s = V`, so `p_x + is in (0,V)` iff `i in {0,1,2,3}`; points of `int Q` have
coordinates in `(0,V)`. QED

**Lemma Z' (pointwise zone lemma).** Let `Q = c + R_theta Q0` have unsigned tilt `t` with
`w(t) <= w*`. If `c_x` is not in `Z(t)` (mod s), then `N_p(Q) >= 1` for all `p in Pi` outside a
Lebesgue-null set. The same holds with `c_y`.

*Proof.* As in Lemma Z of RD_AREA.txt there is a band column `[k's + d, (k'+1)s]` contained in
`[c_x - l/2, c_x + l/2]`, `l = l_s(w)`. For `p in Pi` the vertical line `x = p_x + k's` lies in that
column, so by Lemma CH its open chord `J` in `int Q` has length `>= s`. An open interval of length
`>= s` contains a point of `p_y + sZ`, unless its length is exactly `s` and both endpoints lie in
`p_y + sZ`; for fixed `p_x` this excludes at most one residue of `p_y` mod s. The exceptional set is
therefore null. The point found lies in `int Q`, hence in `Lambda_p` by Lemma P0. QED

**Theorem PC.** Let `0 < T` with `w(T) <= w*` and `2 sigma_T^2 < 1`. Let a packing with `L <= V`
have all unsigned tilts `<= T`. Let `D` be the set of squares whose centre lies in one of the nine
open cells `C_kl(T)`, `k,l in {1,2,3}`. Then `|D| <= 9`, each cell contains at most one centre, and
for EVERY `p in Pi`:
```
    sum_{i in D} N_p(Q_i) <= |D| - 1 .                                   (PC)
```
*Proof.* Cells: diameter `sigma_T sqrt2 < 1`, centres of squares with disjoint interiors are `>= 1`
apart (inscribed open discs). Let `i` not be in `D`. If both centre coordinates were in `Z(t_i)`,
Lemma C (applied with `w(t_i) <= w(T) <= w*`) would put each coordinate in a cell with index in
`{1,2,3}`, and `l_s(w(t_i)) >= l_T` would put the centre in some `C_kl(T)`, i.e. `i in D`. So one
coordinate is outside `Z(t_i)`, and Lemma Z' gives `N_p(Q_i) >= 1` for a.e. `p`. With Lemma P0,
`sum_{i in D} N_p(Q_i) <= 16 - (17 - |D|) = |D| - 1` for a.e. `p`. Each `p -> N_p(Q)` is lower
semicontinuous (an open square contains a point iff it contains all nearby points), so the set of
`p in Pi` violating (PC) is relatively open in `Pi`. A nonempty relatively open subset of the square
`Pi` has positive measure; the set is null, hence empty. QED

**Relation to Theorem ZC.** Integrating (PC) against any band weight `W` (Remark "phase form" of
RD_AREA, Section 2) gives `sum_{i in D} I_W(Q_i) <= |D| - 1`, which is exactly the inequality used in
Theorem ZC. Conversely the family of these inequalities over all `W` (densities concentrating at a
point) is equivalent to (PC). So (PC) is the strongest statement obtainable from Theorem WB (for all
band weights at this `s`), Lemma Z and the zone-cell count together. Theorem ZC with ONE weight is
its fractional relaxation.

## 3. Pinwheel form of (PC) — PROVED

Write the centre of `i in D`, in cell `(k,l)`, as `c_i = g_kl + z_i`, `g_kl = (ks + d/2, ls + d/2)` (the
gap centre of the cell), and the phase as `p = (o,o) + q`, `q in B := [-h/2, h/2]^2`. Put
`Gamma = (s/2, s/2) + sZ^2` and, for a signed tilt `t`, `n_t(y) = #{L in Gamma : y in L + int R_t Q0}`.

**Lemma PF.** `N_p(Q_i) = n_{t_i}(q - z_i)`.

*Proof.* A lattice point `P = p + s(a,b)` lies in `int Q_i` iff `P - c_i in int R_t Q0`. Since
`o - d/2 = s/2`, `P - c_i = (q - z_i) + (s/2, s/2) + s(a - k, b - l)`, i.e. `q - z_i in L + int R_t Q0` with
`L = -(s/2,s/2) - s(a-k, b-l) in Gamma`; `(a,b) -> L` is a bijection `Z^2 -> Gamma`. Lemma P0 says all
lattice points in `int Q_i` are probe points. QED

So (PC) reads: for every `q in B`,
```
    f(q) := sum_{i in D} ( 1 - n_{t_i}(q - z_i) )  >=  1 .                 (PW)
```
Each zone square contributes the integer function `1 - n_t(q - z)`: `+1` on its HOLE (no probe point
covered), `0` where it covers one probe point, `-1` where it covers two. Near the origin the zero set
of `n_t` is the tilted square `{|y.n1| <= eps/2, |y.n2| <= eps/2}` of side `eps(t) = s w(t) - 1`
(`n1 = (cos t, sin t)`, `n2 = (-sin t, cos t)`); the value 2 occurs on the thin overlaps of the four
unit squares centred at `(+-s/2, +-s/2)` with their orthogonal neighbours, which attach to the four
corners of the hole ("pinwheel"). Only the direct count `n_t` is used in certificates.
Numbers: `eps = 0.1261 / 0.1402 / 0.1564` and double-cover strip width `1 - s cos t = 0.0279 / 0.0307 /
0.0344` at `t = 9 / 10 / 11.18` deg, against `h = 0.24565`.


## 4. Weighted lower bounds m_W(t): the certificate lemma (re-proved) — PROVED

A band weight here is `W = X[a][b]/h^2` on the sub-cell `(a,b)` of an `m x m` split of `Pi` and all its
`s`-translates, `0` off the band grid, with `X >= 0` rational, `sum X = m^2` (so each full band cell has
integral 1), and `X` invariant under `(a,b) -> (b,a), (m-1-a,b), (a,m-1-b)` (D4). For a unit square
`Q`, `I_W(Q) = integral of W over Q`; `m_W(t) = inf { I_W(Q) : Q of unsigned tilt t }`.

**Lemma IR (inner square).** Let `0 <= m1 <= m2`, let `(c, sn)` be a rational unit vector with
`T0 = sn/c in [m1, m2]`, `TD = max((T0-m1)/(1+m1 T0), (m2-T0)/(1+m2 T0))`, `lam = 1/(1+TD)`. For a
centre box `z0 + [-r,r]^2` put `a = lam/2 - r(c+sn)`. If `a > 0`, the square
`K = z0 + {x n1 + y n2 : |x|,|y| <= a}` (`n1 = (c,sn)`, `n2 = (-sn,c)`) is contained in `z + R_t Q0` for
every `z` in the box and every `t` with `tan t in [m1, m2]`.
*Proof.* `delta = t - phi` (`tan phi = T0`) has `tan delta = (tan t - T0)/(1 + T0 tan t)`, increasing in
`tan t`, so `|tan delta| <= TD`. A point `k in K` is `z0 + R_phi x` with `|x|_inf <= a`; with
`e = z0 - z`, `|e|_inf <= r`, its coordinates in the frame of `R_phi` are `x + R_{-phi} e`, of sup-norm
`<= a + r(c + sn) = lam/2`. So `K - z` lies in `R_phi(lam Q0)`. A point `R_phi(lam v)`, `v in Q0`, has
coordinates `R_{-delta}(lam v)` in the frame of `R_t`, of sup-norm `<= (lam/2)(|cos delta| + |sin delta|)
<= (lam/2)(1 + |tan delta|) <= 1/2`. QED
Hence `I_W(z + R_t Q0) >= I_W(K)` (W >= 0), and `I_W(K)` is an exact rational (exact clipping against
every sub-cell, shoelace areas; `rdz_kernel.band_integral`).

**Symmetry reduction.** W is invariant under the `s`-translations, the reflection `y -> 2o - y` and the
rotation `rho(x,y) = (2o - y, x)` (transpose composed with `x -> 2o - x`, both D4 symmetries of `X` about
the band-cell centre `(o,o)`, extended periodically). The reflection maps a square of signed tilt
`theta` to one of signed tilt `-theta`; `rho` maps `Q_theta(z)` to `Q_{theta+90}(rho z) = Q_theta(rho z)`;
translations and powers of `rho` move any centre into `o + [0, s/2]^2`. So `m_W(t) >= theta` follows
from `I_W >= theta` for orientation `+t` and centres in `o + [0,s/2]^2`.

**Certificate (`rdz_cert.py`).** For a tilt bin `[a,b]` deg: tangent interval `[tan_lo(a), tan_hi(b)]`
(outward rational enclosures: Machin pi, alternating Taylor series with decreasing terms, outward
rounding; `rdz_kernel`), centre domain `o + [0,s/2]^2` split into an 8x8 grid; a leaf is accepted iff
the EXACT `I_W(K) >= theta`; otherwise the tangent interval is halved or the box quartered (children
cover the parent). Floats only choose where to split. A bin PASSES iff every leaf is accepted.

## 5. Count theorems used for coverage — PROVED (given certified m_W)

**Lemma WB-A.** A square of unsigned tilt `t <= 1/64 rad` has `I_W >= 1` for every band weight: it
contains the open axis-parallel square of side `1/w(t) >= 1/w(1/64) > s` (checked exactly in
`rdz_count.py`), hence a closed axis square of side `s`, i.e. one full period of `W`.

**Theorem KW (k tilted squares).** Let `W` be a band weight with `m_W(t) >= theta` for all
`t in [0,T]`. If a packing with `L <= V` has all unsigned tilts `<= T` and at most `k` of them
`> 1/64 rad`, then `k (1 - theta) >= 1`.
*Proof.* Theorem WB: `16 >= sum_i I_W(Q_i) >= (17 - k') + k' theta` with `k' <= k` the number of tilted
squares (Lemma WB-A for the others); so `k'(1-theta) >= 1`, and `k >= k'`. QED

**Theorem ZC (RD_AREA, re-used).** If moreover `w(T) <= w*` and `2 sigma_T^2 < 1`, then
`9 (1 - theta) >= 1` for every packing with all tilts `<= T` (any `k`).

So a certified `theta > 1 - 1/k` on `[0,T]` excludes the profile class `{k' <= k tilted squares, all
tilts <= T}` (Theorem KW), and `theta > 8/9` excludes all tilts `<= T` (Theorem ZC).

## 6. Phase measures with atoms: the hole lemma and Theorem K3 — PROVED

**Phase form of WB for any measure (PROVED).** For every Borel probability measure `nu` on `Pi` (atoms
allowed) and every packing with `L <= V`: `sum_i E_nu N_p(Q_i) <= 16`, because Lemma P0 holds at EVERY
`p in Pi`. **Lemma WB-A pointwise:** a square of unsigned tilt `<= 1/64 rad` has `N_p(Q) >= 1` for EVERY
`p` (its open inscribed axis square has side `1/w > s`, and an open interval of length `> s` meets every
coset `p_x + sZ`).

**Lemma H (hole lemma).** Let `0 <= t <= 30` deg, `eps = s w(t) - 1`, `H_t = R_t[-eps/2, eps/2]^2` (empty if
`eps < 0`). Then `{y : n_t(y) = 0} is contained in H_t + sZ^2` (with equality; only the inclusion is used).
The same holds for signed tilt `-t` with `H_{-t}` the mirror image.
*Proof.* `n_t` is `sZ^2`-periodic; take `y in C = [-s/2, s/2]^2`. In the coordinates
`a = y.n1, b = y.n2` (`n1 = (c, sn)`, `n2 = (-sn, c)`, `c = cos t`, `sn = sin t >= 0`, `delta = c - sn`,
`w = c + sn`) the four unit squares centred at `(+-s/2, +-s/2)` are the open axis squares
`S1 = (eps/2, eps/2 + 1) x (s delta/2 - 1/2, s delta/2 + 1/2)` and its images under the quarter turn
`(a,b) -> (-b, a)` (`S2, S3, S4`), and `C` maps into `[-sw/2, sw/2]^2`. Let `a > eps/2`. If
`|b - s delta/2| < 1/2` then `(a,b) in S1` (`a <= sw/2 = eps/2 + 1/2`). Otherwise `b <= s delta/2 - 1/2`,
because `b <= sw/2 < s delta/2 + 1/2` (i.e. `2 s sn < 1`, true for `t <= 30` deg). Then
`(a,b) in S4 = (s delta/2 - 1/2, s delta/2 + 1/2) x (-eps/2 - 1, -eps/2)`: indeed
`a > eps/2 >= s delta/2 - 1/2`, `a <= sw/2 < s delta/2 + 1/2`, `b <= s delta/2 - 1/2 < -eps/2` (equivalent
to `s c < 1`) and `b >= -sw/2 > -eps/2 - 1`. The quarter-turn symmetry of the configuration handles
`b > eps/2`, `a < -eps/2`, `b < -eps/2`. So an uncovered `y in C` has `|a|, |b| <= eps/2`, i.e.
`y in H_t`. Negative tilts: mirror `x -> -x` (it preserves `Gamma` and maps `R_{-t}Q0` to `R_t Q0`). QED
Consequence: for a unit square `Q` of tilt `t` (`|t| <= 30` deg) with centre `c`, the set of phases it
misses, `{p in Pi : N_p(Q) = 0}`, is contained in the single closed tilted square
`(c - (s/2, s/2)) + H_t` (mod s), because `N_p(Q) = n_t(c - p - (s/2, s/2))` (proof of Lemma PF).

**Theorem K3.** Let `0 < T <= 30` deg with `d cos T + s sin T < 1` (equivalently `eps(T) < h cos T`).
No admissible packing with `L <= V` has all unsigned tilts `<= T` and at most three tilts `> 1/64 rad`.
The hypothesis holds at `T = 17.46` deg (exact check `rdz_k3.py`); the threshold is `17.4692...` deg.
*Proof.* Let `nu` be uniform on the four corners `{d,s}^2` of `Pi`; their pairwise differences are
`+-(h,0), +-(0,h), +-(h,h), +-(h,-h)`. Suppose a square `Q` of tilt `t <= T` misses two corner phases
`p != p'`. By the consequence of Lemma H, `p - p' = m + v` with `m in sZ^2` and `v in H_t - H_t =
R_t[-eps, eps]^2` (Euclidean norm `<= eps sqrt2 < 0.34`). Every `(p - p') - m` with `m != 0` has norm
`>= s - h = d > 0.73`, so `m = 0` and `p - p' in R_t[-eps, eps]^2`. For `p - p' = +-(h,0)` this needs
`h cos t <= eps(t)`; for `+-(0,h)` the same; for the diagonals `h (cos t + sin t) <= eps(t)`, which is
stronger. But `d cos t + s sin t` increases on `[0, T]` and is `< 1` at `T`, i.e. `eps(t) < h cos t` for
all `t <= T`. So every such square misses at most one corner phase: `sum_{corners} N_p(Q) >= 3`, while
squares of tilt `<= 1/64 rad` give `>= 4` (WB-A pointwise). Summing Lemma P0 over the four corners,
`64 >= 4(17 - k) + 3k = 68 - k`, so `k >= 4` tilts exceed `1/64 rad`. QED
Remarks. (i) The corner measure is not a density; it beats every density weight tried (the float LP
with 10x10 densities reaches only about 16.75 deg for `m > 2/3`). (ii) Beyond `17.47` deg a hole can
contain two adjacent corners of `Pi` and the argument stops (float confirmation: two corner phases
missed at 17.55 deg, `disc/flt_corner.py`).

## 7. Certified results and their coverage effect

| Claim | Statement (every admissible packing, `L <= V`) | Method | Status |
|---|---|---|---|
| TEAM-A-R04-RDZ2-Z95 | some unsigned tilt `> 9.5` deg | Thm ZC + 12x12 weight `W12_T9.5`, `theta = 889/1000 > 8/9` on `[0, 9.5]` (5 bins, 25,333 leaves) | COMPUTED_RIGOROUS + PROVED |
| TEAM-A-R04-RDZ2-K8 | if at most 8 tilts `> 1/64 rad`, some tilt `> 9.75` deg | Thm KW + `W12_T9.75`, `theta = 1751/2000`, `8(1-theta) = 0.996` (4 bins, 11,427 leaves) | COMPUTED_RIGOROUS + PROVED |
| TEAM-A-R04-RDZ2-K7 | if at most 7 tilts `> 1/64 rad`, some tilt `> 10` deg | Thm KW + `W12_T10`, `theta = 343/400`, `7(1-theta) = 0.9975` (4 bins, 8,951 leaves) | COMPUTED_RIGOROUS + PROVED |
| TEAM-A-R04-RDZ2-K6 | if at most 6 tilts `> 1/64 rad`, some tilt `> 10.4` deg | Thm KW + `W12_T10.4`, `theta = 417/500`, `6(1-theta) = 0.996` (4 bins, 6,403 leaves) | COMPUTED_RIGOROUS + PROVED |
| TEAM-A-R04-RDZ2-K5 | if at most 5 tilts `> 1/64 rad`, some tilt `> 11.18` deg | Thm KW + `W10_T11.18`, `theta = 1601/2000`, `5(1-theta) = 0.9975` (4 bins, 9,823 leaves) | COMPUTED_RIGOROUS + PROVED |
| TEAM-A-R04-RDZ2-K4 | if at most 4 tilts `> 1/64 rad`, some tilt `> 12.5` deg | Thm KW + `W10_T12.5`, `theta = 1501/2000`, `4(1-theta) = 0.998` (5 bins, 11,596 leaves) | COMPUTED_RIGOROUS + PROVED |
| TEAM-A-R04-RDZ2-K3 | if at most 3 tilts `> 1/64 rad`, some tilt `> 17.46` deg | Thm K3 (corner phases, Lemma H); exact threshold check | PROVED |

Each statement is an orthant exclusion in the sense of COVERAGE_A2 (generator `(T x k, (1/64 rad) x
(17-k))`; Z95: `(9.5 x 17)`), valid at every `L <= V`, with closed tilt conditions. None uses RP3/RP4,
MP6/MP7, CM9, STRUCT, RP4O1, FC1, BGA or C13-AREA. Z95 uses Theorem ZC (Lemma Z, Lemma C of RD_AREA),
re-derived here as a corollary of Theorem PC (Section 2); K3-K8 use only Theorem WB (phase form),
Lemma WB-A and (for K3) Lemma H. The weights come from a float LP (HEURISTIC origin); only the exact
certificates are evidence. Two weights whose float LP missed a dip FAILED certification and are kept as
negative evidence in `certs/negative/` (a 13-degree weight dips to 0.7467 at the gap centre at 12 deg;
a 10-degree weight dips to 0.8752 near (o+0.4455, o+0.4525)).

**Per-k thresholds** (`T*(k)`: every profile with exactly `k` tilts `> 1/64 rad` and `tau_1 <= T*(k)`
is excluded):

| k | COVERAGE_A2 level A1 | with RD-EXT (candidate) | this worker (new) | source |
|---|---|---|---|---|
| 0-2 | all | all | (17.46; weaker than M1/FIFTEEN) | K3 |
| 3 | 11.18 (AREA-W) | 11.18 | **17.46** | K3 |
| 4 | 11.18 (AREA-W) | 11.18 | **12.5** | K4 |
| 5 | 9.00 | 9.00 | **11.18** | K5 |
| 6 | 8.50 | 9.00 | **10.4** | K6 |
| 7 | 8.25 | 9.00 | **10.0** | K7 |
| 8 | 7.75 | 9.00 | **9.75** | K8 |
| 9 | 7.50 | 9.00 | **9.5** | Z95 |
| >= 10 | 7.4516 | 9.00 | **9.5** | Z95 |

**Regimes of COVERAGE_A2 Section 5.**
- R-B' (k = 3): lower edge `tau_1 > 11.18` becomes `tau_1 > 17.46`. The rows of its `tau_2` staircase with
  `T1 <= 17.46` (11.5 ... 16) and its `tau_3` tables with `tau_1 <= 12` or `13` become vacuous; the example
  survivor `(12,12,12)` is excluded. BGA-C14 ("C14 needs t_max > 11.05") is superseded. The HOME relaxation
  witness `(44.96, 18.92, 18.92)` is untouched (tau_1 > 17.46).
- R-C' (k = 4): lower edge `11.18 -> 12.5`; the example survivor `(12,12,12,12)` is excluded; staircase rows
  `T1 <= 12.5` become vacuous. The C13-AREA-RC threshold 11.18 is re-derived independently of C13-AREA.
- R-E' (k >= 5): `k = 5` needs `tau_1 > 11.18`; `k = 6` needs `tau_1 > 10.4`; `k = 7` needs `tau_1 > 10`; `k = 8` needs `tau_1 > 9.75`;
  `k >= 9` needs `tau_1 > 9.5` (all were 9.00 with RD-EXT).
- R-D' stays empty (RD-EMPTY). R-A is untouched at A1 (FIFTEEN).
- Milestones: for the ALL-k statement the certified value is 9.5 deg (10, 11.05 and 11.18 are NOT reached,
  and Section 8.1 shows why the refined count cannot reach 10.5 without extra geometry); for the
  class-restricted statements, 10 deg is reached for k <= 7, 11.05 (C14, k = 3) and 11.18 (C13, k = 4) are passed.
- E1 (k = 7, tau_1 about 39.8) and E1V lie outside every statement (rdz_controls.py).

## 8. Obstructions: where the area/zone route stops (exact)

**8.1 The pointwise count (Theorem PC) is satisfiable at 10.25 deg — COMPUTED_RIGOROUS.**
`witness_cover_T10.25.json` (sha256 `95542b1f...`): nine zone squares, one per zone cell, C4-symmetric, signed
tilts `2 atan(tau)` with `tau in {112109/1250000, 213243/2500000, 857339/10000000}` (all `<= 10.25` deg), offsets in
the open zone cells; `rdz_cover_check.py`: 48 lines, 591 slabs, 16,521 face points, `min f = 1`, PASS.
The 10.5-degree witness below is described in detail (the 10.25 one has the same structure).
`witness_cover_T10.5.json` (sha256 `904a9150...`) lists nine zone squares, one in each zone cell, all of
signed tilt `2 atan(918869/10^7)` or `2 atan(906951/10^7)` (both `<= 10.5` deg), with offsets in the open zone
cells; the configuration is C4-symmetric about the centre cell (one square at the gap centre of cell
(2,2), two orbits of four). `rdz_cover_check.py` proves EXACTLY that `f(q) = sum_i (1 - n_{t_i}(q - z_i))
>= 1` on all of `B` (arrangement of the 48 relevant edge lines, 575 slabs, 15,687 face points; upper
semicontinuity covers edges and vertices). Adding eight axis-parallel squares at band-cell centres
(each has `N_p = 1` for every `p`, Section 8.2) gives a 17-square configuration in `[0,V]^2`, all tilts
`<= 10.5` deg, with `sum_i N_p(Q_i) <= 16` at EVERY phase `p`: it satisfies Theorem WB for every phase
measure (atoms included), Lemma Z/H and the zone-cell count. It is not a packing (squares overlap).
Consequence: **no argument built only from the band-grid probe counts at this `s` (any weight or
phase measure, any integrality of the phase count) together with Lemma Z and the
nine-cell count can exclude "all tilts <= 10.25 deg" (by the 10.25 witness; the text above describes the 10.5 one).** In particular the milestones 11.05 and 11.18
deg for the all-k statement are out of reach of every refinement of the zone count that does not use
the pairwise disjointness of the zone squares (or other geometry of the actual squares). A pair/cluster
refinement with genuinely JOINT bounds must use that disjointness; its cap is the disjoint covering
problem of Section 9.
Further exact witnesses: `witness_cover_T10.25.json` (above), `_T11.json`, `_T11.5.json`, `_T12.json` (all PASS).
**Bracket for the pointwise count.** Let `T_PC` be the supremum of the `T` for which (PW) is
infeasible (nine zone squares, tilts `<= T`, offsets in the zone cells). Then `9.5 < T_PC <= 10.25`
(COMPUTED_RIGOROUS): the upper bound is the 10.25-degree witness; the lower bound follows from Z95, because a
solution of (PW) at `T <= 9.5` integrated against `W12_T9.5` would give
`sum_{i in D} (1 - I_W(Q_i)) >= 1` with every `I_W >= 889/1000`, i.e. `|D| >= 1000/111 > 9`.
Negative controls of the checker: deleting the centre square of the 12-degree witness gives `min f = 0`;
3,000 random exact points give `min f = 1`.
What the witnesses violate: pairwise disjointness of the zone squares (`--disjoint` reports overlaps).
Whether the covering problem WITH pairwise disjointness of the actual zone squares stays infeasible
beyond 10.25 deg is open (Section 9).

**8.2 Count-refined statements with an unrestricted exceptional square — PROVED (exact inequalities).**
Configuration R45 (`rdz_obstr45.py`): 16 axis-parallel squares centred at the band-cell centres
`(o + ks, o + ls)` (each has `N_p = 1` at every phase, since `h/2 < 1/2 < s - h/2`) and one 45-degree
square centred at the gap centre `g_11` (its open diamond misses every probe point: all probe offsets
satisfy `|x| + |y| >= d > sqrt2/2`). So `sum_i N_p = 16` at every phase. Hence "all tilts `<= theta*`
except at most one" can never be excluded by this route, for any `theta*`: the exceptional squares
must carry a tilt bound, as in Theorems KW/K3. R45 is the combinatorial type of the fifteen-core-sanity
class packing `P_h` at `4 + 1/sqrt2` (16 axis squares + one at 45 deg), compressed into `[0,V]^2`.

**8.3 Limits of the single-weight (plain) count — HEURISTIC.** Density weights with verified float scans:
`M*(T) = 0.8900` (9.75 deg, 12x12), `0.8771` (10.0, 12x12); the zone count needs `> 8/9`, so the plain
count stops near 9.8 deg. Corner atoms do not help for `k >= 4` (LP drops them). The certified 9.5 deg
is therefore within about 0.3 deg of the plain count's reach; beyond it only integrality (Theorem PC)
helps, and 8.1 caps that at 10.25 deg.

**8.4 Why the area route escapes the CM9X obstruction.** CM9X's relaxation R4D keeps containment, a
five-chain, disjoint inscribed boxes and chord-sum capacities on lines in four directions. The area
route rests on a POINT capacity (Lemma P0: each probe point lies in at most one open square), which is
two-dimensional and is violated by overlapping squares even when every line capacity holds. Exactly:
all six CM9X witnesses violate Theorem WB with the UNIFORM band weight (`sum area(Q_i n G)/h^2 =
16.70, 16.04, 16.12, 16.10, 16.16, 16.14 > 16`), and each has an explicit probe point in two squares
(`rdz_cm9x.py`, exact). Two caveats, stated precisely: (i) the area route has its own obstruction for
count-refined statements with an unrestricted exceptional square (8.2), the analogue of CM9X's
`m = 1`; (ii) for the all-k statement it has its own cap at 10.25 deg (8.1), and CM9's master result
(some width `> 2289/2000`, about 9.03 deg) is below both.

## 9. Remaining gap and reopening criteria

- G is unresolved. The recorded lower bound 73/16 and E1 are unchanged; every statement here is a
  restricted-tilt exclusion at `L <= V`, and E1 (tilts 36.6 / 39.8 deg) is outside all of them.
- All-k statement: certified `theta* = 9.5` deg. The single-weight count stops near 9.8 deg (float,
  verified scans); the pointwise count (Theorem PC) has its exact threshold in `(9.5, 10.25]` (8.1).
  Whether (PW) is infeasible for some `T in (9.8, 10.5)` is open: simulated annealing (with and without
  C4 symmetry) found no configuration at 10 deg, but a naive exhaustive key-grid integer search (8x8
  grid, 6,973 non-dominated sampled patterns) did not finish in 20 minutes. Reopening criterion: an exact
  infeasibility certificate for (PW) at some `T > 9.5`.
- With pairwise disjointness of the actual zone squares (the only way a pair/cluster refinement can be
  genuinely joint), float search (non-symmetric) found coarse-grid solutions from 12.5 deg and none at
  11.5 deg; the C4 ansatz with a centre square forces overlaps. No exact disjoint witness was produced,
  so the cap of the disjoint version is only HEURISTIC (between about 11.5 and 12.5 deg). Reopening
  criterion: an exact certificate that (PW) + pairwise disjointness is infeasible at some `T` above
  10.25 deg, or an exact disjoint witness below 12.7 deg (which would close this route).
- Class-restricted statements: K3 stops exactly at 17.47 deg (two corner phases can then be missed).
  For the density-weight statements the certified values were not pushed to their float limits:
  verified float values are `M*(10.0) = 0.8771` (so K8 could reach about 10.0), `M*(12) = 0.772` and
  `M*(12.5) = 0.7608` (so K5 stops below 12 and K4 below about 13); these are HEURISTIC.
- The band period `s = 3937/4000` is inherited; Lemma C at these tilts allows `s` up to about 0.987, and
  the ratio `eps/h` of hole to band cell improves slowly with `s` (0.571 -> 0.553 at 10 deg). Unexplored.

## 10. Reproduction

From this directory, Python 3.14 standard library, `PYTHONDONTWRITEBYTECODE=1`, never `python -O`.
`./final_checks.sh` replays all checkers (log: `final_checks.log`, all PASS). Individually:
```
python3 rdz_k3.py                                                   # K3 CHECK PASS
python3 rdz_count.py ZC 19/2 weights/W12_T9.5.json certs/T95_abc.json certs/T95_d.json
python3 rdz_count.py KW 8 39/4 weights/W12_T9.75.json certs/K8_low.json certs/K8_top.json
python3 rdz_count.py KW 7 10 weights/W12_T10.json certs/K7_low.json certs/K7_top.json
python3 rdz_count.py KW 6 52/5 weights/W12_T10.4.json certs/K6.json
python3 rdz_count.py KW 5 559/50 weights/W10_T11.18.json certs/K5_low.json certs/K5_top.json
python3 rdz_count.py KW 4 25/2 weights/W10_T12.5.json certs/K4b_low.json certs/K4b_top.json
python3 rdz_cover_check.py witness_cover_T10.25.json                # COVER WITNESS CHECK PASS
python3 rdz_obstr45.py                                              # OBSTRUCTION R45 CHECK PASS
python3 rdz_cm9x.py ; python3 rdz_controls.py                       # RDZ_CONTROLS: ALL PASS
./run_kernel2.sh ; ./run_kernel2b.sh                                # SECOND KERNEL AGREES (per block)
python3 rdz_cert.py WEIGHT certs/bins_*.txt OUT.json                # re-certification; hashes must match
```
Files: `rdz_kernel.py` (exact kernel), `rdz_kernel2.py` (second exact area routine + replay driver),
`rdz_cert.py` (branch and bound), `rdz_count.py` (theorem checker), `rdz_k3.py`, `rdz_cover_check.py`,
`rdz_obstr45.py`, `rdz_cm9x.py`, `rdz_controls.py`, `weights/`, `certs/` (with `certs/negative/`),
`witness_cover_T*.json`, `inputs/` (pinned copies of Team B files), `disc/` (HEURISTIC discovery only).

## 11. Adversarial notes for the non-author auditor

Second-kernel status (`kernel2.log`): identical leaf hashes for all bins of Z95, K5, K6 and the weighted
k = 3 certificate, and for the lower bins of K4, K7, K8. Attack, in this order: (1) Lemma H's case analysis and the range `t <= 30` deg; (2) Theorem PC's
null-set + semicontinuity step, Lemma Z' exceptional set, Lemma PF's identity `o - d/2 = s/2`; (3) the
D4/quarter-turn reduction in `rdz_cert.py` (which symmetries the weight really has) and Lemma IR;
(4) outward tangent enclosures and bin coverage in `rdz_count.py`; (5) completeness of the slab sampling
in `rdz_cover_check.py` (every face contains a full slab; usc of `f`); (6) Theorem K3's use of the
corner differences modulo `s`; (7) that K3-K8 need no zone argument (Lemma WB-A only). Replay with your
own kernel; E1 must never be excluded.
