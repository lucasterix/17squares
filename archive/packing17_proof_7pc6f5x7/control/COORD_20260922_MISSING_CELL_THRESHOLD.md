# Coordinator note, 22 Sep 2026 — independent replay + threshold lemma

Author: coordinator. Scripts in the session scratchpad (`coord_mc_replay.py`,
`coord_delta_star2.py`), written without reading the worker's `cert/` code.

## 1. Independent replay of the worker's feasibility witness — CONFIRMED

I rebuilt the witness from the worker's REPORT numbers only, using my own
`fractions.Fraction` separating-axis routine (axes = the two square edge
normals plus the two coordinate axes; a separating axis is *exhibited*, so
this is the sound direction of the disjunction — no disjunction-as-conjunction
step anywhere).

* `V = 11689/2500`, `s = 3937/4000`, `g = V-4s = 3693/5000`, `h = 5s-V = 4913/20000`;
  `g+h = s` and `5g+4h = V` hold exactly.
* `2g^2 = 13638249/12500000 > 1`, so `g > 1/sqrt2`. Exact.
* Both unit squares (3-4-5 edge frame, tilt `arctan(3/4) = 36.8699 deg`) lie in
  `[0,V]^2`: all 8 vertices checked exactly.
* `int Q1 cap int Q2 = empty`: separating axis `u = (3/5,4/5)`, projection gap
  `7s/5 = 27559/20000 = 1.37795 >= 1`.
* `int Q_j cap (C_k x C_l) = empty` for all `j in {1,2}` and all 16 `(k,l)`:
  **32/32 exact separations, 0 failures.**

**Verdict: SOUND.** The twelve-parameter moving-missing-cell relaxation at
`delta = 1/64` is FEASIBLE, hence excludes nothing. The conjecture that it is
infeasible is REFUTED. This is outcome (ii) of `jobs/M20260922_MISSING_CELL.md`.
It is *not* a seventeen-square packing and says nothing against `s_17 = L_B`.

## 2. The obstruction is forced by the hypothesis, not by a bad choice of s

Theorem `thm:hole` requires `0 < s <= ell(delta)`, `ell = 1 + w - w^2`,
`w(t) = cos t + sin t`. One cannot simply enlarge `s` to shrink the gap:
`s <= ell(delta)` caps it, so

    g = L - 4s  >=  L - 4*ell(delta).

A unit square of tilt `t` fits inside a gap-cross — and then meets **no** grid
point, for every phase — as soon as `w(t)*g >= 1`. Since `sup_t w(t) = sqrt2`,
such a witness exists **iff `g > 1/sqrt2`**. Hence:

> **Lemma (coordinator).** The moving-missing-cell relaxation with a 4x4 grid is
> vacuous at tilt bound `delta` whenever `L - 4*ell(delta) > 1/sqrt2`.
> Equivalently it can only ever exclude if `ell(delta) > (L - 1/sqrt2)/4`.

At `L = 11689/2500` the required core side is `s* in (0.9921225, 0.992125)`.

## 3. Exact two-sided enclosures (rational decisions only)

`cos x` and `sin x` bounded by consecutive partial sums of their alternating
series; `ell` is decreasing in `w` for `w > 1/2`, so the bound directions invert.

| delta | `g` enclosure | `2g^2` enclosure | verdict |
|---|---|---|---|
| 1/64  | 0.738570460 .. 0.738573092 | 1.0909726 .. 1.0909804 | witness exists for **every** admissible `s` → VACUOUS |
| 1/80  | 0.725903377 .. 0.725904716 | 1.0538714 .. 1.0538753 | VACUOUS |
| 1/96  | 0.717478402 .. 0.717479173 | 1.0295505 .. 1.0295527 | VACUOUS |
| 1/112 | 0.711470401 .. 0.711470885 | 1.0123803 .. 1.0123816 | VACUOUS |
| **1/128** | 0.706969844 .. 0.706970167 | **0.9996127 .. 0.9996136** | **no gap-cross witness — obstruction dies** |
| 1/160 | 0.700676985 .. 0.700677150 | 0.9818965 .. 0.9818969 | obstruction dies |

`ell(1/64)` is deficient by `7.865e-3`; `ell(1/128)` suffices by `3.246e-5`.

## 4. What this buys — a quantified, dyadic research target

The master's repaired theorem A'' gives **two** tilts `> 1/64` rad, i.e. fifteen
squares with tilt `<= 1/64`. The relaxation needs `<= 1/128`. **The shortfall is
a factor of almost exactly two, and 1/128 is the first dyadic value that works.**

So the precise bottleneck is:

> **Sharpen A'' from `1/64` to `1/128` rad (0.89525 deg → 0.44762 deg).**

### 4a. The converse also holds — this is an exact phase transition

I first recorded a caution that `g < 1/sqrt2` might kill only the *gap-cross*
witness, leaving squares that avoid `J x J` by spanning several gaps. **That
caution was wrong, and the worker's own Theorem B(i) is what refutes it.**

> **Theorem B(i) (worker, audited by me).** If `int Q cap (J x J) = empty` then
> `c_Q(x) <= g` for all `x in J`, so the superlevel set `{c_Q > g}` — an interval,
> by concavity of the chord profile — is disjoint from `J`, hence lies inside a
> single gap and has length `<= g`. For a unit square of tilt `t` that length is
> `f_g(t) = w - g(w^2-1)`, and `f_g <= g` is equivalent to **`w(t) >= 1/g`**.

I verified the chord-profile formula independently at the two extremes:
`t = 0` gives `w = 1`, `f_g = 1` (rectangular profile); `t = 45deg` gives
`w = sqrt2`, `f_g = sqrt2 - g` (triangular profile). Both correct.

Since `w(t) <= sqrt2` for every tilt, a grid-avoiding square can exist **only if**
`1/g <= sqrt2`, i.e. `2g^2 >= 1`. That is precisely the negation of my §2
condition. So the mechanism has an exact phase transition at `g = 1/sqrt2`:

| regime | consequence |
|---|---|
| `2g^2 > 1` (`delta >= 1/112`) | grid-avoiding squares exist — worker exhibits two, and witness 2 survives `M+` — relaxation **vacuous** |
| `2g^2 < 1` (`delta <= 1/128`) | **no grid-avoiding square exists at all**; both remaining squares must contain probe points, and `thm:hole` then forces each to contain *only* the moving hole `(kappa(a), lambda(b))` |

The lower regime is not merely "the known witness dies". It is the strongest
form the condition can take: a single moving point must absorb every probe
incidence of both remaining squares, for all phases `(a,b) in I^2`.

Hypotheses `4s < L < 5s` were checked to hold throughout the table.

### 4b. The one caution that survives

The margin at `1/128` is `3.2e-5` in `s` (`2g^2 = 0.99961`). It is positive and
rationally certified, but any loosening of `ell`, of `U`, or of the core lemma
erases it. `1/112` is already on the wrong side. Do not spend the margin twice.

## 5. Status assigned

* Missing-cell relaxation, `delta = 1/64`: **REFUTED (vacuous)**, worker witness
  + coordinator replay. Blocked *at this delta*, **not in principle** — see §4a.
* Threshold lemma §2–3 and the phase transition §4a:
  **COORD_PROVED / AWAITING_INDEPENDENT_AUDIT.**
* Worker's `M+`, Theorems A/B/C: **WORKER_PROVED (modulo `thm:hole`) /
  AWAITING_INDEPENDENT_AUDIT.** `M+` is refuted as a *sufficient* device by the
  worker's own witness 2, which satisfies both the relaxation and `M+`. Its
  Theorem B(i) is nevertheless what proves §4a, and B(i) does **not** depend on
  `M+` being sufficient.
* Worker's §8 "pinned-window" invariant: **CONJECTURED — must not be used.**
  The worker labelled it so itself; I concur and am enforcing it.

## 6. What actually remains — correcting my own first reading

My first draft of this section said the route reduces to "sharpen A'' from
`1/64` to `1/128`". **That is wrong and I am recording the correction rather
than the claim.** Two things kill it.

**(i) `1/64` is not a rounding; it is the limit of A''.** Theorem `thm:robust`
needs `s = ell(delta) > max(L/5, (2L-4-sqrt2)/4)`. At `L_0 = 11689/2500` the
second term binds (the first, `L_0/5 = 0.93512`, has slack `4.9e-2`):

    (2L_0-4-sqrt2)/4 = 0.98424658...       master's certified ell(1/64) >= 1548095/1572864 = 0.98425229...

**Certified margin `>= 4.79e-6`; true margin `~1.0e-5`.** Since `ell` decreases
in `delta`, solving `ell(delta) = (2L_0-4-sqrt2)/4` gives the absolute ceiling

    delta_max = 0.0156347... rad = 0.8958045 deg,   delta_max / (1/64) = 1.00062.

**A'' is within 0.06% of the largest tilt its own mechanism can ever deliver.**
It cannot be pushed up; `1/64` was chosen as the nearest dyadic below the
ceiling, not as a convenience.

**(ii) Lowering `delta` would in any case be the wrong direction.** "Two tilts
`> 1/64`" already implies "two tilts `> 1/128`". What the relaxation needs is
not a sharper A'' but *fifteen squares of tilt `<= 1/128`*, and A'' only
delivers fifteen of tilt `<= 1/64`. Nor can the grid spacing be rescued
squarewise: `thm:hole` needs one common `s` so that each core meets the lattice
exactly once, so `s = min_i ell(t_i)`, and the worst square sets it.

### The honest decomposition

At `delta = 1/128` the trichotomy is exhaustive — every packing with `L <= U`
satisfies exactly one of:

* **(a)** at least three squares of tilt `> 1/128` (`0.44762 deg`);
* **(b)** at least fifteen squares of tilt `<= 1/128`.

On **(b)** the relaxation is maximally constraining by §4a — no grid-avoiding
square exists, so both remaining squares must contain probes and `thm:hole`
confines every such incidence to the single moving hole. That is a genuine,
non-vacuous problem. **It is not yet proved infeasible.**

Branch **(a)** is *not* supplied by A'', which gives only two such tilts, and is
not covered by the cell family either (whose proved cap concerns three tilts
above `delta* ~ 5.3116 deg`, a different and much larger threshold).

So the round leaves **two** open obligations, not one:

| | obligation | status |
|---|---|---|
| (a) | three tilts `> 1/128` | **unproved**, no mechanism assigned |
| (b) | infeasibility of the `delta = 1/128` relaxation | **non-vacuous, unproved** |

Neither is equivalent to all of G — both are proper subclasses — but neither is
discharged. The mechanism is *alive and correctly located*, not near-complete.

## 7. Why the two mechanisms miss each other — an exact identity, not an accident

The `7.9e-3` shortfall of §3 is not a numerical coincidence at one `L`. Both
mechanisms are "does something fit inside a gap?" arguments about the *same*
gap `d = L - 4s`, and their thresholds differ by a closed-form amount.

> **Proposition (coordinator).** Let `4 < L < 4 + 1/sqrt2`, `gamma = L - 4`, and
> let `d = L - 4s` be the gap of a core grid of common core side `s`. Then
>
> * (a) Theorem A'' (`thm:robust`) reaches its contradiction **iff `d < sqrt2 - gamma`**
>   — its excess-chord interval has length `>= sqrt2 - gamma` and must fail to fit
>   in a gap;
> * (b) the moving-missing-cell relaxation is non-vacuous **iff `d < 1/sqrt2`**
>   — by Theorem B(i) together with the gap-cross witness, which is a two-sided
>   equivalence;
> * (c) `sqrt2 - gamma > 1/sqrt2` for every such `L`, since
>   `sqrt2 - 1/sqrt2 = 1/sqrt2`, with equality **iff `L = 4 + 1/sqrt2`**.
>
> At A'''s own ceiling `4s = 2L - 4 - sqrt2` the gap is exactly `d = sqrt2 - gamma`.
> By (c) that value is `> 1/sqrt2`, so the relaxation is vacuous there. The
> shortfall in the gap is exactly
>
>     (sqrt2 - gamma) - 1/sqrt2  =  1/sqrt2 - gamma  >  0.

Numerically: `1/sqrt2 - gamma = 0.0315` at `L = 4.6756`, i.e. `0.00789` in `s`
— matching §3's independently computed `7.865e-3` deficit.

**Consequence.** A'' can never feed the missing-cell relaxation, at any choice
of constants, for any `L` strictly below `4 + 1/sqrt2 = 4.70710678...`. The
window `d in [1/sqrt2, sqrt2 - gamma)` is precisely where A'' succeeds and the
relaxation is empty. The two become compatible only in the limit
`L -> 4 + 1/sqrt2` — the value of the classical four-block construction, and
**above** the candidate `L_B = 4.67553009360455`, where the deficit is `0.00789`.

This upgrades §6(i) from "A'' happens to be at its ceiling" to "no sharpening of
A'' can ever help". Branch (b) of §6 therefore needs a tilt bound from a
*different* mechanism, not a better constant. That is a firm, exact closure of
the A''-plus-missing-cell combination, and it is the main structural content of
this round.

**Position unchanged: `s_17 <= L_B` exact, `s_17 >= 4.5625` certified, G open.
This round removes a plan and a parameter regime. It removes no domain.**

## 8. CORRECTION (22 Sep, afternoon): the scope of §7

§7 is correct for the **J × J** relaxation and was over-read by me as a
statement about the whole missing-cell *family*. The master's afternoon
results (`responses/master-parallel-20260922/TOKEN_STRUCTURE.tex`) replace
J × J by the pinned pair J × B, B × J, `B = ∪_j (j+γ, j+1)`, and prove
(Theorem `thm:anisotropic`) that **every** unit square meets both, provided
`γ + d < √2`. Now

    γ + d < √2   ⇔   d < √2 − γ,

which is *literally* the hypothesis under which A'' (`thm:robust`) reaches its
contradiction (§7(a)). So the B-band relaxation is non-vacuous **exactly** on
A'''s range, with the same margin (`√2 − 7071/5000 = 1.36e-5`). Only the J × J
version needed the stronger `d < 1/√2`, and only that version is closed by §7.

Consequently:
* MC3's "no sharpening of A'' can ever feed the relaxation" is **retracted as
  a family statement** and kept as a J × J statement (registry updated).
* The dichotomy of §6 (branches (a)/(b) at δ = 1/128) is no longer the
  relevant decomposition: the pinned family works at δ = 1/64 directly, and
  the master's two-angle theorem (TA1, awaiting audit) is its first
  quantified consequence.
* Nothing in §§1–5 changes: the J × J witness stands, the phase transition
  stands, and the global bound remains 4.5625.
