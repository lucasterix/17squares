# REPORT — cons-obst (obstacle-first construction screening, B-CONS)

Provenance: transcribed by the Team B spawner from the final reply of `cons-obst` (wave-10 workflow `wf_eab9377a-ce9` (queue revisions 9-10, 2026-09-24)); report `.md` writes are blocked for subagents. Raw placement/campaign logs excluded from Git (`EXCLUDED_FILES_MANIFEST.json`).

**cons-obst: final reply (queue B-20260923-004 rev 3, queue revision 9)**

**Result:** no configuration below U was found. Two obstacle-first campaigns and a free-pose comparator on a matched budget all ended with nothing below U. Nothing goes to Team A. Lower-bound implication: none.

- **Screen:** 684 obstacle sets were generated and 683 screened.
  - 0 pass the axis-core screen (b = 1).
  - 21 pass with 64/65 cores, 224 with 0.923 cores (target U−1e-4).
  - The b = 1 screen is degenerate below U: E1's own 7-square cluster drops from 10 to 3 as soon as L < U.
- **Placement:** 284 pre-registered sets were placed twice, once with obstacles released (OBST1) and once anchored (OBST2).
  - Below 4.70: 164 and 188. At the U level: 128 and 145.
  - None was feasible at the target side and none ended below U.
- **Free comparator:** the pinned cons-free runner, 822 starts at 740.4M energy evaluations (the two placement runs used 731.7M). 95 below 4.70, 56 at the U level, none below U.
- **Distinct sides below 4.70:** only U and 4.6776483 appear, in every arm. All 25 + 15 pool representatives are within trimmed distance 0.057 of a known structure (E1, or the 4.6776483 family). No new structure.
- **Exact decisions:** 1096 in total (568 FROZEN, 488 NEAR_U, 40 pool representatives).
  - My exact check and the master verifier agree in every case.
  - There is no exact improvement. `--require-improvement` exits 1 for all 568 FROZEN records.
  - The smallest exact feasible side is L_float 4.6755300936045545, which compares greater than U.
- **Comparison with the free route:** the higher hit rate comes only from reusing known geometry. On the E1-independent random family (c), obstacle-first reached 9 U-level hits in 163.6M evaluations (5.5 per 1e8). The comparator reached 7.6 per 1e8. The necessary-condition screen does not predict success: screen-fail controls reached U in 30/60 and 28/60 placements, against 80/203 and 102/203 for the 0.923-only passes.
- **Controls:** all passed. The master-verifier control, the retention negative control, the bit-identical kernel check against cons-free, the exact cross-check of the screen (0 mismatches) and the deterministic replay all behaved as expected.

**Attack first:**
1. The retention scope: search end states at the target side are all retained; intermediate hop states are not examined.
2. The exact dilation lemma and reconstruction in `tools/exact_admit_v1.py`. Re-run the verifier on `exact/*/*_exact.json`.
3. Budget fairness: SLP and screen CPU time are not counted in evaluations, and families a/b reuse E1 or earlier-search geometry.
4. The float screen (`lib/capacity_v1.js`). It affects no claim.

**Recommendation:** spend no more CPU on this formulation and keep the free route. A continuation would need a new mechanism, for example a screen over obstacle neighbourhoods (as in ER6) combined with obstacle sets not derived from known structures.

Files are in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-04\cons-obst\`. The harness blocked REPORT.md; the full text follows.

---

# REPORT — cons-obst (B-CONS obstacle-first construction screening)

## Header
- **Worker and run:** cons-obst, run 20260924-04, wave 10.
- **Queue:** B-20260923-004 rev 3, queue revision 9, master e4cc84d; brief `progress-review-20260924-late/TEAM_B_NEXT.md`.
- **Base:** `codex/team-b` at 130cce63. All files are uncommitted.
- **Claim:** none, so no claim.json.
- **Status:** heuristic discovery (floats), with exact decisions for every retained record and every pool representative.
- **External sources:** none, so no SOURCES.md. The method is the master's centre-capacity route (NEW_ROUTES, read, not re-audited) plus Team B code, copied with attribution and hash:
  - cons-free kernel and runner @1908b1a;
  - cons-pt `ptcore_v2` @d40d7d57;
  - `er6_lib.py`, used read-only in the cross-check.
- **Headline:** no packing below U. **Lower-bound implication:** NONE. A screen failure excludes nothing.

## Domain and conventions
- **Packing:** 17 closed unit squares `c_i + R(θ_i)[−½,½]²` in `[0,L]²`. Boundary contact is allowed; interiors must be disjoint.
- **Residuals (floats):**
  - wall = min over the 68 vertices of min(x, y, L−x, L−y);
  - pair = min over pairs of the max over the 4 edge normals of max(min B − max A, min A − max B);
  - nonnegative = feasible.
- **U:** U_float = 4.675530093604551 is used for retention and statistics only. Exact comparisons use the algebraic U of `inputs/reference_U.json`.

## Controls
- **Master verifier** (`inputs/` = `ba22bc4` copies, sha256 f81c4eab…904a, 5442c892…fa47, 80517f41…dc70):
  - control geometry PASS, exit 0;
  - `--require-improvement` exit 1 (`control_run/`).
- **Retention negative control** (`control_run/retention_control_v1.json`), all OK:
  - U−1e-12 → FROZEN;
  - U+5e-7 → NEAR_U;
  - U+2e-6 → not retained;
  - residual −5e-10 → NEAR_U.
- **Kernel** `lib/core_v1.js` (n-generic cons-free formulas plus a tether):
  - energy and gradient bit-identical to cons-free on 200 random configurations;
  - finite-difference relative error 3.5e-9 with the tether (`smoke/smoke_core_v1.txt`).
- **Screen positive control:** the seven tilted squares of E1V at V give a flow bound of 10 at b = 1, 64/65 and 0.923. That equals the 10 actual axis squares and matches the master's value. The empty container gives 16.
- **Exact cross-check of the screen** (`screen/crosscheck_capacity_v1.json`): 28 sets × 3 phases × 2 directions of strip sums against `er6_lib.sweep_projection` (Fractions). 0 mismatches.
- **Replay** (`smoke/replay_check_v1.json`): bit-identical for OBST2 a0156 and c0582, and for comparator insert #81.

## 1. Obstacle sets (`gen_obstacles_v1.js`, sha bf503c50…)
Every random choice uses `makeRng(seed, index)`. The rules are in the file header and in each record's `rule` field.

- **(a) E1's tilted cluster**, S = {0,3,4,5,7,8,13}:
  - a1: all 99 subsets of size 3–7;
  - a2: 54 in-place mirror, rotation and transpose images, clamped or corner-snapped (including leave-one-out subsets);
  - a3: 24 wall shifts;
  - a4: 30 jittered subsets (0.08, 2°);
  - a5: 10 sets of the full cluster plus one tilted square.
- **(b) Tilted parts** (fold > 5°) of the cons-pt `refs_v1` structures with L ≤ 4.70, excluding E1 and every structure within 0.08 of it:
  - b1: 95 sets;
  - b2: 136 random leave-one-out sets;
  - b3: 68 jittered sets.
- **(c) Stratified random tilted groups:** 168 strata = k ∈ 3..8 × seven 5° angle strata in [10°,45°] × {common angle, two angles} × {corner, wall}.
  - Each group is a polyomino on a rotated lattice with row shear.

Each set was repaired at the target side by an obstacle-only L-BFGS. One set (c0624) failed and was not screened.

## 2. Capacity screen (`screen_v1.js` + `lib/capacity_v1.js`, float, conservative erosion 1e-9)
- **Available centres:** E_b = [½, L−½]² minus the union of int(O + [−b/2, b/2]²).
- **Bounds:** half-open strips of width b in both directions, 8 phases each; the greedy ν_b per strip; the bipartite flow over all 64 phase pairs.
- **Pass rule:** flow_min ≥ 17−k.
- **Core sides:** b = 1 (axis squares), 64/65 (tilt ≤ 1/64 rad), 0.923 (tilt ≤ 5°).

Passes at U−1e-4 (683 screened sets):

| Family | Sets | b = 1 | b = 64/65 | b = 0.923 |
|---|---|---|---|---|
| All | 683 | 0 | 21 | 224 |
| a | 217 | 0 | 3 | 80 |
| b | 299 | 0 | 18 | 100 |
| c | 167 | 0 | 0 | 44 |

At U−1e-3 the numbers are the same except b = 64/65, which drops to 20.

**Finding (probe `screen/probe_e1_capacity_v1.json`):** E1's own cluster, with centres scaled by L/U, has b = 1 flow bound 10 for every L ≥ U. It drops to 3 for every L from U−1e-6 to U−1e-3, while 64/65 and 0.923 stay at 10. With obstacles fixed, the axis-core screen below U effectively tests rigidity. It passes nothing, so it is useless as a discovery gate.

## 3. Placement (pre-registered in `place/jobs_v1.json`)
- **Arms:**
  - P1: all 21 sets passing at 64/65;
  - P2: all 203 sets passing at 0.923 only;
  - P0 (screen-fail controls): every 7th of the 459 sets failing at 0.923, 60 in total.
- **Procedure:** start at L_t = U−1e-4; the 17−k squares are placed on available points (b = 1) greedily, then:
  - phase A: obstacles tethered (w = 1e-2), 60 hops moving the free squares only;
  - phase B: 200 hops;
  - ascent;
  - cons-free descent (≤ 1000 minimisations);
  - polish;
  - verbatim cons-free SLP (300 iterations) below 4.72.
- **Variants:**
  - OBST1 = `place_v1.js` (sha 0d9d69c4…): obstacles free in phase B.
  - OBST2 = `place_v2.js` (sha a7c121ed…): obstacles tethered and unmoved by moves in phase B and the ascent. It uses the same seeds `makeRng(4501, id)`, so the two runs are paired.

Results ("U" = |L − U_float| ≤ 1e-9):

| Group | OBST1 <4.70 | OBST1 U | OBST2 <4.70 | OBST2 U |
|---|---|---|---|---|
| All 284 | 164 | 128 | 188 | 145 |
| P1 (21) | 21 | 18 | 21 | 15 |
| P2 (203) | 104 | 80 | 126 | 102 |
| P0 control (60) | 39 | 30 | 41 | 28 |
| Family a (100) | 43 | 38 | 59 | 52 |
| Family b (128) | 116 | 87 | 121 | 87 |
| Family c (56) | 5 | 3 | 8 | 6 |

- **Feasible at L_t:** 0 in both runs.
- **Below U:** 0 in both runs.
- **Best side:** the U level in every family.
- **Distinct sides below 4.70** (rounded to 1e-7): {4.6755301, 4.6776483} only.
- **Obstacle arrangement kept** (assignment cost ≤ 0.15; `tools/summarize_v1.py`): 26 placements in OBST1 and 56 in OBST2, of which 20 and 38 reached U. Mostly these are E1 subsets regrowing E1.
- **Screen margin:** sets with surplus capacity (+1 at 0.923, mostly k = 3) did worst: 9 of 52 below 4.70 in OBST1.
- **Cost:** OBST1 329.2M evaluations, 150,039 minimisations, 2006 CPU-s. OBST2 402.5M, 186,626, 2472 CPU-s. The screen took 146 CPU-s.

## 4. Free comparator CMP1
- **Runner:** `comparator/cons_free_search.js` and `slp_polish.js`, verbatim from 1908b1a (sha bd7db178…, 6ed31667…). B1 settings (cont, v1, L0 4.90), SLP below 4.70.
- **Seeds:** 4601 uniform, 4602 grid, 4603 insert.
- **Budget rule** (fixed before the run, `campaigns/CMP1/pins.json`): N = ⌈731.7M / (3 × 893,014)⌉ = 274 starts per family. The prefix of 123 starts per family matches OBST1 alone.

| Arm | Evaluations | CPU-s | <4.70 | U level | U per 1e8 evaluations |
|---|---|---|---|---|---|
| OBST1 | 329.2M | 2006 | 164 | 128 | 38.9 |
| OBST2 | 402.5M | 2472 | 188 | 145 | 36.0 |
| Family c only, OBST1+OBST2 | 163.6M | 953 | 13 | 9 | 5.5 |
| CMP1 full (822 starts) | 740.4M | 4137 | 95 | 56 | 7.6 |
| CMP1 prefix matched to OBST1 | 332.1M | 1886 | 44 | 27 | 8.1 |

- Neither arm went below U.
- The obstacle-first advantage comes from families a and b, which reuse E1 or earlier-search geometry (`uses_E1_geometry` = yes).
- Post-hoc retention of comparator outputs: 120 NEAR_U, 0 FROZEN.

## 5. Pool (`tools/pool_v1.js`, post-hoc, trimmed D4 + relabelling distance of cons-pt `ptcore_v2`)
- **OBST:** 25 representatives, clustered at 0.03.
  - 239 members in E1's cluster (d(E1) = 0.003) and 34 in the asm-CA-02 cluster (0.009).
  - The rest are 4.6776483 variants, nearest the free-F1/F2 references at 0.013–0.051.
- **CMP1:** 15 representatives, all within 0.057 of a reference.
- No new structure.

## 6. Exact admission (`tools/exact_admit_v1.py`, sha e64ca624…; `exact/INDEX.json`)
- **Reconstruction:** rational half-angle t with denominator ≤ 1e15, then (1−t²)/(1+t²) and 2t/(1+t²); decimals rounded to denominator ≤ 1e15.
- **Dilation:** by k ≥ max(1, (1+m)/(1+g), (½+m)/(½+w)) with m = 1e-13, followed by an exact recomputation.
- **Own check:** SAT on all 136 pairs; Sturm comparison against the algebraic U.
- **Master verifier:** geometry, plus `--require-improvement` for every FROZEN record and every rational side below U.

Outcomes:
- **FROZEN (568 phase-B end states at U−1e-4):** the raw reconstruction is infeasible in all 568 (own check and verifier FAIL). The dilated versions are feasible and greater than U. `--require-improvement` exits 1 for both versions.
- **NEAR_U (488):**
  - 361 raw reconstructions are feasible and greater than U;
  - 127 raw reconstructions have a tiny overlap; the 482 dilated reconstructions are all feasible and greater than U;
  - 6 had enough margin and needed no dilation.
- **Pool (40):** 37 raw feasible and greater than U; 3 feasible and greater than U after dilation.
- **Overall:** my check and the master verifier agree in all 1096 decisions. There is no exact improvement. The smallest exact feasible side is L_float 4.6755300936045545 (CMP1 insert #81 and a0156), greater than U.
- The regenerable `*_exact.json` files (9.7 MB) are proposed for exclusion from Git in `MANIFEST.json`.

## Deviations
1. **Retention scope:** every phase-B end state at L_t < U is retained, whatever its residuals, so FROZEN holds 568 non-packings, each decided exactly. Intermediate hop states are not examined.
2. **`gen_obstacles_v1`:** the overlap test was fixed (the first generation produced no a5 sets) before screening. The sets file is pinned (f30f2bfc…).
3. **`pool_v1.js`:** the runner-name test was fixed after its first run, which had silently skipped the OBST2 records. Both pools were regenerated with the final version.
4. **`run_exact_batch_v1.sh`:** the first attempt failed on Windows backslash paths before writing any decision. Fixed with forward slashes and `read -r`.
5. **Drift metric:** the per-index `obstacle_max_centre_drift` in the placement records is not a structure measure. The assignment-based "kept" metric is used instead.
6. **Budget matching:** evaluations are counted inside L-BFGS in both runners. SLP, the screen and generation are excluded and reported as CPU time.
7. **Screen inputs:** the core sides are valid inclusions (64/65 ≤ 1/(cos(1/64) + sin(1/64)) and 0.923 ≤ 1/(cos 5° + sin 5°)), but the screen is floating point. It is a discovery gate only.

## Attempted domain and remaining gap
- **Attempted:** 683 repaired sets of k = 3..8 tilted obstacles at L_t = U−1e-4; the screen also ran at U−1e-3. 284 sets were placed under two procedures, and the free comparator ran 822 starts.
- **Gap:** this excludes nothing. Obstacle-first placement does not reach any basin that free search misses.

## Replay
All commands are listed in `checkpoint.json` → `replay_commands`. Campaign records: `campaigns/{OBST1,OBST2,CMP1}/campaign.json`, with pins and specs alongside. Summaries: `place/summary_obst12_v1.json` and `campaigns/CMP1/stats_v1.json`.
