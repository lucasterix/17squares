# AUDIT_ZB — independent re-derivation of Theorem ZB and its ingredients (auditor xaudit-rd-zone-2)

Conventions (PROBLEM.tex, RD_ZONE2.md Section 1): 17 closed unit squares `Q_i = c_i + R_{theta_i} Q0` in
`[0,L]^2`, `L <= V = 11689/2500`, pairwise disjoint interiors, boundary contact allowed; unsigned tilt
`t = dist(theta, (pi/2)Z) in [0, 45 deg]`, `w(t) = cos t + sin t`; `s = 3937/4000`, `d = V - 4s = 3693/5000`,
`h = s - d = 4913/20000`, `o = d + h/2`, `Pi = [d, s]^2`, `Lambda_p = p + s{0,..,3}^2`,
`N_p(Q) = #(Lambda_p n int Q)`, `l_H(w) = w - H(w^2 - 1)`, `Z(t) = (l_s/2 - h, s - l_s/2) + sZ`,
`C_kl(T)` the open zone cells, `sigma_T = s + h - l_s(w(T))`, `w* = (1 + sqrt(1 - s^2))/s`.
A band weight is `W >= 0`, `s`-periodic, supported on the band cells `Pi + sZ^2`, integral 1 per cell,
piecewise constant on the 12 x 12 split, D4-invariant about `(o,o)`; `I_W(Q) = int_Q W`.

Every step below was re-derived by the auditor; where the producer's text is used it is quoted by name.

## A1. Lemma P0 (probe capacity) — SOUND
Probe coordinates lie in `[d, 4s]`, `0 < d`, `4s < V`, so all 16 probe points lie in `(0,V)^2`; a point lies
in at most one open square, hence `sum_i N_p(Q_i) <= 16` for EVERY `p`. For `p_x in [d,s]`: `p_x - s <= 0` and
`p_x + 4s >= d + 4s = V`, so `p_x + is in (0,V)` iff `i in {0,..,3}`: every point of `p + sZ^2` inside
`int Q subset (0,V)^2` is a probe point. Consequently (Fubini, W periodic with unit cell mass)
`int_Pi W(p) N_p(Q) dp = sum_{(i,j)} int_{Pi + s(i,j)} W 1_{int Q} = I_W(Q)`.

## A2. Lemma CH and Lemma Z / Z' — SOUND (with an explicit null-set remark)
Vertical chord of a unit square of tilt `0 < t < 45` at offset `u` from the centre: `1/cos t` for
`|u| <= (cos t - sin t)/2`, then linear down to 0 at `|u| = w/2`, i.e. length `(w/2 - |u|)/(sin t cos t)`
on the sloping part; with `sin t cos t = (w^2-1)/2` the length is `>= H` iff `|u| <= l_H(w)/2` (for
`H <= 1/cos t`). At `t = 0` the open chord at `|u| = 1/2` is EMPTY, so "iff" fails at two offsets: this is
harmless because Lemma Z' is only claimed for a.e. phase (the two extra offsets are a null set of `p_x`).
Lemma Z: with `r = c_x mod s`, if `r >= s - l/2` the column `[ks + d, (k+1)s]` works iff `r <= d + l/2`,
true because `r < s <= d + l/2` (i.e. `l >= 2h`); if `r <= l/2 - h` the column `[(k-1)s + d, ks]` works.
Lemma Z': the line `x = p_x + k's` lies in that column for every `p_x in [d,s]`; its open chord has
length `>= s`, so it contains a point of `p_y + sZ` except when its length is exactly `s` and both ends lie
in `p_y + sZ` (one residue of `p_y` per `p_x`) or (t = 0) the line is a supporting line: a null set of `p`.
The point found is in `int Q`, hence a probe point (A1).

## A3. Lemma C — SOUND
`c_x in [w/2, L - w/2] subset [w/2, V - w/2]`. Zone interval `k = 0`: its right end `s - l/2 <= w/2` iff
`g(w) = (w + l)/2 = w - s(w^2-1)/2 >= s`; `k = 4`: its left end `4s + l/2 - h >= V - w/2 = 5s - h - w/2`
iff the same `g(w) >= s`; other `k` are further out. `g` is concave, `g(1) = 1 > s`, and `g(w) = s` iff
`s w^2 - 2w + s = 0`, roots `(1 -+ sqrt(1-s^2))/s`; so `g >= s` on `[1, w*]`.

## A4. Theorem ZB — SOUND
Let `E` = squares of tilt `> T_z` (`|E| = j`), `D` = squares of tilt `<= T_z` with centre in one of the
nine open cells `C_kl(T_z)`, `k,l in {1,2,3}`. `|D| <= 9`: each open cell has diameter `sigma sqrt2 < 1`
and centres of interior-disjoint unit squares are `>= 1` apart (inscribed open discs). A square of tilt
`t <= T_z` not in `D`: if both centre coordinates were in `Z(t)`, Lemma C (valid as `w(t) <= w(T_z) <= w*`)
puts them in intervals with index in `{1,2,3}`; `l_s` is decreasing on `[1/(2s), oo)` and `w(t) <= w(T_z)`,
so `l_s(w(t)) >= l_s(w(T_z))` and the `t`-intervals are contained in the `T_z`-intervals: the centre is in
some `C_kl(T_z)`, contradiction. So one coordinate is outside `Z(t)` and (Lemma Z', using
`l_s(w(t)) >= l_s(w(T_z)) >= 2h`) `N_p >= 1` for a.e. `p`. With A1, for a.e. `p`:
`sum_{D u E} N_p + (17 - |D| - j) <= 16`, i.e. `sum_{D u E} (1 - N_p) >= 1`. Integrate against the
probability density `W` on `Pi` (A1): `sum_{D u E} (1 - I_W(Q_i)) >= 1`.
Tilt `<= 1/64 rad`: the square contains the open axis square of side `1/w(t) >= 1/w(1/64) > s` (checked
exactly, `xa_profile.py`), hence a closed axis square of side `s`, one full period: `I_W >= 1` (Lemma WB-A).
Tilt `t > 1/64 rad`, `t <= tau_1 <= Y`: `1 - I_W <= 1 - m_W(t) <= 1 - Lam(t) <= bound(t)`.
`Lam(y) <= m_W(t)` for all `t <= y` (y > 0): `t < y` lies in a bin with `a_b <= t < y`; `t = y` lies in a bin
with `a_b < y <= b_b`, because finitely many closed bins covering `[0, Y]` whose members containing `y` all
start at `y` would leave a left neighbourhood of `y` covered only by closed bins ending before `y`, whose
union is closed and misses `y`. `Lam` is non-increasing (larger index set), so `bound` is non-decreasing,
`bound >= 0`, `bound = 0` at tilts `<= 1/64 rad`. The sum over the `<= 9 + j` members of `D u E` is at most
the sum of the `min(k, 9 + j)` largest values `bound(tau_m)`. QED.
Orthant lemma: for a profile in `O(y; tail)`: `tau_m <= y_m` gives `bound(tau_m) <= bound(y_m)`,
`j <= j*`, `min(k, 9+j) <= 9 + j*`, terms `>= 0`: the ZB sum is `<= sum_{m <= 9 + j*} bound(y_m)`. SOUND.
Checker rounding directions (producer and auditor): the 1/64-rad test uses a LOWER bound of 1/64 rad in
degrees (safe: a value that is not certainly `<= 1/64 rad` gets the larger deficit); `T_z` admissibility is
evaluated at an UPPER bound `w_hi >= w(T_z)`, which is safe because `g` and `l_s` are concave with
`g(1) = 1 >= s`, `l_s(1) = 1 >= 2h` (so their minimum on `[1, w_hi]` is attained at an end point) and
`0 < sigma(w) <= sigma(w_hi)` on `[1, w_hi]` (`l_s` decreasing there).
Dropped bins: soundness needs only that the REMAINING bins cover `[0, y]`; the producer re-checks
contiguous coverage after dropping, and the auditor uses only its own certified bins.

## A5. Certificate lemmas — SOUND
Lemma IR (inner square): for `k = z0 + R_phi x`, `|x|_inf <= a`, `z` in the box: the `R_phi`-frame
coordinates of `k - z` have sup-norm `<= a + r(cos phi + sin phi) <= lam/2` (`|R_{-phi} e|_inf <=
(|cos| + |sin|)|e|_inf`); a point `R_phi(lam v)`, `|v|_inf <= 1/2`, has `R_t`-frame coordinates
`R_{-delta}(lam v)` of sup-norm `<= (lam/2)(|cos delta| + |sin delta|) <= (lam/2)(1 + |tan delta|) <=
(lam/2)(1 + TD) = 1/2`, with `|tan delta| <= TD` by monotonicity of `tan(t - phi)` in `tan t`. So `K` lies
in every closed square of the leaf and `I_W(square) >= I_W(K)` (`W >= 0`).
Reduction: `W` is invariant under `s`-translations, `sigma: y -> 2o - y` (maps `z + R_{-t}Q0` to
`sigma(z) + R_t Q0` since `M R_{-t} = R_t M`, `M Q0 = Q0`), and `rho(x,y) = (2o - y, x)` (rotation by 90 deg
about `(o,o)`, maps `z + R_t Q0` to `rho(z) + R_{t+90}Q0 = rho(z) + R_t Q0`); `rho` maps the quadrant
`o + [0,s/2]^2` onto the other three quadrants of the fundamental square `o + [-s/2,s/2]^2`. Verified
numerically-exactly on random squares (`xa_test_kernel.py`: translation, reflection and quarter-turn
invariance of the exact integral).
