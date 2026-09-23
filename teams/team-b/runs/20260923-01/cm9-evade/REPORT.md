# REPORT — TEAM-B-R02-CM9X (family B-CM9X), worker `cm9-evade`, run 20260923-01

Provenance: transcribed by the Team B spawner from the worker's final reply
(report `.md` writes blocked for subagents). Spawner replay (all PASS, < 6 s each):
`failure_analysis.py` (FAILURE ANALYSIS: ALL EXACT CHECKS PASS), `check_witness.py`
(ALL WITNESS CHECKS PASS (6 files)), `e1v_control.py` (E1V CONTROL PASS),
`cross_packing.py` (CROSS PACKING PASS). Proof `CM9X_EVADE.tex` (8 pages).

- Status: candidate; exact-replayed by producer and spawner. Internal adversary
  `cm9-evade-adv`: witnesses and all theorems SOUND (minor wording repairs), BUT
  finding F1 (FALSE): the witnesses DO violate line capacities in directions other
  than 0/45/90/135 deg (exact off-axis lines, 15-18 of 42 tested directions per
  witness). Every statement below that the witnesses violate 'only pairwise
  non-overlap' / 'not any line capacity' is WITHDRAWN; the obstruction holds for
  line capacities in the four directions only. See `../cm9-evade-adv/AUDIT.md`.
  Base HEAD `ac19a81`.
- CM9 status: every use is CONDITIONAL (Team A audits SOUND at `31385c8`/`aba2542`;
  master review pending; not audited by this worker).
- Domain: 17 closed unit squares, disjoint interiors, in [0,L]^2, L <= V =
  11689/2500, boundary contact allowed. Narrow: width <= W = 2289/2000; wide:
  width > W; m = number of wide squares. CM9's surplus sigma = B - (4V - 14) =
  42136531/774700625 ~ 0.05439.

## Task 1 — exactly where CM9 breaks

Phi_w(G) = 2(w - G)/(w^2 - 1); the four cells are the gaps between consecutive
probes plus each wall-to-nearest-probe gap.

- (a) Four-line mass, exact (unconditional): if a square's mass on the four
  probes is < 1, its centre lies in a single cell of length G and the mass is
  >= Phi_w(G) (attained); deficit ((w-1)^2 - 2(1-G))/(w^2-1). Wall cells: the
  mass lemma fails for every width above W+ = 1 + sqrt(83529)/2000 ~ W + 7e-6; at
  45 deg the deficit is 2q + 1 - 2 sqrt2 ~ 0.15069, attained exactly by the
  rational square with half-angle tangent 12/29. Outer cells (a wide square
  between probes): deficit <= 0.04868 < sigma. Middle cell: never a deficit.
- (b) Chain step (unconditional): once a pinned square has width >=
  5722500/4588621 ~ 1.2471 the chain gives no width lower bound on the other two
  pinned squares; an exact extremal chain has total pinned mass ~3.786 < 4V - 14
  = 4.7024; the probe-gap bounds also fail (E1V gaps reach 1.028; some narrow
  squares get mass exactly 0). All 144 five-chains of E1V have a wide pinned
  square: E1 evades CM9 through step (b).
- (c) Capacity count (conditional): CM9's contradiction survives exactly when the
  wide squares' total deficit Σ(1 - M_Z) < sigma; one wide square can break it
  only from a wall cell; two can break it from the outer cells.

## Task 2 — exact obstruction (unconditional)

R4D = containment + a five-chain + pairwise-disjoint inscribed boxes + chord-sum
capacity on every line in the 0/45/90/135 deg directions. Six exact witnesses
with exactly one wide square; none is a packing (14-41 square pairs overlap,
counted by the checker):

| Witness (`witness_*.json`) | Relaxation | L | Notes |
|---|---|---|---|
| `R4D_m1_L466` | R4D | 233/50 = 4.66 (< U) | wide square pinned |
| `R4D_m1_V` | R4D | V | wide square pinned |
| `R4_m1_L466` | R4 (R4D without diagonals) | 233/50 | |
| `R4_m1_V` | R4 | V | |
| `R3diag_m1_caseC_L462` | vertical + horizontal lines only | 231/50 = 4.62 | lowest L |
| `R3diag_m1_caseA_V` | vertical + horizontal lines only | V | all five chain squares narrow; wide square at a wall |

Smallest m for which the extended CM9 system is feasible: m = 1. The witnesses
violate actual square-square non-overlap (incl. between narrow squares).
[WITHDRAWN by internal adversary F1: "not any line capacity" is false — each
R4/R4D witness violates line capacities in off-axis directions, e.g.
R4D_m1_L466 on 2x+y = 6773317/1000000 (excess 0.113).]

## Task 3 — new constraint, dichotomy, open lemma

- Wall constraint (conditional on CM9's lemmas): if some five-chain has three
  narrow pinned squares then Σ_wide (1 - M_Z) >= sigma; with exactly one wide
  square Z: width >= w_A in [1.216867, 1.216868] (tilt > 14 deg) and Z lies
  within 0.04815 of a wall perpendicular to the chain.
- Dichotomy (unconditional): any 16 squares either contain a five-chain or split
  in both axes into four groups of four with box projections disjoint.
- Corollary for m = 1 (conditional): either the wide square hugs a wall as above,
  or the 16 narrow squares have that 4x4 grid-like structure. The R4/R4D witnesses
  are grid-like; the case-A witness satisfies the wall conclusion, so VERTICAL and
  HORIZONTAL line capacities alone cannot strengthen it into an exclusion
  [repair R3; the case-A witness violates 40 of 42 tested other directions].
- H16 (OPEN, falsifiable): for L <= V, 16 narrow squares leave no free open disk
  of radius 1/2. If true it implies m >= 2 and CM9's result; it cannot be proved
  with R4D-type information. Lemma AX proves it at tilt 0, sharply (exact m = 1
  packing at L = 4 + 985/1393 ~ 4.7071, 0.0315 above V). Open for tilts in
  (0, 9.03 deg]; the float search is too weak to count as evidence.

## Reproduction (repo root; exact fractions; < 6 s each)

    python teams/team-b/runs/20260923-01/cm9-evade/failure_analysis.py   # FAILURE ANALYSIS: ALL EXACT CHECKS PASS
    python teams/team-b/runs/20260923-01/cm9-evade/check_witness.py      # ALL WITNESS CHECKS PASS ( 6 files )
    python teams/team-b/runs/20260923-01/cm9-evade/e1v_control.py        # E1V CONTROL PASS
    python teams/team-b/runs/20260923-01/cm9-evade/cross_packing.py      # CROSS PACKING PASS

Line-sum suprema exact: piecewise linear in the line position, evaluated at
every breakpoint with two independent chord kernels that must agree. E1V input:
`teams/team-b/runs/20260922-01/struct-extremal/e1v_certificate.json` at
`8788a6b`. Float discovery code separate in `discovery/`.

## Adversarial checks

E1/E1V has m = 7 (outside the m = 1 corollary); Theorem A is vacuous on E1V (no
five-chain has narrow pinned squares). The four-line mass bound was checked on all
2448 square/chain pairs of E1V and is attained with equality in some. Positive
control: the capacity kernels accept E1V. Attack first: the breakpoint argument
for the diagonal line families; Theorem A's step that a centre in an interior cell
forces M_Z >= 2(sqrt2 - G_out).

## Coverage

No new unconditional exclusion except Lemma AX (weaker than Team A's fifteen-core
candidate). New: proved obstruction (m = 1 feasible in R4D, even below U) and a
conditional wall constraint for m = 1. Remaining gap: excluding m = 1 needs
more than line capacities in the four directions: line capacities in all
directions (open: an exact witness or an infeasibility proof), or pairwise
non-overlap of actual squares (e.g. H16). Not found: an R4 witness for
the wall-hugging case (float searches failed; no claim either way).

Row for CONDITIONAL_COVERAGE.md section 2: CM9X (TEAM-B-R02-CM9X) | candidate;
unaudited | CM9 lemmas (chain, chord profile, four-line mass, pinned profile) —
conditional | for m = 1 only: excludes packings in which a five-chain of narrow
squares exists and the single wide square has tilt <= 14 deg or lies more than
0.04815 from both walls perpendicular to that chain. Obstruction (unconditional):
R4D feasible with m = 1 at L = 233/50 < U, so no argument using only line
capacities in the four directions 0/45/90/135 deg excludes any m >= 1 [F1]. E1 (m = 7) is outside.
