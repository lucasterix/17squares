# AUDIT — TEAM-A-R01-STRUCT (Lemma W, Theorem X, Corollary K, Proposition G)

Auditor: Team A run 20260923-01, worker `adversary-struct` (not the author).
Object: `teams/team-a/runs/20260922-01/structural-alternative/STRUCT.md` (with `REPORT.md`,
`claim.json`) at producer commit `70ac1e45082a32f0c9485edf8f0bd673492f723f`; the worktree copy
is identical (`git diff 70ac1e4 HEAD -- <dir>` is empty).
Inputs used by the object and by this audit (inherited audited, TKPG):
`archive/packing17_proof_7pc6f5x7/responses/master-parallel-20260922/TOKEN_STRUCTURE.tex`
(thm:tokens, the chord profile, cor:packing, lem:gaps with `E subset [0,L]`). Neither the object
nor this audit uses TA1, SC1, `R`, RP3, RP4, MP6 or MP7.

Disclosure: I read `struct_lemma.py` only to see which witness data it uses (lines 190-215,
432-500) and read `struct_tests.json` for comparison. I did not import or run producer code.
Every check below is my own `Fraction` code in this directory (`kernel.py` and four scripts);
witness data come from their primary files.

Conventions throughout: container `[0,V]^2`, `V = 11689/2500` (a packing at `L <= V` is one in
`[0,V]^2`), interiors disjoint and boundary contact allowed. Chords are the open segments
`int Q ∩ line`, and cores are open. Generic phases `a in I = (d,s)` are all but finitely many:
no probe `a + ks` equals a core endpoint. `s = 3937/4000`, `d = 3693/5000`,
`gamma = 1689/2500`, `iota = 63/8000`, `sigma0 = 316307/320000`, `delta0 = 1347/320000`.

## Verdict table

| # | Item | Verdict | Evidence |
|---|---|---|---|
| 1 | W2 (separation `sigma0`) | SOUND | own proof §1; `check_W.py` (safe rounding, sharpness to 1.21e-4, 80,000-pair exact attempt) |
| 2 | W1 (wall insets) | SOUND | own proof §2; W1 exactly tight (axis-parallel wall square) |
| 3 | W3, W5 (full-row ranges, vertical analogue) | SOUND | own proof §3; `check_W.py` (all `r`, strictness, `Y_4` extra `7821/160000` at `r=3`) |
| 4 | W4 (i) order, (ii) closure, (iii), recursion `L_i, U_i` | SOUND | own proof §4; `check_W4_K_G.py` |
| 5 | Theorem X (1)-(4) | SOUND | own proof §5 |
| 5' | Theorem X (5) (`X_4` contains the classical full set, strictly) | REPAIRABLE (textual gap, repaired here) | §5: the written chain gives only `U_i <= x <= L_i + s`; one-line repair gives strict containment. Grid check in `check_W4_K_G.py` |
| 6 | Corollary K (a), (b), (c) | SOUND | own proof §6; W4 infeasibility equals a Corollary K violation on 19,558 grid `kappa` |
| 7 | Proposition G (case list, margin, wall gaps) | SOUND, and it holds for every nondecreasing `kappa` | own case table §7 (independent of the code's recursion); grids; margin exact |
| 8 | Exact tests (thm:negative, PAIR-WITNESS, N1, `s'` witness) | SOUND (all numbers reproduced exactly) | `replay_witnesses.py`; each violation holds for every Cor-K-admissible grid `kappa`; NCORE_r1 added |
| 9 | Counterexample attempts (W2, W3, skip, gap hiding) | no counterexample; the statements are sharp where tested | §9 |
| 10 | E1 control | SOUND | `e1_control_audit.py` (Team B rational E1 at `V` re-verified admissible; E1 outside the class; W1/W2 hold) |
| 11 | What X adds beyond TA1 + SC1 + `R` | author's scope statement accurate; precise delta in §11 | §11 |

Overall: **SOUND as a set of necessary conditions** in the fifteen-core class, with one textual
repair (X(5)) and two wording and scope notes (§10). The object excludes no part of the class by
itself. It still needs master review before promotion. Dependents such as A-JX `joint-x-decide`
may use it only as CONDITIONAL on TEAM-A-R01-STRUCT until master accepts it.

## 1. W2 (item 1)

Claim: if `S, S'` are unit squares with unsigned tilts `<= 1/64`, disjoint interiors, inside
`[0,V]^2`, centres differing by `Delta` with `|Delta_y| <= d`, then `|Delta_x| >= sigma0`.

Own derivation. Let `M = S_0 + (-S'_0)` (the centred squares). It is a convex polygon whose edge
normals are among the edge normals of `S` and `S'`. Interiors are disjoint iff
`Delta ∉ int M`. Since `int M` is the intersection of the open half-planes
`{n·x < h_S(n) + h_{S'}(n)}` over the edge normals `n` of `M`, some unit edge normal `n`
of `S` or of `S'` satisfies `|n·Delta| >= h_S(n) + h_{S'}(n)` (both squares are centrally
symmetric). For a unit square with unit edge directions `e_1, e_2`, `h(n) = (|n·e_1| + |n·e_2|)/2`.
This is `1/2` for its own normal and `(|cos phi| + |sin phi|)/2 >= 1/2` for the other square's
normal. So `|n·Delta| >= 1`, whichever square owns `n`.

Both squares have tilt `<= 1/64`, and the normal set of a square is invariant under rotation by
`pi/2`. So write the owner's normals as `±(cos th, sin th)` and `±(-sin th, cos th)` with
`|th| = t <= 1/64`. The bookkeeping below holds for either owner.
(a) `n = ±(-sin th, cos th)`: `1 <= |Delta_x| sin t + |Delta_y| cos t <= |Delta_x| sin t + d`.
If `t = 0` this gives `1 <= d`, which is false. Otherwise
`|Delta_x| >= (1-d)/sin t >= 64(1-d) = 16.73 > V`. The centres lie in `[w/2, V - w/2]`, and
`w >= 1` because `w^2 = 1 + sin 2t`. So the centres lie in `[1/2, V-1/2]` and
`|Delta_x| <= V - 1`, a contradiction. The inset `1/2` is correct, and even `|Delta_x| <= V`
would suffice.
(b) `n = ±(cos th, sin th)`: `1 <= |Delta_x| cos t + |Delta_y| sin t <= |Delta_x| + d/64`.

Rounding: `(1 - d sin t)/cos t >= 1 - d sin t >= 1 - d/64` for `0 <= t <= 1/64`, so the rational
`sigma0` is on the safe side. At `t = 1/64` the exact value exceeds `sigma0` by at least
`1.207e-4` (rational Taylor enclosure in `check_W.json`).
Sharpness: two squares with tilt `2 atan(1/128) <= 1/64` touch exactly at `|Delta_y| = d`,
`|Delta_x| = (1 - d sin)/cos = sigma0 + 1.214e-4`. Shifting by `1e-9` creates overlap.
Counterexample attempt: 80,000 exact rational pairs (tilts `<= 1/64` certified via `|u| <= 1/128`,
`u = tan(th/2)`), with `|Delta_y| <= d` and `|Delta_x| < sigma0`, including extreme tilts,
`|Delta_y| = d` and `|Delta_x|` within `1e-6` of `sigma0`, and their transposes. None had disjoint
interiors. **SOUND.**

## 2. W1 (item 2)

The core is centred at the square's centre (cor:packing: "centred open axis-parallel core"). The
horizontal projection of a unit square of orientation `th` is `[c_x - w/2, c_x + w/2]` with
`w = |cos th| + |sin th| = cos t + sin t >= 1`. Containment gives `c_x >= w/2`, so
`p = c_x - s/2 >= (w-s)/2 >= (1-s)/2 = iota`. The mirror argument gives `p + s <= V - iota`.
The same holds for `q`. Equality holds for an axis-parallel square touching the wall, so the
bound is exactly tight. **SOUND.**

## 3. W3 and W5 (item 3)

W3. cor:packing gives, in a full row `l`, one core per column `k` with `p_k in [ks, ks+d]` and
`q in [ls, ls+d]`. So any two have `|Delta c_y| = |Delta q| <= d`. Since `d < s`,
`p_{k-1} <= (k-1)s + d < ks <= p_k`. W2 then gives `p_k - p_{k-1} >= sigma0`. Chaining from
`p_0 >= iota` and `p_3 <= V - s - iota = 3s + d - iota` gives
`P^-_k = ks + iota + k delta0` and `P^+_k = ks + d - iota - (3-k) delta0`. Both values are strictly
inside `[ks, ks+d]`, and `P^+_k - P^-_k = d - 2iota - 3delta0 = 227271/320000 > 0`. A core `(p, p+s)`
with `P^- <= p <= P^+` contains `G_k = (P^+_k, P^-_k + s)`, which is nonempty. `G_k` strictly
contains `C_k` on both sides because `iota > 0`. All of this is exact in `check_W.json`.

W5. Cores of column `k` in consecutive full rows have `|Delta p| <= d`. The transposed W2
gives `|Delta q| >= sigma0`, and the rows order them. The chain is started at the wall only when
row 0 (or row 3) is full, and it is restarted at `ls` (or `ls+d`) after (or before) row `r`. This
is correct: nothing is known about a column-`k` core in row `r`. The chain is conservative, which
is allowed. I checked exactly for every `r` that `G'_l ⊇ C_l`, that `G'_l` is strict on both sides
when `l` is not adjacent to `r`, and that it is strict on at least one side otherwise. `Y_4` has
extra length `7821/160000` for `r in {0,3}` and `5127/160000` for `r in {1,2}`. **SOUND.**

## 4. W4 (item 4)

(iii) The three row-`r` cores have bottoms in `[rs, rs+d]`, so W2 applies to every pair. Their
left coordinates are therefore pairwise `>= sigma0 > s` apart. Ordered by `p`, they are disjoint
open intervals with `p^(i) + s < p^(i+1)`. The walls come from W1.

(i) *Proof that probe order equals spatial order.* An open interval of length `s` contains at
most one point of `a + sZ`, and exactly one when neither endpoint is a probe. For `a in (d,s)`,
the probes in `(0,V)` are exactly `a + ks`, `k = 0..3`, since `a - s < 0` and
`a + 4s > 4s + d = V`. Let `x_i` be core `i`'s probe. Then
`x_i < p^(i) + s < p^(i+1) < x_{i+1}`, so the indices increase. The index set comes from
counting. Each full-row column-`k` core has `p in [ks, ks+d]`, so it contains `a + ks` for every
`a in I`. Thus each probe lies in at least 3 cores. It lies in at most 4, because the four
disjoint chords `>= 1` must fit and `V < 5`. The total is 15. So `kappa(a)` is the unique index
with count 3, and the row-`r` cores contain exactly the probes with index `!= kappa(a)`.
Nonincreasing: core `i` contains `k s + a` and `k' s + a'` with `a < a'` in `I`, both inside an
open interval of length `s`. Then `(k - k')s in (a' - a - s, a' - a + s) ⊂ (-s, 2s - d)`, so
`k - k' in {0, 1}`.

(ii) Core `i` contains `k_i(a)s + a` for every generic `a`, so `p^(i) < k_i(a)s + a < p^(i) + s`.
Taking inf and sup gives `p^(i) <= m_i` and `p^(i) + s >= M_i`. No limit argument is needed. The
generic phases are cofinite, and `kappa` is locally constant at every generic phase, since the
probe of each core stays interior under small changes of `a`. So the inf and sup over generic
phases are the inf and sup over the open pieces of `kappa`. These are the closed forms used in
§7. The recursion `L_1 = max(M_1 - s, iota)`, `L_{i+1} = max(M_{i+1} - s, L_i + sigma0)` and its
mirror for `U_i` follow by induction from (ii) and (iii). `(U_i, L_i + s)` lies inside core `i`'s
x-range, possibly empty. **SOUND.**

## 5. Theorem X (item 5)

(1) Let `x in X_4 = X_3 ∩ U_i (U_i, L_i + s)`. Then `x in G_k` for some `k`, and
`p <= P^+_k < x < P^-_k + s <= p + s` for the three full-row column-`k` cores. Also `x` lies in
some row-`r` core's x-range. These are four distinct near-axis squares. For each, `x` lies in the
open centred interval of length `s <= ell(1/64) <= ell(t)` (`ell` is nonincreasing). The chord
profile then gives a vertical chord of length `>= 1`. I re-derived this: the chord is `1/cos t` on
the plateau `|xi| <= (cos t - sin t)/2` and `(w/2 - |xi|)/(sin t cos t)` on the tails, so it is
`>= 1` iff `|xi| <= ell/2`. An exact sample is in `check_W.json`. The two remaining squares' chords
at `x` are open intervals in `(0,V)`, and they are disjoint from the four chords because the
squares have disjoint interiors. lem:gaps (with `E subset [0,L]`) puts each of them in one window
`[m, m+gamma]`. All six chords are pairwise disjoint subsets of `(0,V)`, so the two remaining
chords have total length `<= V - 4 = gamma`.
(2) With three chords of length `>= 1`, the same argument gives a total `<= 1 + gamma`.
(3) For `y in G'_l`, the four cores of row `l` contain `y`, by W5. Apply the argument of (1)
horizontally.
(4) On `A_j` the chord is longer than `gamma`, the length of a window. So `A_j ∩ X_4 = ∅`, and
likewise `A'_j ∩ Y_4 = ∅`.
(5) **Textual gap, with repair.** The proof writes `m_i <= x <= M_i`, `U_i <= m_i` and
`L_i + s >= M_i`. This yields only `U_i <= x <= L_i + s`, but `X_4` is built from open
intervals. *Repair:* a generic `a` lies in an open piece `(a_j, a_{j+1})` on which `k_i` is
constant. Hence `m_i <= k_i s + a_j < k_i s + a = x < k_i s + a_{j+1} <= M_i`, so
`x in (U_i, L_i + s)`. Also `x in C_k ⊂ G_k`. Strictness: `X_4` contains an end interval of
length `iota` of every interior gap (Prop G), and these intervals are disjoint from the classical
full set, which lies in the bands. `Y_4` extends `U C_l` by exactly the lengths recorded in §3.
Exact grid check: every open component of the classical full set lies in one component of `X_4`
on all admissible grid `kappa` (`check_W4_K_G.json`). The gap does not affect (1)-(4). It does
affect the phrase "the classical conclusion" at the end of Prop G, and the repair closes it.

## 6. Corollary K (item 6)

Write `k_i(a) = i-1` if `kappa(a) >= i` and `k_i(a) = i` otherwise; this is W4(i). So core `i`
switches index `i -> i-1` exactly where `kappa` passes from `< i` to `>= i`. If it switches at
`b`, then W4(ii) gives `p^(i) <= (i-1)s + b` (taking `a -> b+`) and `p^(i) + s >= is + b`
(taking `a -> b-`). Hence `p^(i) = (i-1)s + b`: **pinning**.
(a) A jump `k -> k' >= k+2` at `a*` makes cores `k+1` and `k+2` (both `<= k' <= 3`) switch at
`a*`. Then `p^(k+2) - p^(k+1) = s < sigma0`, contradicting W4(iii). This covers every pattern
(`0->2`, `1->3`, `0->3`). For `0 -> 3`, all three cores are pinned at spacing `s`.
(b) Jumps `k -> k+1` at `a*` and `k+1 -> k+2` at `a**` pin `p^(k+1) = ks + a*` and
`p^(k+2) = (k+1)s + a**`. So `a** - a* >= delta0`.
(c) is immediate.
Cross-check: on the producer's 9-point grid, my 47-point grid with `delta0`-spaced pairs, and a
17-point grid at `s'` (165 / 18,424 / 969 `kappa`), the recursion has some `L_i > U_i` **exactly**
when (a) or (b) is violated. So W4 excludes nothing beyond Corollary K on these grids. I
reproduced the producer's count of 63 of 165.
Sharpness: `kappa = 0` on `(d, a*)` and `2` on `(a*, s)`, with `a* = (s+d)/2`, is realized by three
**abstract** disjoint open `s`-cores `p = (a*, s + a*, 3s + d/2)`. They contain the right probes
at 399 exact phases. The skip is impossible for actual near-axis squares only because of W2: all
45 tested actual-square placements overlap. So Corollary K genuinely uses the full widths. **SOUND.**

## 7. Proposition G (item 7): own case table, independent of the code

Full rows: `G_{k-1} ⊇ (ks, ks + iota)` because `P^-_{k-1} + s = ks + iota + (k-1)delta0` and
`P^+_{k-1} < (k-1)s + d < ks`. Also `G_k ⊇ (ks + d - iota, ks + d)` because
`P^+_k <= ks + d - iota` and `P^-_k + s > ks + d`.

Row `r`: for each core `i`, exactly one of three regimes holds for every nondecreasing `kappa`.
Here `kappa_0`/`kappa_1` are its values near `d`/`s`.
- `lo` (`kappa_0 >= i`, index `i-1` throughout): `m_i = (i-1)s + d`, `L_i >= iota + (i-1)sigma0`.
  Core `i` then contains `((i-1)s + d, is + iota + (i-1)delta0) ⊇ (is, is + iota)`.
- `hi` (`kappa_1 < i`, index `i` throughout): `M_i = (i+1)s`,
  `U_i <= V - s - iota - (3-i)sigma0 = is + d - iota - (3-i)delta0`. Core `i` then contains
  `(is + d - iota - (3-i)delta0, (i+1)s) ⊇ (is + d - iota, is + d)`.
- `sw` (switch at `b in (d,s)`): pinned, so core `i` contains `((i-1)s + b, is + b) ⊇ (is, is + d)`.

For gap `k in {1,2,3}`, take core `i = k`. In regimes `lo` and `sw` the left end `(ks, ks+iota)`
is in core `k` and in `G_{k-1}`. In regime `hi` the right end `(ks+d-iota, ks+d)` is in core `k`
and in `G_k`. **This proves Prop G for every nondecreasing `kappa`, admissible or not.** It is
stronger than stated, and Corollary K is not needed. It matches the producer's list
case by case. Exact cross-check: the table interval lies inside `(U_i, L_i + s)` on every grid
`kappa`, and Prop G holds on all 19,558 grid `kappa`. The worst free component is exactly
`d - iota = 29229/40000`.

Margin: `f_j >= sqrt2 - gamma`. This follows from the concavity of `w - gamma(w^2-1)` on
`[1, sqrt2]`; its endpoint values are `1` and `sqrt2 - gamma`. So
`f_j - (d - iota) >= eps + iota > 98607/12500000 > iota`, using
`sqrt2 > 141421356/10^8`, which is exact. This is **official-scale only**. At `s'`,
`eps' = sqrt2 - gamma - d' < 0` exactly (`(gamma + d')^2 > 2`). The margin there is
`iota' + eps' in (0, iota')`, still positive but not `> iota'`.

Wall gaps: `sup A_j = x_j + f_j/2 >= (w_j + f_j)/2 > 1/2 + d/2 > d`, which is correct. Even more,
`(w + f)/2 - 1 = (w-1)(1 - gamma(w+1)/2) >= 0` (master r2). So `sup A_j >= 1 > s`.

Consequence, stated precisely and proved here. Let `M` be the missing set. Then
`|A_j ∩ M| > iota` at the official scale. Proof: `A_j` avoids `X_4`, which contains the
classical full set (X(5), repaired). So `A_j` minus finitely many points lies in the gaps together
with `M`. There are four cases.
- `A_j` meets two interior gaps. Then it contains a whole band `C_k ⊂ M`, and
  `|A_j ∩ M| >= s - d`.
- `A_j` meets a wall gap. By the bound above it contains `C_0` (or `C_3`), so again
  `|A_j ∩ M| >= s - d`.
- `A_j` meets one interior gap. Then `A_j ∩ gap` lies in one free component of length
  `<= d - iota`, so `|A_j ∩ M| >= f_j - (d - iota) > iota + eps`.
- `A_j` meets no gap. Then `|A_j ∩ M| = f_j`.

**SOUND.**

## 8. Exact tests replayed (item 8), `replay_witnesses.py`

Data come from primary files. All five configurations were replayed: frames exactly orthonormal,
squares inside the container, and pair interiors disjoint (SAT). `A_x`, `A_y` were computed from
the piecewise-affine chord function and agree exactly with `f = w - gamma(w^2-1)`. Missing rows
are forced by the pinned conditions.

| Witness | declared `(r, kappa)` | `A ∩ X_4` (exact) | certificate `x`, guaranteed cores, chord − gamma | robust over `kappa`? |
|---|---|---|---|---|
| thm:negative square | `0`, `kappa == 0` (forced: `kappa = 0` near `s`) | `395871/134560000` (both axes) | `459664289/269120000`, full col 1 + core 1, `18851/6400000` | yes: all 2,628 admissible grid `kappa`, min `2.94e-3` |
| PAIR-WITNESS `Q_1`, `Q_2` | `3`, `1` then `2` at `(s+d)/2` | `47563/6728000` each; `A_y ∩ Y_4 = 122579/134560000` for **both** | `13302471/13456000` (col 0 + core 1), `248062013/67280000` (col 3 + core 3), `47563/6720000` | yes: 2,979 grid `kappa`, min `7.07e-3`; analytic: core-1 regime `lo`/`sw` hits `(s, s+iota)`, regime `hi` hits `(s+d-iota-2delta0, 2s)`, and `A_x(Q_1)` meets both |
| N1 `Q_2` | `3`, `kappa == 1` | `306160099/38809000000` | `286210122649/77618000000`, col 3 + core 3, `≈ 7.889e-3` | yes: 2,652 grid `kappa`, min `7.89e-3`. N1 is a near miss: its declared `kappa` is inconsistent with its own forced phases |
| `s'` witness `Q_2` (scale `s'`) | `3`, `kappa == 1` (forced by `Q_1`) | `5179048971/659181620000` | `24306718381231/6591816200000`, col 3 + core 3, `≈ 7.857e-3` | yes: 2,350 grid `kappa`, min `7.86e-3` |
| **NCORE_r1** (new control, run-01 `R_core` eps near miss) | `1`, any `kappa` | `≈ 1.209e-2` (both axes, diamond `Q_1`) | `x = 1.97454`, col 1 + core 2, `≈ 1.209e-2` | yes: 2,979 grid `kappa`, min `1.209e-2`; analytic: `A_x(Q_1) ⊇ [2s, 2s+d]`, and Prop G holds for every `kappa` |

Every certificate is a genuine contradiction with disjoint interiors: four chords of length
`>= 1` plus a chord longer than `gamma` exceed `V` on one line. The margins reported by the
producer (2.9e-3 to 7.9e-3) are confirmed. Scope: none of these is an actual packing. The
exclusion is of the listed relaxation configurations as parts of a class packing.

## 9. Counterexample attempts (item 9)

- W2: 80,000 exact pairs, none disjoint. The exact touching pair shows `sigma0` is sharp to
  `1.21e-4`.
- W3: I built exact leftmost full rows (four equal tilts; packing and cor:packing ranges verified
  exactly). All respect `P^-_k`, with slack 0 at `k = 0, t = 0`. W1 and W2 cannot be tight at the
  same time, so W3 is not sharp, but it is valid.
- Skipped `kappa`: realizable by abstract disjoint `s`-cores (exact), but impossible for actual
  squares (W2). This does not refute Corollary K; it shows that K uses W2 essentially.
- Fat interval hiding in a gap: impossible by §7 for every `kappa`. All three known gap-hiding
  near misses (N1, `s'`, NCORE_r1) violate X by `7.9e-3` to `1.2e-2`, about `iota` or
  `iota + delta0`.
- Observation (information for `core-plus-x`, not a defect of the object): run-01
  `cands/PAIRW_p*.json` places the row-3 cores at `p = (0, 7/4, 92/25)`. `p^(1) = 0 < iota`
  violates W1. Whether a W1-consistent shift survives the `R_core` atoms was not checked here.
  PAIR-WITNESS is killed by X anyway.

## 10. E1 control (item 10), and objections and notes

`e1_control_audit.py`: Team B's exact rational E1 at `V` (`49d4f23`, read with `git show`) is
re-verified as admissible: 17 exact frames, containment, and 136 SAT pairs. It has exactly 10
squares of tilt `<= 1/64` (all axis-parallel). The other 7 have `tan(tilt) >= 0.7433`. So E1 is
**outside** the fifteen-core class, and nothing in STRUCT excludes it. The class-free W1 holds on
all 10 near-axis squares, with minimum slack `7.48e-6`, or 0 on the E1 decimals. The class-free
W2 holds on all 19 near-axis pairs with `|Delta| <= d` in one coordinate; the minimum separation
is `1.00001495 >= sigma0`.

Objections (each with its derivation and repair):
- **O1** (load-bearing only for the final sentence of Prop G): the strictness in Theorem X(5). It
  is repaired in §5 with an explicit proof. Status: REPAIRED here, and the proposed text replaces
  "`m_i <= x <= M_i`" by "`m_i < x < M_i`, since `a` lies in an open piece of `kappa`".
- **O2** (wording, not mathematical): `claim.json` lists N1 among "exact witness[es] of the weaker
  relaxations". N1 is an exact **near miss** of `R`: it violates 4 atoms by about `1e-5`, and its
  declared `kappa` is inconsistent with its own forced phases. `STRUCT.md` §4 labels it
  correctly. Also, `claim.json` defines `X_4` semantically ("guaranteed by W3-W4 alone"), while
  the proofs use the explicit formula `X_3 ∩ U (U_i, L_i + s)`. The explicit formula should be
  the definition.
- **O3** (scope): the "margin `> iota`" of Prop G holds only at the official scale, where
  `eps > 0`. At `s'` it is `iota' + eps' < iota'`. `claim.json`'s domain line "analogue at `s'`"
  should not be read as covering the margin statement.

## 11. What Theorem X adds beyond TA1 + SC1 + `R` (item 11)

`R` (family C) imposes window and `gamma` budgets only on the classical full set, which lies
inside the bands `C_k`. It imposes `<= gamma + 1` on the missing parts of the bands and on
`C_r`, and window and `gamma` budgets on `C_l` for `l != r`. TA1 and SC1 are consequences about
`F = f_1 + f_2`: `F <= D` survives. Theorem X adds necessary conditions on `(Q_1, Q_2, r, kappa)`
that none of these contain:
1. window and `gamma` budgets on `X_4 \ (classical full set)`. This set has positive length
   `>= 3 iota`; it contains an `iota`-end of every interior gap and the widenings of `C_k` inside
   `G_k` covered by row-`r` cores;
2. the `1 + gamma` budget on `X_3 ⊋ U C_k`, including parts of the gaps;
3. horizontal window and `gamma` budgets on `Y_4 ⊋ U_{l != r} C_l`, with extra length
   `7821/160000` or `5127/160000`;
4. Corollary K: every skipping `kappa`, and every pair of consecutive jumps closer than `delta0`,
   is impossible. `R` treats non-consecutive types only as dominated;
5. consequences: `|A_j ∩ M| > iota` (§7), which replaces `eps`, and the tightened centre boxes
   (§5.4 of STRUCT; verified: `y_j >= 3s + iota + 2delta0 + f_j/2` at `r = 3`).

It does **not** exclude any part of the fifteen-core class. It does not change 4.5625, any tilt
domain, or the `F <= D` branch. At the official scale no `R`-feasible configuration is known, so
it is not demonstrated that `R ∧ X` is strictly stronger than `R` at `s`. This is demonstrated
only at `s'`, by the exact `R` witness there. X does kill every known near miss of `R` and
`R_core` at macroscopic margins, about `iota`. That is evidence, not a theorem, that the `eps`
barrier of the gap-hiding branch is lifted. A certified tiling of `R ∧ X` (A-JX) would be needed
to exclude anything.
