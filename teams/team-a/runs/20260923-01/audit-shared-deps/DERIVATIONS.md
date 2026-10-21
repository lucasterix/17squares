# Own derivations of the shared inputs (worker audit-shared-deps, wave 4, run 20260923-01)

Everything below is re-derived from `PROBLEM.tex` and `TOKEN_STRUCTURE.tex` (archive, sha256 prefix
`4fd26bc29bda`, unchanged from `c317736` to `c6f8e6f`). No producer code was imported. Exact checks are in
`check_constants.py`, `check_kappa_types.py`, `check_geometry.py` and `check_versions.py`. Random or grid samples
are consistency tests of the analytic statements below, not their proofs.

## 0. Setting and conventions

A packing is admissible if seventeen closed unit squares lie in `[0,L]^2` and have pairwise disjoint
interiors; boundary contact is allowed. The unsigned tilt `t in [0, pi/4]` is the distance of the orientation
to `(pi/2)Z`. Put `c = cos t`, `a = sin t`, `w = a + c`, `K = ac`, so `w^2 - 1 = 2K = sin 2t`.

The fifteen-core class consists of the admissible packings with `L <= V` in which at least fifteen squares
have `t <= 1/64`. Select fifteen such squares `S_1..S_15`; `Q_1, Q_2` are the other two, with arbitrary tilts.
The constants are `V = 11689/2500`, `s = 3937/4000`, `d = V - 4s = 3693/5000`, `gamma = V - 4 = 1689/2500`,
`D = s + d = 34457/20000` and `h = s - d`. Bands `C_k = (ks + d, (k+1)s)` are open. The windows
`H_m = [m, m + gamma]` (`m = 0..4`) are closed, and `B = U_i B_i` with `B_i = (i + gamma, i + 1)` is open.

For a closed square `Q` and a line `l`, the chord is the open segment `l ∩ int Q`. It is empty on supporting
lines. `g_Q(x)` denotes the length of the vertical chord at abscissa `x`. A phase `a in I = (d, s)` is generic
when no probe `a + ks` equals an endpoint of a core `x`-interval; generic phases are cofinite in `I`.

## E0. Container enlargement and transposition — SOUND

*Statement.* An admissible packing in `[0,L]^2` with `L <= V` is admissible in `[0,V]^2`. The transposition
`tau(x,y) = (y,x)` maps admissible packings in `[0,V]^2` to admissible packings. It preserves unsigned tilts,
maps interiors to interiors and exchanges vertical and horizontal chords.
*Proof.* `[0,L]^2 ⊂ [0,V]^2`, and `tau` is an isometry fixing the container.
*Route match.* Every route applies its certificate to the enlarged packing, transposed where needed, and each
certificate domain contains it. JX and joint-lp use all positions and orientations of `Q_1, Q_2` inside the
container with `m = tan(|t|/2) in [0, 41422/100000]` and both signs; `41422/100000 > sqrt2 - 1` is checked
exactly. core-plus-x uses centres in `[1/2, V - 1/2]^2` and all normals `t in [0,1]`.

## P. TKPG consequences used by all three routes (re-derived; chain-audit-tkpg-ta1 found them SOUND in wave 2)

**P1 (chord profile).** Suppose `K > 0` and `e` is the horizontal offset from the centre. Then
`g(e) = 1/max(a,c)` for `|e| <= w/2 - min(a,c)`, `g(e) = (w/2 - |e|)/K` for `w/2 - min(a,c) <= |e| <= w/2`, and
`g(e) = 0` for `|e| >= w/2`. When `t = 0`, `g = 1` on `|e| < 1/2` and `0` elsewhere. For `0 <= z < 1` the set
`{g > z}` is therefore the open interval of length `f_z = w - 2zK = w - z(w^2 - 1)`, centred at the centre.
Write `f = f_gamma`. Since `f'(w) = 1 - 2 gamma w < 0` and `2 gamma > 1`, `f` is decreasing on `[1, sqrt2]`, and
so `f >= sqrt2 - gamma`. This formula was checked exactly (G1) on 300 squares, and both superlevel sets on each.

**P2 (core lemma).** `ell(t) = w - sin 2t` is nonincreasing on `[0, pi/4]`, because
`ell' = (c - a)(1 - 2w) <= 0`. It satisfies `ell(t) >= 1 - t - t^2/2 - t^3/6`, from `cos t >= 1 - t^2/2`,
`sin t >= t - t^3/6` and `sin 2t <= 2t`. At `t = 1/64` the right-hand side equals `1548095/1572864`, which
exceeds `s` by `2.29e-6` (exact). So every selected square satisfies `s <= ell(t)`.

The open axis-parallel core of side `s` centred at the square's centre lies in `int S_i`. For `p` in the core,
`|u·(p - z)| < (s/2) w <= 1/2`, because `s w <= ell w = 1 - (w-1)^2 (w+1) <= 1`; the polynomial identity is checked
exactly. Every axis-parallel line through the open core meets `S_i` in a chord of length at least 1, because the
offset satisfies `|e| < s/2 <= ell/2` and `{g >= 1}` has length `ell`.

**P3 (probes, tokens, pinned positions).** Take a generic `a in I`. The probes `a + ks`, `k = 0..3`, are exactly
`(a + sZ) ∩ (0,V)`, because `a - s < 0` and `a + 4s > V`. Each open core `x`-interval has length `s`, lies in
`(0,V)` and contains exactly one probe. A probe lies in at most four core intervals: the corresponding squares
have disjoint vertical chords of length at least 1 in `(0,V)`, and `V < 5`. The counts sum to 15, so they are
`(4,4,4,3)`, and `kappa(a)` is the index with count 3.

For generic `(a,b)` the fifteen cores contain fifteen distinct grid points, since open cores are disjoint. The
empty cell is therefore `(kappa(a), lambda(b))`. Probe indices are nonincreasing in the phase. By thm:tokens,
`kappa` and `lambda` are nondecreasing and, after transposition, `lambda == r`. Every core has a constant row,
and full-row cores have constant columns.

A core interval `(p, p+s)` has index `j` at every generic phase if and only if `p in [js, js+d]`. For
necessity, let `a -> d` and `a -> s`; sufficiency follows from `d < a < s`. Hence the column-`k` core of each full
row `l` has `x`-interval containing `C_k` and `y`-interval containing `C_l`, and each row-`r` core has
`y`-interval containing `C_r`.

The breakpoints of `kappa` are non-generic phases. Between consecutive non-generic phases every core index is
constant, so `kappa` is constant there.

**P5 (lem:gaps, repaired).** Let `D_1..D_4 ⊂ [0,V]` be intervals with disjoint relative interiors and lengths at
least 1, and let `E ⊂ [0,V]` be a nonempty open interval disjoint from them. Then `E ⊂ H_j` for some `j`.
If `j` of the `D_i` lie to the left of `E`, then `inf E >= j` and `sup E <= V - (4 - j) = j + gamma`. The
repair is needed: without `E ⊂ [0,L]` the statement is false (chain-audit gives `E = (10,11)` as a
counterexample). This was checked exactly (G3) on 3000 cases.

**P6 (cor:pin).** On a full probe line, four selected chords of length at least 1 are disjoint from the open
chord of `Q_j`, so P5 applies. The last clause, that `int Q_j` misses `B × C_l` for `l != r`, holds on every
line `y in C_l`, because the four row-`l` cores contain `C_l` in their `y`-intervals.

## R. Packing ⇒ family C's relaxation R (family-C REPORT §1, xaudit-C §1) — SOUND (one wording repair)

**Statement (quantifiers).** Let `P` be a packing of the fifteen-core class. Enlarge the container to `V` and
transpose so that `lambda == r`. Let `d = a_0 <= a_1 <= a_2 <= a_3 <= a_4 = s` be the breakpoints of `kappa`.
Then the following hold.

- (R0) `Q_j ⊂ [0,V]^2`, and `int Q_1 ∩ int Q_2 = ∅`.
- (R1) For every `l != r` and every `y in C_l`, each horizontal chord `c_j(y)` lies in one `H_m`, and
  `|c_1(y)| + |c_2(y)| <= gamma`.
- (R2) For every `y in C_r`, the same sum is at most `gamma + 1`.
- (R3) For every `k` and every phase `phi in I \ [a_k, a_{k+1}]`, the vertical chords at `x = ks + phi` each lie
  in one `H_m`, and their sum is at most `gamma`.
- (R4) For every `k` and every `x in C_k`, the vertical sum is at most `gamma + 1`.

**Proof.**

(R0) is admissibility.

(R1): by P3, `y` lies in the `y`-interval of all four row-`l` cores. By P2 the horizontal line at `y` meets the
four corresponding selected squares in chords of length at least 1. These four chords and `c_1(y)`, `c_2(y)`
are pairwise disjoint open subintervals of `(0,V)`. P5 gives the window condition. Adding lengths gives
`|c_1| + |c_2| <= V - 4 = gamma`.

(R2) and (R4) follow the same way from the three row-`r` cores, respectively the three full-row column-`k`
cores, whose intervals contain `C_r`, respectively `C_k`. This gives the bound `V - 3 = gamma + 1`.

(R3), generic `phi`: `phi` is not a breakpoint (P3), so `kappa(phi) != k`. The count at `ks + phi` is then 4,
and we argue as in (R1).

(R3), all `phi` in the open full piece:

- *Window condition.* `[0,V] \ B` is the disjoint union of the closed `H_m`, separated by the open `B_i`.
  Suppose a chord `c_j(x0)` is not inside one window. Being connected, it meets some `B_i`. Then
  `int Q_j ∩ (piece × B_i)` is a nonempty open set, so it contains a point whose abscissa is a generic phase.
  This contradicts the generic case.
- *Sum.* `g_j` is the section length of the open convex set `int Q_j`. It is concave and continuous on the open
  projection interval and 0 elsewhere, including at the endpoints, so `g_j` is lower semicontinuous on `R`.
  Taking generic `x_n -> x0` inside the piece gives `g_1(x0) + g_2(x0) <= liminf (g_1 + g_2)(x_n) <= gamma`.

**Completeness of the kappa model.** A nondecreasing `kappa` from a cofinite subset of `I` into `{0..3}` has
interval level sets in increasing order, so it is determined by `a_1 <= a_2 <= a_3`. Skipped values are
equal breakpoints.

**Objection O1 (wording; resolved by the proof above; not load-bearing).** xaudit-C §1(iii) says the sum budgets
"extend by continuity of open-chord lengths". Continuity fails at supporting lines. For example, an
axis-parallel `Q_j` has `g = 1` on `(x_j - 1/2, x_j + 1/2)` and `g = 0` at `x_j ± 1/2`. The property that is
true, and sufficient, is lower semicontinuity.

None of the three routes needs non-generic probes anyway. Every limit they take can be taken along generic
probes, which are cofinite, and the X-lines of JX and the JB rows of core-plus-x hold at every point of their
open sets directly.

## TY. Typing: A_j meets one band; A_j ⊂ [k_j s, (k_j+1)s + d]; A'_j ⊂ [rs, (r+1)s + d] — SOUND

Let `A_j = {g_j > gamma} = (x_j - f_j/2, x_j + f_j/2)`, and let `F_x` be the union of the open full pieces
`(ks + d, ks + a_k)` and `(ks + a_{k+1}, (k+1)s)`.

1. `A_j ∩ F_x = ∅`, because on `F_x` the chords satisfy `g_j <= gamma` by (R3).
2. `A_j ⊂ (0,V)` has length `f_j >= sqrt2 - gamma > d`. This is K1, `(gamma + d)^2 = (7071/5000)^2 < 2`,
   checked exactly with margin `1.356e-5`. The set `[0,V] \ J` consists of five closed intervals of length `d`,
   so `A_j` meets some band.
3. Suppose `A_j` met `C_k` and `C_{k+1}`. It would contain non-full column-`k` phases arbitrarily close to `s`,
   which forces `a_{k+1} = s`, and non-full column-`(k+1)` phases arbitrarily close to `d`, which forces
   `a_{k+1} = d`. Since `d < s`, this is impossible. Hence `A_j ⊂ [k_j s, (k_j + 1)s + d]`.
4. By (R1), `A'_j` misses every `C_l` with `l != r`. The components of `[0,V] \ U_{l≠r} C_l` have length `d`,
   except the one containing `C_r`, which is `[rs, (r+1)s + d]`. Since `|A'_j| > d`, it lies in that component.

**Presentation gap O2 (resolved by the proof above).** Item 4 is used as a fact by JX (A3), SC1 (eq:box) and
core-plus-x. TA1's text only implies it ("the same bound holds"); chain-audit repair 1 flagged the same point.

## T1. Segment lemma — SOUND

*Statement.* Suppose `A_j` lies in the component `K` of `[0,V] \ F_x` that contains the nonempty missing piece
`M_k = (ks + a_k, ks + a_{k+1})`. Then `a_k = d` or `a_{k+1} = s`.
*Proof.* Otherwise both `(ks + d, ks + a_k)` and `(ks + a_{k+1}, (k+1)s)` are nonempty open full pieces. Then
`K = [ks + a_k, ks + a_{k+1}]` has length at most `h = 0.24565`. But `h < d < f_j`, which is checked exactly.
JX §3.1 states the same thing as "`{kappa = k_j}` is initial, final or `I`".

## T2. Boundary-column lemma (master r2 review; JX §3.2; JOINT_BUDGET 3.3) — SOUND

*Statement.* If `k_j = 0`, then `kappa == 0`, i.e. `a_1 = s`. If `k_j = 3`, then `kappa == 3`, i.e. `a_3 = d`.
*Proof.* The container gives `x_j >= w_j/2`. Therefore
`sup A_j >= (w_j + f_j)/2 = 1 + (w_j - 1)(1 - gamma (w_j + 1)/2) >= 1 > s`. The identity is checked exactly, and
the factor is nonnegative because `gamma (sqrt2 + 1) < 2`. `A_j` is an interval that meets `(d, s)` and reaches
beyond `s`, so it contains `(s - eta, s)`. By TY.1 these are non-full column-0 phases, so `kappa = 0` near `s`;
since `kappa` is nondecreasing, `kappa == 0`. The mirror case uses `inf A_j <= V - 1 < 3s + d`.

All three written versions use exactly this argument. JX phrases it as a contradiction, `A_j ⊂ [0, b]` with
`b < s < 1 <= (w+f)/2`, where `w + f = 2w - gamma(w^2 - 1)` is concave with endpoint values `2` and
`2 sqrt2 - gamma`. The earlier fresh audit (chain-audit, task 5) had checked only the identity.

## T3 / F3. Domination (family C T3; xaudit-C F3) — SOUND, NOT LOAD-BEARING

*Statement (F3).* Suppose both fat intervals lie in the same component `K_k`, with `a_k = d` or `a_{k+1} = s`.
If `R(r, kappa)` holds for `Q_1, Q_2`, then `R(r, kappa == k)` holds for them.
*Proof.* Take the case `a_k = d`. Column `k` becomes missing at the phases `(a_{k+1}, s)`, which weakens its atoms,
since the full atoms imply the missing atom. Columns `j < k` are already full everywhere. Columns `j > k` become
full at their former missing phases. Those lines lie at `x >= (k+1)s + a_{k+1}`. Both squares end before
`ks + a_{k+1} + gamma/2`, because `(w - f)/2 = gamma K <= gamma/2`, and `gamma/2 < s`. So their chords on those
lines are empty and the full atoms hold trivially. The case `a_{k+1} = s` is the mirror image. T3 is the same
argument applied to the non-consecutive two-valued `kappa`.

*Usage.* No route uses T3 or F3. JX covers arbitrary `kappa` through Cki, Ckf and SW (skips included).
JOINT_BUDGET §7 lists them as not used. core-plus-x uses no typing. The grid check `check_kappa_types.py` also
confirms that the other columns' missing pieces are more than `gamma/2` away from `K_k` in all 284 hosting cases.

## CL. Component lemma (JOINT_BUDGET Lemma 3.1; JX §3.5 R-mode table) — SOUND

*Statement.*

- `[0,V] \ F_x` is the union of the gaps `[ks, ks + d]` (`k = 0..4`) and the sets `[ks + a_k, ks + a_{k+1}]`.
- The component containing a nonempty `M_k` is `K_k = [alpha_k, beta_k]`, where `alpha_k = ks + a_k` if
  `a_k > d` and `alpha_k = ks` otherwise, and `beta_k = ks + a_{k+1}` if `a_{k+1} < s` and
  `beta_k = (k+1)s + d` otherwise.
- `K_k` contains no other missing piece, and `K_k ⊂ [ks, (k+1)s + d]`.
- Every component without a missing piece is a gap or a single point, so it has length at most `d`.
- Every non-wall end of `K_k` is the end of an adjacent open full piece.

*Proof.*

- *Left end.* If `a_k > d`, the piece `(ks + d, ks + a_k)` is full. If `a_k = d` and `k >= 1`, the piece
  `(ks - eta, ks) ⊂ C_{k-1}` lies at column-`(k-1)` phases near `s`. These are full because `a_k < s`: `M_k` is
  nonempty, so `a_k < a_{k+1} <= s`.
- *Right end.* If `a_{k+1} = s` and `k <= 2`, the piece `((k+1)s + d, (k+1)s + d + eta) ⊂ C_{k+1}` lies at
  column-`(k+1)` phases near `d`. These are full because `a_{k+1} > a_k >= d`. If `a_{k+1} < s`, the piece
  `(ks + a_{k+1}, (k+1)s)` is full.
- *Separation.* If `M_k` and `M_{k+1}` are both nonempty, then `a_k < a_{k+1} < a_{k+2}`, so `d < a_{k+1} < s`.
  The full pieces `(ks + a_{k+1}, (k+1)s)` and `((k+1)s + d, (k+1)s + a_{k+1})` then separate them.
- *No other long components.* A degenerate point `ks + a_k` with `a_k = a_{k+1}` in `(d, s)` lies between two
  full pieces.

With T1 and T2 this gives JX's table of R-mode components: Ck const `[ks, (k+1)s + d]`, Cki `[ks, ks + b]`,
Ckf `[ks + b, (k+1)s + d]`, SW `[s, s + b]` and `[2s + b, 3s + d]`, with walls at `0` and `V`. It gives
joint-lp's class boundaries the same way.

## Classes. JX's 36 classes and joint-lp's six classes — SOUND (task 3)

**JX.**

- By TY and T1, each `{kappa = k_j}` is initial `(d, b)`, final `(b, s)` or all of `I`.
- If `k_1 < k_2`, the set `{kappa = k_1}` lies left of `{kappa = k_2}`, so it is initial and the other is final.
  T2 excludes the values 0 and 3. So `(k_1, k_2) = (1, 2)`, with `kappa = 1` on `(d, b)` and `2` on `(b, s)`;
  this is SW.
- If `k_1 = k_2 = k`, the class is const, i (for `k = 1, 2`) or f (for `k = 1, 2`). T2 leaves only const for
  `k = 0, 3`.

That gives 9 types, and `r = 0..3` gives 36 classes. The only symmetry JX uses is relabelling `Q_1 <-> Q_2`,
for the 32 same-component classes. There every row is label-symmetric: same ends, symmetric poke sums,
symmetric SAT. SW is tiled on the full grid.

**joint-lp.**

- The reflection `rho_x: x -> V - x` maps `C_k -> C_{3-k}`, `H_m -> H_{4-m}` (because `V - gamma = 4`), gaps to
  gaps and the probe `ks + phi` to `(3-k)s + (s + d - phi)`. So `R(r, kappa)` maps to `R(r, kappa~)` with
  `kappa~(phi) = 3 - kappa(s + d - phi)`, which is nondecreasing, with breakpoints `a~_j = s + d - a_{4-j}`.
- The reflection `rho_y` maps `r -> 3 - r`. Both reflections keep `m` and flip `sigma`, and every sign is tiled.
- Hence every configuration becomes const(k, r) with `k, r in {0,1}`, or switch(r) with `r in {0,1}` (from
  `(k_1, k_2) = (1, 2)`).
- The rows of const(k) use `X_L = ks` (a wall if `k = 0`) and `X_R = (k+1)s + d`. By CL, `K_k` lies in
  `[X_L, X_R]`, and both ends have adjacent full pieces for an arbitrary nondecreasing `kappa`. So the class
  rows are valid even though they ignore `b`.

`check_kappa_types.py` confirms both lists on all 816 `kappa` of an exact grid (284 hosting pairs, with skips and
degenerate breakpoints) and on 1500 exact squares (Part B). Five deliberate mutations are all detected: dropping
the T2 premise, dropping K1, removing SW, a wrong const end, and a wrong switch end.

## WL. Window-limit poke rows and poke sums (JX §4.2; JOINT_BUDGET 2.4, 2b) — SOUND

*Statement.* Suppose `(X - eta, X)` consists of full lines (R-mode) or of X-lines (X-mode), and
`A_j ⊂ [X, ∞)`. Let `p = X - (x_j - w_j/2)`. Then:

- `p <= gamma K_j`, and `p <= 0` when `K_j = 0`.
- If `p > 0`, the chord of `Q_j` at `x = X` is bounded by the two edges incident to the leftmost vertex, has
  length `p/K_j`, and lies in some `H_M` with `M in {0..4}`. The poke rows state exactly this.
- If both squares satisfy the hypothesis at the same `X`, then `p_1 K_2 + p_2 K_1 <= gamma K_1 K_2`.

*Proof.*

- `x_j - f_j/2 >= X` gives `p <= (w_j - f_j)/2 = gamma K_j`. Also `gamma K < min(a,c)`, which is equivalent to
  `gamma max(a,c) < 1`, true because `gamma < 1`.
- The neighbours of the leftmost vertex lie `a` and `c` further right. So for `0 < p < min(a,c)` the line meets
  exactly the two incident edges, and the chord length is `p(a/c + c/a) = p/K`.
- Take generic `x_n -> X^-`. These lines are full, or they are X-lines, so each chord `c_j(x_n)` lies in some
  `H_{m_n}`. Pass to a subsequence with `m_n = M`. Near `X` the chord endpoints are affine in `x`, so the limit
  chord satisfies `M <= y_lo(X)` and `y_hi(X) <= M + gamma`.
- Poke sums: `g_j(x_n) -> p_j/K_j` when `p_j > 0`. When `p_j <= 0`, `g_j(x_n) = 0 >= p_j/K_j`. The sum atom gives
  `<= gamma`; multiply by `K_1 K_2 >= 0`. If `K_j = 0`, then `p_j <= 0`.

Exact checks G4a-c (1500 squares) confirm the edge identification, the length `p/K`, the equivalence of the poke
rows with the window condition, and the nesting and convergence of the chords.

## SAT — SOUND (standard)

Two closed convex polygons with disjoint interiors are weakly separated by a line parallel to an edge of one of
them. An edge normal `n` of `Q_i` gives the condition `sigma n·(z_2 - z_1) >= 1/2 + (|n·u_o| + |n·v_o|)/2`.
The converse is immediate. G5 checks this on 1200 exact pairs (702 overlapping, 498 disjoint) against the exact
overlap area.

## AH1 (thm:anisotropic) — SOUND (used only by core-plus-x)

Suppose `int Q` avoids `B × J`. At every `x in B`, the vertical chord avoids `J`, so it lies in a closed gap of
length `d`. Hence `{g > d}`, an open interval of length `f_d` (P1, `d < 1`), avoids `B`, and so `f_d <= gamma`.
Symmetrically, avoiding `J × B` gives `f_gamma <= d`. Adding the two inequalities gives `2w <= (gamma + d) w^2`,
hence `gamma + d >= 2/w >= sqrt2`, contradicting K1. When `t = 0` both superlevel sets have length `1 > gamma, d`.

core-plus-x's (AN) combines this with P6: `int Q_j` misses `B × C_l` for `l != r`, so it meets `B × C_r`; it also
meets `C_k × B_m` for some `k, m`. G6 confirms the statement on 804 squares, 104 of them structured and
near-extremal. G6-control shows the check is not vacuous: at `s'` (where `gamma + d' > sqrt2`) a square avoiding
`B × J'` exists, while at `s` the same square meets `B × J`.

## CF1 (lem:overlap, cor:connected) — SOUND (used only by core-plus-x, Theorem A)

Take lines `y_1 < y_2 = y_1 + h` with `h < 1`, both crossing `int Q`. The midpoints of closed vertical segments of
length `h` inside `Q` form the rectangle `|u·(z - z_0)| <= (1 - h|u_y|)/2`, `|v·(z - z_0)| <= (1 - h|v_y|)/2`. Its
vertical extent has half-length `(w - h)/2`. The midpoint height `y_1 + h/2` lies strictly inside it, so an open
set of abscissae has both segment endpoints in `int Q`.

core-plus-x applies this within the single band `C_r`, whose height is `h < 1`. A union of pairwise overlapping
open intervals is an open interval, so `G_x(Q)` is connected. cor:connected across consecutive windows `B_i` is
checked by G7.

## SC1 interface — directions consistent (SC1 itself: sc1-audit SOUND, wave 2; not re-audited here)

SC1 says `f_1 + f_2 <= D` with `D = 34457/20000 = s + d`, at the same scale and conventions. Each route uses it
in the correct direction:

- JX-R certifies `f1_lo + f2_lo > D` on each of its 920 leaves.
- joint-lp certifies each regime box by `f1_lo + f2_lo > s + d`.
- core-plus-x kills a box in S1 when `f_min >= D - F_low`, with `F_low = 14142135/10^7 - gamma < sqrt2 - gamma`,
  and in P1 when `f_min1 + f_min2 > D`. Both are strict and exact.

## M1 — not needed

The exclusion of the fifteen-core class already says that at least three tilts exceed `1/64`. The mentions of
"with M1" in JOINT_BUDGET §7 and CORE_PLUS Corollary B are superfluous; xaudit-joint-lp-decide and
xaudit-core-plus-x said the same.
