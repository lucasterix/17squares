# STRUCT — full-square insets in the fifteen-core class (family A-STRUCT)

Worker `structural-alternative`, Team A round 20260922-01, baseline `c91f22d4`.
Nothing here is a packing, changes the certified bound 4.5625, or excludes the
fifteen-core class. All statements are necessary conditions for an actual
packing in the class; the direction is always
"actual packing in the class  ⟹  statement".

## 0. Setting and conventions

- Container `[0,V]^2`, `V = 11689/2500`, `gamma = V - 4 = 1689/2500`. Seventeen unit
  squares with pairwise disjoint interiors; boundary contact allowed.
- Fifteen selected squares ("near-axis") have unsigned tilt `t in [0, 1/64]`
  (unsigned tilt: the orientation reduced mod `pi/2` to `[-pi/4, pi/4]`, in absolute value).
  Width `w(t) = cos t + sin t in [1, w(1/64)]`; the horizontal projection of the square
  is `[c_x - w/2, c_x + w/2]`, likewise vertically.
- Core side `s` with `s <= ell(1/64) = w - sin 2t |_{1/64}` (audited: `s = 3937/4000` and
  `s' = 12303/12500` both qualify via the Taylor bound `1548095/1572864`), `d = V - 4s`,
  `I = (d, s)`, `C_k = (ks + d, (k+1)s)`, `B_i = (i + gamma, i + 1)`, `B = U B_i`.
  Every near-axis square has an OPEN centred axis-parallel core `(p, p+s) x (q, q+s)`,
  `p = c_x - s/2`, `q = c_y - s/2`, inside its interior; every axis-parallel line through the
  open core meets the square in an open chord of length `>= 1` (chord profile of
  `TOKEN_STRUCTURE.tex`, section 2).
- Audited input (TKPG, `cor:packing`, `thm:tokens`): after a transposition the missing
  row `lambda == r` is constant; the twelve cores of rows `l != r` have `p_{k,l} in [ks, ks+d]`
  and `q_{k,l} in [ls, ls+d]`, one per column; the three cores of row `r` have
  `q in [rs, rs+d]`; for every generic phase `a in I` (generic = no probe `a + ks` equals a
  core endpoint) each of the fifteen cores contains exactly one of the probes `a + ks`,
  `k = 0..3`, the three row-`r` cores contain the probes with `k != kappa(a)`, and `kappa`
  is nondecreasing on the generic phases (extended to a step function on `I` with
  breakpoints `d = a_0 <= a_1 <= a_2 <= a_3 <= a_4 = s`, `kappa = k` on `(a_k, a_{k+1})`).
- `lem:gaps` (audited with the repair `E subset [0,L]`): on a line carrying four disjoint
  chords of length `>= 1`, every open interval `E subset [0,V]` whose relative interior
  misses them lies in one closed window `[m, m+gamma]`, `m in {0,..,4}`.
- New constants (exact): `iota := (1-s)/2`, `sigma_0 := 1 - d/64`, `delta_0 := sigma_0 - s`.
  Official scale: `iota = 63/8000`, `sigma_0 = 316307/320000`, `delta_0 = 1347/320000 > 0`.
  Alternate scale `s'`: `iota' = 197/25000`, `delta_0' = 27/6400 > 0`.
  Also `eps := sqrt2 - gamma - d >= 339/25000000 > 0` (enclosure `141421356/10^8 < sqrt2`).

## 1. Lemma W (full-square insets)

**W1 (walls).** For every near-axis square, `p >= (w-s)/2 >= iota` and
`p + s <= V - (w-s)/2 <= V - iota`; the same for `q`.

*Proof.* `S subset [0,V]^2` gives `c_x - w/2 >= 0`, `c_x + w/2 <= V`; substitute
`p = c_x - s/2` and use `w >= 1 > s`. ∎

**W2 (separation).** Let `S, S'` be unit squares with unsigned tilts `<= 1/64`, disjoint
interiors, both inside `[0,V]^2`, centres `c, c'`, `Delta = c' - c`. If `|Delta_y| <= d` then
`|Delta_x| >= sigma_0 = 1 - d/64`. Symmetrically, if `|Delta_x| <= d` then `|Delta_y| >= sigma_0`.

*Proof.* Two convex polygons with disjoint interiors are separated by a line parallel to
an edge of one of them (separating axis theorem): there is a unit edge normal `n` of `S`
or `S'` with `|n . Delta| >= h_S(n) + h_{S'}(n)`, where `h` is the half-width (support
function). For a unit square with edge directions `e_1, e_2`, `h(n) = (|n.e_1| + |n.e_2|)/2`;
for its own normal this is `1/2`, for the other square's normal it is
`(|cos(theta - theta')| + |sin(theta - theta')|)/2 >= 1/2`. Hence `|n . Delta| >= 1`.
Write the orientation of the square owning `n` as `theta` with `|sin theta| = sin t`,
`cos theta = cos t`, `t <= 1/64`. Two cases.
(a) `n = ±(-sin theta, cos theta)`: `1 <= |Delta_y| cos t + |Delta_x| sin t <= d + |Delta_x| sin(1/64)`,
so `|Delta_x| >= (1-d)/sin(1/64) >= 64(1-d) > 16 > V`; but both centres lie in `[1/2, V-1/2]`,
so `|Delta_x| <= V - 1`. Contradiction.
(b) `n = ±(cos theta, sin theta)`: `1 <= |Delta_x| cos t + |Delta_y| sin t <= |Delta_x| + d sin(1/64)
<= |Delta_x| + d/64` (using `cos t <= 1`, `sin x <= x`). Hence `|Delta_x| >= 1 - d/64`. ∎

Remark: the exact bound is `(1 - d sin(1/64))/cos(1/64) > sigma_0`; the rational `sigma_0`
is rounded in the safe direction.

**W3 (full rows).** For every full row `l != r` and every column `k`,
`P^-_k := ks + iota + k delta_0 <= p_{k,l} <= P^+_k := ks + d - iota - (3-k) delta_0`.
Consequently the core contains `G_k x (q, q+s)` with `G_k := (P^+_k, P^-_k + s)`, and
`G_k` strictly contains `C_k` on both sides.

*Proof.* The four cores of row `l` have `p_{k,l} in [ks, ks+d]`, hence are ordered
`p_0 < p_1 < p_2 < p_3` (as `d < s`), and their bottoms lie in `[ls, ls+d]`, so any two
have `|Delta q| = |Delta c_y| <= d`. W2 gives `p_k - p_{k-1} >= sigma_0`. Chaining from
W1: `p_0 >= iota` gives `p_k >= iota + k sigma_0 = ks + iota + k delta_0`;
`p_3 <= V - s - iota = 3s + d - iota` gives `p_k <= 3s + d - iota - (3-k) sigma_0
= ks + d - iota - (3-k) delta_0`. A core `(p, p+s)` with `P^- <= p <= P^+` contains
`(P^+, P^- + s)`, nonempty because `P^+ - P^- = d - 2 iota - 3 delta_0 < s`. Finally
`P^+_k < ks + d` and `P^-_k + s > (k+1)s` since `iota > 0`. ∎

**W4 (exceptional row).** Order the three row-`r` cores by their left coordinates
`p^(1) < p^(2) < p^(3)` and let `k_i(a)` be the probe index of core `i` at a generic phase
`a` (core `i` contains `k_i(a) s + a`). Then:
(i) `k_1(a) < k_2(a) < k_3(a)` and `{k_1(a), k_2(a), k_3(a), kappa(a)} = {0,1,2,3}`, i.e.
`k_i(a)` is the `i`-th smallest element of `{0,1,2,3} \ {kappa(a)}`;
(ii) `p^(i) <= m_i := inf_a (k_i(a) s + a)` and `p^(i) + s >= M_i := sup_a (k_i(a) s + a)`;
(iii) `p^(1) >= iota`, `p^(i+1) - p^(i) >= sigma_0`, `p^(3) + s <= V - iota`.
Define recursively `L_1 = max(M_1 - s, iota)`, `L_{i+1} = max(M_{i+1} - s, L_i + sigma_0)`,
`U_3 = min(m_3, V - s - iota)`, `U_{i} = min(m_i, U_{i+1} - sigma_0)`. Then
`L_i <= p^(i) <= U_i`, and core `i` contains the vertical strip over `(U_i, L_i + s)`.

*Proof.* The three cores have bottoms in `[rs, rs+d]`, so W2 applies to every pair:
the left coordinates are pairwise at least `sigma_0` apart (in particular distinct), which
is (iii) together with W1 for the extreme cores. For (i): the three cores are disjoint
open intervals of length `s`, ordered left to right; each contains exactly one probe of the
generic phase `a` (an open interval of length `s` contains at most one point of `a + sZ`,
and exactly one when no endpoint is a probe), the twelve full-row cores contain the
probes `a + ks` of columns `0..3` in their rows, and by `cor:packing` the row-`r` cores
contain the probes with index `!= kappa(a)`; disjoint intervals contain distinct probes,
and containment respects the order, so the indices increase with `i`. (ii) is the
closure of "core `i` contains `k_i(a)s + a` for every generic `a`" (the generic phases are
dense in `I`; `p^(i) < k_i(a)s + a < p^(i) + s` passes to `<=` in the limit). The
recursion combines (ii) and (iii). ∎

**Corollary K (admissible `kappa`).** (a) `kappa` never jumps by two or more: if `kappa = k`
on a nonempty piece and `kappa = k'` on the next nonempty piece, then `k' = k + 1`.
(b) If `kappa` jumps `k -> k+1` at `a*` and `k+1 -> k+2` at `a** > a*`, then `a** - a* >= delta_0`.
(c) Whenever `L_i > U_i` for some `i`, no configuration exists.

*Proof.* (a) Suppose the jump at `a*` is from `k` to `k' >= k+2`. Below `a*` the index
multiset is `{0..3} \ {k}`, so by W4(i) core `i` has index `i-1` for `i <= k` and `i` for
`i >= k+1`; above `a*` it has index `i-1` for `i <= k'` and `i` for `i > k'`. For
`i in {k+1, k+2}` (both `<= k'`) the index drops from `i` to `i-1` at `a*`, so core `i`
contains `is + a` for `a < a*` and `(i-1)s + a` for `a > a*`; by W4(ii)
`p^(i) <= (i-1)s + a*` and `p^(i) + s >= is + a*`, i.e. `p^(i) = (i-1)s + a*`. Then
`p^(k+2) - p^(k+1) = s < sigma_0`, contradicting W4(iii). (b) The same pinning gives
`p^(k+1) = ks + a*` and `p^(k+2) = (k+1)s + a**`, so W4(iii) reads `s + a** - a* >= sigma_0`.
(c) is immediate. ∎

Remark. The classical relaxations allow every nondecreasing `kappa` (family C only shows
that non-consecutive types are *dominated*); Corollary K excludes them outright, and
constrains the phase distance of consecutive jumps.

**W5 (vertical analogue).** For full rows `l != r` define `Q^-_l`, `Q^+_l` by chaining
through consecutive full rows only: `Q^-_0 = iota` if `0 != r`; `Q^-_l = max(ls, Q^-_{l-1} + sigma_0)`
if `l-1, l != r`; `Q^-_l = ls` if `l - 1 = r`; `Q^+_3 = V - s - iota` if `3 != r`;
`Q^+_l = min(ls + d, Q^+_{l+1} - sigma_0)` if `l, l+1 != r`; `Q^+_l = ls + d` if `l+1 = r`.
Then `Q^-_l <= q_{k,l} <= Q^+_l` for every column `k`, and every full-row core of row `l`
contains the horizontal strip over `G'_l := (Q^+_l, Q^-_l + s)`, which strictly contains `C_l`
on at least one side (both sides when `l` is not adjacent to `r`).

*Proof.* Cores of the same column in two consecutive full rows have `p in [ks, ks+d]`,
hence `|Delta p| <= d`, and W2 (transposed) gives `|Delta q| >= sigma_0`; the row ranges order
them. Walls from W1. No information is assumed about the row-`r` square of the column,
hence the chain stops at row `r`. ∎

## 2. Theorem X (extended full lines)

Let `X_3 := U_k G_k`, `X_4 := X_3 ∩ U_i (U_i, L_i + s)` (from W3, W4, as functions of `r`
and `kappa`), `Y_4 := U_{l != r} G'_l`. Let `Q_1, Q_2` be the two remaining squares,
`A_j = (x_j - f_j/2, x_j + f_j/2)` their open intervals of vertical chords `> gamma`
(`f_j = w_j - gamma (w_j^2 - 1)`, exact for a trapezoidal chord profile because
`sin 2t = w^2 - 1`), `A'_j` the horizontal analogue. Then:

1. for every `x in X_4`, each open vertical chord of `Q_j` at `x` lies in one closed window
   `[m, m+gamma]` and the two chord lengths sum to at most `gamma`;
2. for every `x in X_3`, the two chord lengths sum to at most `1 + gamma`;
3. for every `y in Y_4`, the horizontal chords lie in windows and sum to at most `gamma`;
4. `A_j ∩ X_4 = ∅` and `A'_j ∩ Y_4 = ∅` for `j = 1, 2`;
5. `X_4` contains the classical full set `{a + ks : a in I generic, k != kappa(a)}` and
   `Y_4` contains `U_{l != r} C_l`; both containments are strict (positive extra length,
   e.g. `7821/160000` for `Y_4` at `r = 3`).

*Proof.* (1) For `x in X_4` there is `k` with `x in G_k`, so by W3 the three full-row
column-`k` cores contain `x` in their `x`-range, and by W4 some row-`r` core does too.
Each of these four near-axis squares has an open vertical chord of length `>= 1` at `x`
(a line through the open core). The chords of `Q_1, Q_2` at `x` are open intervals inside
`[0, V]` whose relative interiors miss those four chords (disjoint interiors), so
`lem:gaps` puts each in a window; the six disjoint open chords have total length `<= V`,
so the two remaining ones sum to `<= V - 4 = gamma`. (2) Three chords `>= 1` give
`<= V - 3`. (3) For `y in Y_4` pick `l` with `y in G'_l`; the four column cores of row `l`
contain `y` (W5) and the argument of (1) applies horizontally. (4) On `A_j` the chord of
`Q_j` exceeds `gamma`, the window length. (5) For generic `a` and `k != kappa(a)`,
`x = a + ks in C_k subset G_k`, and the row-`r` core `i` with `k_i(a) = k` satisfies
`m_i <= x <= M_i`, `U_i <= m_i`, `L_i + s >= M_i`. Strictness from W3/W5. ∎

## 3. Proposition G (no gap hiding, with margin)

For every admissible `kappa` and every `k in {1,2,3}`, `X_4 ⊇ (ks, ks + iota)` or
`X_4 ⊇ (ks + d - iota, ks + d)`. Hence every component of `(0,V) \ X_4` inside the gap
`[ks, ks+d]` has length `<= d - iota`, no fat interval `A_j` lies in a gap, and the margin
is `f_j - (d - iota) >= (sqrt2 - gamma - d) + iota > iota = 63/8000`. The wall gaps
`(0, d]`, `[4s, V)` cannot contain `A_j` either (`x_j >= w_j/2 >= 1/2` gives
`sup A_j > 1/2 + d/2 > d`; mirror on the right). Therefore each `A_j` meets the missing
set `{ks + a : kappa(a) = k}` — the classical conclusion — but now with margin `> iota`
instead of `eps = 1.36e-5`.

*Proof.* Full rows: `G_{k-1} ⊇ (ks, ks + iota)` because `P^-_{k-1} + s = ks + iota + (k-1)delta_0`
and `P^+_{k-1} < ks`; `G_k ⊇ (ks + d - iota, ks + d)` because `P^+_k <= ks + d - iota`.
Row `r`, by W4(i) `k_1 in {0,1}`, `k_2 in {1,2}`, `k_3 in {2,3}`, each nonincreasing in `a`:
- `k = 1`, core 1. If `k_1 == 0`: `U_1 <= m_1 = d`, `L_1 >= iota`, so core 1 ⊇ `(d, s + iota)`
  ⊇ `(s, s + iota)`. If `k_1 == 1` (then `kappa == 0`, `k_2 == 2`, `k_3 == 3`):
  `U_1 <= U_2 - sigma_0 <= U_3 - 2 sigma_0 <= V - s - iota - 2 sigma_0 = s + d - iota - 2 delta_0`
  and `L_1 + s >= M_1 = 2s`, so core 1 ⊇ `(s + d - iota, 2s)`. If `k_1` switches `1 -> 0` at
  `a* in (d, s)`: `m_1 = a*`, `M_1 = s + a*`, so core 1 ⊇ `(a*, a* + s)` ⊇ `(s, s + d)`.
- `k = 3`, core 3, mirror: `k_3 == 3` gives `U_3 <= V - s - iota`, core 3 ⊇ `(3s + d - iota, 4s)`;
  `k_3 == 2` (then `kappa == 3`, `k_1 == 0`, `k_2 == 1`) gives `L_3 >= iota + 2 sigma_0`,
  core 3 ⊇ `(3s, 3s + iota + 2 delta_0)`; a switch `3 -> 2` at `a*` gives core 3 ⊇
  `(2s + a*, 3s + a*)` ⊇ `(3s, 3s + d)`.
- `k = 2`, core 2. `k_2 == 1` (then `k_1 == 0`): `L_2 >= iota + sigma_0`, `U_2 <= m_2 = s + d`,
  core 2 ⊇ `(s + d, 2s + iota + delta_0)` ⊇ `(2s, 2s + iota)`. `k_2 == 2` (then `k_3 == 3`):
  `U_2 <= V - s - iota - sigma_0 = 2s + d - iota - delta_0`, `L_2 + s >= M_2 = 3s`, core 2 ⊇
  `(2s + d - iota, 3s)`. Switch `2 -> 1` at `a*`: core 2 ⊇ `(s + a*, 2s + a*)` ⊇ `(2s, 2s + d)`.
Intersecting with the full-row guarantee gives the claim; the length bound follows since
`X_4` meets the gap in an end interval of length `>= iota`, and `f_j >= sqrt2 - gamma > d`
(`gamma + d = 7071/5000 < sqrt2`). ∎

`struct_lemma.py` re-derives `X_4` from the recursion (not from this case list) and checks
Prop G on 165 breakpoint triples (a sample, for the case analysis; the proof is the text
above): 63 triples are excluded by Corollary K, all others satisfy Prop G with the worst
free component in a gap exactly `d - iota = 29229/40000`.

## 4. Exact tests (`struct_lemma.py` → `struct_tests.json`; all `Fraction`)

For each witness: `(r, kappa)`, then `A_j ∩ X_4`, `A'_j ∩ Y_4`, a one-line certificate
(a rational `x` with the guaranteed cores and the chord `> gamma`), and the full Theorem X
budget/window checks.

| Witness (source) | class data | `A_x ∩ X_4` length | certificate `x`, chord − gamma | Theorem X |
|---|---|---|---|---|
| `thm:negative` single square, centre `(67/50,67/50)`, frame `(21/29,20/29)` (TOKEN_STRUCTURE) | `r=0`, `kappa == 0` | `395871/134560000 ≈ 2.94e-3` | `x = 459664289/269120000 ≈ 1.70803`, `18851/6400000 ≈ 2.9e-3`; full col 1 + row-`r` core 1 | violated (also `A_y ∩ Y_4` by the same amount) |
| PAIR-WITNESS `Q_1` (master r2), centre `(4556719/3364000, 112277907/33640000)` | `r=3`, `kappa`: 1 on `(d,(s+d)/2)`, 2 after | `47563/6728000 ≈ 7.07e-3` | `x ≈ 0.98859`, `47563/6720000 ≈ 7.08e-3`; full col 0 + row-`r` core 1 | violated |
| PAIR-WITNESS `Q_2` (reflection in `x = V/2`) | same | `47563/6728000` | `x ≈ 3.68701`, `7.08e-3`; full col 3 + core 3 | violated (`A_y ∩ Y_4` ≈ 9.1e-4 too) |
| N1 near miss `Q_2` (family C), frame `(697/985,696/985)` | `r=3`, `kappa == 1` | `306160099/38809000000 ≈ 7.89e-3` | `x ≈ 3.68742`, `≈ 7.89e-3`; full col 3 + core 3 | violated (`Q_1` passes) |
| `s'` witness `Q_2` (family C, exact `R` witness at `s' = 12303/12500`) | `r=3`, `kappa == 1`, scale `s'` | `5179048971/659181620000 ≈ 7.86e-3` | `x ≈ 3.68741`, `≈ 7.86e-3`; full col 3 + core 3 | violated (`Q_1` passes) |

Interpretation of the certificate line: at the displayed `x`, three full-row cores of the
named column and the named row-`r` core are guaranteed to contain `x` (W3/W4), so the
vertical line carries four chords `>= 1` plus the chord of `Q_j` of length `gamma + (chord − gamma)`;
the total exceeds `V = 4 + gamma`. This is a contradiction with disjoint interiors, not a
budget heuristic.

E1 control (`e1_control.py` → `e1_control.json`): E1 has exactly 10 squares with tilt
`<= 1/64` (indices 1,2,6,9,10,11,12,14,15,16; the other 7 have `tan(tilt) > 1/63`), so it
is NOT in the fifteen-core class and Lemma W's class statements do not apply to it. Its
class-free ingredients hold on E1: W1 for all 10 near-axis squares; W2 for all 19 pairs
with `|Delta y| <= d` or `|Delta x| <= d` (minimum separation exactly 1 `>= sigma_0`).

## 5. What is new relative to TA1 + SC1 + R, exactly

1. **Exact, class-level, independent of chord budgets:** W1–W5 constrain the *positions*
   of the fifteen cores (range of each full-row core shrinks from `d` to `d - 2 iota - 3 delta_0
   = 227271/320000 ≈ 0.7102`; phase intervals widen from `I` to `I'_k ⊋ I`); Corollary K excludes every
   `kappa` that skips a value and every pair of consecutive jumps closer than `delta_0`.
   The relaxations (pinned+phase, `R`, TA1, SC1) allow all of these.
2. **Every known exact witness of the weaker relaxations violates Theorem X**, with margins
   `2.9e-3` to `7.9e-3` (table above). In particular the exact `R` witness at `s'` violates
   Theorem X at `s'`: so `R ∧ X` is strictly stronger than `R` as a relaxation (exact example),
   and Theorem X does not depend on `gamma + d < sqrt2` — it is a different mechanism from
   the one that separates `s` from `s'`.
3. **Prop G lifts the decisive margin of the gap-hiding branch** (the only branch where the
   heuristic infimum of `R`'s excess is near zero, `4 eps`) from `eps = 1.36e-5` to more than
   `iota = 63/8000`; this is the margin an interval certificate would need.
4. **Tightened centre boxes** for `Q_j`: from `A'_j ∩ Y_4 = ∅`, e.g. at `r = 3`,
   `y_j >= 3s + iota + 2 delta_0 + f_j/2` (shift `+0.0163` versus eq. (box) of SAME_CELL), and
   `A_j` avoids the widened bands.
5. **Not shown (honest limits):** at the official scale no configuration feasible for `R`
   is known, so I cannot exhibit a configuration that `R` accepts and `X` rejects at `s`
   (only at `s'`). Conversely I cannot show that `X` excludes nothing new at `s`. The
   shifted PAIR-WITNESS family (`explore_pair.py`, `explore_pair_grid.py`, 289 exact
   mirror-symmetric shifts) never satisfies pinned + Theorem X simultaneously — a sample,
   not a proof that `W` closes the pinned+phase relaxation (that route stays refuted/blocked).
   Theorem X is a necessary condition; it excludes no part of the fifteen-core class by itself.

## 6. Vulnerable steps for the adversary

(i) W2 case (a): the bound `|Delta_x| <= V - 1` and the choice of the representative
orientation; (ii) W4(i): probe order = spatial order of the row-`r` cores; (iii) the
closure step W4(ii) (density of generic phases); (iv) Prop G's case list versus the
recursion in code (the code does not use the case list); (v) the chord `>= 1` on lines
through the *open* core and the open/closed conventions of `lem:gaps`; (vi) `Y_4`: the
chain is deliberately broken at row `r`.
