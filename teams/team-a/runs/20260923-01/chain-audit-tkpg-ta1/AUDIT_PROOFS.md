# Independent derivations: TKPG and TA1 (worker chain-audit-tkpg-ta1)

Object: `archive/packing17_proof_7pc6f5x7/responses/master-parallel-20260922/TOKEN_STRUCTURE.tex`,
sha256 `4fd26bc2...9ef33b`. The file is byte-identical at `c317736`, `8a8f82d` and the worktree
`HEAD` (`479b329`). It already contains the repair `E ⊂ [0,L]` of `lem:gaps`.

I wrote everything below myself, from the statements. The old audits
(`audit-tokens-pin-aniso`, `audit-twoangle-A/B`, the master r2/r3 reviews) were read
only after my derivations, to compare. No producer code was run or imported.
Producer JSON files were read only as coordinate data in `check_task4_controls.py`.

## 0. Conventions

- `V = 11689/2500`, `s = 3937/4000`, `d = V-4s = 3693/5000`, `γ = V-4 = 1689/2500`,
  `D = s+d = 34457/20000`, `h = s-d = 4913/20000`, `δ = 1/64` rad.
- `I = (d,s)`, `C_k = (ks+d,(k+1)s)` and `B_i = (i+γ, i+1)` are open. `J = ∪C_k` and `B = ∪B_i`.
- Squares are closed. `int Q` is the interior. Admissible means interiors are pairwise
  disjoint and boundary contact is allowed.
- The *(open interior) vertical chord* of `Q` at `x` is `{y : (x,y) ∈ int Q}`. It is empty on
  a supporting line (Correction 9). Horizontal chords are analogous.
- The unsigned tilt is `t ∈ [0,π/4]`, the distance of the orientation to `(π/2)ℤ`. Then
  `w = cos t + sin t = |cos θ| + |sin θ| ∈ [1,√2]` and `w² − 1 = sin 2t`.
- *Generic phase* (x-direction): `a ∈ I` such that no probe `a+ks` (`k = 0..3`) is an endpoint of
  any of the fifteen core x-intervals. This excludes at most 30 phases, so generic phases are
  cofinite and dense in `I`. y-generic phases are defined the same way. The x-generic and y-generic
  conditions are separate, so the generic pairs form a product `A × B`.
  Supporting lines of the two remaining squares are NOT excluded, and nothing needs them excluded:
  every statement about a remaining square concerns its interior. At a supporting line the
  interior chord is empty and the statement holds trivially.

## 1. Chord profile (used by TKPG and TA1)

**P1.** Let `Q` have unsigned tilt `t`, with `c = cos t ≥ σ = sin t ≥ 0`, `w = c+σ`, and horizontal
offset `ξ = x − x_0` from the centre. The interior vertical chord has length
`1/c` for `|ξ| ≤ (c−σ)/2`, `(w/2 − |ξ|)/(σc)` for `(c−σ)/2 ≤ |ξ| < w/2` (if `σ > 0`), and `0` for `|ξ| ≥ w/2`.
When `t = 0` the length is `1` on the open projection and `0` elsewhere.

*Proof.* Rotate so that the frame is `u = (c,σ)`, `v = (−σ,c)`. A point with offset `(ξ,η)` is interior
iff `|cξ + ση| < 1/2` and `|−σξ + cη| < 1/2`. For fixed `ξ` the second constraint gives
`η ∈ ((σξ − 1/2)/c, (σξ + 1/2)/c)`, an interval of length `1/c`. The first gives an interval of
length `1/σ ≥ 1/c`, centred at `−cξ/σ`. The intersection has length `1/c` exactly when the
second interval is inside the first. That means `(σξ + 1/2)/c ≤ (1/2 − cξ)/σ`, which for `ξ ≥ 0` is
`ξ(σ² + c²) ≤ (c−σ)/2`, i.e. `ξ ≤ (c−σ)/2`. Beyond this point the length is
`(1/2 − cξ)/σ − (σξ − 1/2)/c = (c + σ − 2ξ)/(2σc)`, which vanishes at `ξ = w/2`.
The function is even in `ξ`. The orientation sign (`σ → −σ`) and the choice of representative
modulo `π/2` only reflect the profile. The horizontal profile is the same, because a quarter turn
swaps the two axes and preserves `t`. ∎

**Superlevel sets.** For `0 ≤ z < 1 ≤ 1/c`, the set `{ξ : chord > z}` is the open interval with
half-width `w/2 − zσc`. Its length is `f_z = w − z·2σc = w − z(w² − 1)`, since `2σc = sin 2t = w² − 1`.
For `t = 0` it is the open projection, of length `1 = f_z(1)`. At level `z = 1` and `t > 0`, the
length is `ℓ(t) = w − (w² − 1)`.

`check_task3_ta1.py` part A verifies P1 exactly for 139 Pythagorean frames (all quadrants,
both signs, and both vertical and horizontal chords). It compares the chords at the
vertex abscissae and at the midpoints between them. Both functions are piecewise linear with
the same knots, so for each tested frame this proves equality on the whole line. Part B checks
the superlevel endpoints exactly. **Verdict: SOUND.**

## 2. Core lemma (cor:packing, first part)

**P2.** If `t ≤ δ` and `0 < s ≤ ℓ(δ)`, the centred open axis-parallel square `K` of side `s` lies in
`int Q`. Every vertical or horizontal line through `K` meets `int Q` in a chord of length `≥ 1`.

*Proof.* The derivative is `ℓ'(t) = −sin t + cos t − 2cos 2t = (c − σ)(1 − 2w) ≤ 0`, so `s ≤ ℓ(δ) ≤ ℓ(t)`.
A core point has `|ξ|, |η| < s/2`, so `|u·(p − z)| ≤ c|ξ| + σ|η| < ws/2`, and the same holds for `v`.
The identity `wℓ = w + w² − w³ = 1 − (w−1)²(w+1) ≤ 1` (checked coefficient-wise in Task 1) gives
`ws ≤ 1`, so `K ⊂ int Q`. A vertical line through `K` has `|ξ| < s/2 ≤ ℓ(t)/2`. There the chord is `> 1`
when `t > 0` (superlevel set at `z = 1`), and `= 1` when `t = 0` (open projection). ∎

**Constants (Task 1, `check_task1_constants.py`, 38/38).**
- Taylor: `ℓ(1/64) ≥ 1 − x − x²/2 − x³/6 = 1548095/1572864`. The directions are
  `cos x ≥ 1 − x²/2`, `sin x ≥ x − x³/6` and `sin 2x ≤ 2x` for `x ≥ 0`. The margin is exactly
  `ℓ_Taylor − s = 451/196608000 > 0`. An independent Leibniz enclosure gives
  `ℓ(1/64) = 0.98425738...`, which also exceeds `s`.
- The admissible core sides form a window. The step `γ + d < √2` needs
  `s > s* = (2V − 4 − √2)/4`, and the margin `s − s*` is about `3.39·10⁻⁶`. The core lemma needs
  `s ≤ ℓ(1/64)`, with margin about `2.3·10⁻⁶`. The official `s` satisfies both by exact comparison.
  This is why family C's `s' = 12303/12500` witness (Task 4, N2c) does not contradict TA1: at `s'`
  we have `γ + d' > √2`.

## 3. Probes and the missing cell

**P3.** Fix `4s < V < 5s` and a generic `a ∈ I`. Then:
- The points of `a + sℤ` in `(0,V)` are exactly `a, a+s, a+2s, a+3s`, because `a − s < 0` and
  `a + 4s > d + 4s = V`.
- Each core x-interval `(p, p+s) ⊂ (0,V)` contains exactly one of them. An open interval of length
  `s` contains at most one point of `a + sℤ`, and exactly one unless `p ∈ a + sℤ`, which genericity
  excludes.
- At most 4 cores contain a given probe `x`. Their squares have pairwise disjoint open chords of
  length `≥ 1` on `{x} × (0,V)`, and `5 > V`.
- The 4 counts sum to 15, so they are `4,4,4,3`. Call the deficient column `κ(a)`; it depends only
  on `a`.

For generic `(a,b)` each core contains exactly one grid point `(a+ks, b+ls)`. Cores are
disjoint open sets, so the 15 occupied cells are distinct. The unique empty cell lies in the
deficient column and the deficient row, so it is `(κ(a), λ(b))`. This is the product form.
The token index `k_i(a) = the k` with `a + ks ∈ (p_i, p_i + s)` is nonincreasing in `a`, and
likewise `l_i(b)`. **Verdict: SOUND.**

## 4. thm:tokens (combinatorial)

*Own proof.* For fixed `b`, all `n²` cells except `(κ(a), λ(b))` are occupied, so
`Σ_i k_i(a) = n·n(n−1)/2 − κ(a)`. The left side is nonincreasing, hence `κ` is nondecreasing.
The same holds for `λ`.

Suppose `κ(a_1) < κ(a_2)` with `a_1 < a_2`. The sum strictly drops, so some token `i` has
`k_i(a_2) < k_i(a_1)`. Fix any `b`. Row membership depends only on `b`. Each row
`ρ ≠ λ(b)` is full: its `n` tokens occupy `n` distinct columns at both phases, so its column sum is
`n(n−1)/2` both times. Since no summand increases, none decreases. So token `i` lies in row
`λ(b)` for every `b`: `l_i ≡ λ`. But `l_i` is nonincreasing and `λ` is nondecreasing, so both are
constant.

If `λ ≡ r`, the row sum `Σ l_i(b) = n·n(n−1)/2 − r` is constant with nonincreasing summands. Hence
every `l_i` is constant. The same column-sum argument then makes every full-row column
constant. The theorem therefore holds on the generic product set. Every downstream use is at
generic phases.

Exhaustive check (`check_task2_tokens_gaps.py`, COMPUTED_RIGOROUS for these sizes only):
all configurations for `n = 2, 3` with `|A| = |B| ∈ {2,3}`, and for `n = 4` with `(|A|,|B|) ∈ {(2,2),(3,2)}`,
0 violations. For `n = 4`, `|A| = |B| = 2` there are 104 configurations, which matches the count of the
old audit.

Note: the abstract theorem allows tokens of row `r` to jump over each other. In the geometric
application the three row-`r` cores are disjoint intervals, so their order is preserved. That is
STRUCT's W4(i), which needs no extra hypothesis. **Verdict: SOUND.**

## 5. Pinned full-row positions (cor:packing, second part)

A core `(p, p+s)` has index `j` at a phase `a` iff `a ∈ (p − js, p − js + s)`. It has index `j` at every
generic `a ∈ (d,s)` iff `(d,s) ⊂ [p − js, p − js + s]`, because generic phases are dense and the
condition is closed. That is equivalent to `js ≤ p ≤ js + d`. Both endpoints are attained. Then
`(p, p+s) ⊇ (js + d, (j+1)s) = C_j`. After the transposition that makes `λ ≡ r`:
- every core has a constant row, so its bottom lies in `[r_i s, r_i s + d]`;
- the twelve cores of the three full rows have constant columns, so their left coordinate lies
  in `[k_i s, k_i s + d]`;
- each full row has one core per column.

An exact grid test of the criterion (204 points, including `js ± 10⁻⁹` and `js + d ± 10⁻⁹`) finds
no mismatch. **Verdict: SOUND.**

## 6. lem:gaps (as repaired) and cor:pin

**lem:gaps.** Let `D_1..D_4 ⊂ [0,L]` have pairwise disjoint relative interiors and lengths `≥ 1`, with
`4 < L < 5`. Let `E ⊂ [0,L]` be a nonempty open interval disjoint from them (equivalently, from their
relative interiors). Then `E ⊂ [j, j+γ]` for some `j ∈ {0..4}`.

*Own proof.* Each `D_i` has nonempty interior. If `E` met `D_i` only at an endpoint, `E` would contain a
neighbourhood of that endpoint and hence interior points of `D_i`, so the two readings of
"disjoint" agree. An open interval disjoint from the open interval `int D_i` lies entirely on one
side of it. Let `j` intervals lie left of `E`. They have disjoint interiors inside `[0, inf E]`, so
`inf E ≥ j`. The other `4 − j` lie inside `[sup E, L]`, so `sup E ≤ L − 4 + j = j + γ`.
Finally, `[j, j+γ]` misses every `B_i`.

The repair `E ⊂ [0,L]` is necessary. `E = (10,11)`, `L = 9/2` is an exact counterexample to the
unrepaired wording, which the old audit found and the master repaired. The bound is tight: for
every `j` the gap `(j, j+γ)` is realised exactly. Random exact tests (4000 configurations) and
tightness checks are in `check_task2_tokens_gaps.py`.

**cor:pin.** At generic `a` with `k ≠ κ(a)`, column `k` carries four selected chords of length `≥ 1`.
These are open intervals at `x = a+ks` strictly inside the cores. The interior chord `E` of a
remaining square at that `x` is an open interval in `(0,V)`, possibly empty, and disjoint from them.
lem:gaps puts it in some `[j, j+γ]`, so `int Q_j ∩ ({a+ks} × B) = ∅`. Rows are analogous.

For the "in particular" clause: if `int Q_j ∩ (B × C_l) ≠ ∅` with `l ≠ r`, this open set contains a
point with generic `y`, which is a contradiction. The same argument works for columns on the
set where `κ(a) ≠ k`. No supporting line is ever counted: the only chords counted with length
`≥ 1` are selected-square chords strictly inside their cores. **Verdict: SOUND.**

## 7. TA1 (thm:twoparameter)

**Statement.** Take the hypotheses of cor:packing at `L = V`, `s = 3937/4000`, `δ = 1/64`. Let
`θ_1, θ_2` be the actual orientations of the two remaining squares, with
`f_i = w_i − γ(w_i² − 1)` and `p_12 = (1 + |cos(θ_1−θ_2)| + |sin(θ_1−θ_2)|)/(2 max w_i)`.
Then `F := f_1 + f_2 ≤ D` or `F + 2p_12 ≤ 2D`.

*Own proof (steps S1-S8).*

- **S1 (fat intervals).** `A_i = (x_i − f_i/2, x_i + f_i/2)` is the exact set of `x` where `Q_i`'s
  interior vertical chord exceeds `γ` (P1 with `z = γ < 1`). `A_i ⊂ (0,V)` because it lies in the
  open projection of `Q_i ⊂ [0,V]²`. The same holds horizontally for `A'_i`, around `y_i`.
- **S2 (forced column).** For generic `a` and `a + ks ∈ A_i`: if `k ≠ κ(a)`, the line `x = a + ks` would
  carry four selected chords `≥ 1` and a disjoint chord `> γ`, all open and pairwise disjoint inside
  `(0,V)`. Their total exceeds `4 + γ = V`, a contradiction. Hence `κ(a) = k`.
  Rows: `b + ls ∈ A'_i` with `b` generic forces `l = λ(b) = r`.
- **S3 (f > d).** `f(w)` is decreasing on `[1,√2]`, since `f' = 1 − 2γw < 0` (because `2γ > 1`). Its
  minimum is `√2 − γ`, and `√2 − γ > d` iff `(γ+d)² = 49999041/25·10⁶ < 2`. The margin is
  `ε > 339/25000000`. The complement of `J` in `(0,V)` consists of five closed pieces of length
  exactly `d`, so `A_i` meets `J`. This needs the strict inequality: an open interval of length exactly `d`
  would fit.
- **S4 (one band).** If `A_i` met `C_k` and `C_{k+1}`, it would contain
  `((k+1)s − e, (k+1)s + d + e)` for some `e > 0`. By S2, `κ = k` at generic phases in `(s − e, s)` and
  `κ = k+1` at generic phases in `(d, d+e)`. Since `d + e < s − e` for small `e`, this contradicts
  monotonicity. So `A_i` meets exactly one band `C_{k_i}`. Being an interval that avoids `C_{k_i±1}`
  and lies in `(0,V)`, it satisfies `A_i ⊂ [k_i s, (k_i+1)s + d]`.
- **S5 (phase length).** `T_i = (A_i ∩ C_{k_i}) − k_i s ⊂ I` is a nonempty open interval with `κ = k_i` at its
  generic points. There are four cases, according to whether the left and right ends of `A_i` lie in
  the band. They give `|T_i| ∈ {h, ≥ f_i − d, ≥ f_i − d, f_i}`, so `|T_i| ≥ min(h, f_i − d)`.
- **S6 (same column).** If `F > D` and `k_1 ≠ k_2`, then `T_1 ∩ T_2` is open and cannot contain a generic
  point, so it is empty and `|T_1| + |T_2| ≤ h`. But `min(h, f_1−d) + min(h, f_2−d) > h`:
  if some `f_i − d ≥ h`, the other term is positive by S3; otherwise the sum is `F − 2d > D − 2d = h`.
  Hence `k_1 = k_2 =: k`.
- **S7 (centre box).** From S4, `x_i ∈ [ks + f_i/2, (k+1)s + d − f_i/2]`, so
  `|x_1 − x_2| ≤ D − F/2`. For rows, by S2 every band met by `A'_i` is `C_r`; by S3 it meets one. By the
  argument of S4, `A'_i ⊂ [rs, (r+1)s + d]`, so `|y_1 − y_2| ≤ D − F/2`. This part holds without
  assuming `F > D`.
- **S8 (separation).** Two closed convex polygons with disjoint interiors are separated along an edge
  normal `n` of one of them. For either square the support half-widths along `n` sum to
  `(1 + W(θ_1−θ_2))/2`, where `W(x) = |cos x| + |sin x|` (identity checked exactly, D1).
  Also `|n·Δz| ≤ ‖n‖₁‖Δz‖_∞ = w_{i(n)}‖Δz‖_∞ ≤ max w · ‖Δz‖_∞`, so `‖Δz‖_∞ ≥ p_12` on every branch of the
  disjunction. Combining with S7 gives `F + 2p_12 ≤ 2D` whenever `F > D`. ∎

**Correction 4 (signs and relative angle).** TA1 uses the actual signed orientations, so it is
internally consistent. For fixed unsigned tilts `x ≤ y` there are two possible values of `W(Δ)`:
`W(y−x)` for equal signs and `W(x+y)` for opposite signs. The exact identity
`W(x+y) − W(y−x) = 2 sin x (cos y − sin y) ≥ 0` holds (E1, checked for all pairs of the frame list).
Consequently:
1. The sign-agnostic necessary filter is `F ≤ D` or `F + 2p_min ≤ 2D`, with
   `p_min = (1 + W(y−x))/(2w(y))`.
2. Replacing `2p_12` by `2/max w` gives a valid but weaker necessary condition. It is not
   an equivalence.
3. The two signs are not interchangeable. The exact pair with frames `(6844/6845, 117/6845)` and
   `(105/137, 88/137)` fails ALT1. It satisfies ALT2 for equal signs, with slack
   `154416698927217/1697248166784250000`. It fails ALT2 for opposite signs, with slack
   `−4956271263972783/1697248166784250000` (E4).
4. TA1 forces at least one large tilt, not both. The pair `(99/101, 20/101)`, `(4/5, 3/5)` has
   `w_1 = 119/101 < 121/100` and passes ALT1. The pair `(14399/14401, 240/14401)`, `(21/29, 20/29)`
   has first tilt `> 1/64` and passes ALT2 (E2, E3). These reproduce the master r2 witnesses.

Downstream, SC1's certificate parameterises the signed pair `(θ_1, θ_2) ∈ [−π/4, π/4]²` and uses
`W(θ_1 − θ_2)`, so it is consistent. **Verdict on TA1: SOUND.**

**cor:thirteen.** The margins `2f_0 − D = 437863/6250000` and `1/W − (D − f_0) = 152221/3025000000`
are exact. They combine with `f ≥ f_0` on `[1, W]` (f is decreasing) and `p_12 ≥ 1/W`. The threshold
`t*` with `w(t*) = 121/100` lies in `(13.8259955°, 13.8259956°)` (rigorous Leibniz/Machin enclosure).
The decimal "13.826" overstates it (Correction 8). The safe guaranteed statement is `t > 13.8259°`,
or the exact form `w > 121/100`. **Verdict: SOUND (exact form).**

**Axis-parallel partner.** This is a consequence of TA1. If one remaining square has tilt 0, then
ALT1 fails, because `1 + √2 − γ > D`. ALT2 fails too: `g(w) = f(w) + 1/w` is decreasing and
`g(√2) = (3/2)√2 − γ > 2D − 2 = 21213/10000 − γ`, because `4.5 > (21213/10000)²`. The margin is only
about `2.03·10⁻⁵` (F1-F3). This agrees with SC1(a), which says both tilts are > 2.40°.

## 8. Tightness (Task 4; `check_task4_controls.py`)

- **ALT1 is attained.** Put square 1 at `2 atan(1/9)`, so that `f_1 = 0.90575...`, and choose `f_2 := D − f_1`.
  This `f_2` is rational and lies in `(√2 − γ, 1)`, so a tilt `t_2` with `f(w(t_2)) = f_2` exists by the
  intermediate value theorem. `w_2` lies in a rational bracket of width `2⁻⁶⁰` around `1.3217`.
  With `A_1 = (s, s+f_1)` left-aligned in cell 1 and `A_2 = (3s+d−f_2, 3s+d)` right-aligned in cell 2,
  we get `T_1 = (d, f_1)` and `T_2 = (f_1, s)`, which abut exactly. `κ` equals 1 then 2, which is
  nondecreasing. The squares are disjoint with an x-gap of about 0.587 and lie in the container.
  This shows S6 is sharp.
- **ALT2 is attained in the limit.** Take equal tilts with equal orientation and diagonal
  displacement `(1/w)(1, ±1)`, touching along the common normal. Then `‖Δz‖_∞ = p_12 = 1/w`, and the
  fat intervals are at opposite corners of the common cell. `F + 2p_12 = 2D` holds exactly at the
  unique root `w* ∈ (121/100, 1211/1000)` of `f(w) + 1/w = D`. With the Pythagorean frame from
  `(m,n) = (2614, 317)` we have `0 < w − w* < 3·10⁻⁷`. For this frame, every premise of TA1's proof
  holds exactly in cells `(1,1)`, `(2,2)` and `(1,2)` for both signs: touching (SAT gap exactly 0),
  `F > D`, and fat intervals in the common cell in both axes. The ALT2 slack is `5.4·10⁻⁷`.
  So S7 and S8 are both sharp and the constant `121/100` is within `4·10⁻⁵` of the method's ceiling
  (compare `w* = 1.21003818...`).
- **Informational.** The same near-tight configurations violate the pinned rectangles of cor:pin/SC1
  (4 each). This is consistent with SC1's claim that the regime `F > D` is empty in the class. It is
  not a check of SC1.

## 9. Findings (none is a counterexample)

Presentation and interface repairs; none changes a statement proved:

1. **(TA1 proof, S7)** The containment `A'_i ⊂ [rs, (r+1)s + d]` is only implicit in the TA1 text ("the
   same bound holds"). SC1 (eq:box), family C and A-CORE (Lemma 2b) use it as a stated fact.
   *Repair:* state it as part of the lemma, with the S7 proof above.
2. **(TA1 proof)** "extend ... into at most one adjacent gap". If `A_i` extends into both gaps, it
   contains all of `C_{k_i}`, and the length is `h` (first case). The case split is complete. This was
   already noted by audit-twoangle-A.
3. **(cor:thirteen)** The decimal is explanatory only. Guaranteed decimal: `> 13.8259°`. Correction 8
   applies.
4. **(claims.json wording)** For TKPG, "generic phases exclude supporting endpoints" should read:
   "generic phases exclude core endpoints; the remaining squares' supporting lines need no
   exclusion because only their interior chords (empty there) enter".
5. **(interface with SC1, lem:cols)** "for generic `a < inf T`" should read "for generic `a ≤ inf T`". At `a = inf T`
   monotonicity gives only `κ ≤ k`, but the text's second argument works verbatim with `≤`. This is a
   wording issue only.

## Appendix: AH1/CF1 checks (outside the assigned objects)

A-CORE's Lemma 1 uses these lemmas, so I checked them for Task 5.
- **lem:overlap.** The midpoints of closed vertical segments of length `h ∈ (0,1)` inside `Q` form the
  rectangle with half-sides `(1 − h|u_y|)/2 > 0` and `(1 − h|v_y|)/2 > 0`. Its vertical extent is
  `|u_y| + |v_y| − h(u_y² + v_y²) = w − h`, centred at `y_0`. Two lines `y_1 < y_2 = y_1 + h` that cross
  `int Q` have their midpoint strictly inside that extent. An open set of abscissae then gives
  interior midpoints, hence both endpoints in `int Q`. **SOUND.**
- **thm:anisotropic.** Suppose `int Q` avoids `B × J`. Then `{vertical chord > d}` is an open interval of
  length `f_d`, and it avoids `B`. So it lies in a closed piece of `(0,V) \ B`, of length `γ`, which gives
  `f_d ≤ γ`. Symmetrically `f_γ ≤ d`. Adding the two gives `2w ≤ (γ + d)w²`, so `γ + d ≥ 2/w ≥ √2`,
  which contradicts `7071² < 2·5000²`. At `t = 0` both superlevel sets are the open projection, of
  length 1 > γ, so the contradiction is immediate. **SOUND.**
- **cor:connected.** The only step not written out in the text: the bands met are consecutive because
  the projection is an interval. Consecutive bands are joined by lem:overlap applied to lines within
  distance `< 1`, since the gaps have length `γ < 1`. **SOUND.**
- **cor:unique.** "Every phase" must be read as "every generic phase", which the text itself says.
  **SOUND.**
