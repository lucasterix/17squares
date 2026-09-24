# DERIVATION_STRONG — rows of the strengthened coupled relaxation (S1, W+, S2), derived independently

Worker `c14r2-kernelA-coupled` (Team A; written in run 20260923-04). NON-AUTHOR of these lemmas.
Statements re-derived: `teams/team-a/runs/20260923-03/c14-orbit20/ORBIT20.md` §3 (Lemma W+, Lemma S1,
Lemma S2; producer `c14-orbit20`, commit `e07cb9d`). I read the producer's `o20_verify.py` only for the
certificate FORMAT (file layout, disjunction and option names). Every row below is derived here and
implemented in my own code (`kc_strong.py`, on top of `kc_coupled.py` and kernel A `xa_lib.py`).
This file extends `DERIVATION.md` (unchanged; its §0 conventions apply).

Direction: every statement is "actual packing of the class ⟹ condition". Nothing here is a packing.

## 1. Lemma S1 (A–A separation) — disjunction `aa:a:b`

**Statement.** Let `a ≠ b` be two cores (tokens) of the structure; their A squares have unsigned tilt
`≤ ε = 1/64` and centres `C_a = (X_a, Y_a)`, `C_b = (X_b, Y_b)`. Put `Δ = C_b − C_a`. Then
`max(|Δx| + |Δy|/64, |Δy| + |Δx|/64) ≥ 1`.

*Proof.* The two A squares are closed unit squares with disjoint interiors. By the separating axis
theorem for two convex polygons with disjoint interiors, some unit edge normal `n` of one of them (the
owner) satisfies `|n·Δ| ≥ h_own(n) + h_oth(n)`, with `h` the support half-width. `h_own(n) = 1/2`. For
the other square with orthonormal frame `(u', v')`: `h_oth(n) = (|n·u'| + |n·v'|)/2 ≥ ((n·u')² + (n·v')²)^{1/2}/2
= 1/2`. So `|n·Δ| ≥ 1`. The owner's rotation angle, reduced modulo `π/2`, is `ψ` with `|ψ| ≤ ε` (its
unsigned tilt is `≤ ε`), so `n ∈ {±(cos ψ, sin ψ), ±(−sin ψ, cos ψ)}` and
`|n·Δ| ≤ |Δx| + |sin ψ||Δy| ≤ |Δx| + |Δy|/64` or `|n·Δ| ≤ |Δy| + |Δx|/64` (`|sin ψ| ≤ |ψ| ≤ 1/64`). ∎

**Rows.** `|Δx| + |Δy|/64 ≥ 1` implies `σx Δx + σy Δy/64 ≥ 1` with `σx = sgn Δx`, `σy = sgn Δy` (either
sign if zero). So one of the 8 options holds (format names `x{σx}{σy}`, `y{σy}{σx}`):

| option | row (Δ = C_b − C_a, `a` the first key of `aa:a:b`) |
|---|---|
| `xAB` | `A·Δx + B·Δy/64 ≥ 1` |
| `yAB` | `A·Δy + B·Δx/64 ≥ 1` |

with `A, B ∈ {+, −}`. The set of 8 rows is invariant under `Δ ↦ −Δ` (relabelling `A, B`), so the
disjunction is sound whichever of `a`, `b` is called first; only the option NAMES depend on the
convention. Centred form of `xAB`:
`A(δX_a − δX_b) + (B/64)(δY_a − δY_b) ≤ A(ζX_b − ζX_a) + (B/64)(ζY_b − ζY_a) − 1`, exact coefficients.
Valid for every pair of distinct cores, in every configuration of the class (no hypothesis on boxes).

## 2. Lemma W+ (full-chord insets) — tightened core boxes `wl` (constant structures only)

Setting: a constant hole structure `H` (two hole cells), tokens at the 14 cells `(k,l) ∉ H`, with the
Fix bounds of C14-TOK (e),(g) (CONDITIONAL), the same bounds kernel A uses:
`ks ≤ p_kl ≤ ks + d`, `ls ≤ q_kl ≤ ls + d` (`(p, q)` = lower-left corner of the open core of side `s`).

**Statement.** For an occupied cell `(k,l)` let `b` (resp. `a`) be the number of occupied cells `(k,l'')`
with `l'' < l` (resp. `l'' > l`). For occupied `(k,l)`, `(k,l')` with `l < l'` let `n` be the number of
occupied cells strictly between them in column `k`. Then
`q_kl ≥ b`, `q_kl + s ≤ V − a`, `q_kl' − q_kl ≥ s + n`; and the same along rows for `p`.

*Proof.* Fix `x0` in the open band `(ks + d, (k+1)s)` (nonempty: `s > d`). For every occupied `(k,l)`,
`p_kl ≤ ks + d < x0 < (k+1)s ≤ p_kl + s`, so the line `x = x0` crosses the open core of `(k,l)`. Its A
square (tilt `≤ 1/64`) meets the line in an open chord `J_kl` of length `≥ 1` (FOURTEEN Lemma core),
and `J_kl ⊇ (q_kl, q_kl + s)` because the open core lies in the open A square. The `J_kl` are pairwise
disjoint (disjoint interiors) and lie in `(0, V)` (containment). Two open cores of column `k` are
disjoint open squares whose x-ranges both contain `x0`, so their y-ranges are disjoint; by Fix
`q_kl ≤ ls + d < (l+1)s ≤ q_kl'` for `l < l'`, hence `q_kl + s ≤ q_kl'` (disjoint intervals of equal
length, ordered left ends). Disjoint intervals containing ordered disjoint intervals are ordered the
same way, so the `J`'s are ordered by `l`. Below `J_kl` lie `b` pairwise disjoint intervals of length
`≥ 1` inside `(0, inf J_kl)`: `q_kl ≥ inf J_kl ≥ b`. Above: `q_kl + s ≤ sup J_kl ≤ V − a`. Between
`J_kl` and `J_kl'` lie `n` such intervals: `q_kl' ≥ inf J_kl' ≥ sup J_kl + n ≥ q_kl + s + n`. Rows: the
same with a horizontal line `y = y0` in `(ls + d, (l+1)s)` and `p`. ∎

**Tightened boxes.** The constraints on the `p`'s (per row `l`, and independently the `q`'s per column
`k`) are: the box `[max(ks, ι), min(ks + d, V − s − ι)]` (Fix and W1, as in kernel A), W2 chains
`p_{k'l} − p_{kl} ≥ σ0` for consecutive occupied cells of row `l` (kernel A's chains), W+ pairwise
`p_{k'l} − p_{kl} ≥ s + n` for every occupied pair `k < k'` of row `l`, and W+ walls `p_kl ≥ b`,
`p_kl + s ≤ V − a`. All are difference/bound constraints that every actual packing satisfies, so any
bound derived from them by the propagation `lo[v] ← max(lo[v], lo[u] + c)`, `hi[u] ← min(hi[u], hi[v] − c)`
(for a constraint `x_v − x_u ≥ c`) is valid; I iterate to the fixpoint (the constraint graph of a row is
a DAG ordered by `k`, so the iteration terminates; I stop when nothing changes). The core-centre box is
`[lo + s/2, hi + s/2]`. If some `lo > hi`, the structure has no packing (not expected; asserted).

**Use.** With `wl`, the core variables live in the tightened boxes; every coupled row of DERIVATION.md
remains valid because its hypotheses only need VALID bounds on the core positions:
- `ch` (§2 there): (H1), (H2) checked on the tightened boxes, which hold in every packing;
- linked windows (Lemma LW): `Cov(E, side)` computed from the tightened `P^±` (step 1 of LW needs only
  `p_c ≤ P^+_c` and `P^-_c ≤ p_c`), with the same "exactly four, ordered" condition.
The T-square boxes, the guaranteed 4-covered sets `X4`, `Y4`, the live components, the regions and
the valid poke ends stay those of kernel A (W14 bounds): the typing of the T squares is not changed.

## 3. Lemma S2 (T square versus full A square) — disjunction `ta:i:c`

**Statement.** Let `T_i` have tilt box `m ∈ [m0, m1]`, sign `σ`, centre `z`, frame `u = (c, σa)`,
`v = (−σa, c)` (`c = cos t`, `a = sin t`, `m = tan(t/2)`), and let core `c*` have its A square with
centre `C` and rotation `τ`, `|τ| ≤ ε = 1/64` (mod `π/2`). Put `Δ = C − z`,
`W = w_lo (1 − ε²/2) − |c − a|_hi ε`, `K = (1 + W)/2`, where `w_lo` is kernel A's lower enclosure of
`w = c + a` on the box and `|c − a|_hi` the upper enclosure of `|c − a|`. Then one of 12 options holds:
`u+: u·Δ ≥ K`, `u−: −u·Δ ≥ K`, `v+: v·Δ ≥ K`, `v−: −v·Δ ≥ K`, and `xAB: A·Δx + B·Δy/64 ≥ K`,
`yAB: A·Δy + B·Δx/64 ≥ K` (`A, B ∈ {+, −}`).

*Proof.* `T_i` and the A square have disjoint interiors. The relative rotation of the two frames is
`σt − τ` modulo `π/2`. For two unit squares at relative angle `α`, the support half-width of either
along an edge normal of the other is `w̃(α)/2`, `w̃(α) = |cos α| + |sin α|` (even and `π/2`-periodic).
`w̃(σt − τ) = w̃(t − στ)`; put `τ' = στ`, `|τ'| ≤ ε`, `α = t − τ' ∈ [t − ε, t + ε]`. Here
`t ≥ 2 arctan(1/128) > 0` and `t ≤ 2 arctan(41422/100000) < π/4 + 10^{-5}`, so `α ∈ (−ε, π/2)`.
On `(−ε, 0)`, `|sin α| > sin α`; on `[0, π/2)`, equality; so `w̃(α) ≥ cos α + sin α
= (c + a) cos τ' + (a − c) sin τ' ≥ w (1 − ε²/2) − |c − a| ε ≥ W` (using `cos τ' ≥ 1 − τ'²/2`,
`|sin τ'| ≤ |τ'| ≤ ε`, `w > 0`, and the enclosures). By SAT some edge normal `n` of one square gives
`|n·Δ| ≥ 1/2 + w̃/2 ≥ K`. If `n` is a T normal (`±u`, `±v`) this is one of the first four options
(sign chosen by the separating direction). If `n` is an A normal, `|n·Δ| ≤ |Δx| + |Δy|/64` or
`≤ |Δy| + |Δx|/64` exactly as in S1, giving one of the other eight. ∎

**Centred rows.** `u+`: `u·δz − u·δC ≤ max_{u ∈ encl} u·(ζC − ζz) − K`; `u−`: `−u·δz + u·δC ≤
−min u·(ζC − ζz) − K`; axis options: `−A δx_i − (B/64) δy_i + A δX_c + (B/64) δY_c ≤ ... ` with the
exact right-hand side `A(ζx_i − ζX_c) + (B/64)(ζy_i − ζY_c) − K` for `xAB` (Δ = C − z, so the row is
`A(X_c − x_i) + (B/64)(Y_c − y_i) ≥ K`). `W` is computed exactly from kernel A's enclosures (`w_lo`,
`c`, `a` intervals); a smaller `W` only weakens the row.

## 4. Certificates and coverage (tile files of c14-orbit20)

A record `{box, tree}` of a tile file with header `{holes, cells, signs, strong, ...}` is checked as a
coupled certificate (DERIVATION.md §5) with, in addition, the disjunctions `aa:a:b` (if `aa ∈ strong`,
`a < b` distinct core keys) and `ta:i:c` (if `ta ∈ strong`), and the `wl` core boxes (if `wl ∈ strong`).
A leaf may use `ch` rows without an option (valid unconditionally, §2 of DERIVATION.md).
Coverage of a tile file: the union of the certified tilt boxes (and, with `sym01`, of their images
under exchanging the two tilt coordinates; valid because the two T squares then have the same cell and
the same sign, so relabelling them maps a packing to a packing of the same class with exchanged tilts)
is measured exactly (area of a union of rectangles) and compared with the full domain
`[1/128, 41422/100000]^2`. A tile file is COMPLETE only if the union is the whole domain.

## 5. Scope

S1 and S2 are unconditional geometric facts about A squares (tilt `≤ 1/64`) and T squares. W+ is
CONDITIONAL on the Fix bounds of C14-TOK (e),(g) (as are W14 and the whole C14 relaxation). W+ is
derived here for constant hole structures only; a moving pattern with `wl` is UNSUPPORTED.
