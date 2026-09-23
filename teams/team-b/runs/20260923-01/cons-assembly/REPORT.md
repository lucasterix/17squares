# REPORT — cons-assembly (Team B, B-CONS)

Provenance: transcribed by the Team B spawner from the final reply of worker `cons-assembly` (workflow run `wf_b1f97159-14f` (resumption after the third usage-limit stop, 2026-09-23)); report `.md` writes are blocked for subagents.

Non-author replay check `cons-check-cons-assembly` (`../cons-check-cons-assembly/CHECK.md`): CONSISTENT-WITH-NOTES — all 29 exact exports feasible and greater than U under two independent exact checkers and the master verifier; nothing below U; FROZEN empty; three start replays bit-identical; notes N1-N6 (B6 budget fields understate the moves; the U-basin energy threshold behind the 122/13/2 counts is not recorded (reproduced with E < 2.55e-6); s401 has 95 successes at Lt (93 below 4.7071); checkpoint says 20 clusters where the pool has 21).

Size policy: the raw per-start logs `runs/**/results.jsonl` (26 files, 28.4 MB) are NOT committed (`.gitignore`); their sha256 are listed in `EXCLUDED_LOGS_MANIFEST.json`.

Producer's final summary (verbatim, abridged to the key facts): no packing below U; FROZEN empty; B1-B6: 18 bounded campaigns plus one refinement, ~50,100 starts, ~7.3 CPU-hours; B6 searched directly at Lt = 4.674 < U (27,428 starts, 0 feasible); 29 exact exports all greater than U, best L = 4675530094073/10^12 = U + 4.7e-10.


- **Claim ID / approach family:** no claim. This is an experiment record for B-CONS: structured assemblies, then free local optimisation with adjacency-changing moves.
- **Producer and immutable base commit:** worker cons-assembly. Base checkout 4ea6138 (codex/team-b); HEAD was 682e78d at resume. Policy files were read at ba22bc4. The directory is not committed yet.
- **Status:** heuristic search record, plus exact rational exports of packings that do not improve on U. No candidate is below U.
- **Exact domain:** 17 closed unit squares with free centres and signed angles in [0,L]², touching allowed. The search covered only what the budgets reached, so nothing is excluded.
- **Dependencies:**
  - The master verifier, copied to `inputs/verify_rational_packing.py` from ba22bc4.
  - `inputs/control_packing_at_V.json` and `inputs/reference_U.json`.

## Formulation

**Runner** `assembly.js` (Node v24, floating point, discovery only):
- **Variables:** all 51 (17 centres and 17 signed angles) are free, plus the side L.
- **Penalty:** squared wall violations plus squared negative separating-axis gaps.
- **Optimiser:** analytic gradient and L-BFGS.

**Two modes:**
- **Compress:** continuation in L plus Metropolis basin-hopping on L.
- **Energy:** basin-hopping at a fixed side Lt. A penalty P below 1e-22 counts as feasible; the result is then compressed, SLP-polished and pushed down a ladder.

**Moves** (all can change which squares touch):
- swapAngle: exchange the angles of a tilted square and an axis-parallel one.
- reinsertWorst: remove one of the three most-stressed squares and reinsert it at the best of 300 sampled holes.
- relocate: the same for a random square.
- rotateCluster: rigidly rotate 2–5 nearby squares.
- flipSign: mirror the tilt of a square or of its tilted neighbours.
- swapNeighbours: exchange the centres of two nearby squares, keeping their angles.
- regionReseed: re-randomise a disc.
- jiggle and resampleAngle.
- shake (energy mode only): displace the most-stressed squares and their neighbours.

**Supporting tools:**
- `slp.js`: vertex-level sequential LP polish.
- `catools.py`: independent vertex-based float validation, exact rational export (rational half-angle, rational centres, uniform inflation), distance under the 8 container symmetries and relabelling, and post-hoc clustering.

**Start families.** These only generate the starting layout and are never imposed during optimisation:
- wallcluster: axis-parallel wall rows plus one tilted cluster of k = 1..9 squares.
- stagger: staggered rows.
- twoclusters: two tilted clusters with independent orientations.
- diagband: tilted diagonal band(s).
- gridholes: 4×4 grid minus h cells plus h+1 tilted squares.
- blocks: rigid 2×2, 2×3, 3×3 or 1×3 blocks, or two blocks, rotated as a unit.
- uniform: the control.

**Why structured starts** (`pool/start_structure_stats.json`, 2000 starts per family):

| Start family | Mean axis-parallel squares | Along walls | Mean largest co-oriented tilted group | Starts with group ≥ 5 | Starts with group ≥ 7 |
|---|---|---|---|---|---|
| uniform | 0.72 | 0.11 | 2.97 | 1.6% | 0% |
| structured | 9–14 | 6–11 | 4.4–5.4 | 19–59% | up to 33% |

A "co-oriented group" means tilted squares whose tilts lie within 3° of each other. The structured families supply arrangements that uniform sampling essentially never starts from. Measured at the endpoints, this gave no advantage (see Results).

## Batches

Each process is one campaign; records are in `campaigns/TB-CA-*.json`.

| Batch | Mode and settings | Campaigns (starts) |
|---|---|---|
| B1 | compress | wallcluster s101 (648), wallcluster s102 (653), gridholes s103 (686) |
| B2 | compress + SLP | stagger s201 (826), diagband s202 (773), blocks s203 (743) |
| B3 | compress, identical settings | twoclusters s301 (781), uniform control s302 (744) |
| B3 | energy, Lt 4.69 | wallcluster s303 (3090 starts, 72 successes) |
| B4 | energy, Lt 4.69 | blocks s401 (3073 starts, 93 successes), stagger s402 (4401, 5), uniform s403 (3075, 93) |
| B5 | compress, declared 30° tilt cap | cap30-uniform s501 (847), cap30-blocks s502 (stopped after 67 starts) |
| B5 | energy, SLP-started ladder of 0.0003 × 5 | twoclusters s503 (2277 starts, 72 successes) |
| B5 | refinement | refine s504: 7 distinct non-U basins, up to 6000 moves each, 577 s |
| B6 | energy at Lt = 4.674 below U, log-Metropolis Te 0.3, 300 moves | gridholes s601 (10,268 starts), diagband s602 (8174), uniform s603 (8986); 0 successes |

## Results

**Candidate pool** (`pool/pool_final.json`): 21 clusters from 167 polished inputs. The clustering is post-hoc and was not imposed during search. The distance is the maximum centre distance plus folded angle difference, minimised over symmetries and relabellings; "trim-3" allows three squares to stay unmatched.

| Pool ID | Side (float) | Cluster size | Source / note | E1 distance, trim-3 |
|---|---|---|---|---|
| CA-00 | 4.6755300936046 (U value) | 107 | reached by all 8 families | 0 |
| CA-01 | 4.6755302729 | 1 | E1 core with one square jammed at a 2.69° tilt | 0.001 |
| CA-02 | 4.6756321936 | 1 | — | 0.022 |
| CA-03 | 4.6757016035 | 1 | — | 0.014 |
| CA-04 | 4.6776482950 | 29 | 8 axis-parallel squares plus 8 at about +39.6° | 0.337 |
| CA-05 | 4.6777262562 | 1 | — | 0.336 |
| CA-06 | 4.6782555801 | 1 | — | 0.192 |
| CA-07 | 4.6785748271 | 1 | — | 0.020 |
| CA-08 | 4.6830282847 | 1 | — | 0.192 |
| CA-09 | 4.7071067812 | 11 | 16 axis-parallel squares plus one at 45° | 0.918 |
| CA-10 to CA-20 | 4.7088 to 4.7320 | — | only the uncapped SLP diagnostics of the 30° cap runs | — |

Below 4.70 the pool therefore forms two structural families: E1-like and CA-04-like.

**Exact exports:**
- `exact/final/FP-CA-00..08.exact.json` with matching `.verifier.json` files.
- 20 earlier exports in `exact/`.
- All of them: geometry PASS, comparison "greater", `--require-improvement` exit 1.
- Float residuals of the representatives are at least 0 up to about 1e-15. CA-03 is the exception at 4e-13.

**Attempts below U:**
- 58 ladder stages with target below U: 0 feasible. The smallest overlap energy reached was 1.0e-8.
- B6: the lowest energies were 1.759e-6 (uniform), 1.765e-6 (diagband) and 1.794e-6 (gridholes). The U basin squeezed to 4.674 has 1.82e-6 (`pool/energy_probe_Lt4.674.json`).
- Starts reaching the U-basin energy level: uniform 122, diagband 13, gridholes 2.

## Reproduction

Run everything from `teams/team-b/runs/20260923-01/cons-assembly/`. It needs Python 3.12 (standard library only) and Node v24, and fetches nothing from the network.

- **Control:** `python inputs/verify_rational_packing.py inputs/control_packing_at_V.json` → exit 0. With `--require-improvement` → exit 1.
- **Self-test:** `node assembly.js --selftest`.
- **One campaign:** `node assembly.js --family F --seed S [--mode energy --Lt ...] --time 1500 --out DIR`.
  - The options for each run are in its campaign record under `actual_budget.options`, and in `runs/B6/command_options.txt`.
  - Start i uses the seed `mixSeed(S, i)`. A single start replays with `--start-index i --starts 1`. Bit-identical replays are shown for s303 starts 268, 689, 1168 and 1220; s401 start 374; and s503 starts 18, 717, 1791 and 342.
- **Regenerating records:** the order is listed in `checkpoint.json` under `replay_commands`.
- **Runner identity:** `assembly.js` SHA-256 53b3c020…, `slp.js` 8a27b39a…. Earlier batches have their own snapshots under `runs/B*/`.

## Adversarial checks

- The negative control passes geometry and fails `--require-improvement`.
- All retained configurations were re-validated with independent vertex-based float code, and all exports with the master verifier.
- A B4 bug is fixed and documented: an unguarded SLP step could return an infinite side. It affected 2 starts, which are recorded as a known issue and replayed.
- **Attack first:**
  1. The E1 identification (trimmed matching and rattlers).
  2. The basin identification of B6 states, which rests on float energies and relaxation.
  3. Any use of failure rates as evidence.

## Coverage gained and exact remaining gap

Nothing is excluded, and no lower-bound implication follows.

What the search did establish:
- It reaches E1 again independently, from every family.
- It finds a second structural family at 4.6776483 and above.
- The 30° cap is useless in this budget.

Next falsifiable experiments:
- Non-greedy sub-U acceptance, for example parallel tempering over Lt in [4.674, 4.69].
- Seeds penalised for being close to known basins.
- Starts without wall rows.
- Calibrating the engine on other n before trusting any failure rates.

**Key files** (all under `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\cons-assembly\`):
- `assembly.js`
- `campaigns\TB-CA-B6-subU-uniform-s603.json` (plus the other 18 records in `campaigns\`)
- `pool\pool_final.json`
- `pool\e1_distance_final.json`
- `pool\exact_all_check.json`
- `exact\final\`
- `checkpoint.json`
