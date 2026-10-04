# REPORT — fd2 (FD_2 falsification gate for the r = 2 free-disk rung)

Provenance: transcribed by the Team B spawner from the final reply of `fd2` (relaunch workflow `wf_825ee237-9f2` (queue revisions 13-16, 2026-09-24)); report `.md` writes are blocked for subagents.

**fd2 final reply (worker fd2, run 20260924-05, B-20260924-008 rev 2, rev14 P4)**

The FD_2 falsification gate found no witness at either width. This null result is not evidence for FD_2. A power calibration showed that the same search cannot find the known FD_6 witness unless it is started from E1V, so the null is weak.

- **m = 2 at w = 21/20:** no witness in 328 starts. The budget was 8.18e7 counted L-BFGS iterations (at most 250,000 per start, soft cap; maximum reached 255,041). 306 starts reached a feasible configuration at L = V.
- **m = 2 at w = 127/125:** no witness in 328 starts, 8.20e7 iterations, 309 feasible starts.
- **Best free-disk radius at L = V (floats, discovery only):** 0.4777212653 at 21/20 and 0.4777209400 at 127/125. Both equal the "cross" value (V−4)/√2 = 0.4777213414 to within 4e-7: sixteen near-axis squares with one row gap and one column gap meeting at the disk. No start in any campaign exceeded that value. In the best configurations both free squares are axis-parallel. When both free squares are genuinely tilted (about 27.4°), the best radius is 0.46386.
- **Continuing in L at radius 1/2:** from the best m = 2 configurations the smallest L reached is 4.70711, i.e. 4 + 1/√2; from the tilted ones it is 4.72024. This matches the m = 0 and m = 1 controls (4.70711).

**Controls (same pipeline and budget)**
- **E1V, exact:** passes. E1V minus each of its 7 tilted squares, with that square's inscribed disk, is accepted exactly as an FD_6 witness at L = V for w in {21/20, 127/125, 5479/5000}. It is rejected as an FD_5 witness because only 10 squares are narrow (11 needed).
- **Full pipeline at m = 6:** passes. All 32 starts seeded from E1V reach radius ≥ 1/2 at V, and the search → polish → rationalise → exact-check chain accepts `exact/ctrl_fd6_e1v0_exact.json`.
- **m = 0 (w = 5479/5000) and m = 1 (w = 21/20):** no hits in 328 starts each (best radius 0.4777213 and 0.4777212). Nothing contradicts the accepted H16-R3 or H16W105.
- **m = 6 without E1V seeding (search-power calibration):** 296 starts, 0 hits, best 0.4777211, although an exact FD_6 witness exists. The search families cannot reach E1-type tilted clusters. The m = 2 null says nothing about mechanisms of that kind.
- **GDEF-ENDPOINT-01:** checked exactly with tan(t/2) = 1/100: v = ell(w)/2 = 98000599/200040002, v − (c−s)/2 = s(1−c) > 0, and the open chord there is exactly 1. A tilted square resting in a window of width exactly 1 between two axis squares is accepted as a contact (gap exactly 0) and rejected after any 1e-9 narrowing or lowering. Corrected wording for t > 0: chord ≥ 1 iff |v| ≤ ell(w)/2, and chord > 1 iff |v| < ell(w)/2.
- **Other checks:** the H16W witnesses A, B, C are valid square-plus-disk configurations but correctly not FD instances. The exact checker rejects each 1e-9 mutation. My checker reproduces Team A's minimum gaps on their five pack16 packings (0.015184, 0.109591, 0.002035, 0.002035, 0.002000). Re-running one start (C-m2a wA 24) gives an identical record.

**Handed to the r = 2 pilot:** exact near-miss 14+2 configurations in `exact/MANIFEST.json`. Each is 16 unit squares at L = V with an exactly certified open disk of radius r_x < 1/2. They are relaxation objects, not FD_2 witnesses and not 17-square packings.

| File | w | r_x | Free-square tilts |
|---|---|---|---|
| `nm_m2a_wA24` | 21/20 | 0.477718315 | both axis-parallel |
| `nm_m2a_grid24` | 21/20 | 0.477719175 | 34.5° and 0° |
| `nm_m2a_grid21` | 21/20 | 0.463855609 | ±27.4° |
| `nm_m2b_wA10` | 127/125 | 0.477720689 | both axis-parallel |
| `nm_m2b_grid20` | 127/125 | 0.463850353 | ±27.4° |

**Assessment**
- (a) Gain over accepted scopes: none. There is no theorem; the exact controls agree with H16-R3, H16W105 and E1V.
- (b) Remaining gap: FD_2(w) is completely open at both widths.
- (c) Proposed decision: the gate is passed only in the weak sense that no cheap counterexample exists. Because the m = 6 calibration failed, any r = 2 certificate pilot must itself carry exact controls against tilted clusters. I propose no automatic escalation: no m = 3–5 runs and no larger budget.

**Attack first:** the no-E1V m = 6 calibration (it exposes how weak the search is), then the exact acceptance chain in `fd_exact.py`.

Report `.md` writes are blocked for subagents, so the full report follows.

---

# REPORT — fd2: FD_2 falsification gate (B-20260924-008 rev 2; FD-LADDER limited to m = 2)

- **Claim ID / family:** no claim. This is an experiment gate in B-CM9X (the free-disk ladder).
- **Producer and base:** worker fd2, branch codex/team-b (HEAD ab8daa0); origin/main 833d690; origin/codex/team-a f70406c. Launched by the Team B spawner on 2026-09-24; relaunch notes rev14 (P4).
- **Status:** heuristic. The float searches found nothing, and a null is not evidence for FD_2. All exact controls and exports were re-checked by the producer only; the non-author exact replay check is pending.
- **Domain:**
  - L ≤ V = 11689/2500.
  - Closed unit squares, pairwise disjoint interiors, contact allowed.
  - Fourteen squares of width |cos θ| + |sin θ| ≤ w, and two squares Z1, Z2 of any orientation.
  - One open disk of radius 1/2 contained in [0,L]² and missing all interiors.
  - Widths tested: w = 21/20 and w = 127/125.
- **Statement under test:** FD_2(w) says no such configuration exists. FD_0(5479/5000) (= H16-R3) and FD_1(21/20) (= H16W105) are master-accepted. E1V minus a tilted square refutes FD_6.
- **Pinned inputs** (`inputs/MANIFEST.json`):
  - `e1v.json`: sha256 80517f416215e07ae4202a28d53c9fdbb0f3e6d27ebf00de9d059d82ddbddc70.
  - Team A `pack16/*.json`, taken from f70406c (last commit touching them: cbf9cf18).
  - H16W witnesses A, B, C from `teams/team-b/runs/20260923-01/h16w/controls/`.

## Experiment gate

`gate.json` was written before any computation. In summary:

- **Target:** the statement FD_2(w) above; try to falsify it with an exact relaxation witness.
- **Purpose:** a cheap gate before any r = 2 GRID-DEFICIT pilot. If FD_2(127/125) were true, then τ₄ > t(127/125) ≈ 0.9242° > 1/64 rad, which would empty C14. E1 is untouched either way.
- **Added information:** m ≥ 2 had never been tested.
- **Controls:** C-E1V (exact), C-FD6-float, C-m0, C-m1, C-GDEF-ENDPOINT-01, C-witnesses, C-mutation.
- **Pilot limit:**
  - Five campaigns of 328 starts each: pack16 40, wA 32, wB 32, wC 32, grid 48, cross 32, diag 32, e1v 32, random 48.
  - Per start: at most 250,000 L-BFGS iterations, 10 basin hops, 3000 iterations per relaxation, 80 continuation steps, 2 shakes.
  - Fixed seeds; at most 3 processes; no wall-clock budgets.
- **Stop rules:** a control hit stops everything; no automatic escalation.
- **Success:** an exact witness, or a stated null with near-miss exports.
- **Scale decision and reopening:** see the last section.

Deviations, all disclosed:
- Engineering smoke tests were run in the scratchpad before the campaigns. They are not campaign data.
- Two repairs were made before the campaigns, after the smoke tests showed many starts failing to reach L = V: (1) an early exit from relaxations that make too little progress, and (2) a fallback feasibility step that grows the square half-side at L = V, with up to 4 repair perturbations.
- The "random" family alternates unstructured starts (even indices) with row-structured random starts (odd indices).
- The C-m6 no-E1V run was paused to give its process slot to C-m2a. Its incomplete wB and wC family files were deleted and rerun from scratch; this is logged in `C-m6.log`.
- The `lneed` and `polish` modes were added after launch. The code paths used by the search are unchanged, and the determinism replay confirms this.

## Proof or certified construction

No FD_2 witness was found, so there is nothing to certify for m = 2.

The acceptance chain is exact (`fd_exact.py`, Fractions only, explicit raises):
- Rotations are rational: cos = (1−t²)/(1+t²), sin = 2t/(1+t²).
- **Containment:** a square lies in [0,L]² iff its bounding box of half-width (|c| + |s|)/2 does.
- **Disjoint interiors:** checked by weak separation along one of the four edge normals. This is exact because P − Q is a polygon whose edge normals are the ±normals of P and Q, and 0 ∉ int(P − Q) iff one of its facet inequalities is violated or tight at 0.
- **Disk vs square:** the open disk misses int Q iff dist(p, Q)² ≥ r², computed in the square's orthonormal frame.
- **Disk containment:** p ∈ [r, L−r]².
- **FD_m(w) witness test:** 16 squares, one disk with r ≥ 1/2, L ≤ V, and #{width ≤ w} ≥ 16 − m. The "largest narrow width" is the (16−m)-th smallest width.
- **Narrow tilts:** `narrow_tan_ok` requires |t| ≤ 41/100 and width(t) ≤ w, which is equivalent to |t| ≤ t_w, because width is increasing in |t| on [0, √2 − 1].

## Reproduction

D = teams/team-b/runs/20260924-05/fd2. Run from the repository root with stdlib Python, never `-O`.

- `python -B D/fd_exact.py controls` → `FD2 EXACT CONTROLS PASS`.
- `python -B D/fd_exact.py check D/exact/<name>_exact.json` → the verdict line. The control file gives an FD_6(21/20) WITNESS; the five `nm_*` files give "NOT an FD_2 witness: disk radius … < 1/2".
- **Discovery (floats), deterministic:**
  - `cd D/discovery && bash run_campaign.sh <cid> <m> <w> [families]`
  - Campaign ids: C-m0 = (0, 5479/5000), C-m1 = (1, 21/20), C-m2a = (2, 21/20), C-m2b = (2, 127/125), C-m6 = (6, 21/20).
  - The runs write plain `.jsonl`; the stored records are gzipped as `D/campaign/*.jsonl.gz`.
  - `python -B D/discovery/summarize.py <cid> D/campaign/<cid>_*.jsonl.gz`.
- **Export chain:**
  - `extract.py` → `node fd_search.js polish 2 <w> <float.json> 1e-7 <r_best − 3e-6> <polished.json>` → `python -B fd_rationalise.py <polished.json> 2 <w> auto <exact.json>`.
  - For the FD_6 control: `polish 6 21/20 … 5e-7 0.5000005` and `rationalise … half`.
- **Continue in L:** `node fd_search.js lneed <m> <w> <float.json> 1 0 <out.json>`.
- **Gradient check:** `node fd_search.js gradcheck 2 21/20 x 0 0 x` → relative error 1e-9.
- **Hashes:** `fd_search.js` b2ee2053…0a87, `fd_exact.py` 17c9dec1…dfc4, `fd_rationalise.py` 6d81f9fc…c9c9. Node v24.15.0, Python 3.12.10.

## Results (discovery floats unless marked exact)

| Campaign | m | w | Starts | Feasible at V | Hits (r ≥ 1/2 at V) | Best r at V |
|---|---|---|---|---|---|---|
| C-m0 | 0 | 5479/5000 | 328 | 327 | 0 | 0.4777213055 |
| C-m1 | 1 | 21/20 | 328 | 322 | 0 | 0.4777212140 |
| C-m2a | 2 | 21/20 | 328 | 306 | 0 | 0.4777212653 |
| C-m2b | 2 | 127/125 | 328 | 309 | 0 | 0.4777209400 |
| C-m6, no E1V seeding | 6 | 21/20 | 296 | 274 | 0 | 0.4777211370 |
| C-m6, e1v family | 6 | 21/20 | 32 | 32 | 32 | 0.5880 |

- The cross value (V−4)/√2 = 0.4777213414. No start in any campaign exceeded it by more than 1e-9.
- Total budget used: 4.026e8 iterations over 1640 starts.
- Most starts without a feasible configuration at V come from starts that put free squares at grid junctions or force E1V squares to be narrow. Their compression jams at 4 + 1/√2.
- For m = 2, the best configurations with both free squares tilted have r = 0.46386 at 21/20 and 0.46385 at 127/125.
- Continuing in L at radius 1/2 reaches 4.70711 from the best configurations of every campaign and 4.72024 from the tilted ones.

## Adversarial checks

- **Producer controls:** C-E1V (7/7 accepted as FD_6, 7/7 rejected as FD_5), C-FD6-float, C-m0/C-m1 null, C-GDEF-ENDPOINT-01, C-witnesses, C-mutation, the Team A pack16 cross-check, and the determinism replay.
- **Pending:** a non-author exact replay of `exact/*.json`.
- **Weak points:**
  - Search power: the no-E1V m = 6 calibration fails, so the float families cannot find E1-type clusters.
  - Thin or sliver witnesses may be missed.
  - Radius maximisation stays at the cross value, so the tilted-cluster region of configuration space is essentially unexplored.

## Coverage gained and exact remaining gap

- **Gained:** nothing. No exclusion and no exact obstruction; the controls agree with WP147, EXT461, CM9, F15, H16-R3, H16W105, SI20 and scoped C14.
- **Remaining gap:** FD_2(w) is open at both widths. With this search, the ladder remains uncharted between m = 2 and m = 6.
- **Proposed next decision:**
  - Treat the gate as passed only in the weak sense that no cheap counterexample exists.
  - Before any r = 2 pilot, give it exact controls against tilted clusters: the exported near misses plus E1V-derived configurations.
  - No m = 3–5 runs, no larger budget, no 8-D cover, no implied k = 7 coverage.
- **Reopening condition:** a new start mechanism (a structural way for two free squares to open a disk-sized hole below 4 + 1/√2), or a search that passes the no-E1V m = 6 calibration.

Files are in C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-05\fd2:
- gate.json
- checkpoint.json
- result.json
- fd_exact.py
- fd_rationalise.py
- inputs\MANIFEST.json
- discovery\fd_search.js
- discovery\run_campaign.sh
- discovery\summarize.py
- discovery\extract.py
- campaign\*_summary.json
- campaign\*.jsonl.gz
- campaign\lneed\
- exact\MANIFEST.json
- exact\*_exact.json
