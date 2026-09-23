# A-CORE continuation: exact run-01 facts, the relaxation `R_core+`, and the corner theorem for interior rows

Worker `core-plus-x`, Team A run 20260923-01 (family A-CORE). Base: branch `codex/team-a` at `6a10406`; run-01
inputs `teams/team-a/runs/20260922-01/core-row-geometry/` at `70ac1e4`. Scope: the fifteen-core class at
`L <= V` (container enlarged to `V` if necessary), surviving regime `F <= D`. Nothing here is a packing, changes the
certified bound 4.5625, or closes G. E1 is not in the fifteen-core class (fact F7) and nothing here can exclude it.

## 0. Setting and conventions

Constants (exact): `V = 11689/2500`, `gamma = V - 4 = 1689/2500`, `s = 3937/4000`, `d = V - 4s = 3693/5000`,
`D = s + d`, `iota = (1-s)/2 = 63/8000`, `C_k = (ks + d, (k+1)s)`, `B_i = (i + gamma, i + 1)` (all open),
`eps = sqrt2 - gamma - d > 0` (`(gamma + d)^2 = (7071/5000)^2 = 49999041/25000000 < 2`).
Identities used below: `V = 4s + d = 4 + gamma`, hence `V/2 = 2s + d/2 = 2 + gamma/2` and
`2 + gamma - 2s = 2s + d - 2 = (gamma + d)/2`.

Squares are closed; `int Q` is the interior; admissibility means interiors pairwise disjoint and boundary contact
allowed. Chords are OPEN interior chords `{y : (x, y) in int Q}` (vertical) or `{x : (x, y) in int Q}` (horizontal);
a supporting line has an empty chord (STATUS correction 9). For a unit square, `n = (cos a, sin a)` with
`a in [0, pi/2)` denotes its unique outward edge normal in the closed first quadrant (the four outward normals are
spaced by `pi/2`); `e_+` / `e_-` are the edges with outward normals `n` / `-n`. Unsigned tilt `t = min(a, pi/2 - a)`,
`w = cos a + sin a`, `f = w - gamma (w^2 - 1)`.

Inherited inputs (control/claims.json; not re-audited here): TKPG (thm:tokens, cor:packing, cor:pin with the
repair `E subset [0,L]`), TA1, SC1. Run-01 results used (worker-proved, UNAUDITED, `CORE_ROW.md` @ `70ac1e4`):
Proposition 1 (packing => `R_core`), Lemma 1 (`G_x(Q_j)` is a nonempty open interval), Lemma 3. They are restated
where used, with the proof steps this document needs re-derived (sec. 2).

Replay hygiene: the run-01 checkers were copied verbatim into `run01_copy/` (sha256 of the originals:
`core_geom.py 6566bd71...6c77`, `rcore_check.py 6cde44cf...0955`, `kill_plus.py 6773df2d...ca7b`) and re-run for
information only. Every fact below is certified by this worker's own kernel `cpx_exact.py` (separating axes AND an
independent exact clipped-area test on every square-rectangle pair; own chord-sum sup; own convexity certificate).

## 1. TEAM-A-R02-CORE-FACTS (COMPUTED_RIGOROUS; replay `facts_replay.py`)

Relaxations (definitions in sec. 2): `R_core^0` = (C0),(C1),(C2),(C4),(C5); `R_core = R_core^0 + (JB)`;
`R_core+ = R_core + (C2+)`; `R_core+^0 = R_core^0 + (C2+)`.

| # | exact fact | data |
|---|---|---|
| F1 | PAIR-WITNESS (`r = 3`, master's square and its reflection in `x = V/2`, cores `p = (0, 7/4, 92/25)`) satisfies every atom of `R_core^0`; in `R_core` exactly one atom fails: JB row `C_2`, excess `5157563/8400000` | `run01_copy/cands/PAIRW_p.json` |
| F2 | PAIR-WITNESS also satisfies `R_core+^0` with the explicit vertical positions `b_1 = b_2 = b_3 = 73827/20000 = 3s + d` | out/facts.json |
| F3 | N1 (`r = 3`, official scale) and the `s'`-witness (`r = 3`, at its own scale `s' = 12303/12500`): the complement of `G_x(Q_1) U G_x(Q_2)` in `[0, V]` holds at most 2 pairwise disjoint open intervals of length `s` (resp. `s'`), so no three row-`r` cores fit | `N1_nop.json`, `ALT_nop.json` |
| F4 | NCORE_r1 (`r = 1`, `F <= D`) violates `R_core` only in 9 atoms, each of excess `<= 2236627/164795400000 ~ 1.357e-5` (C4 x2, C5 x4, JB row `C_2`, JB column pieces in `C_1`, `C_2`) | `NCORE_r1.json` |
| F5 | NCORE_r1 with its cores violates `R_core+` for EVERY vertical position: core 3 (`x`-range `(5353/2000, 14643/4000)`) meets `int Q_2` for `b in [s, c_1]` and `int Q_1` for `b in [c_1, s + d]` (`c_1 ~ 1.7068`, dyadic), by convexity of the separating gap in `b` | out/facts.json |
| F6 (new) | NCORE_r1's diamond satisfies the hypotheses of the corner lemma (Lemma 6 below) with width bound `57409449/57410000 < 1`; core 2 covers `x = 2s` from the left | out/facts.json |
| F7 | E1 (60-digit decimals read as exact rationals) has at most 10 squares of unsigned tilt `<= 1/64` (test `min(|c|,|s|)/max(|c|,|s|) <= 100/6399`, and `100/6399 > tan(1/64)`, an over-count), so E1 is outside the fifteen-core class | `archive/legacy_workspace/candidate_data.json` |

Direction: F1, F2 are exact witnesses of RELAXATIONS (not packings); F3-F5 are exact exclusions of individual
configurations (points), not of neighbourhoods. F2 shows that vertical positions do not kill PAIR-WITNESS; F1 shows
that only the joint budget does.

## 2. The relaxation `R_core+` and why every packing satisfies it

Fix a packing of the fifteen-core class with constant missing row `r` (after transposition), remaining squares
`Q_1, Q_2`, and the three row-`r` near-axis squares `S_1, S_2, S_3` with open centred cores
`K_i = (p_i, p_i + s) x (b_i, b_i + s)`, ordered `p_1 < p_2 < p_3`.

**Definition (`R_core+`).** Data `(r; Q_1, Q_2; p_1, p_2, p_3; b_1, b_2, b_3)` with `Q_j` unit squares, satisfying

* (C0) `Q_j subset [0,V]^2`; `int Q_1 cap int Q_2 = empty`; (SC) `f_1 + f_2 <= D`.
* (C1) `0 <= p_1`, `p_1 + s <= p_2`, `p_2 + s <= p_3`, `p_3 + s <= V`.
* (C2) `int Q_j cap ((p_i, p_i + s) x C_r) = empty`.
* (C2+) `rs <= b_i <= rs + d` and `int Q_j cap ((p_i, p_i + s) x (b_i, b_i + s)) = empty` for all `i, j`.
* (C4) `int Q_j cap (B_i x C_l) = empty` for all `i` and all `l != r`.
* (C5) `int Q_j cap (((p_i, p_i + s) cap C_k) x B_m) = empty` for all `i, k, m`.
* (JB) for `l != r`, `y in C_l`: `|c_1(y)| + |c_2(y)| <= gamma`; for `y in C_r`: `<= gamma + 1`; for `x in C_k`
  inside some `(p_i, p_i + s)`: `|v_1(x)| + |v_2(x)| <= gamma`; for `x in C_k` outside the closed core intervals:
  `<= gamma + 1`.

(C2) is implied by (C2+) (`C_r subset (b_i, b_i + s)` because `b_i <= rs + d` and `b_i + s >= (r+1)s`); it is kept
as a separate atom because `R_core` (run 01) has it without (C2+).

**Proposition 2 (PROVED; packing => `R_core+`).** Every packing of the fifteen-core class with missing row `r`
yields data satisfying `R_core+`.

*Proof.* (C0), (SC): admissibility and SC1 (inherited). (C2+): each `K_i` is the open axis-parallel square of side `s`
centred at the centre of `S_i`; since `S_i` has unsigned tilt `<= 1/64` and `s <= ell(1/64)`, `K_i subset int S_i`
(chord profile, TOKEN_STRUCTURE sec. 2, inherited); `int S_i cap int Q_j = empty` gives `K_i cap int Q_j = empty`.
`b_i in [rs, rs + d]` is part of (T) = thm:tokens/cor:packing (inherited). (C1): the `K_i` are pairwise disjoint and
each contains `(p_i, p_i + s) x C_r`, so their `x`-intervals are pairwise disjoint; `K_i subset S_i subset [0,V]^2`.
(C2) follows from (C2+). (C4), (C5), (JB): Proposition 1 of run 01 (derived there from cor:pin, the count of the
fifteen cores on generic probe lines, and chord lengths `>= 1` through cores); restated: for generic phases `a` the
probe `x = a + ks` is pinned iff it lies in some row-`r` core `x`-interval, and pinned lines carry four cores, so
`int Q_j` avoids `{x} x B` there; the set of such `x` is dense in `(p_i, p_i + s) cap C_k`, and an open set meeting
`((p_i, p_i + s) cap C_k) x B_m` meets one of these lines. QED

No converse: `R_core+` forgets the twelve fixed cores' positions, the full squares `S_i` around their cores, and the
disjointness of the fifteen near-axis squares from each other (except through (JB)).

**Elementary strengthenings used only where stated (PROVED).**
(W1e) `p_1 >= iota`, `p_3 + s <= V - iota`, `b_i >= iota`: `S_i subset [0,V]^2` has centre `p_i + s/2 >= w_i/2 >= 1/2`
(its horizontal projection has length `w_i >= 1`), so `p_i >= (1-s)/2`; likewise on the right. (This is STRUCT's W1;
the proof is one line and uses no STRUCT lemma.)
(Disc) `int Q_j` misses the open disc of radius `1/2` about `(p_i + s/2, b_i + s/2)`: the inscribed disc of `S_i`.

**`R_core++` (CONDITIONAL on TEAM-A-R01-STRUCT, Lemma W; under adversary audit in `../adversary-struct/`).**
Add: W4(iii) `p_{i+1} - p_i >= sigma_0 = 316307/320000`; W3/W5: every fixed core of cell `(k, l)`, `l != r`, contains
`G_k x G'_l` with `G_k = (P^+_k, P^-_k + s)`, `G'_l = (Q^+_l, Q^-_l + s)`; hence (C4++) `int Q_j` avoids
`G_k x G'_l` for `l != r`. Every use of `R_core++` below is labelled CONDITIONAL.

## 3. The corner lemma and Theorem A (interior rows, central crossing)

**Lemma 6 (corner lemma; PROVED).** Let `Q` be a unit square whose first-quadrant outward normal
`n = (cos a, sin a)` has `0 < a < pi/2`. Put `X = 2s`, `Y = 2s + d`. Assume
(H1) the vertical line `x = X` meets the closed edge `e_-` and meets `int Q`;
(H2) the horizontal line `y = Y` meets the closed edge `e_+` and meets `int Q`;
(H3) the open vertical chord of `Q` at `x = X` has upper end `> 2`;
(H4) the open horizontal chord of `Q` at `y = Y` has left end `< 2 + gamma`.
Then `int Q` meets `{X} x B_1 = {2s} x (1 + gamma, 2)` or `B_2 x {Y} = (2 + gamma, 3) x {2s + d}`.

*Proof.* Write the open chords as `(y_P, y_Q)` at `x = X` and `(x_L, x_R)` at `y = Y`; they are nonempty by
(H1), (H2), and their endpoints `P = (X, y_P)`, `R = (x_R, Y)` are the extreme points of the closed chords. On the
line `x = X` the function `n . z = X cos a + y sin a` is strictly increasing in `y` (`sin a > 0`) and
`n . z >= min_Q n . z` on `Q`, with equality exactly on `e_-`; by (H1) the line contains a point of `e_-`, which is
therefore the lowest point of `Q` on the line: `P in e_-`, `n . P = min_Q n . z`. Likewise (`cos a > 0`, (H2)) the
rightmost point of `Q` on `y = Y` lies on `e_+`: `n . R = max_Q n . z`. The width of `Q` in its edge-normal
direction is 1, so `n . (R - P) = 1`, i.e.
`1 = cos a (x_R - 2s) + sin a (2s + d - y_P)`.  (*)
Suppose the conclusion fails. The chord `(y_P, y_Q)` has `y_Q > 2` (H3) and misses `(1 + gamma, 2)`; if `y_P < 2`
it would contain `(max(y_P, 1 + gamma), 2)`. Hence `y_P >= 2`. The chord `(x_L, x_R)` has `x_L < 2 + gamma` (H4)
and misses `(2 + gamma, 3)`; hence `x_R <= 2 + gamma`. With `cos a, sin a > 0`, (*) gives
`1 <= cos a (2 + gamma - 2s) + sin a (2s + d - 2) = (cos a + sin a)(gamma + d)/2 <= sqrt2 (gamma + d)/2 < 1`,
using `2 + gamma - 2s = 2s + d - 2 = (gamma + d)/2` and `(gamma + d)^2 < 2`. Contradiction. QED

The margin of the final inequality is `1 - (gamma + d)/sqrt2 = eps/sqrt2 ~ 9.6e-6`; it is used as an exact
inequality, not as a numerical margin, so no tiling is involved. The lemma is special to the central crossing:
at any other crossing of a column gap and a row gap the two windows are shifted by `2 iota = 1 - s` relative to the
gap corner, the bound becomes `(cos a (xhi - X) + sin a (Y - ylo)) <= |(xhi - X, Y - ylo)|`, and for the neighbouring
crossings (e.g. `X = 3s`, windows `[2, 2+gamma]`, `[3, 3+gamma]`) this is `sqrt(0.72285^2 + 0.70710^2) ~ 1.0112 > 1`:
no contradiction. The coincidence `V/2 = 2s + d/2 = 2 + gamma/2` is exactly what makes the central crossing tight.

**Theorem A (PROVED, depends on Proposition 2 / run-01 Proposition 1 and the inherited TKPG).** Let `r = 1`. No
data of `R_core^0` (hence none of `R_core`, `R_core+`, `R_core++`, and no packing of the fifteen-core class with
missing row 1) contains a square `Q in {Q_1, Q_2}` such that
(i) `G_x(Q) = proj_x(int Q cap (R x C_1))` meets the open interval `(s + d, 3s)`;
(ii) `Q` satisfies (H1)-(H4) of Lemma 6 (lines `x = 2s`, `y = 2s + d`); and
(iii) the reflection `Q' = rho_x(Q)` in the line `x = V/2` satisfies (H1)-(H4) of Lemma 6.
For `r = 2` the same holds after the reflection `y -> V - y` (which maps band `C_2` to `C_1`, `B_i` to `B_{3-i}` and
preserves every relaxation). The same statement with `Q` replaced by its transpose covers the transposed setting.

*Proof.* Gap arithmetic from (C1): with `g_0 = p_1`, `g_1 = p_2 - p_1 - s`, `g_2 = p_3 - p_2 - s`,
`g_3 = V - p_3 - s`, all `>= 0` and `sum g = V - 3s = D`, the closed gaps are `[0, p_1] subset [0, D]`,
`[p_1 + s, p_2]`, `[p_2 + s, p_3]`, `[p_3 + s, V] subset [3s, V]`, and `2s <= p_2 + s`, `p_2 <= 2s + d`.
By (C2), `G_x(Q)` is an open interval (run-01 Lemma 1; only connectedness is used, and a union of pairwise
overlapping open chords is connected) disjoint from the three open core intervals, hence contained in one closed gap.
By (i) it contains a point `x* in (s + d, 3s)`, which excludes the first and the last gap (`D = s + d`).
Case gap 2: `p_2 + s <= x* < 3s`, so `p_2 < 2s <= p_2 + s`, and core 2's interval contains `(2s - e, 2s)` for some
`e > 0`. By (C5) with `k = 1` (note `(2s - e, 2s) subset C_1`), `int Q` misses `(2s - e, 2s) x B_1`; since `int Q` is
open, it misses `{2s} x B_1`. By (C4) with `l = 2 != r`, `int Q` misses `B_2 x C_2`, hence (openness again, `2s + d`
is the lower end of `C_2`) `B_2 x {2s + d}`. This contradicts Lemma 6 via (ii).
Case gap 1: `s + d < x* <= p_2 <= 2s + d`, so core 2's interval `(p_2, p_2 + s)` contains `(2s + d, 2s + d + e)`
for some `e > 0`, inside `C_2`. (C5) with `k = 2` and openness give that `int Q` misses `{2s + d} x B_1`; (C4) with
`l = 2` gives that `int Q` misses `B_1 x {2s + d}`. The reflection `rho_x : x -> V - x` maps the vertical segment
`{2s + d} x B_1` to `{2s} x B_1` (its `y`-range is unchanged) and the horizontal segment `(1 + gamma, 2) x {2s + d}`
to `(2 + gamma, 3) x {2s + d} = B_2 x {2s + d}`. So `int Q'` misses both segments of Lemma 6's conclusion,
contradicting Lemma 6 via (iii). QED

Symmetry used for `r = 2`: `y -> V - y` maps `C_k -> C_{3-k}`, `B_m -> B_{3-m}`, a row-`r` core bottom
`b in [rs, rs + d]` to `V - b - s in [(3-r)s, (3-r)s + d]`, and leaves (C0), (C1), (JB), (SC) unchanged; so it maps
data of each relaxation with missing row `r` to data with missing row `3 - r`.

**Corollary A1 (explicit family; PROVED).** Let `0 <= rho < (1 - d)/2` (e.g. `rho = 1/10`). Every unit square with
centre `(x_1, y_1)`, `|x_1 - V/2| <= rho`, `|y_1 - V/2| <= rho`, and first-quadrant normal `(c, g)` with
`|c - g| <= d - 2 rho` satisfies (i)-(iii). Hence for `r in {1, 2}` no packing of the fifteen-core class contains such
a square among its two exceptional squares; in particular (`rho = 1/10`, `|c - g| = sqrt2 |sin(45deg - a)|`) no
exceptional square of unsigned tilt `>= 22.7` deg is centred within `1/10` (L_inf) of `(V/2, V/2)`; with `rho = 0`
no exceptional square of unsigned tilt `>= 13.6` deg is centred at `(V/2, V/2)` (angles rounded in the safe
direction: `sqrt2 sin(22.3 deg) <= d - 1/5`, `sqrt2 sin(31.4 deg) <= d`, checked with a Taylor upper bound).
NCORE_r1's diamond lies in this family (`rho = 0`, `c - g = -1/5741`).

*Proof.* Put `delta_x = x_1 - V/2`, `delta_y = y_1 - V/2`, `M = max(c, g) <= 1`, `w = c + g >= 1`, and recall
`V/2 - 2s = 2s + d - V/2 = d/2`. The closed edge `e_-` has endpoints `z - (c, g)/2 +- (-g, c)/2`, so its `x`-range is
`[x_1 - w/2, x_1 + (g - c)/2]`; (H1) needs `x_1 - w/2 <= 2s <= x_1 + (g - c)/2` and `x_1 - w/2 < 2s < x_1 + w/2`: this
follows from `d/2 + delta_x <= d/2 + rho < 1/2 <= w/2` and `(c - g)/2 <= (d - 2 rho)/2 <= d/2 + delta_x`. (H2): the
`y`-range of `e_+` is `[y_1 + (g - c)/2, y_1 + w/2]`, and `2s + d - y_1 = d/2 - delta_y` lies in
`[(c - g)/2, w/2)` by the same two inequalities. (H3): the point `(2s, y_1)` lies in `int Q` because
`|n.(2s - x_1, 0)| = (d/2 + delta_x) c < 1/2` and `|n_perp.(2s - x_1, 0)| = (d/2 + delta_x) g < 1/2`; so the upper
chord end exceeds `y_1 >= V/2 - rho > 2` (as `rho < gamma/2`). (H4): symmetric, `(x_1, 2s + d) in int Q` and
`x_1 <= V/2 + rho < 2 + gamma`. (iii): the reflection has centre `(V - x_1, y_1)` and first-quadrant normal `(g, c)`;
the conditions are symmetric in `delta_x -> -delta_x`, `c <-> g`. (i): the vertical chord at `x_1` contains
`(y_1 - 1/2, y_1 + 1/2)` (for `|eta| < 1/2`, `|n.(0, eta)| = |eta| g < 1/2`, `|n_perp.(0, eta)| = |eta| c < 1/2`),
which meets `C_1 = (s + d, 2s)` because `y_1 - 1/2 <= V/2 + rho - 1/2 < 2s` (equivalent to `rho < (1-d)/2`) and
`y_1 + 1/2 > s + d`; and `x_1 in (s + d, 3s)` since `rho < V/2 - s - d = 3s - V/2`. So `x_1 in G_x(Q) cap (s+d, 3s)`.
For the angle forms: `|c - g| = sqrt2 |sin(pi/4 - a)|`, and `(d - 2/10)/sqrt2 >= 0.38085 > sin(22.3 deg)`,
`d/sqrt2 >= 0.52219 > sin(31.4 deg)` (exact check with `sin x <= x - x^3/6 + x^5/120`, `pi < 355/113`,
`sqrt2 < 14143/10000`). QED

Exact replay (`theorem_a_check.py`): the rational inequalities of the proof for `rho = 1/10` and `rho = 0`; the
lemma's hypotheses and its conclusion on NCORE_r1 and on 2000 exact rational samples of the family (samples are a
consistency test of the kernel, not part of the proof); the negative controls below.

**What Theorem A does and does not do.** It removes, by an exact argument, the entire eps-level near-miss family
found in run 01 for interior rows (NCORE_r1 and the eps-level optima of `R_core` and `R_core+^0`), without using
vertical positions, joint budgets, `F <= D` or the partner square. It uses only (C1), (C2), (C4), (C5). It is a
statement about the fifteen-core class, so it cannot touch E1. It does not exclude diamonds at other crossings.

**Why vertical positions are not the mechanism (HEURISTIC + exact control).** In the float search restricted to the
central family without (JB) (`runs/cen_nojb.jsonl`) the best configuration violates only C4/C5 atoms of the diamond
(`~4.8e-6`) while all six (C2+) atoms hold with positive slack; the NCORE_r1 kill (F5) is caused by the particular
partner position (partner in the right wall column, blocking core 3 from below), not by the diamond.

## 4. What remains after Theorem A: landscape (HEURISTIC) and exact box machinery

### 4.1 Float landscape (HEURISTIC; `search_plus.py`, discovery only, never a proof)

Objective: minimise the largest signed atom violation over all variables (13 for `R_core+`: two squares, four
gaps, three vertical positions). "Theorem A" below means: the atoms of Lemma 6 are added (a configuration satisfying
its hypotheses with a flanking core is counted as violating). Restarts: 160-240 per line, structured starts
(near-diamonds at gap crossings) plus random ones. A float search can miss the optimum: the `r = 0` line for
`R_core^0` needed ~90 restarts before reaching the known feasible region (PAIR-WITNESS, F1).

| row `r` | relaxation | best max violation | binding atoms at the optimum | file |
|---|---|---|---|---|
| 1 | `R_core+`, `Q_1` forced into the central family | 4.46e-4 | JB rows `C_1`, `C_2`, `F <= D` | `runs/cen_jb.jsonl` |
| 1 | `R_core+^0`, central family | 4.8e-6 (eps level) | C4/C5 of the diamond; all C2+ atoms slack | `runs/cen_nojb.jsonl` |
| 1 | `R_core+`, no family restriction, no Theorem A | 4.65e-4 | the central-family JB near-miss again | `runs/r1_D_plus_nocorner.jsonl` |
| 1 | `R_core^0` + Theorem A | 5.24e-3 | C4, containment, disjointness, `F <= D` | `runs/r1_A_core0_corner.jsonl` |
| 1 | `R_core` + Theorem A | 5.54e-3 | C4/C5 of two near-diamonds | `runs/r1_B_core_corner.jsonl` |
| 1 | `R_core+` + Theorem A | 5.54e-3 | same | `runs/r1_C_plus_corner.jsonl` |
| 0 | `R_core^0` | -1.19e-4 (feasible) | (interior point; cf. exact witness F1/F2 after reflection) | `runs/r0_A_core0.jsonl` |
| 0 | `R_core` | 7.95e-3 | C5, C4, JB row `C_0`, `F <= D`, disjointness | `runs/r0_B_core.jsonl` |
| 0 | `R_core+` | 7.75e-3 | same family | `runs/r0_C_plus.jsonl` |

Reading (HEURISTIC): (a) the only eps-level and sub-1e-3 near-misses of interior rows are the central-crossing
family, which Theorem A removes exactly; after it the best interior-row configuration found violates `R_core^0`
by `~5e-3`. (b) Wall rows need (JB): `R_core^0` is feasible there (exact witness F1), `R_core` has best `~8e-3`.
(c) Vertical positions (C2+) did not change any optimum by more than float noise once Theorem A is in place;
the next lost information is not the cores' heights but the pairwise geometry of the full squares.
The JB-level near-miss of line 1 is explained exactly: for a 45-degree diamond centred between `y = 2s` and
`y = 2s + d` the two horizontal chords there sum to `2(sqrt2 - d) = 2(gamma + eps)`; JB row `C_2` caps the upper
one by `gamma`, so JB row `C_1` leaves the partner at most `1 - 2 eps` at height `2s`, while a partner of tilt
`t_2` crossing that height on its plateau has chord `1/cos t_2`; the balance is `(1/cos t_2 - 1 + 2 eps)/2`,
`~4.6e-4` at the smallest tilt `2.43` deg allowed by `F <= D`.

### 4.2 Exact box machinery (for certificates over parameter boxes)

**Lemma 7 (inner square; PROVED).** Let a box of square parameters be `t in [t_0, t_1]` (first-quadrant normal
`n(t) = ((1-t^2)/(1+t^2), 2t/(1+t^2))`, i.e. normal angle `2 atan t`), centre in `[x_0,x_1] x [y_0,y_1]`. Put
`t_m`, `c_m` the midpoints, `h_x, h_y` the half widths and any `m >= sqrt2 max|t - t_m| + sqrt(h_x^2 + h_y^2)` with
`m < 1/2`. Then the square `K_in` with centre `c_m`, normal `n(t_m)` and side `1 - 2m` is contained in every unit
square `Q` of the box.
*Proof.* Write `R = [n, n_perp]`, `R_m = [n(t_m), n(t_m)_perp]`. For `p in K_in`, `xi = R_m^T (p - c_m)` has
`|xi|_inf <= 1/2 - m`, and `eta = R^T (p - c)` satisfies
`eta - xi = R^T (c_m - c) + (R^T - R_m^T)(p - c_m)`. The first term has sup-norm `<= |c - c_m|_2 <= sqrt(h_x^2+h_y^2)`.
`R^T - R_m^T` is a rotation-scaling with norm `|n - n(t_m)| = 2 sin(|a - a_m|/2) <= |a - a_m| = 2|atan t - atan t_m|
<= 2|t - t_m|`, and `|p - c_m|_2 <= sqrt2 (1/2 - m) <= sqrt2/2`, so the second term is `<= sqrt2 |t - t_m|`. Hence
`|eta|_inf <= 1/2` and `p in Q`. QED
Consequences used by the box tests: `K_in subset Q` implies `int K_in subset int Q`, so any open set met by
`int K_in` is met by `int Q`; shadows and chords of `K_in` are contained in / not longer than those of `Q`; hence
capacity counts and chord sums computed on `K_in` are valid one-sided bounds. `f` depends only on
`w = cos a + sin a = (1 - t^2 + 2t)/(1 + t^2)`, unimodal on `[0,1]` with maximum `sqrt2` at `t = sqrt2 - 1`, and
`f` is decreasing in `w` on `[1, sqrt2]`; so `f_min(box) = f(max w)`.

Box tests (all exact in the verifier `bb_verify.py`; letters are the certificate codes): S1 `f_min >= D - F_low`
with `F_low = 1.4142135 - gamma < sqrt2 - gamma <= f(partner)` (so `F > D`); S2 `K_in` leaves the container; S3
`int K_in` meets some `B_i x C_l`, `l != r` (C4; clipped area > 0); S4 box inside the Corollary A1 family; S5
fewer than three `s`-intervals fit outside `Phi(K_in)` (run-01 Lemma 3); pair tests P1 `f_min1 + f_min2 > D`;
P2 inner squares overlap; P3 capacity outside `Phi_1 u Phi_2 u {x in C_k : v_1 + v_2 > gamma}` below 3 (C5, C2,
JB columns inside cores); P3o a column chord sum `> gamma + 1`; P4 a row chord sum above its budget.
The search (`bb_search.py`) uses a float mirror (`bb_fast.py`) only to steer; every kill is re-proved by the
exact verifier, which also checks that the replayed tree covers the whole root domain.

**History (superseded).** A first engine (`bb_core.py`, `bb_pair.py`, `bb_search.py`, `bb_verify.py`, kept for
reference; its partial runs were discarded) tiled `R_core`, `r = 1`, with squares shrunk by the full positional
uncertainty: 17.8 million nodes covered only 52% of the 6-dimensional volume. Two defects were diagnosed: (a)
`x`-translation-invariant quantities were evaluated on shrunken squares; (b) near-diamonds at the crossings
`(V/2, ls + d/2)` far from the band `C_r` satisfy (C4) up to `eps` and were never excluded, because the anisotropic
constraint (AN) was missing. Engine v2 (sec. 4.3) and the cuts of sec. 5 fix both; see sec. 6-7.

### 4.3 Engine v2 (`bb2.py`): translation-robust tests and the anisotropic constraint

`K0` = the square of Lemma 7 for the box with its `x`-extent collapsed to 0 (centre `(0, y_m)`, half side
`1/2 - m0`, `m0 = sqrt2 max|t - t_m| + h_y`): every `Q` of the box with centre abscissa `x_Q` contains
`K0 + (x_Q, 0)`. Chord lengths at a given height and band-shadow lengths are invariant under `x`-translation, so
they are bounded below by those of `K0` for the whole `x`-range; `x`-dependent atoms use exact Minkowski sets:
C4 kills when the open intervals `(B_i^- - sh^+, B_i^+ - sh^-)` (`sh` = shadow of `K0` in `C_l`) cover the whole
admissible `x`-range; disjointness kills when `x_2 - x_1` is forced into the open chord at height 0 of
`K0_1 - K0_2`; the forbidden set `Phi` used for capacity is the intersection over the `x`-range of the translates.
New single test (inherited thm:anisotropic + C4): `int Q_j` meets `B x C_r` and `J x B`; with the OUTER square of
Lemma 7 (half side `1/2 + m`, same proof), a box whose outer square misses all `B_i x C_r` (or all `C_k x B_m`) is
killed. New pair test (measure): the three core intervals have total length `3s` and avoid `G_x(Q_1) u G_x(Q_2)`,
so `|G_1| + |G_2| - |proj_x Q_1 cap proj_x Q_2| <= D`.

## 5. General corner lemma (Lemma 6*) and core cuts

**Lemma 6* (PROVED).** Let `sigma = (sx, sy) in {+1,-1}^2` and write primed coordinates `x' = sx x`, `y' = sy y`.
Let `Q` be a unit square whose image `Q'` has first-quadrant outward normal `n' = (c', g')` with `c', g' > 0`
(`n' = (cos a, sin a)` if `sx = sy`, `(sin a, cos a)` otherwise). Let `X', Y', ylo', xhi'` be reals with
(H1') `x' = X'` meets the closed edge `e'_-` and `int Q'`; (H2') `y' = Y'` meets `e'_+` and `int Q'`;
(H3') the open chord of `Q'` at `x' = X'` has upper end `> ylo'`; (H4') the open chord at `y' = Y'` has left end
`< xhi'`. If `(xhi' - X')^2 + (Y' - ylo')^2 < 1`, then `int Q'` meets `{X'} x (ylo' - (1 - gamma), ylo')` or
`(xhi', xhi' + 1 - gamma) x {Y'}`.
*Proof.* Lemma 6's proof in primed coordinates (a reflection maps unit squares, interiors and open chords to the
same objects): `P' in e'_-`, `R' in e'_+`, `1 = n'.(R' - P') = c'(x'_R - X') + g'(Y' - y'_P)`; if the conclusion
fails, `y'_P >= ylo'` and `x'_R <= xhi'`, so by Cauchy-Schwarz
`1 <= c'(xhi' - X') + g'(Y' - ylo') <= sqrt((xhi' - X')^2 + (Y' - ylo')^2) < 1`. QED

**Corollary 6* (core cuts; PROVED, uses (C4), (C5)).** In `R_core^0` data with missing row `r`, let `Q = Q_j`
satisfy Lemma 6* with `X in {ks : 1 <= k <= 4} U {ks + d : 0 <= k <= 3}`, `Y` an end of a pinned row band
(`Y = ls` with `l - 1 != r`, or `Y = ls + d` with `l != r`), the vertical segment of the conclusion equal to
`{X} x B_m` for some `m` (i.e. `ylo' = m + 1` if `sy = 1`, `ylo' = -(m + gamma)` if `sy = -1`) and the horizontal
one equal to `B_i x {Y}` (`xhi' = i + gamma` if `sx = 1`, `xhi' = -(i + 1)` if `sx = -1`). Then no row-`r` core
covers `X` from the band side: if `X = ks`, no core has `p < X <= p + s`; if `X = ks + d`, none has
`p <= X < p + s`.
*Proof.* Such a core contains `(X - e, X) subset C_{k-1}` (resp. `(X, X + e) subset C_k`); (C5) and openness of
`int Q` give `int Q cap ({X} x B_m) = empty`; the row of `Y` is pinned, so (C4) and openness give
`int Q cap (B_i x {Y}) = empty`; this contradicts Lemma 6*. QED

Tight values (exact, `theorem_a_check.py` part 1 has the central one): for a near-diamond at the crossing of the
column gap `[ks, ks + d]` with a row gap next to the band `C_r`, the relevant vector has components
`gamma + 2k iota` or `d - 2k iota` and `d - 2 iota (l+1)` or `(1 + gamma) - ...`; e.g. for `r = 1` the corner at
`X = s`, `Y = 2s + d` gives `|(gamma + 2 iota, 2s + d - 2)| = |(0.69135, 0.70710)| = 0.98889 < 1` and the lower
corners at `Y = s` give `0.9777`; only the central crossing needs Theorem A's exact `eps` argument.
In the engine a cut is applied robustly: (H1')/(H2') from the box ranges of the centre and of `(c', g')`,
(H3')/(H4') by a point of the box's inner square (Lemma 7) on the line beyond `ylo'` / before `xhi'`. The capacity
count splits free components at cuts, with the strict side counted exactly (one core fewer when the piece
length is an integer multiple of `s`); cuts at component ends are ignored (over-count, conservative).

## 6. Theorem B1: no interior missing row (certificate; status in sec. 6.4)

### 6.1 The relaxation actually certified (`R_cert`)

Data `(r; Q_1, Q_2)`, unit squares, such that there exist `p_1, p_2, p_3` with:
(C0) containment and disjoint interiors; (SC) `f_1 + f_2 <= D`; (C4); (AN) `int Q_j` meets some `B_i x C_r` and
some `C_k x B_m` (thm:anisotropic, inherited-audited, combined with (C4)); (C1), (C2), (C5) in the p-free form of
run-01 Lemma 3 (cores avoid `Phi_1 u Phi_2`); (JB-rows) the row budgets of (JB); (TA) Theorem A; (CUT) the cuts of
Corollary 6*. Every item is implied by a packing of the fifteen-core class with missing row `r` (sources in
sec. 2, 3, 5); (TA) and (CUT) are themselves consequences of (C1), (C2), (C4), (C5), so `R_cert` is implied by
`R_core^0` + (SC) + (AN) + (JB-rows). The column budgets of (JB) and the vertical positions (C2+) are NOT used.

### 6.2 Statement

**Theorem B1 (COMPUTED_RIGOROUS once sec. 6.4 reports the full exact replay; CONDITIONAL on run-01 Proposition 1
and Lemma 3, which are worker-proved and unaudited).** For `r = 1` (and by the reflection `y -> V - y`, `r = 2`)
`R_cert` has no data. Consequently no admissible packing of seventeen unit squares in `[0, L]^2`, `L <= V`, has
fifteen squares of unsigned tilt `<= 1/64` whose exceptional core row (after transposition) is an interior row.
Together with SC1 (inherited: `F > D` impossible) the fifteen-core class at `L <= V` is reduced to missing row
`r in {0, 3}` (wall rows) with `F <= D`. E1 is not in the class (fact F7) and is untouched.

### 6.3 Certificate

Domain (all orientations, all positions): `Q_1`: `t in [0, 1]`, `x in [1/2, V/2]` (WLOG by `x -> V - x`, which
preserves `r` and every atom), `y in [1/2, V - 1/2]`; `Q_2`: `t in [0, 1]`, centre in `[1/2, V - 1/2]^2`.
Search: `bb2_search.py 1 jb cert2/r1_jb` (float-steered DFS, 6,413,602 nodes, 1,236 tasks, trace alphabet
`. K U`). Verification: `bb2_verify.py cert2/r1_jb` replays every trace with the integer box tree of `bb2.py` and
re-proves every leaf with `bb2.node_kill` in EXACT mode (`fractions.Fraction`, `TOL = 0`); a leaf the exact test
does not kill is re-tiled exactly by the verifier (none so far); tree completeness (every `U` matched by exactly one
task, task 0 = the root pair) is checked. Kill tests and their implications: sec. 4.2-4.3 and 5 (Lemma 7 inner and
outer squares; K0 translation argument; Minkowski chord for disjointness; measure bound; Corollary 6* cuts with
the exact strict count).

Controls. Positive: boxes containing the exact `R_core^0` witnesses PAIR-WITNESS (`r = 3`) and two rationalised
float optima at `r = 0` (`controls/ctl_r0_*.json`, each exactly checked by `rcoreplus_check.py` and the anisotropic
atoms) are never killed with JB off at any of 17 nested depths, in both number modes (`bb2_controls.py` ->
`CONTROLS PASSED`); with JB on they die by the row budget (P4). Negative: the same engine on `r = 0` WITHOUT JB
(where `R_core^0` is feasible) does not close: 27.2 million nodes, 98.95% of the volume, 3,496 pending and growing
(`cert2/ctl_r0_nojb.log`), whereas `r = 1` with JB closed at 6.4 million nodes with the pending count decreasing
to 0.

### 6.4 Status of the replay

Full exact replay DONE (`out/verify_r1_jb.json`): 1,236 tasks, 3,206,184 leaves re-proved in exact `Fraction`
arithmetic, 0 repairs, 0 failures, trace/tree complete, `CERTIFIED: true`, 648 s on 8 processes. Engine hashes
(sha256): `bb2.py 0d5b0f93...4244`, `bb2_search.py c84c7646...b326`, verifier logic as in `bb2_verify.py`
(`out/engine_hashes.txt`; a frozen copy of the three files is in `frozen_engine/`). Hence Theorem B1 holds as
stated in 6.2, CONDITIONALLY on run-01 Proposition 1 and Lemma 3 (unaudited) and on the inherited TKPG, SC1 and
thm:anisotropic (TA1 is not used). It uses neither vertical core positions nor column budgets.

What an adversary should attack first: (1) the soundness of each kill test as implemented (sec. 4.2, 4.3, 5; the
file `bb2.py`, functions `single_data`, `corner_cuts`, `pair_kill`, `capacity`), in particular the strict count in
`capacity` and the robust hypotheses of Lemma 6*; (2) run-01 Proposition 1's derivation of (C5) and (JB-rows);
(3) the mirror WLOG `x_1 <= V/2`; (4) whether (AN) is correctly derived from thm:anisotropic and (C4).

## 7. Theorem B0: wall rows (brief task 4)

**Theorem B0 (COMPUTED_RIGOROUS once the exact replay in 7.2 completes; same conditions as B1).** For `r = 0`
(and by `y -> V - y`, `r = 3`) `R_cert` has no data; Theorem A is not used (it concerns interior rows only).

### 7.1 Certificate

`bb2_search.py 0 jb cert2/r0_jb`: 33,508,063 nodes, 7,267 tasks, pending 0 (`cert2/r0_jb.log`), same engine
(hashes in `out/engine_hashes.txt`). Controls: as in 6.3 (the `r = 0` JB-free negative control is the relevant
one: without the row budgets the same search does not close, because `R_core^0` is feasible at wall rows, e.g.
PAIR-WITNESS reflected). Independent kill audit: 4,000 random leaves, 12,000 exact points, every kill reason,
no mismatch (`out/kill_audit_r0_jb.txt`).

### 7.2 Replay status

Full exact replay DONE (`out/verify_r0_jb.json`): 7,267 tasks, 16,750,399 leaves re-proved in exact `Fraction`
arithmetic, 0 repairs, 0 failures, trace/tree complete, `CERTIFIED: true` (three checkpointed chunks of at most
18 minutes, `cert2/verify_r0_jb*.log`). Verifier self-tests: a forged `K` on a box containing PAIR-WITNESS (JB off)
is rejected ("kill not reproduced"); a truncated trace is rejected; a `K` replacing a split is flagged as an
incomplete trace. Hence Theorem B0 holds, with the same conditions as B1, and Corollary B (sec. 7.3) follows.

### 7.3 Consequence (CONDITIONAL; only if both B0 and B1 are certified)

**Corollary B.** No admissible packing of seventeen unit squares in `[0, L]^2` with `L <= V` has at most two
squares of unsigned tilt `> 1/64` rad. Proof: at most two large tilts means at least fifteen squares of tilt
`<= 1/64`, i.e. the fifteen-core class (cor:packing at scale `V`); after transposition its missing row is constant
(`r in {0,1,2,3}`); SC1 excludes `F > D`; for `F <= D` every packing yields `R_cert` data (sec. 6.1), which do not
exist for `r in {1,2}` (B1) nor `r in {0,3}` (B0). Combined with M1 (at least two large tilts, inherited) this
says: at least three unsigned tilts exceed `1/64` rad. Dependencies: run-01 Proposition 1 and Lemma 3 (unaudited),
Theorem A, Lemma 6*/Corollary 6*, Lemma 7 (this worker, candidates), inherited TKPG, SC1, thm:anisotropic.
It does not touch E1 (ten near-axis squares) and is not a lower bound for `s_17`.

## 8. Exact witnesses where the relaxation stays feasible (brief task 5)

| file | relaxation satisfied exactly (own evaluator `rcoreplus_check.py`) | only failing atom with JB |
|---|---|---|
| `run01_copy/cands/PAIRW_p.json` + `b = (3s+d, 3s+d, 3s+d)` (F2) | `R_core+^0`, `r = 3` | JB row `C_2`, excess `5157563/8400000` |
| `controls/ctl_r0_01_plus.json` | `R_core+^0`, `r = 0` (82 atoms) | JB row `C_1`, excess `~0.591` |
| `controls/ctl_r0_02_plus.json` | `R_core+^0`, `r = 0` (82 atoms) | JB row `C_1`, excess `~0.402` |

All three also satisfy the anisotropic atoms and are RELAXATION witnesses, not packings (they ignore the twelve
fixed cores' positions and the fifteen full squares). They show: (i) cores with vertical positions do not exclude
wall rows; (ii) the row budget is the load-bearing atom there, with macroscopic excess. For interior rows no
witness of `R_core^0` + Theorem A was found (float optimum `~5e-3` infeasible) and Theorem B1 excludes `R_cert`.
Next lost information, for the tilt classes this family does not reach: pairwise full-square geometry among the
fifteen near-axis squares and the positions of the twelve fixed cores (STRUCT Lemma W supplies part of it,
conditionally).

## 9. Proposition 1' (own re-derivation of the atoms of `R_cert` from the inherited statements; PROVED)

Setting: an admissible packing in `[0, V]^2` with fifteen selected squares of unsigned tilt `<= 1/64`; `Q_1, Q_2`
the other two. Inherited (control/claims.json, TKPG): cor:packing (cores of side `s` inside the selected squares,
after transposition three full rows `l != r` of four cores with left coordinates in `[ks, ks + d]` and bottoms in
`[ls, ls + d]`, and one row `r` of three cores with bottoms in `[rs, rs + d]`; every open core interval contains
exactly one probe `a + ks` for generic `a in I = (d, s)`; chord property: every axis-parallel line through an open
core meets its square in an open chord of length `>= 1`); cor:pin (for generic `a` and `k != kappa(a)`,
`int Q_j` misses `{a + ks} x B`; `int Q_j` misses `B x C_l` for `l != r`); thm:anisotropic.

(C1) The three row-`r` cores contain `R x C_r`-strips `(p_i, p_i + s) x C_r` (their `y`-intervals contain `C_r`);
disjoint open cores force disjoint `x`-intervals; cores lie in `[0, V]^2`.
(C2) `(p_i, p_i + s) x C_r subset K_i subset int S_i`, disjoint from `int Q_j`.
(C4) cor:pin, second statement.
(C5) Fix `k` and generic `a`, `x = a + ks in C_k`. Each full row has exactly one core containing `x`: its column-`k`
core contains `C_k` (left coordinate in `[ks, ks + d]`), and any other core of that row contains a different probe,
hence not `x` (an open interval of length `s` contains at most one point of `a + sZ`). So the count of cores
containing `x` is `3 + #{i : x in (p_i, p_i + s)}` and, since the row-`r` cores are disjoint, at most 4; by
cor:packing the counts over `k` sum to 15 with exactly one count 3 at `k = kappa(a)`. Hence `k != kappa(a)` iff
`x` lies in some row-`r` core interval, and then cor:pin gives `int Q_j cap ({x} x B) = empty`. The generic `x` are
dense in `(p_i, p_i + s) cap C_k`; `int Q_j cap (((p_i, p_i + s) cap C_k) x B_m)` is open, so if nonempty it would
contain a point with generic `x`. Hence (C5).
(JB rows) Let `l != r` and `y in C_l`. The four cores of row `l` have `y`-intervals containing `C_l`, so the line at
height `y` crosses all four open cores, and by the chord property each of the four squares has an open chord of
length `>= 1` on it; these four chords and the two open chords of `Q_1, Q_2` are pairwise disjoint subsets of
`(0, V)` (disjoint interiors), so `|c_1(y)| + |c_2(y)| <= V - 4 = gamma`. For `y in C_r` the three row-`r` cores give
`<= V - 3 = gamma + 1`.
(AN) thm:anisotropic: `int Q_j` meets `B x J` and `J x B` (first factor = `x`); with (C4) the first becomes
`int Q_j` meets `B x C_r`.
(SC) SC1.
Hence every such packing yields data of `R_core^0` + (JB rows) + (AN) + (SC), and by Theorem A and Corollary 6*
(which are consequences of (C1), (C2), (C4), (C5)) data of `R_cert`. This is the same content as run-01
Proposition 1 restricted to the atoms used; it is written out here so that the conditional dependency of
Theorems B0/B1 is on inherited-audited statements plus this worker's (unaudited) derivation, both open to the
stage-2 adversary.
(Connectedness of `G_x`, used by Theorem A only.) For `y` in `Y = proj_y(int Q) cap C_r` the open horizontal chords
`c(y)` are nonempty open intervals, any two heights in `C_r` differ by less than `h < 1`, so by lem:overlap
(inherited-audited) any two chords' projections overlap; a union of pairwise overlapping open intervals is an open
interval. Hence `G_x(Q) = U_{y in Y} c(y)` is an open interval (run-01 Lemma 1, same argument).

## 10. Summary of what is proved here and how it depends on unaudited steps

| statement | label | depends on |
|---|---|---|
| F1-F7 (sec. 1) | COMPUTED_RIGOROUS | definitions only |
| Proposition 2, W1e, Disc (sec. 2) | PROVED | TKPG |
| Lemma 6, Theorem A, Corollary A1 (sec. 3) | PROVED | (C1),(C2),(C4),(C5) i.e. sec. 9 + TKPG |
| Lemma 7 (sec. 4.2) | PROVED | none |
| Lemma 6*, Corollary 6* (sec. 5) | PROVED | (C4),(C5) |
| Theorem B1 (r = 1, 2) | COMPUTED_RIGOROUS, CONDITIONAL | sec. 9 (unaudited), SC1, TKPG, thm:anisotropic, lem:overlap; certificate `cert2/r1_jb` (exactly replayed) |
| Theorem B0 (r = 0, 3) | COMPUTED_RIGOROUS, CONDITIONAL | same; certificate `cert2/r0_jb` (exactly replayed) |
| Corollary B | CONDITIONAL | B0, B1, M1 |
| float landscapes (sec. 4.1) | HEURISTIC | - |
