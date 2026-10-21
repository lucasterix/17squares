# DERIVATION — the coupled rows of R14 ∧ X14, derived independently

Worker `c14r2-kernelA-coupled` (Team A, run 20260923-03). NON-AUTHOR of the coupled mode.
Source of the statement being re-derived: `teams/team-a/runs/20260923-01/c14-struct-decide/C14X.md`
§3 "Coupled mode" (producer `c14-struct-decide`, committed at `08b11ad`). I read the producer's
verifier (`c14x_verify.py`) only to learn the certificate FORMAT (variable order, row names,
which rows an option offers). Every row below is derived here from the geometry, and my kernel
(`kc_coupled.py`) builds every coupled row from this derivation, in my own code.

Direction: every statement is "actual packing in the class ⟹ row". Nothing here is a packing.

## 0. Setting and conventions

Constants: `V = 11689/2500`, `s = 3937/4000`, `d = V − 4s`, `γ = V − 4`, `σ0 = 1 − d/64`.
Squares are closed unit squares, interiors pairwise disjoint, boundary contact allowed, inside
`[0,V]^2` (a packing at `L ≤ V` is one in `[0,V]^2`). A *chord* of a square on a line is the
line's intersection with the OPEN square (an open segment; empty on a supporting line).

Class: C14 with a fixed hole structure (constant: hole set `H`, 14 fixed tokens; moving: a
Lemma M pattern with 14 tokens). The 14 A squares have tilt `≤ 1/64`; each has the centred open
axis-parallel core of side `s`, lower-left corner `(p_c, q_c)`, centre `C_c = (X_c, Y_c) =
(p_c + s/2, q_c + s/2)`, which is ALSO the centre of the A square. Lemma W14 (audited SOUND,
CONDITIONAL on C14-TOK) gives `P^-_c ≤ p_c ≤ P^+_c`, `Q^-_c ≤ q_c ≤ Q^+_c`, i.e. the *core box*
`X_c ∈ [P^-_c + s/2, P^+_c + s/2]`, `Y_c ∈ [Q^-_c + s/2, Q^+_c + s/2]`.

Used facts (all audited SOUND earlier; re-derived where used):
- (Core) an A square with tilt `≤ 1/64` meets every horizontal/vertical line through its open core
  in a chord of length `≥ 1`, and the chord contains the core's own chord (the core lies in the
  open A square).
- (W2) two A squares whose centres satisfy `|ΔY| ≤ d` have `|ΔX| ≥ σ0`; transposed likewise.
  Proof re-derived: SAT gives an edge normal `n` of one of them (orientation `θ`, `|θ| ≤ 1/64`) with
  `|n·Δ| ≥ 1/2 + 1/2`. For `n = ±(−sin θ, cos θ)`: `1 ≤ |ΔX|/64 + d`, so `|ΔX| ≥ 64(1−d) > V − 1`,
  impossible because both centres lie in `[1/2, V−1/2]`. For `n = ±(cos θ, sin θ)`:
  `1 ≤ |ΔX| + d/64`. ∎
- Typing, sub-labels, windows (X14) and the decoupled rows are those replayed by kernel A
  (`xa_lib.py`, byte-identical copy here; audited SOUND by xaudit-c14-struct-decide).

## 1. Variables of a coupled instance

A coupled job has `N` T squares (tilt boxes `m_i ∈ [m0_i, m1_i]`, signs `σ_i`) and variables
- `z_i = (x_i, y_i)`, `i < N`: the T centres; box from (B1)–(B3) in their weakest form, exactly as
  in the decoupled relaxation;
- `(X_c, Y_c)` for EVERY core `c` of the structure (14 cores), in the core box of W14.

Variable order (format convention, shared with the producer): T variables `0..2N−1`, then the
cores in the order of their keys sorted as STRINGS (`"00" < "01" < … < "33"` for constant
structures; `"0" < "1" < "10" < … < "13" < "2" < … < "9"` for moving patterns), `X_c` then `Y_c`.

**Validity of the box.** In an actual packing with this structure, the actual T centres lie in the
T box (typing/labels) and the actual core centres lie in the core boxes (W14). A spatial case
split `v ≤ c | v ≥ c` on ANY variable (T or core) is exhaustive.

## 2. Row `ch:ax:a:b` (W2 between two cores)

Let `a ≠ b` be two cores, `ax ∈ {x,y}` and `o` the other axis. Let `[lo_c, hi_c]` be the W14 core
box of `c` on an axis. Hypotheses, checked on the W14 boxes (hence valid in every configuration,
independent of the leaf):
- (H1) `max(hi_a^o, hi_b^o) − min(lo_a^o, lo_b^o) ≤ d` (so `|Y_a − Y_b| ≤ d` always, for `ax = x`);
- (H2) `hi_a^ax ≤ lo_b^ax` (so `X_a ≤ X_b` always).

**Row.** `X_b − X_a ≥ σ0` (for `ax = x`; `Y_b − Y_a ≥ σ0` for `ax = y`).

*Proof.* `a`, `b` are distinct tokens, hence distinct A squares. By (H1) and W2, `|X_b − X_a| ≥ σ0`;
by (H2), `X_b − X_a ≥ 0`. ∎

Because (H1),(H2) are properties of the structure, the row holds for every configuration of the
class; a leaf may use it without choosing any option. Centred form (`v = ζ + δ`):
`δX_a − δX_b ≤ ζX_b − ζX_a − σ0`, exact coefficients `+1, −1`.

## 3. Coupled rows `tc:i:c:opt` (T square versus core, core centre a variable)

*Claim.* The closed core `K_c` and the T square `T_i` have disjoint interiors.
*Proof.* `int K_c` (the open core) lies in the open A square, and `int T_i ∩ int A_c = ∅`. ∎

By the separating axis theorem for two convex polygons with disjoint interiors, some edge normal
`n` of one of them satisfies `|n·(C_c − z_i)| ≥ h_T(n) + h_K(n)` in the separating direction, where
`h` is the support half-width. With `u_i = (c_i, σ_i a_i)`, `v_i = (−σ_i a_i, c_i)`,
`c = (1−m²)/(1+m²)`, `a = 2m/(1+m²)`, `w = c + a`:
- `n = e_x`: `h_T = (|u_x| + |v_x|)/2 = w/2`, `h_K = s/2`;
- `n = e_y`: the same;
- `n = u_i` or `v_i`: `h_T = 1/2`, `h_K = s(|n_x| + |n_y|)/2 = s w/2`.

So one of the eight rows holds:

| option | row |
|---|---|
| `xr` | `x_i − X_c ≥ (w+s)/2` |
| `xl` | `X_c − x_i ≥ (w+s)/2` |
| `yu` | `y_i − Y_c ≥ (w+s)/2` |
| `yd` | `Y_c − y_i ≥ (w+s)/2` |
| `u+`, `v+` | `n·(C_c − z_i) ≥ 1/2 + s w/2` |
| `u−`, `v−` | `n·(z_i − C_c) ≥ 1/2 + s w/2` |

**Weakest form over a tilt box.** The right-hand sides increase with `w`, so `w ≥ w_lo` gives a
valid weaker row. Normal rows have coefficients in the interval enclosures of `u`, `v` (kernel A's
enclosures, audited). Centred form of `u+`:
`u·δz_i − u·δC_c ≤ u·(ζC_c − ζz_i) − (1/2 + s w_lo/2)`, with right-hand side upper end
`max_{u ∈ box} u·(ζC − ζz) − K_lo`. For the actual configuration the actual `u` lies in the box,
so the actual coefficients lie in the intervals and the actual left side is `≤` this upper end.

## 4. Linked window rows `pk:i:S:mK:lc` and `pk:i:S:mK:hc`

**Covering cores.** For a left end `E` (side `L`) of the x-component `J_x` of `T_i`, with `0 < E < V`
and `E` the right end of an interval of `X4`, let
`Cov(E, L) = { c : P^+_c < E ≤ P^-_c + s }`; for a right end `E` (side `R`, left end of an `X4`
interval): `Cov(E, R) = { c : P^+_c ≤ E < P^-_c + s }`; for `B`/`T` the same with `Q^±`.
*Linked rows exist* only if `|Cov| = 4` and, listing `Cov` as `c_0, …, c_3` by the lower ends of
their core boxes on the OTHER axis, `hi(c_j) ≤ lo(c_{j+1})` on that axis (W14 boxes).

**Lemma LW.** Let an actual packing of the class have `T_i` with `A_i ⊂ J_x = [E, e_R]` (typing), and
suppose `T_i` pokes strictly past the left end: `x_i − w_i/2 < E`. Suppose `Cov(E, L)` satisfies
the conditions above. Then there is `m ∈ {0,…,4}` such that, with `n_lo`, `n_hi` the outward
normals of the lower and upper edge at the leftmost vertex of `T_i`,
- (lo) `n_lo·((E, m) − z_i) ≥ 1/2` and (hi) `n_hi·((E, m+γ) − z_i) ≥ 1/2`;
- (lc) if `m ≥ 1`: `n_lo·((E, Y_{c_{m−1}} + s/2) − z_i) ≥ 1/2`;
- (hc) if `m ≤ 3`: `n_hi·((E, Y_{c_m} − s/2) − z_i) ≥ 1/2`.

*Proof.*
1. `P^+_* := max_{c∈Cov} P^+_c < E`. For `x ∈ (P^+_*, E)` and `c ∈ Cov`:
   `p_c ≤ P^+_c < x < E ≤ P^-_c + s ≤ p_c + s`, so the vertical line at `x` crosses the open core of
   `c`; by (Core) its A chord `I_c(x)` has length `≥ 1` and contains `(Y_c − s/2, Y_c + s/2)`.
2. For `x > x_i − w_i/2` (close to it) the T chord `I_T(x)` is nonempty. Put
   `x* = max(P^+_*, x_i − w_i/2) < E`; for `x ∈ (x*, E)` all five chords exist.
3. `I_T(x)` and the four `I_c(x)` are pairwise disjoint open intervals of `(0, V)` (disjoint
   interiors; containment in `[0,V]^2`).
4. Order. Disjoint intervals are totally ordered. `I_{c_j} ⊃ (Y_{c_j} ± s/2)`, so the four core
   intervals are disjoint, `|Y_{c_j} − Y_{c_k}| ≥ s`; the box condition gives `Y_{c_j} ≤ Y_{c_{j+1}}`,
   hence `Y_{c_j} < Y_{c_{j+1}}` and `I_{c_0} < I_{c_1} < I_{c_2} < I_{c_3}`.
5. Gap index. `I_T(x)` is connected and misses the four chords, so it lies in exactly one gap: there
   is a unique `m(x) ∈ {0,…,4}` with `sup I_{c_{m−1}} ≤ inf I_T` and `sup I_T ≤ inf I_{c_m}`
   (conventions `sup I_{c_{−1}} = 0`, `inf I_{c_4} = V`).
6. Bounds at `x`. Below `I_T` lie the `m` chords `I_{c_0..c_{m−1}}`, each of length `≥ 1`, so
   `inf I_T ≥ sup I_{c_{m−1}} ≥ max(m, Y_{c_{m−1}} + s/2)` (the second term only if `m ≥ 1`). Above lie
   `4 − m` chords, so `sup I_T ≤ inf I_{c_m} ≤ min(m + γ, Y_{c_m} − s/2)` (second term only if
   `m ≤ 3`; `V − (4 − m) = m + γ`).
7. Shape of the chord. From `A_i ⊂ J_x`: `x_i − f_i/2 ≥ E`, so the poke depth is
   `E − (x_i − w_i/2) ≤ (w_i − f_i)/2 = γ(w_i² − 1)/2 = γ a_i c_i < min(a_i, c_i)` (`γ < 1`,
   `a, c ≤ 1`). The two edges at the leftmost vertex have x-extents `a_i` and `c_i`, so for
   `x ∈ (x_i − w_i/2, E]` the line meets exactly these two edges, and
   `I_T(x) = (y_lo(x), y_hi(x))` where `(x, y_lo(x))` is on the lower edge line
   `n_lo·(P − z_i) = 1/2` and `(x, y_hi(x))` on the upper edge line. Both are affine in `x`.
8. Limit. `m(x)` takes five values, so a sequence `x_k ↑ E` in `(x*, E)` has a constant `m`.
   Passing to the limit in step 6 (affine, hence continuous, `y_lo`, `y_hi`):
   `y_lo(E) ≥ m`, `y_lo(E) ≥ Y_{c_{m−1}} + s/2` (`m ≥ 1`), `y_hi(E) ≤ m + γ`, `y_hi(E) ≤ Y_{c_m} − s/2`
   (`m ≤ 3`).
9. Translation. `(n_lo)_y < 0` (derived table below), so along `x = E` the function
   `y ↦ n_lo·((E, y) − z_i)` is strictly decreasing and equals `1/2` at `y_lo(E)`. Hence
   `y ≤ y_lo(E) ⟺ n_lo·((E, y) − z_i) ≥ 1/2`; with `y = m` and `y = Y_{c_{m−1}} + s/2` this is (lo)
   and (lc). Likewise `(n_hi)_y > 0` gives `y ≥ y_hi(E) ⟺ n_hi·((E, y) − z_i) ≥ 1/2`: (hi), (hc). ∎

The same `m` serves the abstract rows (lo, hi) and the linked rows (lc, hc): they come from the same
sequence. (Independently: the windows `[j, j+γ]` are pairwise disjoint because `γ < 1`, so the gap
index of step 5 IS the window index of X14.)

**Other sides.** `R`: `E` is a right end, lines `x ∈ (E, E+η)` are in `X4`; step 1 uses
`p_c ≤ P^+_c ≤ E < x < P^-_c + s`; the poke is `x_i + w_i/2 > E` and the depth bound uses
`x_i + f_i/2 ≤ E`. `B`/`T`: transpose (horizontal lines, chords along `x`, cores ordered by their
X-boxes; `lo`/`hi` mean smaller/larger `x`; points `(X_{c_{m−1}} + s/2, E)` and `(X_{c_m} − s/2, E)`).

**Edge table** (derived; vertices `z ± u/2 ± v/2`, extreme vertex minimises/maximises one coordinate;
low/high = smaller/larger coordinate ALONG the end line):

| sign | side | extreme vertex | n_lo | n_hi |
|---|---|---|---|---|
| + | L | `−u/2 + v/2` | `−u = (−c, −a)` | `v = (−a, c)` |
| + | R | `u/2 − v/2` | `−v = (a, −c)` | `u = (c, a)` |
| + | B | `−u/2 − v/2` | `−u = (−c, −a)` | `−v = (a, −c)` |
| + | T | `u/2 + v/2` | `v = (−a, c)` | `u = (c, a)` |
| − | L | `−u/2 − v/2` | `−v = (−a, −c)` | `−u = (−c, a)` |
| − | R | `u/2 + v/2` | `u = (c, −a)` | `v = (a, c)` |
| − | B | `u/2 − v/2` | `−v = (−a, −c)` | `u = (c, −a)` |
| − | T | `−u/2 + v/2` | `−u = (−c, a)` | `v = (a, c)` |

The required strict signs (`(n_lo)_y < 0 < (n_hi)_y` for L/R; `(n_lo)_x < 0 < (n_hi)_x` for B/T) hold
because `a, c > 0` for `m ∈ [1/128, 41422/100000]`. This is the table of kernel A (`TiltBox.sides`),
re-derived here.

**Centred form (side L/R).** `n_x(E − x_i) + n_y(Y_c ± s/2 − y_i) ≥ 1/2` becomes
`n_x δx_i + n_y δy_i − n_y δY_c ≤ n_x(E − ζx_i) + n_y(ζY_c ± s/2 − ζy_i) − 1/2`, and the right-hand side
is replaced by its maximum over the interval enclosure of `n`. `B/T`: the same with the roles of the
coordinates exchanged and `δX_c` in place of `δY_c`.

**The option set.** For a valid end, the disjunction `pk:i:S` has options `np` (no strict poke:
`x_i − w_i/2 ≥ E` for L) and `m0..m4`. Option `mK` consists of: `p` (weak poke, `x_i − w_i/2 ≤ E`),
`lo`, `hi`, and — only when the linked-row conditions hold at this end — `lc` (if `K ≥ 1`) and `hc`
(if `K ≤ 3`). By Lemma LW, in every actual configuration either `np` holds or all rows of some `mK`
hold. When the linked conditions fail, no linked row is offered (a certificate using one is REJECTED).

## 5. Certificates, tilings and closure (unchanged logic)

A leaf `Σ_i y_i (row_i)` with `y_i > 0` is valid iff `Σ y_i ρ_i^hi + Σ_j max|S_j|·hw_j < 0` over the
leaf's box (T AND core variables): for every configuration in the box the combination gives
`−Σ max|S_j| hw_j ≤ Σ_j S_j δ_j ≤ Σ y ρ ≤ Σ y ρ^hi`, a contradiction. A leaf may use the rows of the
options chosen on its path, plus any `ch` row (§2, valid unconditionally). An empty box is a leaf.
Tilings (pairs AND triples): leaves pairwise interior-disjoint in ALL N dimensions, each inside
exactly one initial box, areas (volumes) summing exactly to each initial box; initial boxes equal
the product of my own F-domains (recomputed from the singles certificates by the same kernel).
Closure is C14X.md §4 unchanged: a complete coupled job is an alternative to a complete decoupled
job for the same cells and signs.

## 6. What coupling loses and does not lose (scope)

The coupled relaxation keeps ONE centre per core, shared by all rows and all T squares of the job,
but still ignores the third T square (in pair jobs), the phase coupling of sliders, the A squares'
tilts beyond the core lemma, and any interaction among A squares other than `ch` rows. It is a
relaxation: exact relaxation points (the const-0 witnesses) are not packings.
