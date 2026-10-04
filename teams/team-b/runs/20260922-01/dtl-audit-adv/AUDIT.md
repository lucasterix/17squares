# Adversarial audit of `dtl-audit` (Team B round 20260922-01) — worker `dtl-audit-adv`

Auditor: Team B worker `dtl-audit-adv` (did not author any audited object).
Audited objects: `teams/team-b/runs/20260922-01/dtl-audit/` as committed in producer
checkpoint `532630f` (no working-tree diff at audit time). SHA-256:

| file | sha256 (first 16) |
|---|---|
| DTL_REPAIRED.tex | 7e5df1f4bbbf44c2 |
| claim.json | cd1fc8f48d1c3857 |
| cert_dtl_audit.py | 3aeb41abec417851 |
| dtl_exact.py | ca2f982d4ae16590 |
| check_facts.py | d87b5835b1bc5069 |

Independent code (nothing imported from `../dtl-audit/`): `adv_exact.py` (kernel:
Fraction, exact field Q(sqrt2), brute-force open chords by half-plane clipping, exact SAT
packing checker), `adv_check.py` (all certificates below), float discovery only:
`disc_rows_float.py`, `disc_univ_float.py`, `disc_diag_float.py`.

Conventions as in PROBLEM.tex: `Q_i = a_i + R_{theta_i}[-1/2,1/2]^2 ⊆ [0,L]^2`, interiors
pairwise disjoint, boundary contact allowed. `fold(t) = dist(t, (pi/2)Z)`,
`w(a) = cos a + sin a`, `lambda(a,h) = w(a) - h sin 2a`, `V = 11689/2500`.

## Verdicts

| Item | Verdict | Exact content |
|---|---|---|
| 1. TEAM-B-R01-DTLCOMMON (common-tilt corollary) | **SOUND** | Proof re-derived independently (below); the four instances satisfy the hypotheses exactly; E1 is outside the domain; exact packings in the angle class exist at L = 126/25 and 51/10 (non-vacuous); statement sharp at beta2 = 0. Wording caveat on `coverage_gain` (not on the statement). |
| 2a. Riemann-sum lemma | **SOUND** | Covering and line count re-proved. |
| 2b. Universal no-go (L >= 41/10) | **SOUND** (strengthened) | Closed form: the Riemann bound is decisive iff `L^2 - 2L >= 17/2`, i.e. `L >= 1 + sqrt(19/2) ~ 4.08221`; certified at 40823/10000. |
| 2c. Tilt-spread no-go (T_spr, L >= 41/10) | **SOUND** (strengthened) | Discriminant proof; certified at L = 4091/1000. |
| 2d. Supremum 5/sqrt2 along axis lines (phi = 0) | **SOUND** | Exact finite argument; not attained. Float scan over all beta in [0,45] deg: nothing beats it. |
| 3. Diagonal obstruction (common 45 deg, aligned lines) | **SOUND** (strengthened) | Reduction to `t0 in [0,rho)`, `k >= 0` holds by rho-periodicity (proof below; missing from the tex). Independent exhaustive exact cell sweep: `min N(V) = 18` over all `0 < rho < 1`, all `c0` (`h = 1`, hence all `h <= 1`). |

No FALSE item found. No counterexample exists to any of the three results (items 1–3 are
proved below independently of the producer's code).

## 1. Common-tilt corollary (TEAM-B-R01-DTLCOMMON)

**Statement (as in claim.json).** Let `F(b) = V w(b) - sin 2b`. If `0 <= eps < pi/4`,
`beta2 in [0, pi/4]`, `F(beta2) < 5 lambda(eps,1)` and `V/cos beta2 < 5`, there is no
admissible 17-packing in `[0,L]^2`, `L <= V`, with `fold(theta_i - theta0) <= eps` for all
`i`, for some `theta0` with `fold(theta0) <= beta2`.

**Independent proof.** Any such packing is also a packing in `B = [0,V]^2` (containment is
monotone in L), so work with B. Take the normal `u = (cos theta0, sin theta0)`, `h = 1`.

* Square profile (checked by brute-force clipping, P1c): for `a = fold(theta_i - theta0)` the
  set `{c : |ell_c ∩ int Q_i| >= 1}` is an interval of length `lambda(a,1)` (closed if
  `a > 0`, open `(m, m+1)` if `a = 0`). `d/da lambda(a,1) = (cos a - sin a)(1 - 2w(a)) <= 0`
  on `[0, pi/4]` (as `w >= 1`), so `lambda(a_i,1) >= lambda(eps,1)`.
* Hence any progression `c_k = c0 + k rho` with `rho < lambda(eps,1)` meets every square in a
  chord `>= 1` (a closed interval of length `> rho`, or an open one of length `>= lambda > rho`,
  contains a progression point).
* Open chords of distinct squares on one line are disjoint subsets of `ell_c ∩ int B`, so a line
  carries at most `floor(S(c))` squares with chord `>= 1`, `S(c) = |ell_c ∩ int B|`.
* Container profile, `beta = fold(theta0)`, `sigma = sin beta cos beta`, `E = V w(beta)`,
  `t = c - min_B <x,u>`: `S = t/sigma` on `(0, V sin beta]`, plateau `V/cos beta`,
  `S = (E - t)/sigma` on `[V cos beta, E)`, `0` outside `(0,E)` (`beta > 0`); `S = V` on `(0,V)`
  if `beta = 0`. Re-derived by brute force in all 8 signed positions of theta0 (P1b).
* `F' = (cos b - sin b)(V - 2w(b)) >= 0` since `V > 2 sqrt2 >= 2w`; so `F(beta) <= F(beta2) <
  5 lambda(eps,1)` and `V/cos beta <= V/cos beta2 < 5`.
* `beta > 0`: choose `F(beta)/5 < rho < lambda(eps,1)` and
  `t0 in (max(0, E - sigma - 5 rho), sigma)` (nonempty because `E - 2 sigma = F(beta) < 5 rho`).
  Then `rho > F(0)/5 = V/5 > 1/2 >= sigma`, so `t_{-1} < sigma - rho < 0`; `S(t0) = t0/sigma < 1`;
  `t_1..t_4` carry `<= floor(V/cos beta) = 4`; `t_k > E - sigma` for `k >= 5` so `S < 1`.
  Total `<= 16 < 17`: contradiction. `beta = 0`: `V/5 <= rho < lambda(eps,1)`, `t0 = V - 4 rho`:
  four lines in `(0,V)`, `4*4 = 16`. QED.

Attack points, all closed: the direction is `phi = theta0` exactly (exists by hypothesis);
`t_{-1} < 0` needs only `rho > 1/2`; lines with `S < 1` contribute `floor(S) = 0`; `F`
monotone as shown; `eps` is the quotient metric on `R/(pi/2)Z`, which is exactly the relative
fold `a_i` seen by lines of normal `theta0` (squares are `pi/2`-periodic in `theta`). The
hypothesis `V/cos beta2 < 5` is redundant (if `V >= 5 cos b` then `b >= 20.7 deg` and
`F(b) > 5.3`), harmless.

**Exact checks (adv_check.py).** P1a: all four `(tau_b, tau_e)` pairs satisfy
`F(beta2) < 5 lambda(eps,1)` (margins 1.10e-3, 1.05e-3, 1.33e-3, 2.69e-4), `V < 5 cos beta2`,
`beta2 <= pi/4`, `eps < pi/4`, with Pythagorean cos/sin (exact rationals). `b*` bracket
`(2atan .0686, 2atan .0687)` confirmed (float `b* ~ 7.85614 deg`). P1b: the proof's explicit
`(rho, t0)` re-evaluated with brute-force chords of `[0,V]^2` for 13 folds per instance x 8
signed positions: max `N(V) = 16` (416 cases). P1c: 1440 squares with signed angle
`theta0 + a`, `|a| <= eps`, at pseudo-random rational positions, all covered by a chord `>= 1`.

**E1 negative control (P1d).** From `archive/legacy_workspace/candidate_data.json`: signed
classes mod 90 deg are `0, 36.624, 50.195` (i.e. -39.805). `max_ij |sin 2(theta_i-theta_j)|
= 0.98360 > sin(4 eps_max) = 0.00960` (exact arithmetic on the 60-digit data; margin 0.97
against a data error of order 1e-58), so some
pair has `fold(theta_i - theta_j) > 2 eps_max`; by the triangle inequality for fold, E1 and all
its images under the symmetries of the square container lie outside every domain.

**Sanity constructions (P1e, exact SAT).** (i) 17 squares, all with signed angle exactly
`beta2 = 2atan(131/2000)`, admissible in `[0, 126/25]^2`; (ii) 17 squares with angles
`beta2 + {-eps, 0, +eps}`, `eps = 2atan(3/2500)`, admissible in `[0, 51/10]^2`. So the domain is
non-empty (above V). The proof works verbatim with V replaced by any `L >= 2 sqrt2` (needed for
`F` monotone and `rho > 1/2`; smaller L are excluded by area); at these L its
hypothesis fails (`L w - sin 2b = 5.396, 5.463 >= 5 lambda`), as it must. At `beta2 = eps = 0`
it excludes exactly `L < 5`, and 17 axis-parallel squares fit in `[0,5]^2`: sharp. For
`beta2 ~ 7.5 deg` the DTL bound is `(5 + sin 2b)/w = 4.6873` while row packings need `~5.0334`
(float): I could NOT construct a common-tilt packing "slightly above" V; the gap
`[4.687, 5.033]` for common tilt is open and irrelevant to soundness. The chain
`17 <= #(square,line) pairs <= N` was verified on packing (i) for 21 `(rho, c0)`.

**Caveat (wording only).** `claim.json` `coverage_gain` says "fold(theta0) in (7.4516, 7.849]
deg and spread eps <= 0.1375 deg". That is not the certified set: e.g. `fold(theta0) = 7.8`,
`eps = 0.1` deg is NOT covered. Since the theorem is proved for every admissible pair, its
full reach is the region `{F(fold theta0) < 5 lambda(eps,1)}` (union of the boxes, F monotone); float `eps*(b)`: 0.168 deg at 7.4516, 0.150 at 7.495,
0.069 at 7.689, 0.027 at 7.792, 0.003 at 7.849. Replace by "the union of the (beta2, eps)
boxes, or the region F(fold theta0) < 5 lambda(eps,1)". FC1 lower endpoint: FC1 gives
`L >= 2 + 3/w`, which excludes `L <= V` only for `fold theta0 + eps < 7.4516...` (strict).

## 2. Riemann-sum no-go and axis supremum

**Lemma (re-proved).** `f >= 0` nondecreasing on `(-inf, m]`, nonincreasing on `[m, inf)`,
zero off `(0,E)`, `∫f = A`, `max f = F`. Let `p_1<..<p_a` be the progression points in `(0,m]`,
`q_1<..<q_b` those in `(m,E)`. Then `rho f(p_i) >= ∫_{p_i-rho}^{p_i} f`,
`rho f(q_j) >= ∫_{q_j}^{q_j+rho} f`; these tile `[p_1-rho, p_a] ∪ [q_1, q_b+rho] ⊇
[0,p_a] ∪ [q_1,E]` (`p_1 - rho <= 0`, `q_b + rho >= E` since the neighbouring points lie outside
`(0,E)`); the gap `(p_a, q_1)` has length `rho` if `a,b >= 1`, and `<= rho` in the cases
`a = 0`, `b = 0`, `a = b = 0` (then the neighbours of the gap are progression points outside
`(0,E)` or `p_a`/`q_1`). So `rho Σ f(t_k) >= A - rho F`. The number of progression points in
the open interval `(0,E)` is `<= ceil(E/rho) < E/rho + 1`. With `floor(x) > x - 1`:
`N > (L^2/h - E)/rho - F/h - 1`, `E = L w(beta) <= sqrt2 L`, `F = L/cos beta <= sqrt2 L` for
every direction (S depends on `fold(phi)` only), `∫S = L^2`.

**Universal no-go, closed form (P2a).** Universal admissibility is `0 < h <= 1`,
`rho < r*(h) = min(1, sqrt2 - h)` (`h <= 1` is necessary: a square with `theta = phi` has all
chords `<= 1`). With `g = (L^2/h - sqrt2 L)/r* - sqrt2 L/h - 1`:
(i) `h <= sqrt2 - 1`: `g` decreasing in `h`, `g >= (L^2 - sqrt2 L)(sqrt2+1) - sqrt2 L - 1`
(19.79 at 4.1); (ii) `h in [sqrt2-1, 1]`: `h(sqrt2-h)(g-16) = 17h^2 - 17 sqrt2 h + L^2 - 2L >=
L^2 - 2L - 17/2`. So `N >= 17` whenever `L^2 - 2L >= 17/2`, i.e. `L >= 1 + sqrt(19/2) =
4.08221`, and the Riemann bound alone cannot do better (equality at `h = sqrt2/2`). Certified
exactly at `41/10` and `40823/10000`. Monotonicity in L (container nesting) extends to all
larger L.

**Tilt-spread no-go (P2b).** For `T_spr = {k pi/34}` and any phi: some `alpha <= delta = pi/68`,
some `alpha >= pi/4 - delta`, so `h <= 1/cos delta`, `rho < min(1+delta, sqrt2 - h k)`,
`k = cos 2 delta`. In the second regime `h(sqrt2 - hk)(g-16) = 17k h^2 - sqrt2(17 + L(1-k))h +
L^2 - 2L`, nonnegative for all `h` if `Delta(k) = 2(17 + L(1-k))^2 - 68k(L^2-2L) <= 0`;
`Delta` decreases in `k`, and `k >= 1 - 2(22/476)^2`. In the first regime `g` decreases in `h`
(`L/(1+delta) > sqrt2`) down to the switch point. Certified at `41/10` (`Delta = -3.79`) and
`4091/1000` (`Delta = -0.017`).

**Parameter attack.** `h > 1`: never universally admissible (above); tilt-dependent `h` up to
`1/cos(pi/68)` is covered by P2b, whose bound holds for all `h < sqrt2/k`. Directions: the
lemma uses only `E, F <= sqrt2 L`, valid for every phi. Offsets: the lemma holds for every
progression. So no parameter choice beats 4.1 (in fact 4.0823 universal / 4.091 for T_spr).

**Axis supremum (P2c).** `phi = 0`: `N = K floor(L/h)`, `K` = lines in `(0,L)`
`>= ceil(L/rho) - 1`. `N <= 16` with `q = floor(L/h)` forces `rho >= L/(K+1)`,
`h > L/(q+1)`, and `rho + h < sqrt2` (always, as `rho < sqrt2 - h`), so
`L(1/(K+1) + 1/(q+1)) < sqrt2`, maximal at `K = q = 4`: `L < 5/sqrt2`. Conversely every
`L < 5/sqrt2` is reached (`h, rho` slightly above `L/5`). Exact enumeration at
`L = 8839/2500 > 5/sqrt2`; part-A instance `N = 16` re-evaluated with brute-force chords.
Float scan (`disc_univ_float.py`, 91 directions x 120 h x 40 rho, ~3.5 min): best universal
reach per direction is maximal at `beta = 0` (3.5333 on the grid); e.g. 3.35 at 10 deg,
3.33 at 45 deg. Consistent with the producer's float remark.

## 3. Diagonal obstruction

Setting: all squares at signed angle `pi/4`, `phi = pi/4` (`alpha_i = 0`), `0 < h <= 1`,
`0 < rho < 1`. `D = V sqrt2`, `S(t) = 2 min(t, D - t)` on `(0,D)` (line `x + y = s`, chord
`sqrt2 s` resp. `sqrt2(2V - s)`). `N` is nonincreasing in `h`, so `h = 1` is the worst case.
With `u = t - D/2`: `floor(S) = #{j >= 1 : |u| <= a_j}`, `a_j = (D-j)/2`, `j = 1..6`
(`6 < D < 7`), so `N(rho,u0) = Σ_j #{k in Z : |u0 + k rho| <= a_j}`.

**Periodicity (missing in the tex, closes the "k >= 0, t0 in [0,1]" question).** The
progression `c0 + rho Z` equals `t0 + rho Z` with `t0 = (c0 - m_B) mod rho in [0, rho) ⊆ [0,1)`;
then every point with `k < 0` is `< 0` and has `S = 0`. The producer's B&B covers
`rho in [9/10,1]`, `t0 in [0,1]`, `k >= 0`, and drops only lines (for `t0 > rho`), which can only
lower its lower bound. Its per-box bound `floor(2 min(a, D_lo - b))` and the layer bound use
`D_lo <= D` (conservative). Hence the producer's certificate is valid for all `c0`.

**Independent exact method (P3).** `N` is upper semicontinuous in `(rho, u0)` (sum of indicators
of closed sets), so its minimum over the closed domain equals its minimum over open cells. The
breakpoints are `u0 = ±a_j (mod rho)`; their cyclic order changes only at critical
`rho = |x - y|/m`, `x, y in {±a_j}`, `m in N`. Between consecutive critical values (sorted exactly
in Q(sqrt2)) one rational `rho*` and one midpoint per cyclic gap represent every cell. Result:
`rho in [1/4, 1]`: 117 strips, 1404 cells, **exact minimum N = 18** (e.g. `rho ~ 0.92892`);
`rho <= 1/4`: layer bound `Σ_j floor(2a_j / rho) >= 72`. Float grid cross-check
(`disc_diag_float.py`) also gives 18.
So the aligned diagonal family gives `N(V) >= 18 > 16` for all admissible parameters: it
excludes nothing at V, with one unit of slack (the producer's "min leaf 17" is a lower bound).

## Remaining gap / what an adversary of this audit should attack

Nothing in items 1–3 is open. The DTLCOMMON domain is measure-negligible; all reach statements
labelled float in `DTL_REPAIRED.tex` (Phi({b}) values, "nothing outside near-common tilts
with fold <= b*", `Phi({pi/4}) ~ 4.596`) remain float. Part G (E1-like brackets, L > 3.57) and
check_facts.py were replayed (PASS) but not re-derived here. Attack first: my Q(sqrt2) sign test
and the u.s.c. cell argument in P3 (the only non-elementary step).
