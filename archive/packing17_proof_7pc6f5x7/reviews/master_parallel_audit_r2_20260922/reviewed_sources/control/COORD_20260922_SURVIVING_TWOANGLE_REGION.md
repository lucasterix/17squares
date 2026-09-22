# Coordinator note v2, 22 Sep 2026 (pm) — the surviving two-angle region under TA1

**v1 of this note contained two invalid inferences, found within the hour by the
master's parallel audit (`reviews/master_parallel_audit_r2_20260922`, R2-MA1/MA2)
with exact certificates. v1 is archived at
`reviews/coord_snapshot_20260922_r2/COORD_SURVIVING_TWOANGLE_REGION_v1_SUPERSEDED.md`
and must not be used to prune any search.** Status of TA1 itself: audit A returned
all nine items SOUND; audit B items 1–4 SOUND, item 5 (constructive refutation)
still running. Nothing below is a packing statement.

## The two retractions

1. **"The only surviving pairs have both tilts ≥ 13.83°" — FALSE.** cor:thirteen
   forces *at least one* remaining tilt above the threshold. My own table showed
   asymmetric survivors and the sentence contradicted it. Exact survivors with
   the smaller width `< 121/100`:
   * frames `(99/101,20/101)`, `(4/5,3/5)`: `w₁ = 119/101`, ALT1 holds with slack
     `282946313/5100500000 > 0`;
   * frames `(14399/14401,240/14401)`, `(21/29,20/29)`: `w₁ = 14639/14401`, its
     tilt `2·atan(1/120) > 1/64`; ALT1 fails but ALT2 holds with slack
     `423375364396777/71509732472810000 > 0`.
   So neither the asymmetric domain nor the `f₁+f₂ > D` branch may be discarded.
2. **The free-Δ relaxation `2p ≥ 2/max(w₁,w₂)` treated as an "iff" — FALSE.**
   For fixed tilts `x ≤ y` the relative angle is confined to `±(y−x)`, `±(x+y)`
   mod 90°, and the exact minimum of the pair term is
   `2p_min = (1+cos(y−x)+sin(y−x))/w(y)` (same orientation signs; the
   opposite-sign numerator exceeds it by `2 sin x (cos y − sin y) ≥ 0`).
   The v1 table was an *outer* approximation of the surviving region. Exact
   false survivor of the relaxed test: axis-parallel + 3-4-5 pair has
   `D − F = −14287/500000` and `2D − F − 2p_min = −35017/1750000` — excluded by
   the true filter, admitted by mine.

## The exact filter (replayed by me, `coord_filter_replay.py`, own code)

For tilts `x ≤ y` with `F = f(w(x)) + f(w(y))`, `f(w) = w − γ(w²−1)`:

    survives TA1  ⇔  F ≤ D   or   F + 2p_min ≤ 2D,   2p_min = (1+cos(y−x)+sin(y−x))/w(y).

"Survives" means TA1 does not exclude the tilt pair; it never means a packing
exists. All three master certificates above reproduce exactly on my code.

**All-angle axis-partner exclusion (new, exact).** If one remaining square is
axis-parallel (`w₁ = 1`, `f₁ = 1`) then ALT1 needs `f₂ ≤ D − 1 = 0.72285 < √2 − γ`
(impossible), and ALT2 reads `f(w) + 1/w ≤ 2D − 2`, whose left side is decreasing
on `[1,√2]` (both terms are, since `2γ > 1`) with infimum `3/√2 − γ` at `w = √2`.
With `q = 35355339/50000000 < 1/√2`: `3q − γ − (2D−2) = 1017/50000000 > 0`. So
**TA1 excludes every pair with an axis-parallel remaining square, at every
partner tilt** — margin `2.0e-5`, exact. The v1 table's "axis partner survives
above 18.2°" was an artefact of the relaxation.

## What families A/B/C should take from this

* Survivors are: symmetric pairs with both tilts ≥ 13.83°; asymmetric pairs
  with one tilt below 13.83° and the other above the exact curve (not the v1
  curve); never an axis-parallel remaining square.
* In the regime `F > D`, TA1's proof gives `k₁ = k₂` and
  `‖z₁ − z₂‖_∞ ≤ D − F/2` — a same-cell statement (family B's territory).
* A family-C witness with both `w ≤ 1.21` refutes TA1 (C was not told TA1).

## Phase-order status (family A + master, 22 Sep pm)

The assigned conjecture is **refuted for interior columns**: an exact class-(1,3)
square (centre `(4556719/3364000, 112277907/33640000)`, frame `(21/29,20/29)`) has
`S(Q) = (d, 592633/800000)`, `sup S(Q) < s` by `194767/800000`. Its reflection in
`x = V/2` is a disjoint class-(2,3) square, and the pair admits a common
nondecreasing κ (switch at `(s+d)/2`): **no phase-only barrier can exclude
distinct columns (1,2).** The pair fails the JOINT M+ horizontal budget at
`y = 59/20` (chord sum `511433/400000 > γ`), so it is not an M+ witness. Boundary
columns 0 and 3 are settled by a short proof (`(w+f_γ)/2 − 1 = (w−1)(1 − γ(w+1)/2)
≥ 0`), so distinct forced columns can only be `(1,2)`. The next distinct-column
attack must couple phase order to the joint chord budgets or to the actual core
positions.
