# Actual exceptional-row core geometry: definitions, the relaxation `R_core`, lemmas

Family A-CORE, Team A round 20260922-01, worker `core-row-geometry`. Baseline commit `c91f22d4`.
Scope: the fifteen-core class only (hypotheses of cor:packing of
`archive/packing17_proof_7pc6f5x7/responses/master-parallel-20260922/TOKEN_STRUCTURE.tex` at `L <= V`,
container enlarged to `V` if necessary). Nothing here changes the certified global bound 4.5625; G stays open.

## 0. Setting and conventions

`V = 11689/2500`, `s = 3937/4000`, `d = V - 4s = 3693/5000`, `gamma = V - 4 = 1689/2500`, `D = s + d = 34457/20000`,
`h = s - d = 4913/20000`, `I = (d, s)`, `C_k = (ks + d, (k+1)s)` (open), `B_i = (i + gamma, i + 1)` (open),
`B = U_i B_i`, `J = U_k C_k`. Exact facts used: `C_k` is a proper subinterval of `B_k`; `gamma < d < s < 1`;
`h < 1`; `gamma + d = 7071/5000 < sqrt2` (`7071^2 = 49999041 < 5*10^7`); `eps := sqrt2 - gamma - d > 0`.

Squares are closed; `int Q` is the interior; "interiors disjoint, boundary contact allowed" throughout. Chords are
OPEN interior chords `{y : (x,y) in int Q}` (vertical) or `{x : (x,y) in int Q}` (horizontal); a supporting edge line
has an EMPTY interior chord (STATUS correction 9). "Generic phase" `a in I`: `a + ks` (k = 0..3) is not an endpoint of
any of the fifteen core x-intervals (x-generic); y-generic likewise; generic phases are cofinite in `I`
(audit-tokens-pin-aniso, definition adopted here).

For a unit square with unsigned tilt `t in [0, pi/4]`: `w = cos t + sin t`, `f = w - gamma (w^2 - 1)` = length of the
open interval of probe coordinates whose chords exceed `gamma` (the "fat interval"), centred at the centre coordinate
(TOKEN_STRUCTURE, chord profile). `f >= sqrt2 - gamma > d` for every tilt (TA1's proof; needs `gamma + d < sqrt2`).

Inherited, audited facts used (control/claims.json: TKPG, TA1, SC1, all "inherited-audited"; none re-audited here):
* (T) after transposing coordinates the missing row `lambda == r` is constant; the twelve cores in rows `l != r` have
  fixed cells `(k,l)`, left coordinate in `[ks, ks+d]`, bottom in `[ls, ls+d]`; the three cores of row `r` have bottoms
  `b_i in [rs, rs+d]` and left coordinates `p_1 < p_2 < p_3`; for generic `a`, the probes `a + ks`, `k != kappa(a)`,
  lie one in each `(p_i, p_i + s)`; `kappa` is nondecreasing on generic phases (thm:tokens, cor:packing).
* (P) cor:pin (with the repair `E subset [0,L]`): for generic `a` and `k != kappa(a)`,
  `int Q_j cap ({a+ks} x B) = empty`; for `l != r`, `int Q_j cap (B x C_l) = empty`.
* (A) thm:anisotropic: `int Q_j` meets `B x J` and `J x B`. cor:connected: `F_x(Q) = proj_x(int Q cap (R x B))` and
  `F_y(Q)` are nonempty open intervals. lem:overlap.
* (S) SC1: `F = f_1 + f_2 <= D` for the two remaining squares (both tilts > 2.40 deg; one > 18.19 deg).

`Q_1, Q_2` are the two remaining (non-core) squares, centres `z_j = (x_j, y_j)`, unsigned tilts `t_j`.

## 1. The shadows `G_x(Q_j)` (BRIEF task 1)

**Definition.** `G_x(Q) := proj_x( int Q cap (R x C_r) )`, the open x-shadow of the part of `int Q` inside the
exceptional band. Likewise `F_x(Q) := proj_x( int Q cap (R x B) )` (cor:connected). Since `C_r subset B_r subset B`,
`G_x(Q) subset F_x(Q)`.

**Lemma 1 (PROVED).** In the fifteen-core class with `lambda == r`, for `j = 1, 2`, `G_x(Q_j)` is a nonempty open
interval. Moreover `x_j in G_x(Q_j)`.

*Proof.* Openness: projection of an open set. Interval: let `Y = proj_y(int Q_j) cap C_r`, an open interval (both
factors are open intervals). For `y in Y` the open horizontal chord `c(y)` of `Q_j` at height `y` is a nonempty open
interval and `G_x(Q_j) = U_{y in Y} c(y)`. Any two heights `y_1 < y_2` in `Y` satisfy `y_2 - y_1 < |C_r| = h < 1`, so
lem:overlap (two horizontal lines at distance `< 1` crossing the interior of a unit square have chords whose
projections overlap in a nonempty open interval) gives `c(y_1) cap c(y_2) != empty`. A union of pairwise intersecting
open intervals is an open interval (any two points lie in the union of two intersecting intervals, which is an
interval). Nonemptiness: by (A) `int Q_j` meets `B x J = U_l (B x C_l)`; by (P) it misses `B x C_l` for every
`l != r`; hence it meets `B x C_r subset R x C_r`. Finally `x_j in G_x(Q_j)`: the vertical chord through the centre is
`(y_j - 1/(2 cos t_j), y_j + 1/(2 cos t_j))` (for `t in [0,pi/4]` the constraint `|eta cos t| <= 1/2` dominates
`|eta sin t| <= 1/2`), of length `>= 1`; Lemma 2(b) below gives `y_j in [rs + f_j/2, rs + D - f_j/2]`, and
`f_j/2 + 1/2 > d` (as `f_j > d > 2d - 1`) shows that this chord meets `C_r = (rs + d, (r+1)s)` from either side. QED

**Lemma 2 (PROVED; TA1's argument, restated).** (a) For `l != r` the horizontal fat interval
`A'_j = (y_j - f_j/2, y_j + f_j/2)` misses `C_l`; hence (b) `A'_j subset [rs, rs + D]`, i.e.
`y_j in [rs + f_j/2, rs + D - f_j/2]`; (c) the vertical fat interval `A_j = (x_j - f_j/2, x_j + f_j/2)` meets exactly
one band `C_{k_j}`, `A_j subset [k_j s, k_j s + D]`, and `kappa(a) = k_j` for every generic `a` in
`T_j = (A_j cap C_{k_j}) - k_j s`.
*Proof.* (a) If `y in A'_j cap C_l`, the open chord at height `y` has length `> gamma`; by (P) it avoids `B`, so it
lies in one component of `(0,V) \ B`, all of which are closed intervals of length `gamma`: contradiction. (b) `A'_j`
is an interval of length `f_j > d` avoiding every `C_l`, `l != r`; the components of `[0,V] \ U_{l != r} C_l` are the
gaps `[ls, ls+d]` (length `d < f_j`) and `[rs, (r+1)s + d] = [rs, rs + D]`. (c) is thm:twoparameter's proof (TA1,
audited): a probe `a + ks in A_j` carries a chord `> gamma`, which cannot be pinned, so `kappa(a) = k`; two bands would
force `kappa = k` near `s^-` and `kappa = k+1` near `d^+`, contradicting monotonicity. QED

## 2. The relaxation `R_core` (BRIEF task 1: complete list, direction of every implication)

Data: `r in {0,1,2,3}`; the two squares `Q_1, Q_2`; the three row-`r` core left coordinates `p_1 < p_2 < p_3`.
Write `K_i^x = (p_i, p_i + s)`.

* (C0) `Q_j subset [0,V]^2` (`j = 1,2`) and `int Q_1 cap int Q_2 = empty`.
* (C1) `0 <= p_1`, `p_1 + s <= p_2`, `p_2 + s <= p_3`, `p_3 + s <= V`.
* (C2) `int Q_j cap (K_i^x x C_r) = empty` for all `i, j`; equivalently `G_x(Q_j) cap K_i^x = empty`.
* (C4) `int Q_j cap (B_i x C_l) = empty` for all `i`, all `l != r`, `j = 1,2` (twelve open rectangles per square).
* (C5) `int Q_j cap ((K_i^x cap C_k) x B_m) = empty` for all `i, k, m, j` (whenever `K_i^x cap C_k != empty`).
* (JB) joint chord budgets. Rows: for `l != r` and every `y in C_l`, `|c_1(y)| + |c_2(y)| <= gamma`; for `y in C_r`,
  `<= gamma + 1`. Columns: for `x in C_k cap U_i K_i^x`, `|v_1(x)| + |v_2(x)| <= gamma`; for `x in C_k` outside the
  closed cores, `<= gamma + 1` (`v_j(x)` = vertical open chord of `Q_j` at `x`, `c_j(y)` = horizontal).

`R_core^0 := (C0) & (C1) & (C2) & (C4) & (C5)` (no joint budgets); `R_core := R_core^0 & (JB)`.

**Proposition 1 (PROVED). Every admissible packing in the fifteen-core class with constant missing row `r` yields
data satisfying `R_core` (actual packing => R_core). No converse is claimed: `R_core` forgets the vertical positions
`b_i` of the row-`r` cores, the positions `(q_{k,l}, q'_{k,l})` of the twelve fixed cores inside their cells, the full
squares around all fifteen cores (widths `w >= 1 > s`), and the fifteen squares' disjointness from each other except
through the chord counts.**

*Proof of each item.* (C0): admissibility. (C1): each row-`r` core is an open square of side `s` whose y-interval
`(b_i, b_i + s)` contains `C_r` (`b_i <= rs + d`, `b_i + s >= (r+1)s`); two such cores overlap vertically, so disjoint
interiors force disjoint x-intervals; cores lie inside their squares, hence in `[0,V]^2`. (C2): `K_i^x x C_r` is
contained in the open core `K_i subset int Q_(i)`, whose interior is disjoint from `int Q_j`. (C4): (P), second
statement. (C5): for generic `a` and `k`, the probe `x = a + ks` lies in the fixed core of cell `(k,l)` for every
`l != r` (its x-interval `(q, q+s)`, `q in [ks, ks+d]`, contains `C_k`); so column `k` has count 4 iff exactly one
row-`r` core contains `x`, i.e. `k != kappa(a) <=> a + ks in U_i K_i^x` (cores are disjoint, so at most one contains
`x`). By (P), `int Q_j cap ({x} x B) = empty` for those `x`. The set of such `x` is `J cap U_i K_i^x` minus finitely
many points; `int Q_j cap ((K_i^x cap C_k) x B_m)` is open, so if nonempty it contains a generic probe line,
contradiction. (JB): at a height `y in C_l`, `l != r`, generic, the four squares of row `l` have open chords of length
`>= 1` (chord property of the cores) with pairwise disjoint relative interiors, disjoint from the two open chords of
`Q_1, Q_2`; total length `<= V = 4 + gamma` gives the row budget; in row `r` the three row-`r` squares give
`<= gamma + 1`; columns likewise with the count 4 (inside a core, by the equivalence above) or 3 (outside). Extension
from generic to all probes in the open pieces: chord lengths are continuous in the probe coordinate except at an
axis-parallel projection endpoint, where the open chord is empty (value 0, below the one-sided limit), so the budget
holds everywhere the checker evaluates it (one-sided limits, safe direction). QED

**Lemma 3 (PROVED; p-free form of (C1)&(C2)&(C5)).** Put `Phi_j := G_x(Q_j) U (F_x(Q_j) cap J)` and
`Phi := Phi_1 U Phi_2` (open). Then `(C2) & (C5)` hold for given `p` iff every `K_i^x` is disjoint from `Phi`; and
`p_1 < p_2 < p_3` satisfying `(C1) & (C2) & (C5)` exist iff
`sum over the closed components c of [0,V] \ Phi of floor(|c| / s) >= 3`.
*Proof.* `x in F_x(Q_j)` iff `int Q_j cap ({x} x B) != empty`; so `int Q_j cap (X x B) = empty` iff
`X cap F_x(Q_j) = empty`, for any set `X`; with `X = K_i^x cap C_k` this is (C5), with `B` replaced by `C_r` and
`X = K_i^x` it is (C2). Three pairwise disjoint open `s`-intervals inside `[0,V] \ Phi` lie in its closed components;
`n` disjoint open intervals of length `s` inside a closed interval of length `l` need `ns <= l`, and `floor(l/s)`
of them fit. QED

**Lemma 4 (PROVED).** Under (S), `f_j < s` for `j = 1, 2` (indeed `f_j <= s - eps`).
*Proof.* `f_{3-j} >= sqrt2 - gamma`, so `f_j <= D - (sqrt2 - gamma) = s - (sqrt2 - gamma - d) = s - eps`. QED

**Lemma 5 (PROVED; single gap index).** In `R_core` data coming from a packing, let gap `m` be the closed component
`[p_m + s, p_{m+1}]` of `[0,V] \ U_i K_i^x` (`p_0 + s := 0`, `p_4 := V`). Then gap `m subset [ms, ms + D]` contains
only probes `a + ms` (index `m`); each `G_x(Q_j)` lies in one gap `m_j`; and `m_j = k_j` (the column of Lemma 2(c)).
*Proof.* `sum_i g_i = D` for the gap lengths `g_i >= 0` gives gap `m = [ms + sum_{i<m} g_i, ms + sum_{i<=m} g_i]
subset [ms, ms + D]`, and `(ks + d, (k+1)s)` meets `[ms, (m+1)s + d]` only for `k = m`. `G_x(Q_j)` is connected and
disjoint from the cores (C2), so it lies in one gap `m_j`; `x_j in G_x(Q_j)` (Lemma 1). `A_j cap C_{k_j}` is a nonempty
open set of probes with `kappa = k_j`, hence (proof of Prop. 1, (C5)) disjoint from the cores, hence inside one gap,
which contains probes of index `k_j`, so it is gap `k_j`. `A_j` is an interval containing `x_j in` gap `m_j` and a
point of gap `k_j`; if `m_j != k_j` it would contain a whole core, so `f_j = |A_j| >= s`, contradicting Lemma 4. QED

## 3. Exact facts about known configurations (COMPUTED_RIGOROUS, `rcore_check.py`)

| configuration | source | (C0),(C4) | cores fit `[0,V] \ (G_1 U G_2)` | cores fit `[0,V] \ Phi` | JB | verdict |
|---|---|---|---|---|---|---|
| N1 (r=3) | family C `nearmiss_N1.json` | C4 fails: `B_2 x C_2`, excess 611393793/19113432500000 | 2 < 3 | 1 < 3 | (not evaluated: no p exist) | killed by cores (family C sec. 8 reproduced) |
| s'-witness at `s' = 12303/12500` (r=3) | family C `altscale_witness.json` | pass | 2 < 3 | 2 < 3 | (no p exist) | killed by cores (reproduced) |
| PAIR-WITNESS (r=3), cores `p = (0, 7/4, 92/25)` | master `phase_witness_certificate.json` + reflection in `x = V/2` | pass | 3 | 3 | row `C_2` sum exceeds `gamma` by 5157563/8400000 | **exact witness of `R_core^0`; killed only by (JB)** |

Consequence (PROVED by the exhibited witness): the three exceptional-row cores together with all pinned conditions
(`R_core^0`) do NOT exclude the surviving regime; "kill by cores" is configuration-specific. Any theorem for `F <= D`
must couple the cores with the joint budgets (or with information `R_core` discards).

Replay: `/opt/homebrew/bin/python3 rcore_check.py cands/PAIRW_p_noJB.json` (expected `PASS 0/73`),
`... cands/PAIRW_p.json` (expected `FAIL 1/83`, the row-`C_2` atom), `... cands/N1_nop.json`, `... cands/ALT_nop.json`.
