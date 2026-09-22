# Coordinator note, 22 Sep 2026 (pm) — the surviving two-angle region under TA1

**Status: CONDITIONAL on the independent audit of TA1 (r2 audit-twoangle-A/B).**
Nothing here may be cited as proved until that audit returns SOUND. Script:
session scratchpad `coord_surviving_region.py` (floats for the eye; the
theorem's own margins were replayed exactly in `coord_twoangle.py`).

## What TA1 says, in the form families A/B need

In the fifteen-core class (L = 11689/2500, s = 3937/4000, D = s+d = 1.72285),
with f_i = w(t_i) − γ(w(t_i)² − 1) (DECREASING in w on [1,√2]: f(1)=1,
f(√2)=√2−γ=0.73861) and p₁₂ = (1+w(θ₁−θ₂))/(2 max(w₁,w₂)) ≥ 1/max(w₁,w₂):

    ALT1:  f₁ + f₂ ≤ D          or          ALT2:  f₁ + f₂ + 2 p₁₂ ≤ 2D.

A pair (t₁,t₂) is excluded **for every orientation difference** iff
f₁+f₂ > D and f₁+f₂ + 2/max(w₁,w₂) > 2D (ALT2 is weakest when the edges are
parallel, w(Δ)=1). The boundary of the surviving region:

| t₁ (deg) | w₁ | smallest surviving t₂ (deg) | which alternative opens |
|---|---|---|---|
| 0 | 1.00000 | **18.205** | ALT2 |
| 5 | 1.08335 | 16.691 | ALT2 |
| 10 | 1.15846 | 15.066 | ALT2 |
| 13.826 | 1.21000 | 13.830 | ALT2 (the corollary's symmetric threshold) |
| 17.5 | 1.25442 | 17.5 (= t₁) | ALT2 |
| ≥ 18.2 | ≥ 1.2624 | = t₁ | ALT1 |

Exact corner: with t₁ = 0, ALT1 needs f₂ ≤ D−1 = 0.72285 < √2−γ, impossible;
so an axis-parallel remaining square forces its partner to satisfy
f₂ + 2/w₂ ≤ 2D−1 = 2.4457, i.e. tilt ≳ 18.2°.

## Consequences for the pair problem (families A, B, C)

1. The **only** surviving pairs have both tilts ≥ 13.83°, and if one is below
   18.2° the other is above the curve. Family A/B should work in
   f₁+f₂ ≤ D (both squares strongly tilted, short fat intervals) — the regime
   where TA1's phase-length argument does NOT force a common column.
2. In the regime f₁+f₂ > D, TA1's proof already yields k₁ = k₂ and
   ‖z₁−z₂‖_∞ ≤ D − (f₁+f₂)/2. That is a *same-cell* statement: family B's
   one-cell capacity question is exactly what closes this regime, and it can
   use the explicit centre box.
3. A family-C witness with **both** w ≤ 1.21 would refute TA1 (C was not told
   TA1). A witness with both tilts ≥ 18.2° would be consistent with TA1 and
   would retire the relaxation.
4. The full theorem is stronger than the corollary: p₁₂ grows with w(θ₁−θ₂),
   so pairs with edge directions 45° apart are excluded up to larger tilts.
   The table above is the *weakest-Δ* boundary.

## Coordinator's own check of the token theorem (TA1's foundation)

Exhaustive enumeration of every family of fifteen tokens on a 4×4 board with
two movers over three ordered phases, nonincreasing coordinates, and the
distinctness constraint at every phase (291 valid families out of 68943
candidates): κ and λ were nondecreasing and at most one was non-constant in
every case; 0 violations. Smoke test only; the independent audit is the
evidence that counts.
