# JOINT_BUDGET — an exact LP relaxation of family C's relaxation `R`, and its certified tiling

Worker `joint-lp-decide`, Team A run 20260923-01, family A-JOINT. Continuation of run-01
`joint-budget-relaxation` (commit `70ac1e4`). Everything below is stated for the official scale

    V = 11689/2500,  s = 3937/4000,  d = V - 4s = 3693/5000,  gamma = V - 4 = 1689/2500,
    D := s + d,  C_k = (ks + d, (k+1)s),  H_m = [m, m + gamma]  (m = 0..4).

`R` is a RELAXATION (two squares plus combinatorial data); it is not a packing. Labels follow
WORKER_RULES: PROVED / COMPUTED_RIGOROUS / CONDITIONAL / HEURISTIC.

## 0. Summary of what is claimed

* (PROVED, sec. 2-3) For every configuration of `R(r, kappa)` there is a relabelling of the two squares
  and a reflection of the picture after which the configuration satisfies every row of one of six
  explicit linear systems `LP(class, tilt box)`, for any tilt box containing its two tilts
  (classes const00, const01, const10, const11, switch0, switch1).
* (PROVED, sec. 4) LP infeasible on a tilt box (with an exact Farkas vector) implies that no
  configuration of `R` of that class has its two tilts in that box.
* (COMPUTED_RIGOROUS, sec. 5) The whole tilt domain of each of the six classes is tiled; every box is
  either outside `F <= D` or LP-infeasible with a stored exact Farkas certificate; an independent
  verifier (own constraint functions, own interval code, no imports from the producer) accepts all
  certificates and the partition. A second tiling WITHOUT the `F <= D` pruning is reported in sec. 5.
* (candidate, sec. 7) Hence `R` has no configuration with `F <= D` at the official scale; with
  xaudit-C sec. 1 (packings satisfy `R`) and SC1 (`F <= D`), the fifteen-core class is empty at every
  `L <= V`. This is a CANDIDATE needing an adversary; it does not touch packings with three or more
  tilted squares, so it does not close G.

## 1. The relaxation `R(r, kappa)` (as defined by family C; derivation audited in xaudit-C sec. 1)

Two closed unit squares `Q_j = z_j + R_{t_j}[-1/2,1/2]^2`; a missing row index `r` (constant after
transposition); `kappa` a nondecreasing step function on `I = (d, s)` with breakpoints
`d = a_0 <= a_1 <= a_2 <= a_3 <= a_4 = s`, `kappa = k` on `(a_k, a_{k+1})`. Atoms:
(R0) container `Q_j subset [0,V]^2`; disjoint interiors (a separating edge normal).
(R1) every row `l != r`, every generic `y in C_l`: each open horizontal chord of `Q_j` lies in one
closed `H_m` (gap atom), and the two chord lengths sum to `<= gamma` (sum atom). (R2) row `r`:
sum `<= gamma + 1`. (R3) column probes `x = ks + phi`, `phi in I` generic with `kappa(phi) != k`
("full"): gap atom and sum `<= gamma`. (R4) `kappa(phi) = k` ("missing"): sum `<= gamma + 1`.
Generic-phase rule: probes avoid knots and breakpoints; one-sided limits on knot-free intervals.

Dependency (inherited-audited, not re-audited here): every admissible packing in `[0,V]^2` whose
fifteen squares other than `Q_1, Q_2` have unsigned tilt `<= 1/64` satisfies `R(r, kappa)` for some
`r, kappa` after transposition (archive `.../r3_20260922/xaudit-family-C/REPORT.md` sec. 1, built on
TOKEN_STRUCTURE / TKPG). A packing in `[0,L]^2` with `L <= V` is one in `[0,V]^2`.

## 2. Necessary conditions of `R` for a single square (PROVED)

Tilt reduction. `R_{90deg} Q_0 = Q_0`, so every square has a tilt `t in (-45, 45]` degrees. Write
`m = tan(|t|/2) in [0, sqrt2 - 1]`, `sigma = sign t` (`+1` for `t = 0`), `c = cos t = (1-m^2)/(1+m^2)`,
`a = |sin t| = 2m/(1+m^2)`, frame `u = (c, sigma a)`, `v = (-sigma a, c)`, `Q = {p : |u.(p-z)| <= 1/2,
|v.(p-z)| <= 1/2}`. Width `w = c + a`, `K := a c`. The tiling uses `m in [0, MMAX]`,
`MMAX = 41422/100000 > sqrt2 - 1` (`MMAX^2 + 2 MMAX - 1 > 0`, exact).

**Lemma 2.1 (chord profile).** For `a > 0` the vertical chord of `Q` at `x = x_z + e` has length
`ell(e) = (w/2 - |e|)/K` for `w/2 - min(a,c) <= |e| <= w/2`, the constant `1/max(a,c) >= 1` for
`|e| <= w/2 - min(a,c)` (a trapezoid), and `0` for `|e| >= w/2`; for `a = 0` it is `1` on
`|e| < 1/2` and `0` outside. The same holds for horizontal chords (the square is invariant under
`R_{90}`).
*Proof.* From the extreme vertex the two adjacent edges have slopes `tan t` and `-cot t` in absolute
value; at horizontal distance `p` from it the chord is `p(a/c + c/a) = p/K` until the nearer
neighbouring vertex (horizontal distance `min(a, c)`), then constant `min(a,c)/K = 1/max(a,c)`. QED.

**Lemma 2.2 (fat interval).** `{e : ell(e) > gamma}` is the open interval of length
`f = w - 2 gamma K = w - gamma (w^2 - 1)` centred at `x_z` (as `w^2 = 1 + 2K`). On `w in [1, sqrt2]`,
`f` is decreasing (`f'(w) = 1 - 2 gamma w < 0` since `2 gamma > 1`), so
`f >= sqrt2 - gamma > d`: indeed `(gamma + d)^2 = 49999041/25000000 < 2`, i.e.
`eps := sqrt2 - gamma - d > 0` (`eps = 1.356e-5`). Also `f <= w` and `(w - f)/2 = gamma K`.

**Lemma 2.3 (fat containment (P)).** Let `A_j = (x_j - f_j/2, x_j + f_j/2)`. `A_j` is disjoint from
every open full column piece: the full pieces of column `k` are `(ks+d, ks+a_k)` and
`(ks+a_{k+1}, (k+1)s)` (when nonempty); on them every chord is `<= gamma` (gap atom: the chord lies in a
set of length gamma; this holds at generic probes and extends to the whole open piece by continuity of
`ell` for `a > 0`; for `a = 0` the set `{ell = 1}` is open and would contain generic probes). The same
for horizontal chords and full rows `C_l`, `l != r`. PROVED.

**Lemma 2.4 (poke rows (K)).** Let `X` be a boundary such that the open interval `(X - eta, X)` lies
in a full column piece for small `eta > 0`, and suppose `A_j subset [X, +inf)`. Put
`p = X - (x_j - w_j/2)` (poke depth). Then either `p <= 0` ("nopoke": `x_j - w_j/2 >= X`) or
`p > 0` and there is `M in {0,...,4}` with `p >= 0`, `n_lo.((X, M) - z_j) >= 1/2` and
`n_hi.((X, M + gamma) - z_j) >= 1/2`, where `n_lo, n_hi` are the outward unit normals of the two edges
at the leftmost vertex, `n_lo` the one with negative y-component:
`sigma = +1: (n_lo, n_hi) = (-u, v)`; `sigma = -1: (-v, -u)`.
*Proof.* From `A_j subset [X, inf)`: `p <= (w - f)/2 = gamma K < min(a, c)` (as `gamma max(a,c) < 1`).
If `p > 0` then `K > 0`, and the line `x = X` meets exactly the two edges at the leftmost vertex
(the neighbouring vertices are at horizontal distance `>= min(a,c) > p`), so its chord is
`[y_lo, y_hi]` with `y_lo` on the line `n_lo.(q - z) = 1/2`, `y_hi` on `n_hi.(q - z) = 1/2`.
Chords at probes `xi -> X^-` are nonempty, continuous in `xi`, each in some `H_{m(xi)}`, `m(xi)` in a
finite set, `H_m` closed: the limit chord `[y_lo, y_hi] subset H_M` for some `M`; and `[y_lo, y_hi]`
lies in `[0, V]`, so `M in {0..4}`. On the line `x = X`, `y -> n_lo.((X,y) - z)` has slope
`n_lo,y < 0` (`-a` resp. `-c`, and `a > 0`), equals `1/2` at `y_lo`; so `M <= y_lo` iff
`n_lo.((X,M) - z) >= 1/2`. Symmetrically `y_hi <= M + gamma` iff `n_hi.((X, M+gamma) - z) >= 1/2`
(slope `n_hi,y > 0`). The leftmost vertex is `z + (-u+v)/2` (`sigma = 1`) resp. `z + (-u-v)/2`
(`sigma = -1`), whose edges have outward normals `{-u, v}` resp. `{-u, -v}`. QED.
The other sides by reflection: right side `X_R` (full piece `(X_R, X_R + eta)`):
`sigma = 1: (n_lo, n_hi) = (-v, u)`, `sigma = -1: (u, v)`; bottom side `Y_B` (horizontal chords at
`y -> Y_B^-`, point `(M, Y_B)` beyond the LEFT edge, `(M + gamma, Y_B)` beyond the RIGHT edge):
`sigma = 1: (-u, -v)`, `sigma = -1: (-v, u)`; top side: `sigma = 1: (v, u)`, `sigma = -1: (-u, v)`.
(Table `POKE_NORMALS` in `verify_certs.py`; `jlp.py` derives the same pair by the sign of the normal
component; the two agree, and both are tested in `controls.py` C3/C5.)

**Walls (W).** `x_j - w_j/2 >= 0`, `x_j + w_j/2 <= V`, same in `y` (container). PROVED.

## 2b. Pair conditions (PROVED)

**(Sigma) poke sums.** If both squares satisfy the hypothesis of 2.4 for the same `X`, the sum atom at
probes `xi -> X^-` gives `ell_1 + ell_2 <= gamma` there, with `ell_j = p_j/K_j` if `p_j > 0`, else 0.
Since `p_j/K_j <= ell_j` also when `p_j <= 0`, and multiplying by `K_1 K_2 >= 0`:
`K_2 p_1 + K_1 p_2 <= gamma K_1 K_2` (for `K_1 = 0`: `p_1 <= gamma K_1 = 0`, so the left side is `<= 0`).

**(S) separation.** Disjoint interiors of two convex polygons iff a separating line parallel to an
edge exists: for some `n in {u_1, v_1, u_2, v_2}` and sign `e`:
`e n.(z_2 - z_1) >= 1/2 + (|n.u_o| + |n.v_o|)/2` (`o` = the other square). Eight options.

## 3. Coverage: every configuration of `R` falls in one of six LP classes (PROVED)

Let `F_x` be the union of the open full column pieces; `M_k = (ks + a_k, ks + a_{k+1})` the missing
piece of column `k` (possibly empty).

**Lemma 3.1 (components).** `[0,V] \ F_x` is the union of the gaps `G_k = [ks, ks+d]` (`k = 0..4`) and
the sets `[ks + a_k, ks + a_{k+1}] cap C_k`. Its connected component containing a nonempty `M_k` is
`K_k = [alpha_k, beta_k]` with `alpha_k = ks + a_k` if `a_k > d`, else `ks`; `beta_k = ks + a_{k+1}` if
`a_{k+1} < s`, else `(k+1)s + d`. It contains no other missing piece. Every component containing no
missing piece is a single gap or a single point, of length `<= d`.
*Proof.* If `a_k > d`, `(ks+d, ks+a_k)` is full, so the component starts at `ks + a_k`. If
`a_k = d`, the gap `G_k` is in the complement; left of `ks` lies column `k-1` near phase `s`, which is
full because `kappa(s^-) >= k` (`kappa` takes the value `k` on `M_k` and is nondecreasing), so the
component starts at `ks` (for `k = 0`: at `0`). Symmetrically on the right (`kappa(d^+) <= k`).
Two missing pieces `M_k, M_{k+1}` are separated: both nonempty forces `d < a_{k+1} < s`, so both
`(ks + a_{k+1}, (k+1)s)` and `((k+1)s + d, (k+1)s + a_{k+1})` are full. A component without missing
pieces consists of gap points and degenerate points `ks + a_k` with `a_k = a_{k+1}`; such a point lies
between two nonempty full pieces unless it is a gap endpoint. QED.

**Lemma 3.2 (fat intervals).** `A_j subset K_{k_j}` for some `k_j` with `M_{k_j}` nonempty, and the
horizontal fat interval of each square lies in `[rs, (r+1)s + d]` (with `0`, `V` at `r = 0, 3`).
*Proof.* `A_j subset (x_j - w_j/2, x_j + w_j/2) subset [0,V]` (container), `A_j` is connected, open and
disjoint from `F_x` (Lemma 2.3), so it lies in one component; its length `f_j > d` (Lemma 2.2)
excludes the components of Lemma 3.1 without missing piece. Rows: the full rows are all `C_l`,
`l != r`; the long component is row `r`'s. QED.
(This step is where `gamma + d < sqrt2` is used; at `s' = 12303/12500` it fails and the exact `R`
witness of family C hides a fat interval in a gap — see `controls.py` C1.)

**Lemma 3.3 (boundary columns; internal to `R`).** If `k_j = 0` then `a_1 = s` (`kappa == 0`); if
`k_j = 3` then `a_3 = d` (`kappa == 3`). *Proof.* `x_j >= w_j/2`, so the right end of `A_j` is
`>= (w+f)/2 = 1 + (w-1)(1 - gamma(w+1)/2) >= 1 > s` (`gamma(1+sqrt2)/2 < 0.82`). If `a_1 < s` then
`beta_0 = a_1 < s`, contradiction. Mirror for column 3. QED. (This is the master's boundary-column
argument, here derived from atoms of `R` alone.)

**Proposition 3.4 (classes).** For every configuration of `R(r, kappa)`: either both `A_j` lie in the
same `K_k`, or (after relabelling) `A_1 subset K_1`, `A_2 subset K_2`, with `d < a_2 < s`.
*Proof.* Different columns `k_1 < k_2`: by 3.3 neither is 0 or 3 (e.g. `k_1 = 0` forces
`kappa == 0`, so `M_{k_2}` is empty). So `{k_1,k_2} = {1,2}`; `M_1 = (s+a_1, s+a_2)`,
`M_2 = (2s+a_2, 2s+a_3)` nonempty give `d <= a_1 < a_2 < a_3 <= s`. QED.

**Lemma 3.5 (the LP rows hold).** Define the types
* `const(k, r)`: both squares; column boundaries `X_L = ks` (wall `0` if `k = 0`),
  `X_R = (k+1)s + d` (wall `V` if `k = 3`); row boundaries `Y_B = rs` (wall if `r = 0`),
  `Y_T = (r+1)s + d` (wall if `r = 3`);
* `switch(r)`: variable `a in [d, s]`; `Q_1`: `X_L = s`, `X_R = s + a`; `Q_2`: `X_L = 2s + a`,
  `X_R = 3s + d`; rows as above.
Rows of a type: for each square and non-wall side: (P) `fat` (`x - f/2 >= X_L` etc.); the disjunction
{`nopoke`} or {`poke exists` and `poke m=M lo/hi`, `M = 0..4`} of Lemma 2.4; for wall sides (W).
Pair rows: `pokesum` at every boundary shared by both squares (const: `L` if `k >= 1`, `R` if
`k <= 2`; both types: `B` if `r >= 1`, `T` if `r <= 2`) and the separation disjunction (S).
Claim: a configuration with both `A_j subset K_k` satisfies all rows of `const(k, r)` (for an arbitrary
nondecreasing `kappa`), and one with `A_1 subset K_1`, `A_2 subset K_2` satisfies all rows of
`switch(r)` with `a = a_2`.
*Proof.* const: `K_k subset [ks, (k+1)s + d]` gives (P). Lemma 2.4 needs a full piece `(X - eta, X)`
at `X = ks`: column `k-1` near phase `s`, full since `kappa(s^-) >= k`; at `X = (k+1)s + d`: column
`k+1` near phase `d`, full since `kappa(d^+) <= k`. Its hypothesis `A_j subset [X, inf)` is (P).
(Sigma) at the same probes. Rows: every row `l != r` is full. switch: `A_1 subset K_1 subset [s, s+a_2]`
(`beta_1 = s + a_2` as `a_2 < s`); full pieces: left of `s`, column 0 near phase `s`
(`kappa(s^-) >= 2`); right of `s + a_2`, `(s + a_2, 2s)` (nonempty, `kappa = 2 != 1` there, or larger);
`A_2 subset [2s + a_2, 3s + d]`; left of `2s + a_2`, `(2s + d, 2s + a_2)` (nonempty, `kappa <= 1`
there); right of `3s + d`, column 3 near `d` (`kappa(d^+) <= 1`). QED.

**Symmetries.** (i) `x -> V - x` maps configurations of `R(r, kappa)` to configurations of
`R(r, kappa~)`, `kappa~(phi) = 3 - kappa(s + d - phi)` (nondecreasing), since `C_k <-> C_{3-k}`,
`H_m <-> H_{4-m}` (`V - gamma = 4`), `[0,V]` is invariant and chords are reflected; the tilt changes
sign, `m` is unchanged; `K_k <-> K_{3-k}`. (ii) `y -> V - y`: `r <-> 3 - r`, `kappa` unchanged, tilt
changes sign. (iii) relabelling `Q_1 <-> Q_2` preserves `R`. Hence every configuration can be brought
to one with both squares in `K_0` or `K_1` and `r in {0,1}` (classes const00, const01, const10,
const11) or to the switch situation with `r in {0,1}` (switch0, switch1). The tiling covers both signs
of both tilts, `m in [0, MMAX]`; for const classes one of each unordered pair of tilt cells (the
relabelled configuration lies in the other ordering). No class is left out: `r in {2,3}` is (ii);
distinct columns are (1,2) only (3.4); "different rows" cannot occur (all rows `!= r` are full, 3.2);
the transposed (constant `kappa`, varying row) picture is the same `R` after transposition; fat
intervals in gaps are impossible (3.2).

## 4. The LP on a tilt box and the direction of every relaxation (PROVED)

A tilt box is `(sigma_j, [m_j^0, m_j^1])`, `j = 1, 2`. Enclosures (both codes): `c in [c(m^1), c(m^0)]`,
`a in [a(m^0), a(m^1)]` (monotone on `[0,1]`); `w` is unimodal with maximum `sqrt2` at `sqrt2 - 1`:
`w_lo = min(w(m^0), w(m^1))`, `w_hi = w(m^1)` if `m^1 <= 4142/10000 < sqrt2-1` (jlp) resp. if the box
does not contain `sqrt2 - 1` (verifier, `max` of the ends), else `141421357/10^8 > sqrt2`;
`f in [f(w_hi), f(w_lo)]` (Lemma 2.2); `K` = product of intervals; every row coefficient is
evaluated by interval arithmetic from these (an enclosure over the box).

Variable box: `x_j in [X_L^min + f_lo/2, X_R^max - f_lo/2]` (walls: `0`, `V`; for switch
`X_R^max = 2s` for `Q_1`, `X_L^min = 2s + d` for `Q_2`), same in `y`; `a in [d, s]`. Every
configuration of the class with tilts in the box lies in it (by (P)/(W), `f >= f_lo`, `w >= f`).

Linearisation (jlp, `Lin.linearize`): a row `sum_i alpha_i(theta) delta_i <= beta(theta)`
(`delta = z - z_c`, `|delta_i| <= h_i`, enclosures `alpha_i in [alpha_i^-, alpha_i^+]`,
`beta <= beta^+`) implies `sum_i mid(alpha_i) delta_i <= beta^+ + sum_i rad(alpha_i) h_i`, because
`sum (mid - alpha_i(theta)) delta_i <= sum rad h`. So the relaxed row is implied by the exact one for
every parameter in the box: the LP is a relaxation in the correct direction.

Decision (`jlp.decide2`): single-square trees (branch on the disjunctions side by side, prune by LP),
then every surviving pair of leaves with the pair rows, then the eight separation options. An
infeasible LP returns a Farkas vector `y >= 0` verified exactly (`y^T A >= 0` on the shifted variables
including bound rows, `y^T b < 0`), which proves emptiness of that branch.

**Theorem 4.1.** If every branch of the tree for `(class, box)` carries a valid Farkas certificate,
no configuration of `R` of that class has tilts in the box. *Proof.* Such a configuration satisfies
the always-rows and one option of every disjunction (3.5), i.e. all rows of one branch, contradicting
its certificate. QED.

**Independent verification (verify_certs.py).** For a leaf with multipliers `y_i` on rows `g_i <= 0`
(its own derivation of each row from sec. 2, own interval class, own enclosures), it writes
`sum y_i g_i(theta, z_c + delta) = sum_v C_v(theta) delta_v + E(theta)` and checks
`E.lo - sum_v h_v max|C_v| > 0` — a lower bound of the combination over the whole tilt box and
variable box, contradicting `g_i <= 0`. It uses no LP and no code of the producer, and also checks
that each leaf uses only rows valid on its branch, that every disjunction is split into all options,
that all surviving leaf pairs are certified, and that the boxes partition the domain.

## 5. Results (COMPUTED_RIGOROUS)

`tile.py CLASS 16 512 9` (initial 16x16 grid per sign pair, split into quadrants while LP-feasible):

| class | inf boxes | regime (F > D) | splits | unresolved | witness | verifier (Farkas leaves, min margin) |
|---|---|---|---|---|---|---|
| switch0 | 744 | 328 | 16 | 0 | 0 | 22677, 5.98e-4 — COMPLETE |
| switch1 | 1509 | 328 | 271 | 0 | 0 | 85042, 3.75e-6 — COMPLETE |
| const00 | 468 | 216 | 52 | 0 | 0 | 80143, 5.13e-5 — COMPLETE |
| const01 | 1754 | 265 | 497 | 0 | 0 | 570641, 3.09e-7 — COMPLETE |
| const10 | 1754 | 265 | 497 | 0 | 0 | 554151, 3.09e-7 — COMPLETE |
| const11 | 3677 | 340 | 1163 | 0 | 0 | 1773973, 4.16e-6 — COMPLETE |

No box stayed unresolved and no LP point ever passed `myR.py` (no `R` witness). The finest boxes have
m-width `MMAX/128`. const01 and const10 give identical counts, as transposition predicts.
The run without `F <= D` pruning (`TILE_NOREGIME=1`, `certs_full/`) is recorded in sec. 5b/5d.

### 5b. Strong form (no `F <= D` pruning; `TILE_NOREGIME=1`, directory `certs_full/`)

| class | inf | split | unres | witness | independent verifier |
|---|---|---|---|---|---|
| switch0 | 1072 | 16 | 0 | 0 | COMPLETE, 32801 leaves, min margin 5.985e-4 |
| switch1 | 1837 | 271 | 0 | 0 | COMPLETE, 100978 leaves, min margin 3.745e-6 |
| const00 | 1218 | 230 | 0 | 0 | COMPLETE, 247877 leaves, min margin 1.141e-5 |
| const01 | 3039 | 837 | 0 | 0 | COMPLETE, 1205544 leaves, min margin 3.087e-7 |
| const10 | 3039 | 837 | 0 | 0 | COMPLETE, 1168814 leaves, min margin 3.087e-7 |
| const11 | patch: the 340 regime boxes of the weak run re-tiled without pruning (`TILE_ROOTS_FROM`, `certs_patch/`); status in sec. 5d | | | | |

The boxes with `F > D` are LP-infeasible as well, so for the classes marked COMPLETE here the result
does not use SC1.

### 5d. const11 without pruning: 230 UNRESOLVED boxes, all in `F > D`

The strong form was completed for five classes. For const11 a full no-pruning rerun was stopped
(machine overload) and replaced by a PATCH: the 340 `regime` boxes of the verified weak run were
re-tiled without pruning (`TILE_ROOTS_FROM=certs/const11.jsonl.gz tile.py const11 16 512 3`,
`certs_patch/const11.jsonl.gz`, summary with every unresolved box in
`certs_patch/const11.summary.json`). Result: 2822 LP-infeasible boxes, 904 splits, **230 boxes still
LP-feasible at the minimum m-width `MMAX/512 = 20711/25600000`**, no `R` witness. Independent
verifier in patch mode: 2822 boxes, 1774752 Farkas leaves verified, min margin 5.269e-6, 230 uncovered
(INCOMPLETE, as stated). All 230 lie in
`F > D` (they are sub-boxes of weak-run regime boxes), so Theorem J (`F <= D`) is unaffected, but the
strong form "no `R` configuration at all" is NOT established for const11.
The closest LP point (HEURISTIC) had `myR` total excess `4.37e-3`. A local search from it
(`explore/fd_search*.py`, HEURISTIC) converged to the exact rational configuration of
`c2_counterexample.py`: `r = 1`, `kappa == 1`, `Q_1` axis-parallel with centre `(s + 1/2, s + 1/2)`,
`Q_2` at tilt just below 45 degrees near the opposite corner of the cell; exact total excess
`7.26e-5`, seven violated atoms each of order `eps` (`<= 1.38e-5`), `F - D = 0.0158`. So `R` itself is
`eps`-close to feasible in the `F > D` part of const11: excluding that part needs SC1 (actual cores)
or a new mechanism, not finer boxes. The same exact configuration REFUTES family C's CONJECTURED C2
as literally stated ("fat intervals meeting missing bands => total excess >= 2 eta = 0.0315"):
COMPUTED_RIGOROUS, `c2_counterexample.py` (its `Q_2` fat interval overshoots `2s + d` by `6.9e-6`, so a
variant of C2 requiring containment is not refuted).

### 5c. On the expected `eps`-barrier

The brief expected the 45-degree gap-hiding family (`eps = 1.36e-5`) to need very fine boxes. In the
regime `F <= D` it does not: that family places a fat interval over a GAP, which Lemma 3.2 excludes exactly (length
`f >= sqrt2 - gamma > d`), before any LP is set up; inside the six classes the LP points that the
tiling encountered never came within `0.039` (const11), `0.047` (const01), `0.062` (switch1),
`0.068` (const00) of `R`-feasibility in total `myR` excess (HEURISTIC information from the split
records; the minimum is near family C's proper-configuration value `2 eta = 0.0315`). The finest
certified boxes have m-width `20711/12800000` (const11). The "min margin" column is the verifier's
exact positive lower bound of the combined Farkas inequality (unnormalised); only its sign matters.

Controls (`controls.py`, all PASS): C1 at `s'` the family-C witness satisfies every LP row of its
(gap) type and `decide2` is FEASIBLE on its point box and on a `2e-6` box — the LP is not
over-constrained on a genuine `R` configuration; the gap type is empty at the official scale
(`f > d`); C2 PAIR-WITNESS satisfies all single-square and separation rows and fails exactly the row
`pokesum B`, i.e. the atom (row `C_2` sum at `y -> 3s^-`) it fails in `R`; C3 3056 random
`R`-satisfying single squares (const11/const01) satisfy the jlp rows, C3v 9252 checks of the
`var`-boundary code path, C5 the verifier's own row functions on the same squares, C6 separation rows
hold iff interiors are disjoint (3000 pairs) and pokesum rows hold on 10499 pairs within the boundary
chord budget; C4 E1 has 7 squares tilted above 1/64 (not in the class). `tamper_test.py`: the
verifier rejects zeroed multipliers, missing options, rows from another branch, missing pairs and false
regime claims. Genuine switch single squares satisfying all their atoms were not found in 30000
random draws (discovery only), so the switch rows are direction-tested through the shared code path
(C3v) and the verifier rows, not on switch samples.

## 6. Provenance and changes to run-01 code

`base/` holds byte copies from `70ac1e4` (sha256: joint_lp.py `4e52c28e…`, myR.py `0e61862e…`,
regressions.py `33c9fcf0…`, tests_lp.py `7beb55e7…`). `myR.py`, `regressions.py` are unchanged.
`jlp.py` is a rewrite of `joint_lp.py`; the substantive change is a BUG FIX: run-01 set
`w_lo = w(m0)` on boxes with `m1 > 4142/10000`, which is not a lower bound when `m1 > sqrt2 - 1`
(w decreases there) — a non-conservative enclosure for boxes at or right of 45 degrees. Run-01 only
used point boxes, where it is harmless. Other changes: scale parameter, canonical row names,
certificate trees, `var_boxes` derived from the sides.

## 7. Result statement, dependencies, remaining gap

**Theorem J (candidate `TEAM-A-R02-JOINT-TILE`, COMPUTED_RIGOROUS given the certificates).** At the
official scale there is no configuration `(Q_1, Q_2, r, kappa)` satisfying all atoms of `R(r, kappa)`
with `f_1 + f_2 <= s + d`. Moreover (strong form, same status) no configuration at all of the classes
switch0, switch1, const00, const01, const10, i.e. every configuration of `R` is, up to the symmetries of
sec. 3, of class const11 with `F > D` (where 230 boxes remain LP-feasible and `R` is `eps`-close to
feasible, sec. 5d).

**Corollary (CONDITIONAL on xaudit-C sec. 1 and SC1; SC1 is used only for const11, i.e. both
exceptional squares with fat intervals in one interior cell, in the part `F > D`).**
No admissible packing of seventeen unit squares in `[0,L]^2`, `L <= V`, has fifteen squares of unsigned
tilt `<= 1/64` rad. With M1 (at least two tilts `> 1/64`): every admissible packing at `L <= V` has at
least THREE squares of unsigned tilt `> 1/64` rad. E1 (seven tilted squares) is consistent with this.

Dependencies: xaudit-C sec. 1 (packings satisfy `R`; TOKEN_STRUCTURE/TKPG), SC1 (`F <= D`), M1 for the
reformulation. Not used: RP3/RP4, MP6/MP7, TEAM-A-R01-STRUCT, RP4O1, the `4 eps` conjecture, any
endpoint-phase lemma, family-C's T1-T3 or xaudit F3 (re-derived in sec. 3 from `R`).

Vulnerable steps for the adversary: Lemma 3.1/3.5 (components under arbitrary `kappa`, fullness of the
probe neighbourhoods), Lemma 2.4 (edge identification, the bound `p < min(a,c)`), the tilt reduction
and `MMAX`, the enclosure of `w` near 45 degrees, the verifier's row functions (`POKE_NORMALS`), and
the inherited derivation of `R` itself (in particular the gap atom at pokes, which is where both
exclusion mechanisms bite).

Remaining gap to G: all packings with at least three squares of tilt `> 1/64` rad outside the
restricted domains of FF1/RP3/RP4/MP6/MP7. The final Lean objective is untouched.

What `R` loses relative to packings (so that an `R` statement is scoped correctly): the fifteen
near-axis squares enter only through the band/gap structure (their exact positions, the three row-`r`
cores' positions and the full squares around cores are forgotten); an `R` witness would therefore not
be a packing, while an `R` exclusion excludes packings only through xaudit-C sec. 1.
