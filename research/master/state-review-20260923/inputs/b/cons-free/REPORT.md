# REPORT — cons-free (family B-CONS, independent free formulation)

Provenance: transcribed by the Team B spawner from the worker's final reply
(report `.md` writes blocked for subagents). Queue B-20260923-004 (rev 3).
Spawner replay (2026-09-23): verifier copy `inputs/verify_rational_packing.py`
sha256 `f81c4eab…904a` = `ba22bc4:research/master/open-search-20260923/verify_rational_packing.py`;
`exact/B1_insert46_exact.json` geometry PASS, L = 4675530093613907/10^15,
`greater`, exit 0, and exit 1 with `--require-improvement`; `F4` (L =
233946321604361/5·10^13) and `F8` (L = 4688437406934607/10^15) geometry PASS,
`greater`. Note: `FROZEN/NONE.json` names campaigns B1-B5; B6 (run afterwards)
also produced no feasible configuration below U (no configuration feasible at all
at 4.68 under its tabu), so nothing was frozen in any campaign.

- Claim ID / family: B-CONS, formulation `cons-free`. No claim (no claim.json).
- Producer: worktree `codex/team-b` at `4ea6138` (uncommitted at run time); runner
  snapshot plus sha256 in each campaign directory. Policy master `ba22bc4`;
  verifier from `00050cf` via `ba22bc4`.
- Status: heuristic discovery; exact reconstructions are exact-replayed
  non-improvements.
- Domain: 17 closed unit squares a_i + R(θ_i)[−½,½]² in [0,L]²; all centres and
  signed angles free; boundary contact allowed; interiors disjoint.
- Statement: within the budgets below, no configuration with L < U and
  nonnegative residuals was found. Lower-bound implication: NONE.

## Independence

Formulation, code and batches B1-B2 were built from PROBLEM.tex and the numerical
value of U only. `archive/legacy_workspace/candidate_data.json` was opened only
after B1 and B2 were recorded, and only to compute distances from E1. The
control was run through the verifier; its square data was not inspected.

## Main finding

From random starts the search independently found a U-level structure: after SLP
polishing its side is 4.675530093604555 (U to ~1e-14), with 9 axis-aligned
squares, one loose square, one square at 36.62 deg and six at 39.805 deg; distance
from E1 d = 0.034 (max centre distance 0.020, max folded angle difference 0.014
rad) — E1's structure up to container symmetry and small shifts (the producer
attributes the shifts to the loose square; not checked).

## Method

- Penalty E(z;L) = Σ_pairs pen² + Σ_vertices,walls viol², pen = separating-axis
  penetration depth of the two actual squares on their four edge normals; E = 0
  exactly for admissible packings (no shrinking, no relaxation).
- L-BFGS inside monotonic basin hopping. Moves v1: worst-square removal with
  largest-hole reinsertion, position swaps, angle re-sampling, global jiggle; v2
  adds rigid rotation of a local cluster and strip shifts; v3 adds removal and
  reinsertion of 2-4 squares.
- Side: continuation in L (B1) or a fixed target (B2-B6), then continuation.
- Repair by uniform dilation: centres -> k·centres, L -> kL with k = max(1,
  1/(1+g), ½/(½+m)) (gap' >= k·gap + (k−1), wall' >= k·m + (k−1)/2).
- SLP polish: minimise the change of L over linearised wall constraints and
  fixed-axis separation constraints in a trust region; every accepted step is
  dilation-repaired.
- Start families: uniform, stratified jittered grid, sequential largest-hole
  insertion, tilted (4-12 squares at 20-45 deg, random sign).
- Residuals: wall = min over vertices of min(x, y, L−x, L−y); pair = min over
  pairs of max over the four axes of the separating gap; nonnegative = feasible.

## Batches (3 processes each)

| Batch | Setting | Wall time | Starts | Local minimisations | Result |
|---|---|---|---|---|---|
| B1 | continuation from L0 = 4.90 | 3×8 min | 316 | 142,920 | 275 end at 4+1/√2; 24 reach the U level |
| B2 | fixed side 4.69 | 3×20 min | 266 | 350,762 | 97 feasible |
| B3 | fixed side 4.675 (< U) | 3×20 min | 147 | 441,435 | none feasible; min energy 2.586e-7, in E1's structure |
| B4 | tabu at 4.69 | 3×~110 s | 25 | 34,506 | stopped: tabu check missed restart kicks and continuation |
| B5 | full tabu at 4.69 | 3×20 min | 296 | 433,587 | 27 feasible; E1's structure never reappeared |
| B6 | tabu at 4.68 (22 known representatives) | 3×20 min | 209 | 418,580 | none feasible |

Total: 1,259 starts, ~1.82 million local minimisations, ~3.5 CPU-hours.

## Candidate pool (`pool/pool_all.json`)

237 feasible float configurations below 4.70, grouped post hoc into 30 clusters
and 11 structure families. Polished local optima: F0 4.67553009360455 (E1's
structure); F1, F2 4.67764829497 (d(E1) ~ 0.91-0.97); F3-F10 4.67857483,
4.67892643, 4.68012531, 4.68383132, 4.68810339, 4.68843741, 4.68985727,
4.69332835. Best per start family: 4.6755300936045554 (uniform, grid, insert);
4.6776482949651390 (tilted; ran only with F0 excluded by the tabu).

## Exact exports (`exact/INDEX.json`)

F0-F8 rebuilt as exact rational squares (rational half-angle, rational centres,
uniform dilation k = 1+2e-12): the master verifier passes geometry for all nine;
all compare `greater` than U. F0: L = 4675530093613907/10^15. Control: geometry
PASS; exit 1 with `--require-improvement`.

## Defects recorded

- The first SLP step was numerically unstable (stuck up to 1.4e-4 above U); B2
  and B3 recorded in-line polished values with that version. Rewritten and all
  sub-4.70 records re-polished (`slp2.jsonl`): every B1-B3 record converges to one
  of U, 4.6776483 or 4.6785748.
- The tabu is a heuristic, not a geometric statement; ~7 variants of the 4.6776
  family slipped through in B5. B4 stopped (tabu leak) and kept as a record.
- Replay is deterministic (B1 uniform start 55 bit-identical).

## Reproduction

`checkpoint.json` lists the replay commands; campaign records
`campaigns/B*/campaign.json` with `spec.json`; pool `pool/pool_all.json`; exact
files indexed in `exact/INDEX.json`:

    python export_exact.py exact/X_numeric.json exact/X_exact
    python inputs/verify_rational_packing.py exact/X_exact.json   # exit 0, PASS, greater; exit 1 with --require-improvement

## Adversarial checks / attack first

Control; gradient vs finite differences (1.7e-9); Python float re-check
independent of the JavaScript; master verifier on every exact candidate;
deterministic replay. Attack first: (1) penalty zero iff admissible, and the SAT
penetration gradient; (2) `export_exact.py`'s dilation bound, then re-run the
verifier on `exact/*_exact.json`.

## Coverage and remaining gap

Excludes nothing. Attempted domain: the six batches above. Below 4.70 the
reached landscape contains 11 structure families; the best is E1's at U. Whether
a better structure exists outside the reach of this search is open. Producer's
suggested next step: a different formulation rather than more runs on the same
penalty landscape — e.g. contact-graph enumeration seeded from the 11 families,
or much larger symmetry-breaking moves.
