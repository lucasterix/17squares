# AUDIT — TEAM-B-R02-CM9X (worker `cm9-evade`), adversary `cm9-evade-adv`, run 20260923-01

- Auditor: Team B worker `cm9-evade-adv`; did not author any part of CM9X.
- Object: `teams/team-b/runs/20260923-01/cm9-evade/` at producer commit **`49883be`**
  (`git diff --quiet 49883be -- teams/team-b/runs/20260923-01/cm9-evade/` holds; the witnesses are
  read by my scripts with `git show 49883be:<path>`). Background: master CM9
  (`research/master/chain-chord-mass-20260922/NINE_DEGREE_THEOREM.tex`), treated as CONDITIONAL.
- Independence: all checks use my own exact kernel (`adv_kernel.py`, written from scratch; no
  producer import). I ran the producer's four replays only to confirm their stated outputs
  (all four print the stated PASS line; their output JSONs were rewritten byte-identically).
- Nothing here changes the recorded unrestricted lower bound 4.5625.

## Replay (repository root; Python 3.12 stdlib; exact `Fraction` arithmetic)

| command | expected last line | time |
|---|---|---|
| `python teams/team-b/runs/20260923-01/cm9-evade-adv/adv_selftest.py` | `ADV SELFTEST PASS` | 1 s |
| `python teams/team-b/runs/20260923-01/cm9-evade-adv/adv_witness.py` | `ADV WITNESS: ALL SIX PASS UNDER BOTH CONVENTIONS` | 12 s |
| `python teams/team-b/runs/20260923-01/cm9-evade-adv/adv_task1.py` | `ADV TASK1: ALL EXACT CHECKS PASS` | 15 s |
| `python teams/team-b/runs/20260923-01/cm9-evade-adv/adv_e1v.py` | `ADV E1V: ALL CHECKS PASS` | 2 s |
| `python teams/team-b/runs/20260923-01/cm9-evade-adv/adv_line_cert.py` | `ADV LINE CERT: 4 WITNESSES VIOLATE AN EXPLICIT OFF-AXIS LINE CAPACITY` | 7 s |
| `python teams/team-b/runs/20260923-01/cm9-evade-adv/adv_more_dirs.py` | (table; writes `adv_more_dirs.json`) | 55 s |
| `python teams/team-b/runs/20260923-01/cm9-evade-adv/adv_e1_chains.py` | legacy E1: 144 chains, 0 with three narrow pinned | 2 s |

Floats appear only in printouts and in one clearly labelled float cross-check (diagonal chords in
`adv_selftest.py`; line sampling in `adv_line_cert.py`). No certified comparison uses floats.

## Verdict summary

| # | item | verdict |
|---|---|---|
| 1 | six witnesses (R4D/R4/R3 feasibility, m = 1, not packings) and Corollary `obs` (four directions) | **SOUND** |
| 1' | interpretive claims "witnesses violate only pairwise non-overlap", "not further line capacities" (tex §Task 3, Remark anatomy), "not any line capacity" (REPORT), "needs SAT" (claim.json remaining_gap) | **FALSE** — exact counterexample lines (F1) |
| 2 | Task 1(a): Theorem 1 (exact four-probe mass), W+, 45° deficit, 12/29, outer/middle cells | **SOUND** |
| 3 | Task 1(b): w_crit, explicit chain 3.786, probe gaps, E1V statistics | **SOUND-WITH-REPAIR** (wording R1, R2) |
| 4 | Theorem A (conditional on CM9) incl. interior-cell step, w_A, 0.04815; master's pinned-profile warning | **SOUND** (conditional); remark "Sharpness against line information" **OVERSTATED** (R3) |
| 5 | Lemma D (dichotomy); Lemma AX and its sharpness packing | **SOUND** (wording R4) |
| 6 | Scope: H16 open, nothing excluded beyond conditional m = 1 domain, E1 control | **SOUND-WITH-REPAIR** (remaining-gap wording, F1) |

## 1. The six witnesses

**Model.** Square = centre C, half-angle tangent τ, `cos=(1-τ²)/(1+τ²)`, `sin=±2τ/(1+τ²)`; open
interior `|(z-C)·u|<1/2, |(z-C)·v|<1/2`. I checked **both** orientation conventions (±). The
repository convention is +: E1V (`e1v_certificate.json` at 8788a6b) is a packing under + and has 8
overlapping pairs under −. All line-capacity results are identical under ± (the chord function of
every one of the four families is invariant under reflection in the line through C parallel or
perpendicular to the family; verified exactly in `adv_selftest.py`).

**Interior chord kernel.** Directly from the two open slabs (a slab parallel to the line counts only
if the line is strictly inside it), so supporting edge lines get chord 0 (STATUS correction 9).
Self-tests: unit axis square at x = 0, 1 gives 0; three stacked overlapping axis squares give an
excess visible only as a one-sided limit (my routine returns slack −1; a breakpoint-only evaluator
would return 0); closed-form profile agreement at 900 random offsets (exact).

**Supremum argument (my proof).** Fix a family f = const and a square Q. The t-set of the open
interior on the line f = s is `(max(a_u,a_v), min(b_u,b_v))` with each `a_g, b_g` affine in s (or a
constant all/none slab). The length `max(0, hi − lo)` changes its affine formula only where two of
these affine functions coincide or where a constant slab switches; each such s is the f-value of an
intersection of two edge lines of Q, i.e. of a vertex of Q. So each chord is affine on every open
interval between consecutive vertex values; the container section is affine between the f-values
of the container corners. Therefore the slack (section − Σ chords) is affine on each open interval
of the merged breakpoint set, its infimum there is the smaller one-sided limit, obtained exactly by
extrapolation from the points at 1/3 and 2/3 (midpoint = affinity check, asserted); values at the
breakpoints themselves are evaluated directly. Minimum over all these = exact infimum over all lines.

**Results** (convention +; convention − identical except overlap counts 17/17 for the two R4D files):

| witness | rel | L | wide (width) | contained, chain, boxes | min slack V / H (exact inf) | D+ / D− | overlapping pairs (NN+WN) |
|---|---|---|---|---|---|---|---|
| R4D_m1_L466 | R4D | 233/50 | #16 (1.41290) | yes, yes, disjoint | 0.001546 / 0.011321 | ≥ 0 / ≥ 0 | 16 (12+4) |
| R4D_m1_V | R4D | V | #16 (1.40723) | yes, yes, disjoint | 0.009715 / 0.004915 | ≥ 0 / ≥ 0 | 16 (12+4) |
| R4_m1_L466 | R4 | 233/50 | #16 (1393/985) | yes, yes, disjoint | 0.010527 / 0.010527 | not required | 18 (14+4) |
| R4_m1_V | R4 | V | #16 (1.41405) | yes, yes, disjoint | 0.067574 / 0.067574 | not required | 14 (10+4) |
| R3diag_caseC_L462 | R3 | 231/50 | #16 (1.41421) | yes, yes, (39 box overlaps; not required) | 0.019611 / 0.019611 | not required | 41 |
| R3diag_caseA_V | R3 | V | #16 (1.35329) | yes, yes, (41 box overlaps) | 0.000742 / 0.000742 | not required | 41 |

For D± the exact infimum is 0, attained only at the container corners (section 0, no chord); away
from the corners the least relative slack is 1.27% (R4D_V, D+) and 2.59% (R4D_L466, D+). Exactly one
square has width > 2289/2000 in every witness. Every overlapping pair has an exact rational point in
both open interiors (Sutherland–Hodgman clip with positive area, vertex average, strict slab test;
SAT agrees on all 136 pairs); points in `adv_witness.json`. So none is a packing.
Further claims confirmed: in the first five the wide square is the middle pinned square; in the
R4/R4D witnesses the 16 narrow squares have at most 4 pairwise disjoint open box projections in each
axis (no narrow five-chain); in case A all five chain squares are narrow, pinned mass − B =
8.39·10⁻⁹ ∈ (0, 10⁻⁸), every narrow unpinned square has four-probe mass ≥ 400000001/399999999 > 1
(consistent with CM9's lemmas — no counterexample to CM9 arises), M_Z = 0.90377 ≤ 1 − σ, wall gap
0.011965 ≤ 0.029355. Anatomy of R4_m1_V: 10 NN pairs (SAT depth ≤ 0.0995) and 4 WN (≤ 0.3084).
Positive control: E1V passes all four families (V/H sup 4.675466 / 4.675481 ≤ V).

**Corollary `obs`** (no argument from R4D premises excludes m = 1 at any L ∈ [233/50, V]): SOUND.
Monotonicity in L holds (sections only grow with the container); the chain-lemma length inequality
follows from containment plus disjoint box projections, so it holds on R4D. "m = 1 is the smallest
feasible m" is correctly marked conditional on CM9 for m = 0.

### F1 (FALSE as stated): the witnesses DO violate further line capacities

`adv_more_dirs.py` tests 40 rational directions a·x + b·y = s (|a|,|b| ≤ 5) plus the two edge normals
of the wide square, with the same exact one-sided-limit argument. Violated directions: R4D_L466 18,
R4D_V 17, R4_L466 15, R4_V 16 of 42 (R3 witnesses 40 of 42). Explicit single-line certificates
(`adv_line_cert.py`, exact; float sampling agrees to 3 decimals):

| witness | line | Σ interior chords | container chord | excess |
|---|---|---|---|---|
| R4D_m1_L466 | 2x + y = 6773317/1000000 | 5.322808 | 5.210038 | 0.112769 |
| R4D_m1_V | x + 2y = 832313/125000 | 5.554424 | 5.227480 | 0.326944 |
| R4_m1_L466 | 4x + y = 7272993/1000000 | 5.026195 | 4.803418 | 0.222777 |
| R4_m1_V | 2x + y = 6461311/1000000 | 5.256763 | 5.227480 | 0.029283 |

(The R4_L466 line meets only narrow squares 2–6.) Hence the sentences "The witnesses violate only
pairwise non-overlap of actual squares" (tex §Task 3), "The missing information is therefore
pairwise non-overlap … not further line capacities" (Remark anatomy), "not any line capacity"
(REPORT Task 2) and claim.json `remaining_gap` "Excluding m = 1 … needs pairwise non-overlap (SAT)"
are refuted or unsupported. What is proved is only: capacities in the four directions
0/45/90/135° plus box disjointness plus chain cannot exclude m = 1. Line capacities in other
directions exclude all six witnesses; whether some m = 1 configuration survives all line
directions is open. **Repair:** restrict these sentences to the four directions and state the new
open question.

## 2. Task 1(a) — SOUND

Theorem 1(i): M < 1 forces every probe offset > ℓ₁/2 ≥ (c−s)/2 (s(1−c) ≥ 0), so chords are
max(0,(w−2d)/(w²−1)); p is not a probe; interior cell ⇒ offsets sum to G_k ⇒ M ≥ Φ_w(G_k); wall
cell ⇒ M ≥ (2w−2q₀+2a)/(w²−1) ≥ Φ_w(G₀). (ii): G_k > 1−(w−1)²/2 ≥ c (since (w−1)² ≤ s² and
s²/2 ≤ 2sin²(t/2) = 1−c), placements admissible and neighbour probes at offset ≥ w/2 — correct.
(iii): sign of ∂_wΦ is −(w²−2Gw+1) < 0 for G < 1 — correct. Exact tests: (ii) min over all
positions (exact breakpoint enumeration) equals μ in 420/540 random CM9 layouts × tilts and is ≥ 1
in the rest (narrow tilts); (i) incl. wall refinement at 1454 random positions with arbitrary probes
and at all 2448 E1V incidences. Constants: G_out = 17186785081/18312000000, G_mid = 10311121/11445000,
2(1−q) = 83529/4000000, W+ − W ∈ (6.90, 6.95)·10⁻⁶, consecutive cells ≥ 1+2b−q > √2; τ = 987/12500
at the wall gives M = Φ_w(q) = 0.9999604; 2q+1−2√2 ∈ (0.150690, 0.150691); 12/29 (width 1393/985)
at the wall gives M = Φ exactly; outer deficit needs w > 1.35056 and is ≤ 2G_out+1−2√2 ∈
(0.048679, 0.048680) < σ; middle 2G_mid+1−2√2 < −0.0265. All exact (√2 enclosed to 10⁻¹⁶).

## 3. Task 1(b) — SOUND-WITH-REPAIR

w_crit = 1/(V−3−b) = 5722500/4588621 ∈ (1.2471065, 1.2471070) — exact; vacuity iff w* ≥ w_crit
checked on both sides. 12/29 chord < h(d) at d = b/2, 9/20, D. Explicit chain: boxes have disjoint
open x-projections, x-extents in [0, V]; u₁ = 3/2 > V−1−5b/2, u₁−q = 0.5104 > D; six pinned chords
0, 1, 0.5607, 0.5765, 1.0006, 0.6481, sum 3.78585 < 4V−14. Outer-gap bound
V−1−b₃−(b₁+3b₂)/4−q = 1.2718 at boxes 985/1393. E1V (own enumeration): m = 7; 144 five-chains, all
along x, none along y; every one has a wide pinned square; narrow squares have no five-chain
(max 4/4); probes ordered in all chains; max consecutive probe gap 1.02815; 2448 incidences, 464
with M < 1, 432 with equality in the Theorem 1 bound, 32 narrow incidences with M = 0. Legacy E1
(60-digit data, margins either exactly 0 between exact axis-parallel squares or ≥ 4.96·10⁻³):
same 144 chains, none with three narrow pinned squares.
**R1** "Exact extremal chain" (tex Prop 2(3), REPORT) — no minimality is proved; say "explicit".
It is a box chain, not part of a packing (at equal heights three pairs overlap; heights are free).
**R2** Prop 2 proof (1): "the bound is ≤ 1 iff 1/w* ≥ V−3−b" is correct only if "the bound" means the
box bound V−2−b−1/w*; read as the width bound it is reversed. State: width bound ≤ 1 iff
1/w* ≤ V−3−b iff w* ≥ w_crit.

## 4. Theorem A (conditional on CM9) — SOUND; one remark OVERSTATED

Checked step by step. With narrow pinned squares, CM9's pins, u₁ ≤ V−1−5b/2, pinned widths ≥ w₀
(each pinned box ≤ V−2−2b because the other two are ≥ b), offsets in [b/2, D], probe order and
gaps ≤ q all hold; CM9's four-line mass lemma is applied only to narrow unpinned squares, its
pinned profile only to the three narrow pinned squares; the wide square gets only the unconditional
Theorem 1(i). **The master's warning is respected: no pinned profile is applied to an unpinned
square.** Count: 4V ≥ Σ M ≥ (14−|Z|) + B + Σ M_Z ⇒ Σ(1−M_Z) ≥ σ. Interior-cell step: G₁,G₃ ≤ G_out,
G₂ ≤ G_mid < G_out (pinned boxes ≥ b), Φ_w(G) ↓ in w (G < 1) and ↓ in G, so M_Z ≥ 2(√2−G_out) =
0.951321 > 1−σ = 0.945609 (exact). Wall step: 1−σ ≥ (2w−2q+2a)/(w²−1) ⇒ a ≤ f(w); f′(w) =
(1−σ)w−1 > 0 on [w_A, √2]; a_max = (1−σ)/2−√2+q ∈ (0.048147, 0.04815). w_A ∈ [1.216867, 1.216868]
(sign change, P increasing, smaller root < 1); cos14°+sin14° < 1.212218 < w_A (Taylor bounds with a
Machin-derived π enclosure). L < V handled correctly. Case-A witness instantiates the conclusion.
CM9 dependency sanity (not an audit of CM9): pinned-profile inequality holds at 1973 random exact
(w, d) samples. Negative control: Theorem A is vacuous on E1V and legacy E1 (no chain with narrow
pinned squares); Corollary m1 requires m = 1 (E1 has m = 7).
**R3** "Sharpness against line information … Theorem A cannot be upgraded to an exclusion by line
capacities alone": the case-A witness satisfies only vertical/horizontal capacities; it has 41 box
overlaps and violates 40 of 42 tested directions including both diagonals (excess 2.0 / 11.3 in t
units). Restrict to "by vertical and horizontal line capacities alone"; REPORT already notes no R4
wall-case witness was found.

## 5. Lemma D and Lemma AX — SOUND

Lemma D: pairwise-meeting open x-projections ⇒ pairwise disjoint open y-projections (box interiors
disjoint) ⇒ y-chain; else clique ≤ 4, greedy colouring with ≤ 4 colours; a class of ≥ 5 is an
x-chain; else exactly four classes of four. Correct. **R4** "box projections … pairwise disjoint"
must read "open box projections" (closed ones may touch).
Lemma AX: points x_j = ξ+(j−k)λ satisfy 0 < x₁ < 1, x₄ > L−1, x₄ < L, gaps < 1 for λ < 1 close to 1
(uses strict ξ ∈ (L−5+k, k)); every open unit interval in (0,L) contains one; 16 squares ↔ 16 grid
points is a bijection; complement of S is five closed intervals of length L−4. Correct. Sharpness
packing (four 2×2 axis blocks + 12/29 square at the centre, L = 4+985/1393) verified exactly in both
conventions: contained, no overlapping pair, m = 1, L−V = 0.03151; 985/1393 exceeds 1/√2 by < 4·10⁻⁷,
consistent with the lemma.

## 6. Scope — SOUND-WITH-REPAIR

H16 is stated as an open conjecture; its consequence (m ≥ 2) and the disk-replacement argument
(R4D-type information cannot prove H16) are correct. The only unconditional exclusion is Lemma AX;
Theorem A / Corollary m1 are correctly labelled conditional on CM9 and limited to m = 1; E1/E1V lie
outside every excluded domain. Required: the remaining-gap statements must not say that SAT is the
missing information (F1).

## Required repairs (none affects a proved exclusion)

1. F1: restrict "violate only non-overlap / not further (any) line capacities / needs SAT" to the
   four directions (tex §Task 3 first sentence, Remark anatomy; REPORT Task 2 and Coverage;
   claim.json `remaining_gap`); cite the four explicit off-axis lines above.
2. R1 "extremal" → "explicit". 3. R2 reword Prop 2(1) proof. 4. R3 restrict the sharpness remark to
   vertical/horizontal lines. 5. R4 "open" box projections in Lemma D.

## Remaining gap

Unchanged: excluding m = 1 needs information beyond 4-direction capacities, boxes and chain; line
capacities in further directions are NOT yet shown insufficient. CM9 itself (and hence Theorem A)
awaits master acceptance. Attack next: an R-all-lines relaxation (capacities in every direction)
for m = 1 at L ≤ V — either an exact witness or an infeasibility argument.
