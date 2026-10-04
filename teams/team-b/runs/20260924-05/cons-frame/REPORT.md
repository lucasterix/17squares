# REPORT — cons-frame (frame-elimination core census, B-CONS)

Provenance: transcribed by the Team B spawner from the final reply of `cons-frame` (relaunch workflow `wf_825ee237-9f2` (queue revisions 13-16, 2026-09-24)); report `.md` writes are blocked for subagents. The 13 MB float census table is excluded from Git (`EXCLUDED_FILES_MANIFEST.json`).

**cons-frame final reply (B-20260923-004 rev 6, rev14 notes P6)**

**Result:** no packing below U was found. Across all 342 exact decisions there is no exact improvement, and my own exact check agrees with the master verifier in every case. Nothing goes to Team A. Lower-bound implication: none. Label: restricted: frame squares exactly axis and wall-flush; count vectors near E1 unless labelled otherwise; core fold band per stratum; excludes nothing.

- **Step 1, census:** the premise holds under the rule I pre-registered.
  - 6,382 float-feasible structures below 4.70 are classified. For the five lowest levels, the loose-square-aware minimum hitting set has size 1. With all-corner f_max representatives there are 3 vectors (10:B4R4T3L3/c1111, 11:B4R4T4L3/c1111, 9:B4R3T3L3/c1111).
  - Each level is realised exactly as its core plus an exact greedy frame. U is realised in the exact field K; L2 to L5 in rational numbers.
  - One exact failure: L3's export V2a-S971 has exact T-wall capacity 1, while the float census (tolerance 1e-8) reported 2.
- **Step 2, typed controls:** all pass.
  - C1: from E1's core, the exact greedy in K reproduces E1's ten frame squares exactly, with zero slack on every wall. The reference polynomial vanishes at L, so L = U, which is not an improvement.
  - C2 (E1V) and C3 (4.6776483 export): verifier exit 0, and exit 1 with `--require-improvement`.
  - C4 and C5 are numerical checks only, not a rigidity proof. At U+1e-9 the energy is 0; at U−1e-9 it ends at 1.2e-18, above the 1e-20 threshold. C4 is weak: the scaled core itself is already infeasible.
- **Step 3, calibration gate:** pass, on the reading I pre-registered.
  - E1-vector stratum: 32 U hits in 123.0M evaluation-equivalents (26.0 per 1e8).
  - Comparator (the pinned free search, prefix matched to the same budget): 7 hits (5.66 per 1e8).
  - Ratio 4.60 (90% CI 2.23–10.5); 19 hits of the 4.6776483 structure.
  - The 3× advantage is not statistically established. Pooling both strata gives 2.30. Against the full comparator run it is 3.44, and a fresh-seed replication (K1) gives 3.40 (CI 2.42–4.78).
  - The advantage belongs to a search that knows E1's count vector and was tuned on pilot runs. It is not blind search.
  - The fallback was not run.
- **Step 4, bounded census:** 970 starts, 82 CPU-min.
  - E1-independent vectors found only known levels: L5, L3 and 4.68198.
  - The two mid-angle core strata produced nothing below 4.70.
  - New structure N: side 4.696564867, above U, 55 hits. It is an exact rational packing (verifier PASS) and not an improvement.

**Attack first:**
1. The gate reading: the pooled reading fails, the core band and start family were tuned on pilots, and the CI includes values below 3.
2. The retention scope: only repaired and SLP outputs are examined.
3. The owner-map step of the Lemma FE proof.
4. The trimmed novelty metric, which merges L3 into the E1 cluster.

The harness blocked REPORT.md; the full text follows.

---

# REPORT — cons-frame (B-CONS frame-core census; queue B-20260923-004 rev 6, rev14 notes P6)

## Header
- **Worker and run:** cons-frame, run 20260924-05, relaunched after a usage-limit stop; resumed from the checkpoint at step 1.
- **Base:** codex/team-b @70ad794f, no git mutation. All files are uncommitted, in `teams/team-b/runs/20260924-05/cons-frame/`.
- **Status:** heuristic discovery (floats), with exact decisions for every retained record, every stratum best and every novel structure, plus exact controls.
- **Claim:** none, so no claim.json.
- **Headline:** no packing below U. **Lower-bound implication:** NONE.

## (a) Gain versus accepted scopes
None. There is no new bound and no exclusion, and nothing changes WP147, EXT461 (pending), CM9, F15, RC1, H16-R3, H16W105, SI20 or C14. The census premise is an empirical classification of Team B's catalogue, not a frame theorem.

## (b) Remaining gap
147/32 ≤ s_17 ≤ U, with EXT461 (461300/99853) pending. Whether a packing with L < U exists is open. The frame-core search is restricted: exactly axis-parallel, flush frame squares, catalogue count vectors, and core fold bands. It excludes nothing.

## (c) Proposed next decision (recommendation to the master, not policy)
- Keep the frame-core runner as a maintained, low-cost generator. Do not scale it automatically, and keep the independent free route.
- Reopen a larger census only for count vectors or wall words that come from a mechanism, for example an exact frame-capacity deficit analysis. Do not add more catalogue vectors near E1.

## Step 1: zero-CPU census
- **Tool and rule:** `census/census_v1.py` with `lib/frame_geom_v1.py` (sha ae36f26b…). The rule was pre-registered in `census/PREREG_census.json`; the summary is in `census/summary_v1.json`.
- **Scanned:**
  - 11,590 files and 50,463 configurations;
  - 15,224 lie in (4.6, 4.70);
  - 6,382 distinct float-feasible ones kept, 1,774 dropped as infeasible.
- **Rows per level:** U 3,168, L2 605, L3 22, L4 186, L5 56.
- **Loose squares:** handled through the frame capacity G(T) and iterated relocation.
- **Premise HOLDS:**

| Reading | Result |
|---|---|
| Minimum hitting set | size 1: 9:B4R3T3L3/c1111 |
| f_max reading | size 2 |
| All-corner f_max representatives | 3 vectors: U, L3, L4 → 10:B4R4T3L3/c1111; L2 → 11:B4R4T4L3/c1111; L5 → 9:B4R3T3L3/c1111 |

- **Frame and core profiles:**

| Level | Frame + core | Core angles |
|---|---|---|
| U | 10 + 7 | 6 × 39.8°, 1 × 36.6° |
| L2 | 11 + 6 | 5 × 39.63°, plus one loose at 43.5° |
| L3 | 10 + 7 | 40.4° and 36.1° |
| L4 | 10 + 7 | 40.5° to 42.6° |
| L5 | 9 + 8 | 37.0° and 45° |

- **Exact realisations** (files in `controls/`):
  - U in K (C1), E1V at V (C2), L2 from S001 (C3);
  - L3 from S971P, L4 from S005, L5 from S006 (`controls/exact_levels_v2.json`);
  - each is its core plus an exact greedy frame with all corners occupied, checked by my own exact check and the master verifier: geometry PASS, `--require-improvement` exit 1.
- **Finding (exact failure):** the L3 export V2a-S971 fails exactly. Its exact T-wall capacity is 1, while the float census (tolerance 1e-8) reported 2.
- **Public context** (SOURCES.md):
  - Sam Burns' blog describes 4.677648294965133 as 11 axis squares plus 6 at 39.63°. The prompt says "E. Burns"; the author I found is Sam Burns. The description matches C3.
  - jlevy/squares PR #125: cold n = 17 searches end about 2.15e-3 above Bidwell.

## Step 2: typed controls (all pass)
- **Master verifier control:** exit 0, and exit 1 with `--require-improvement`.
- **C1 (field K of rti/kfield.py):**
  - E1's core plus the exact greedy frame reproduces all 10 E1 frame squares exactly;
  - the slack is 0 on every wall;
  - the full configuration is admissible in K;
  - the reference polynomial is exactly 0 at L and L lies in the isolating interval, so L = U and this is not an improvement;
  - the rational master verifier is not used for C1.
- **C2 and C3:** exactly feasible; verifier exit 0, and exit 1 with `--require-improvement`.
- **C4 (weak instance check):** for a rationalised, scaled E1 core, the minus case fails and the plus case passes. The scaled core is itself infeasible at the minus side.
- **C5 (NUMERICAL, not a rigidity proof):** masked L-BFGS started from E1.
  - At U+1e-9: E = 0.
  - At U−1e-9: E_end = 1.2e-18, above the 1e-20 threshold.
  - The energy scales as ΔL².
- **Retention negative controls:** passed for runners v2 and v3 (`control_run/retention_v2`, `control_run/retention_v3`).

## Lemma FE (`LEMMA_FE.tex`; compiles to 3 pages without warnings)
- **Statement:** take L > 2, any core family and a count vector (Γ, m). A frame of exactly axis-parallel, flush squares exists if and only if both hold:
  - no core intrusion meets an occupied corner cell;
  - some owner map for the empty corners lets the leftmost greedy on every wall place m_w unit intervals that avoid the open intrusion intervals.
- **Proof ingredients:** an intrusion lemma, a lemma for adjacent and opposite walls, and greedy optimality on a line.
- **Scope:** a search device only. Every admission is decided on the full 17-square configuration.

## Step 3: calibration gate CAL1
Pre-registered in `campaigns/CAL1/prereg_CAL1.json`.

- **Runner `fe_search_v2.js`:**
  - frame squares have one degree of freedom, along their wall;
  - the core is free, with a fold band of at least 20° (penalty);
  - verbatim cons-free kernel, B1 continuation and basin hopping;
  - Lemma-FE reframe move;
  - verbatim SLP.
- **Pilots:**
  - v1: 0/50 below 4.70 in E1's vector (4.7071 attractor with axis core squares);
  - v2: 7/25 U hits with the feu start family and 1/25 with fei, so feu was chosen;
  - the gate itself uses fresh seeds.
- **Comparator:** the CMP1 records of cons-obst (pinned bytes, same host). Replays of uniform start 0 and grid start 1 are bit-identical.
- **Accounting:** evaluation-equivalents = evaluations + FE overhead + C_SLP · SLP calls, with C_SLP = 9,317 from `tools/bench_v1.js`. SLP is under 0.5% of the budget.

| Arm | Starts | Eval-eq | CPU-s | U hits | L2 hits | U per 1e8 |
|---|---|---|---|---|---|---|
| S_E1 (E1 vector) | 130 | 123.0M | 685 | 32 | 0 | 26.0 |
| S_L2 (L2 vector) | 130 | 88.9M | 450 | 0 | 19 | – |
| CMP1 matched prefix (137 records) | – | 123.7M | 725 | 7 | 8 | 5.66 |
| CMP1 full | 822 | 741.3M | 4,137 | 56 | 39 | 7.55 |

- **G1 (primary):** ratio 4.60; conditional 90% CI [2.23, 10.5], 95% CI [1.99, 12.3]; CPU-time ratio 5.35.
- **G2:** 19 L2 hits.
- **Verdict:** GATE PASS (`calibration/gate_v1.json`).
- **Not gating** (`calibration/gate_addendum_v1.json`):

| Comparison | Ratio | 90% CI |
|---|---|---|
| Pooled S_E1 + S_L2 vs matched comparator | 2.30 | [1.31, 4.17] — would fail |
| S_E1 vs full CMP1 | 3.44 | [2.32, 5.06] |
| K1 (fresh seeds) vs full CMP1 | 3.40 | [2.42, 4.78] |

- **Interpretation:**
  - the 3× advantage is not statistically established; the lower limit is about 2.4×;
  - the advantage belongs to a search that knows E1's count vector and was tuned on the pilots.
- **Pool:** all 32 U hits are E1 (trimmed distance ≤ 0.023).
- **Calibration CPU:** about 28.5 CPU-min, including pilots, bench and replay.
- **Fallback:** not run, because the gate passed.

## Step 4: bounded census CENSUS1
- **Pre-registration and driver:** `campaigns/CENSUS1/prereg_CENSUS1.json`, `census/run_census1.sh`.
- **Budget:** 970 starts, 4,933 CPU-s (82 CPU-min; cap 2 CPU-h), 995M evaluations.

| Stratum | Vector, band | uses_E1_geometry | Starts | Hits | Best |
|---|---|---|---|---|---|
| K1 | 10:B4R4T3L3/c1111, [20,45] | E1 count vector | 200 | U 49, N 23 | U |
| K2 | 11:B4R4T4L3/c1111, [20,45] | no | 150 | L2 20 | L2 |
| K3 | 10:B4R3T3L3/c1011, [20,45] | E1-feasible vector | 150 | U 30, N 14 | U |
| K4 | 9:B4R2T3L2/c0011, [20,45] | no | 150 | L5 34, L3 7 | 4.6785748 |
| K5 | 8:B3R3T3L3/c1111, [20,45] | no | 120 | 4.68198 × 32 (cons-sym S008) | 4.6819799 |
| K6 | E1 vector, [10,34] | vector yes; band excludes E1's angles | 100 | none below 4.70 | 4.7203415 |
| K7 | 8:B3R3T3L3/c1111, [10,34] | no | 100 | none below 4.70 | 4.7365774 |

- **No side below U** in any arm. FROZEN 0, NEAR_U 204.
- **Stuck starts:** 10 K3 starts ended at L = 5.0.
- **New structure N (side 4.696564867):**
  - 55 hits, all in strata with E1's vector (CAL1 S_E1, K1, K3);
  - nearest reference sym-S018, at trimmed distance 0.107;
  - 10 axis squares, 5 at 43.33°, 1 at 37.78°, 1 loose;
  - exact rational packing `exact/CAL1/CAL1_21121111_feu_5101_102_raw_exact.json`, L = 587070608384337/125000000000000, greater than U, verifier PASS;
  - not an improvement.
- **Ledger:** `ledger_v1.json`.

## Exact admission
- **Tools:** `tools/exact_admit_v1.py` (verbatim from cons-obst @e51c611d), driven by `tools/admit_batch_v1.py`.
- **Decisions:** 342 in total.
  - CAL1: 74 NEAR_U plus 20 novel or best records.
  - CENSUS1: 204 NEAR_U plus 44 novel or best records.
- **Result:** 0 errors and 0 exact improvements. My own check and the master verifier agree in all 342.
- **Smallest exact feasible side:** float 4.675530093604555, which compares greater than U.
- **Team A hand-off:** none.

## Attack first
1. **Gate reading.** The per-stratum reading was pre-registered, but the pooled reading fails. The band and start family were tuned on pilots, and the CI includes values below 3.
2. **Retention scope.** Only repaired and SLP outputs are examined; intermediate states are not.
3. **Lemma FE proof.** The owner-map step, and the bookkeeping at unoccupied corners.
4. **Novelty metric.** It merges L3 into the E1 cluster (distance < 0.03), so structures close to E1 can be hidden.
5. **C_SLP.** It was measured on random configurations.

## Deviations
- **Extra control:** the numerical check C5 was added alongside C4, following the rev14 notes.
- **exact_levels_v1 → v2:** v1 failed on V2a-S971; v2 adds fallback exports, and the v1 record is kept as `exact_levels_v1_run1.json`.
- **File name:** the v3 retention-control output keeps the name `retention_control_v2.json`.
- **Budget:** pilot CPU is counted inside the 30-minute calibration cap.
- **Git exclusions proposed** in `MANIFEST.json`: `census_v1.json` (13 MB) and the regenerable `*_exact.json` files.

## Replay
Commands are in `checkpoint.json` → `replay_commands`; file hashes are in `pins.json`.

Files are in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-05\cons-frame\`:
- REPORT.md was blocked, so this text is the report.
- Main files: `fe_search_v2.js`, `fe_search_v3.js`, `LEMMA_FE.tex`, `pins.json`, `ledger_v1.json`, `SOURCES.md`, `MANIFEST.json`, `checkpoint.json`.
- Folders: `census/`, `controls/`, `calibration/`, `campaigns/`, `census1/`, `exact/`.
