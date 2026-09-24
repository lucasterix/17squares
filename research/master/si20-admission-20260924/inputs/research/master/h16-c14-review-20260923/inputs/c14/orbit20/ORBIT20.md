# ORBIT20 — the exact R14 ∧ X14 witnesses of constant orbit {(1,1),(2,2)}

Worker `c14-orbit20`, Team A run 20260923-03 (research wave), family A-14.
Immutable inputs: commit `0b065d6` (shard `teams/team-a/runs/20260923-01/c14-shards/const-0/`,
`teams/team-a/runs/20260923-01/c14-struct-decide/C14X.md`, `teams/team-a/runs/20260923-01/fourteen-core/FOURTEEN.tex`).
Nothing here proves G, changes the certified bound 73/16, or touches E1. Every exclusion is
CONDITIONAL on C14-TOK (e),(g) (candidate, audited SOUND, not master-accepted) and on C14X.md
sections 1-4 (adversary-SOUND), exactly like the shard it continues.

## 0. Setting and conventions

`V = 11689/2500`, `s = 3937/4000`, `d = V - 4s`, `γ = V - 4`, `ι = (1-s)/2`, `σ0 = 1 - d/64`, `ε = 1/64`.
Admissible packings of 17 closed unit squares with pairwise disjoint interiors in `[0,L]^2`, `L <= V`,
treated in `[0,V]^2`; boundary contact allowed; chords are open; generic phases as in FOURTEEN.
`C14^c(H)`: exactly three unsigned tilts in `(1/64, π/4]`, the fourteen A squares have tilt `<= 1/64`,
and the missing multisets of their cores are constant with hole set `H = {(1,1),(2,2)}` (orbit 20).
By C14-TOK (g),(e) every core is *fixed*: `p_kl ∈ [ks, ks+d]`, `q_kl ∈ [ls, ls+d]` (Fix).
T squares: tilt `t`, `m = tan(t/2)`, `c = cos t`, `a = sin t`, `w = c + a`, sign `σ`; frame
`u = (c, σa)`, `v = (-σa, c)`. Cell code `0101` = live x-component 0 with label 1, live y-component 0
with label 1 (both fat intervals meet `C_1` and miss `C_2`), i.e. "hole cell (1,1)"; `0202` likewise
for (2,2). The relaxation `R14 ∧ X14` (coupled mode) is C14X.md section 3.

## 1. Task 1 — realizability as ACTUAL packings (HEURISTIC)

Float penalty search over actual 17-square packings (`search.py`, own code after reading the
approach of `fifteen-core-sanity/sq.py`): the 14 A squares have tilt exactly `<= 1/64` by
parametrisation `θ = sin(φ)/64`; the three T squares are free or forced into tilt ranges; SAT overlap
depth + containment penalty, L-BFGS on `L + μE` for `μ = 10..10^7`, then fixed-L compression.
Starts: the 8 coupled witnesses (A squares at the core centres, T0/T1 at the witness centres and
tilts, the third T square random in the other hole), 4x4 grids with holes (1,1),(2,2), diagonal
chains, random. 320 runs:

| family (T0,T1 range; T3 range) | runs | best L | T tilts at the best (deg) |
|---|---|---|---|
| witness starts (free; T3 >= 1/64) | 40 | 4.7095025 | 0.90, 44.58, 0.90 |
| grid (free; free) | 40 | 4.7285293 | 34.38, 34.38, 0.90 |
| diagonal chains (free; free) | 40 | **4.7071068** | 45.00, 45.00, 1.19 |
| witness starts, T0,T1 in [30,45] | 30 | 4.7147613 | 44.73, 44.89, 0.90 |
| witness starts, T0,T1 in [35,40] (witness tilts) | 40 | 4.7167890 | 39.99, 40.00, 0.90 |
| witness starts, T3 >= 8.03 | 30 | 4.7317015 | 45.00, 43.19, 30.21 |
| grid, T3 >= 8.03 | 30 | 4.7303846 | 0.90, 45.00, 8.03 |
| grid, T3 >= 20 | 30 | 4.7677014 | 40.51, 45.00, 20.00 |
| random with soft cells (free) | 40 | 4.7071823 | 44.56, 44.84, 30.60 |

All 320 final configurations are float-feasible (max violation < 1e-9) and **none reaches `L <= V`**;
the best is `4.7071068 ≈ 4 + 1/√2` (two 45° squares), `0.0315` above `V`. Typical optima push the
third T square to the class boundary tilt 1/64 or a T square to 45°. Label: **HEURISTIC** (float
discovery; the random-start part is weak evidence, as in fifteen-core-sanity). Since no
configuration reached `L <= V`, nothing was rationalised and the admission checker
`resolve/adversary-admit-f0/repaired/admit_indep_R2.py` was not invoked (there is no candidate).

**Pair-level realizability (HEURISTIC, `search16.py`, `search16t.py`).** Without the third T square:
14 A squares + the two T squares at `L = V` exactly, with the T fat intervals typed in cell `0101`
(inside `[7937/8000, 147339/40000]`, meeting `C_1`, missing `C_2`, both axes) and the 14 cores in Fix.
From the 8 witnesses (tilts fixed): minimal max overlap 0.0073-0.024. From 38 witness-based and
40 random starts (tilts free in `[1°, 45°]`): best energy 3.8e-4, max overlap 0.0072, never 0.
So even the PAIR of the witness does not seem realisable by actual squares; the loss is about
`7e-3` in length, while the relaxation witnesses have slack `1.6e-4 .. 6.3e-4`.

## 2. Task 2 — lost information (EXACT checks)

`wit_analyze.py` (own code, `geomq.py`) evaluates, with Fractions, true constraints of an actual
packing that `R14 ∧ X14` does not contain, at every coupled witness (T centres, point tilts and the
14 core centres, read as A-square centres). `o20_controls.py` re-derives the relaxation rows with my
own code and confirms that every coupled witness IS a point of the original relaxation
(min best-option slack `1.575e-4` for pp/mm, `6.347e-4` for pm/mp, identical to the shard's replay).

| # | true constraint omitted by R14 ∧ X14 | status in R14 ∧ X14 | violated by |
|---|---|---|---|
| L1 | disjointness of the open cores of NON-chain pairs (diagonal neighbours) | absent (only same-row / same-column W2 chains) | all 8: cores 12-21 overlap by 0.0122-0.0127; also 01-10 (H1H1 pp, mp, mm by 0.008-0.010) and 23-32 (H2H2 mp); H2H2 pp/mm/pm leave far cores 10-21 overlapping by 0.72 |
| L2 | sharp A-A separation `max(|Δx|+|Δy|/64, |Δy|+|Δx|/64) >= 1` (Lemma S1) | W2 uses the worst offset d: `|Δx| >= σ0` | 14 pairs per H1H1 witness, incl. chain pairs (e.g. 00-01 by 0.011) |
| L3 | T square vs the FULL A square (side 1, any tilt <= 1/64) (Lemma S2) | only T vs the core of side s | 4-6 pairs per witness, by 0.0089-0.0097 |
| L4 | full A chords `>= 1` on lines through the cores, ordered from the walls (Lemma W+, and the 1-D line test with T chords) | absent (cores of side s; W1 only) | every coupled witness, on 484-781 of 999 rational lines per axis; e.g. core 01 has `Y = 1.4888 < 1 + s/2` |
| L5 | the third T square | absent from pair jobs | all 8: exact box cover shows NO point of `[1/2,V-1/2]^2` at distance `>= 1/2` from the two T squares and the 14 cores, so no unit square of any tilt fits |
| L6 | T-T separation | exact (8-option SAT) | not lost |

L5 proof: distance to a convex set is convex, so if the 4 corners of a box are within `< 1/2` of one
obstacle so is the whole box; a unit square with centre `p` contains the open disk `B(p,1/2)`, and a
disk meeting a closed convex body with nonempty interior meets its interior; containment forces
`p ∈ [1/2, V-1/2]^2`. L4's line test: on the line, the A chords are disjoint open intervals of length
`>= 1` containing their core chords, inside `(0,V)`, avoiding the T chords; a greedy left-to-right
placement decides feasibility exactly (`geomq.line_feasible`).

Mechanism of the witness (read off the exact data): both T squares have their centres in the box
`(s+d-f/2, 2s+d-f/2]^2` of side about `s`; separation puts them in opposite corners (upper-left and
lower-right). The upper-left square wedges between A(0,1), A(0,2) and A(1,2) and pushes A(1,2) to the
right; the lower-right one pushes A(2,1) up. The relaxation lets the cores of (1,2) and (2,1) overlap
at the corner shared by the two holes (L1), and ignores that the A squares are unit squares (L2-L4).

## 3. Task 3 — proved strengthening and exact kill

All three lemmas are necessary conditions for every packing of `C14^c(H)` (direction: packing ⇒
condition). Dependencies: Fix (C14-TOK (e),(g), CONDITIONAL) for Lemma W+; nothing but the
definitions for S1 and S2.

**Lemma W+ (full-chord insets).** For an occupied cell `(k,l)` let `b` / `a` be the numbers of occupied
cells below / above it in column `k`, and for occupied `(k,l)`, `(k,l')`, `l < l'`, let `n` be the number
of occupied cells strictly between. Then `q_kl >= b`, `q_kl + s <= V - a`, `q_kl' - q_kl >= s + n`; the
same holds for `p` along rows.
*Proof.* Take `x0` in the open band `C_k = (ks+d, (k+1)s)`. By Fix, `p_kl <= ks+d < x0 < (k+1)s <= p_kl + s`
for every occupied `(k,l)`, so the line `x = x0` crosses every open core of column `k`. By FOURTEEN Lemma
core it meets each such A square in a chord `J_kl` of length `>= 1`, and `J_kl ⊇ (q_kl, q_kl+s)` because
the open core lies in the interior of the A square. The `J_kl` are pairwise disjoint (disjoint
interiors) and lie in `(0,V)` (containment). The core chords are pairwise disjoint (two open cores with
overlapping x-ranges and disjoint interiors have disjoint y-ranges) and ordered by `l` (Fix:
`q_kl <= ls+d < (l+1)s <= q_k,l+1`); disjoint intervals containing ordered disjoint intervals are
ordered the same way. So below `J_kl` lie `b` disjoint intervals of length `>= 1` inside `(0, inf J_kl)`,
whence `q_kl >= inf J_kl >= b`; symmetrically `q_kl + s <= sup J_kl <= V - a`; and
`q_kl' >= inf J_kl' >= sup J_kl + n >= q_kl + s + n`. ∎
Combined with Fix, W1 and W2 by Bellman-Ford (longest paths of a difference system), this tightens
the core-centre boxes ('wl'); for orbit 20 by 0.0037 to 0.027 (e.g. top-row cores `q >= 3` instead of
`3σ0 + ι = 2.9732`).

**Lemma S1 (A-A separation).** Two A squares (unsigned tilts `<= ε = 1/64`) with centres `c, c'`
satisfy `max(|Δx| + |Δy|/64, |Δy| + |Δx|/64) >= 1`, i.e. one of the 8 linear options
`sx·Δx + sy·Δy/64 >= 1`, `sy·Δy + sx·Δx/64 >= 1` (`sx, sy = ±1`) holds.
*Proof.* Separating axis theorem: some edge normal `n` of one of them has `|n·Δ| >= h(n) + h'(n)`, with
`h(n) = 1/2` for the owner and `h'(n) = (|n·u'| + |n·v'|)/2 >= 1/2`. The owner's normals are
`±(cos ψ, sin ψ)`, `±(-sin ψ, cos ψ)` with `|ψ| <= ε` (choose the representative mod π/2), so
`|n·Δ| <= |Δx| + sin ε |Δy| <= |Δx| + |Δy|/64` or `<= |Δy| + |Δx|/64`. ∎

**Lemma S2 (T vs full A square).** Let a T square have tilt box `m ∈ [m0,m1]`, sign `σ`, centre `z`, and
an A square centre `C`, `Δ = C - z`. With
`W = w_lo (1 - ε²/2) - |c-a|_hi ε` (a lower bound of `min_{|τ|<=ε} w(t-τ)` over the box) and
`K = (1+W)/2`, one of 12 options holds: `±u·Δ >= K`, `±v·Δ >= K`, `sx·Δx + sy·Δy/64 >= K`,
`sy·Δy + sx·Δx/64 >= K`.
*Proof.* The relative angle of the two frames is `≡ σt - τ (mod π/2)` with `|τ| <= ε`; the support
half-width of either square along an edge normal of the other is `w̃(t - τ')/2`, `w̃(α) = |cos α| + |sin α|`,
`τ' = στ`. For `α = t - τ' ∈ [t-ε, t+ε] ⊂ (-ε, π/2)`: `w̃(α) >= cos α + sin α = (c+a) cos τ' + (a-c) sin τ'
>= w_lo (1 - ε²/2) - |c-a|_hi ε = W`. SAT then gives the four T-normal options with `1/2 + W/2`, and
for an A normal `n` (angle within `ε` of an axis) `|n·Δ| <= |Δx| + |Δy|/64` or `|Δy| + |Δx|/64`. ∎
(Implemented, but not needed for the results below.)

**Strengthened relaxation R14X+.** Coupled `R14 ∧ X14` (C14X section 3) with: the core-centre boxes of
Lemma W+ ('wl'), the disjunction `aa:a:b` of Lemma S1 for chosen core pairs ('aa'), and optionally
`ta:i:c` of Lemma S2 ('ta'). Dropping any disjunction only weakens it, so every subset of pairs is a
valid relaxation. Direction: an actual packing of `C14^c(H)` with the given cells, signs and tilts
gives a point of R14X+ (C14X section 3 for the inherited rows, the three lemmas for the new ones).

### 3.1 Exact kill of all ten witnesses

(a) **Direct (COMPUTED_RIGOROUS, `o20_controls.py`).** Each of the 8 coupled witness points lies
outside the Lemma W+ boxes, and violates `aa:12:21` (slack `-0.0128` for pp/mm, `-0.0133` for pm/mp;
the H2H2 pp/mm/pm points violate `aa:10:21` by `-0.73` as well).

(b) **At the witness TILTS (COMPUTED_RIGOROUS, CONDITIONAL on C14-TOK).** For each of the 8 instances
(cells `0101,0101` or `0202,0202`; signs pp, mm at `m = (8490713/25600000, 1828193/5120000)`; pm, mp at
`m = (2163319/6400000, 2163319/6400000)`), the relaxation R14X+ with the SINGLE extra disjunction
`aa:12:21` (no box tightening) is infeasible: 8 exact certificate trees in `certs_point/pt_*_aa.json`,
verified by my independent verifier `o20_verify.py` (O20 VERIFY PASS; 1840-2751 exact leaves each,
min normalised Farkas margin `1.1e-4`). Hence no point of R14X+ has those tilts; this kills the 8
coupled witnesses and also the 2 decoupled ones (they have the same cells, signs and tilts as
H1H1 pp and H1H1 mp). The T-square positions are not fixed: this is infeasibility of the whole
strengthened relaxation at those tilts.
Honest negative: Lemma W+ alone kills pp and mm (certificates `pt_*_{pp,mm}_wl.json`, verified) but
**not** pm and mp: R14X+ with 'wl' only is float-feasible at the pm/mp witness tilts (B&B reached a
leaf whose LP is feasible and satisfies every disjunction). So the diagonal separation (L1/S1) is the
decisive lost information; the wall-chain insets (L4) are not enough on their own.

Negative controls: the certificates are rejected when relabelled as certificates of the original
relaxation (strong = []), when a Farkas multiplier is scaled by 1/1000, and when a branch option is
deleted (`o20_controls.py`, all rejected).

### 3.2 Beyond the witness tilts: point scans and tiling of the pair jobs

Strengthening used from here on: 'wl' + `aa` on the 11 diagonal-neighbour core pairs
`01:10, 01:12, 02:13, 03:12, 10:21, 12:21, 12:23, 20:31, 21:30, 21:32, 23:32` (any subset is sound).

**Point scans (DISCOVERY; every 'cert' is a genuine exact certificate at that tilt point, not saved).**
Spatial-first B&B at point tilts on the 6x6 grid of cell centres `m = MMIN + (k+1/2)(MMAX-MMIN)/6`
(t = 4.77, 12.49, 20.09, 27.52, 34.72, 41.65 deg) and on `m ∈ {0.39, 0.40, 0.41, 20711/50000, 41421/100000}`
(t up to 44.9999 deg) for `(0101,0101)`:

| signs | points | infeasible (certificate found) | feasible | max time per point |
|---|---|---|---|---|
| pp (m0 <= m1) | 21 + 15 near 45° | all | none | 65 s |
| pm | 36 + near 45° | all | none | 54 s |
| mm (m0 <= m1) | 21 | all | none | 54 s |

So no tested tilt pair of two T squares in hole cell (1,1) survives R14X+. (Files `out/scan_*.jsonl`,
`out/scan45_*.jsonl`.) mp is pm with the two T squares relabelled.

**Cross pairs (DISCOVERY).** The shard's float-feasible points of the 28 cross pairs of the 8 non-(B,B)
cells (original relaxation, `disc_cross_20.jsonl`, sign pp, first listed point): under R14X+ 26 of 28
are certified infeasible at that point; 2 remain feasible: `(0101,0202)` at `m = (1/64, 1/64)` (one
nearly axis-parallel T square in each hole, expected to be realisable) and `(010B,020B)` at
`m = (2163319/6400000, 2163319/6400000)`. (`out/cross_R14Xplus.jsonl`.) If the other 26 cross pairs
closed over their whole domains, every one of the 56 distinct-cell triples would contain a closed pair
(a triple cannot contain both `(0101,0202)` and `(010B,020B)`), so orbit 20 would close with pair jobs
only. This is the named next step; it is NOT done here.

**Certified tiling (COMPUTED_RIGOROUS for the certified boxes; INCOMPLETE).** Jobs `H1H1_pp` (with the
label-swap symmetry, `--sym01`) and `H1H1_pm` over the whole tilt domain `[1/128, 41422/100000]^2` (no
F-domain restriction, so no dependence on the shard's single certificates): init grid 4x4, bisection
to depth <= 10, per-box B&B (`o20_bnb.bnb2`), certificates in `certs_tile/*.jsonl.gz`, verified by
`python3 o20_verify.py tile certs_tile/H1H1_pp certs_tile/H1H1_pm` (every box's tree re-checked exactly,
then an exact dyadic coverage test). Status at the end of this session (INCOMPLETE; about 1.5 h of
wall clock per job on a machine with load average near 100):

| job | certified boxes | exact leaves | min normalised margin | certified fraction of the tilt domain | open / feasible boxes |
|---|---|---|---|---|---|
| H1H1_pp (label-swap symmetric) | 163 | 162,312 | 3.8e-6 | 0.4062 | 0 / 0 |
| H1H1_pm | 83 | 60,640 | 1.3e-7 | 0.2080 | 0 / 0 |
| H1H1_mm | not started | | | | |

Certified statement (COMPUTED_RIGOROUS, CONDITIONAL on C14-TOK): no packing of `C14^c({(1,1),(2,2)})`
has two T squares in cell `0101` with signs `(+,+)` (resp. `(+,-)`) and tilt pair in a certified box
(for `(+,+)` also in its swapped image). The hardest region is next to 45°: boxes of width (MMAX-MMIN)/128 ≈ 0.0032 in m
(about 0.36°) are needed there even when the partner tilt is small. No box was left open at the
maximal depth and no box centre was feasible, consistent with the point scans. The tiling is resumable: `sh run_tile.sh H1H1_pp 1,1 --sym01`, `sh run_tile.sh H1H1_pm 1,-1 ""`,
`sh run_tile.sh H1H1_mm -1,-1 --sym01` (each run stops after 1150 s and resumes where it stopped).

## 4. Code changes (disclosed)

Copied from const-0 at 0b065d6 into `c14x/` (hashes of the copies before modification in
`c14x_COPIED_SHA256.txt`); changes:
- `c14x_geom.py`: after `_build`, coupled problems call `o20_strong.add_rows` (adds nothing unless
  `C14X_STRONG` is set).
- `c14x_tile.py`: `make_problem` uses the Lemma W+ boxes when `C14X_STRONG` contains `wl` (coupled only).
- `flt_lp.py`: Dantzig pricing with Bland fallback, retries, and a second solver starting from the
  feasible box basis (the Bland-only solver failed with 'unbounded dual' on the larger LPs). Floats
  only propose multipliers; every leaf is checked exactly.
- New: `o20_strong.py` (families wl, aa, ta), `o20_bnb.py` (spatial-first B&B), `probe_point.py`,
  `probe2.py`, `o20_tile.py` (tiling driver).
- The producer verifier `c14x_verify.py` is copied unmodified and NOT used as evidence; evidence is
  my verifier `o20_verify.py`, which imports nothing from `c14x/`.

## 5. Reproduction

From `teams/team-a/runs/20260923-03/c14-orbit20/`:
- `python3 o20_verify.py certs_point/*.json` → 12 x CERT OK, `O20 VERIFY PASS`.
- `python3 o20_controls.py witness_in certs_point/pt_0101_pp_aa.json` → witnesses confirmed, killed by
  wl and aa, negative controls rejected, `O20 CONTROLS PASS`.
- `python3 wit_analyze.py --grid 1000 --depth 8 witness_in/*.json` → table of section 2.
- `python3 e1_control.py` → `E1 CONTROL PASS` (E1 has 7 tilts > 1/64; not in C14).
- `python3 summ_search.py runs/*.jsonl` → section 1 (HEURISTIC).
- Regenerate point certificates: `sh run_point_certs.sh` (about 5 minutes).

## 6. Remaining gap

- The witnesses are killed at their tilts, and R14X+ is infeasible at every tested `(0101,0101)` tilt
  point, but the pair jobs `(0101,0101)` pp/pm/mm are only partially tiled (40.6% / 20.8% / 0% of the
  tilt domain) and `(0202,0202)` is not run (it is the half-turn image; either run it or prove the
  H-equivariance of R14X+ and of the certificates). Resume commands in section 3.2.
- Closing orbit 20 then needs, for each of the 56 distinct-cell triples, a closed sub-pair: the point
  data suggest that 26 of the 28 cross pairs may close under R14X+ (all but `(0101,0202)` and
  `(010B,020B)`), which would suffice; each needs a full tiling for 4 sign pairs.
- Everything is CONDITIONAL on C14-TOK (e),(g); Lemma S2 and 'ta' are implemented but unused.
- No statement here touches G, the bound 73/16 or E1 (E1 has 7 tilts > 1/64 and is outside C14).
