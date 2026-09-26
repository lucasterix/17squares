# RESULT p2-s2-engine (plan item S2.1: engine and estimator validation)

Status of everything in this file: **FLOAT pilot** unless a claim says otherwise. The
engine gives no certificate. No tree-size estimate for n = 11 or n = 17 is reported here;
for those n only per-node timings appear.

Directory: `/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine`.
Attempt 1 ran 13:00–13:51 and was killed by the lead's session limit. Attempt 2 (this one)
ran from 15:10 to about 16:15 CEST on 26 Sep 2026. CPU used: about {{CPUH}} CPU-h of the 6 CPU-h cap.

## Gate report

{{GATE}}

## 1. Engine (`engine.py`)

**Formulation (as specified).**
- Variables: the centres c_i = (x_i, y_i). Angles are fixed.
- Container: r_i ≤ x_i, y_i ≤ L − r_i, with r_i = (|cos a_i| + |sin a_i|)/2.
- Each pair (i < j): Δ = c_j − c_i must avoid the open Minkowski difference.
  - For different classes this is an octagon: faces are the 4 normals of each square, offset h = (1 + ω(a_i − a_j))/2, with ω(x) = |cos x| + |sin x| (octagon lemma, B4).
  - For equal classes (a_i ≡ a_j mod 90°) it is a square: 4 normals, h = 1.
  - Test T1 checks the face data against polygon clipping (20 000 random pairs, 0 mismatches).
- A node fixes one face for some pairs, stored as LP rows n·Δ ≥ h.

**Node test.**
1. FBBT box propagation over all rows.
2. Classification of undecided pairs on the box range of Δ:
   - 0 feasible faces: the node closes (`closed_prop`);
   - exactly 1: that face is forced (propagation in the sense of B4 Thm 3.4, no branching);
   - a face valid on the whole box: the pair is implied and needs no row.
3. HiGHS LP: simplex, presolve off, 1 thread, feasibility tolerances 1e-9.
4. If the LP point violates no undecided pair (depth ≤ TOL_PACK = 1e-7), the leaf is a **packing**, and `verify_packing` re-checks it with a separate vertex-SAT code path.

Documented tolerances: a face counts as feasible when UB ≥ h − 1e-7 (conservative); a pair counts as implied when LB ≥ h − 1e-9.

**Branching.**
- `failfirst` (default): the undecided, non-implied pair with the fewest box-feasible faces. Ties go to the largest penetration depth at the box centre, then the smallest index.
- `failfirst_viol` (recommended for wave 1): the same rule restricted to pairs violated at the LP vertex, ties by largest violation there. The LP is cold-started at every node, so the vertex is deterministic and the rule is replay-safe.
- Children: the faces of the chosen pair that are box-feasible **and** pass child FBBT plus child LP. If no child survives, the node closes (`no_feasible_child`).

**Deviation from the task text.** "Fewest LP-feasible faces" is implemented as "fewest FBBT-box-feasible faces". This is a superset, and it is cheap. Checking all 8 faces of all undecided pairs by LP would cost up to about 8·136 LPs per node at n = 17. Faces are LP-checked only for the chosen pair. The exact LP box (`box='lp'`, 4n LPs per node) is available, but costs 10–20× more (§4).

**Symmetry breaking (S1–S3).** Proof: `s2_engine_lemmas.tex/.pdf`, Lemma 1 (BEWIESEN). Check: test T2 (FLOAT).
- (S1) Inside every angle class, x is non-decreasing in label order. Hence Δ_x ≥ 0 for same-class pairs i < j, which the box test uses.
- (S2) The centroid of the designated class K* (smallest class, ties by first label) lies in the closed lower-left quadrant about (L/2, L/2).
- (S3) Only if the angle multiset is mirror-symmetric mod 90° and the K* angle is 0° or 45°: Σ_{K*} x ≤ Σ_{K*} y.

Validity: rotate by k·90° about the centre (angles are unchanged mod 90°), reflect in the diagonal if (S3) applies (a ↦ −a maps classes onto classes of equal size), then relabel inside classes.

**Estimator side.**
- `Engine.dive` is the live Knuth dive.
- `estimator.py` holds the stored-tree Knuth and SS (Chen) samplers, `exact_moments` (bottom-up E[X], E[X²]) and `batch_seeds` (SeedSequence).
- Stored-tree sampling equals live sampling in distribution: every complete tree passes the live-vs-stored replay with 0 mismatches (30 dives each), and the live end-to-end check is in §3.4.

## 2. Exact trees for n = 5, 6, 7, 8 (and 10)

All trees come from a complete DFS with `store=True` (parent array, outcome per node). Node counts are exact integers of the deterministic float engine, so their label is FLOAT. Each profile's optimum s_prof has its source in the table note.
- For all-axis n = 6, 7, 8, s = 3 is exact.
- For n5_base, s5 = 2 + 1/√2 is exact.
- For n10_8x0_2x45, s = s10 = 3 + 1/√2 (Stromquist), and the optimal packing has exactly this profile.
- Other profiles: float optimum from `profile_optimum` (DFS to the first packing, LP polish, repeat). The last DFS at s − 1e-6 must be complete.

Corrections to attempt 1:
- The first n = 8 tilted profiles had wrong optima: 5×0+3×20 was stuck in a tolerance loop, 4×0+4×45 was only an upper bound. The DFS at s − 1e-2 and s − 1e-3 found verified packings (overlap ≤ 6.7e-16). The trees marked INVALID below were therefore replaced.
- Corrected optima: 4×0+4×45 has s = 3.414213562373095, which is 2+√2 to 1e-15 (FLOAT). 5×0+3×20 has s = 3.2288031784966913 (FLOAT). In both cases the final DFS at s − 1e-6 is complete (55 249 and 40 399 nodes).

Negative controls: at s + 1e-3 every complete case found a packing that `verify_packing` accepts (overlap ≤ 2.7e-15). The tampered-packing control T6b is rejected. `n8_rand` (8 distinct angles) is incomplete at the 1.5e6-node cap, and so is its control; it is not used.

{{TREETABLE}}

Leaf types: `closed_fbbt` (FBBT infeasible), `closed_prop` (a pair with no box-feasible face), `closed_lp` (LP infeasible), `no_child` (no child survived), `packing` (a genuine packing leaf, which must be 0 below s).

## 3. Estimator validation

### 3.1 Protocol
- **Trees:** every complete tree without a packing ({{NTREES}} trees, 10 … {{TMAX}} nodes, n = 5 … 10, both branching rules).
- **Estimators:**
  - Knuth: uniform child, X = 1 + d1 + d1 d2 + …; one estimate is the mean of N dives.
  - SS: Chen's heuristic sampling with types (depth, min(#children, 3)), at the **same node-expansion budget**: probes = N·E[path]/(nodes expanded per probe).
- **Repeats:** R = 40 per N, N ∈ {100, 300, 1000, 3000, 10000}, seeds from SeedSequence. The ratio reported is estimate/exact.
- **Exact single-dive relative variance:** relvar = E[X²]/T² − 1, from the bottom-up recursion (Lemma 2a). The N-dive estimate has relative s.d. √(relvar/N).
- **Integrity:** tree SHA-256 equals the value recorded at build time, and E[X] = T exactly for every tree. Both are integer checks and all passed.

### 3.2 Table (N = 10 000, the wave-1 N)

{{VALTABLE}}

### 3.3 The ratio depends on relvar/N (pooled over all trees and all N)

{{CURVE}}

relvar grows with tree size. The fit log10 relvar = a·log10 T + b over trees with T ≥ 1000 gives {{TREND}} (FLOAT). Label: VERMUTUNG / FLOAT extrapolation. If this trend continued to 1e10-node trees, relvar would be far above N = 1e4, which is outside the validated regime.

### 3.4 Live end-to-end check (the wave-1 code path, `Engine.dive`, N = 10 000, R = 3)

{{LIVE}}

### 3.5 T3b resolution (the open item from attempt 1)
- The failing T3b configuration (seeds 12 + 7919 r on synthetic tree 1) had all 10 of 10 batch z-scores negative, combined z = −3.50.
- With fresh seeds the estimator shows no bias:
  - 1200 independent 2e4-dive estimates on the 6 synthetic trees give z-scores with mean 0.060 and s.d. 1.045;
  - 40 fresh 10-batch combined tests give mean −0.10 and s.d. 0.92.
- The formula check T3a (exact path enumeration: mean equals size) passes.
- Conclusion: a seed artefact of small consecutive-offset seeds in numba's MT19937, with p ≈ 1e-3 under the null.
- Fix: seeds now come from `numpy.random.SeedSequence` (`estimator.batch_seeds`). All ratios in this file were recomputed with the final code.

### 3.6 Adopted estimator for wave 1
{{ADOPT}}

## 4. Timing at n = 11 and n = 17 (per node only; `results/timing.json`, `results/timing_failfirst_viol.json`)

Settings: 300 live dives each, CPU time (`time.process_time`), machine loaded by 6 other agents and the background campaign; wall time ≈ 1.4–1.6× CPU. Profiles and angles are those of §5.

| profile | n | L | rule | ms/node (CPU) | LP solves/node | ms/dive | mean dive length |
|---|---|---|---|---|---|---|---|
{{TIMING}}

- ALERT check: none of the 6 060 n = 17 dives ended in a packing leaf. Per rule that is 5 profiles × 2 L × 300 dives with the FBBT box plus 30 E1 dives with the LP box, at L = U − 0.002 and U − 1e-4. So no candidate below U appeared and there is no ALERT (FLOAT).
- With the exact LP box (`box='lp'`): Trump11 costs 4.2–4.5 ms/node (50–52 LP/node) and E1 7.1–7.2 ms/node (78–79 LP/node).
- For comparison, jlevy's n = 11 run (T-035/T-036) needed about 98 core-h for about 1.5e8 cells, i.e. about 2.3 ms per cell. The nodes of that run and of this engine are different objects, so this is a cost-per-node comparison only.

## 5. Wave-1 profiles (`profiles.json`, built by `profiles.py`)

Normal form: every angle is folded to (−45°, 45°]; the whole profile is fixed up to the global mirror a ↦ −a. Each anchor is the profile's own float optimum: the catalogue configuration, snapped to the profile angles and LP-polished (min L with the face assignment of maximal slack), then re-checked by `verify_packing`.

| profile | angle multiset (deg, signed, normal form) | source | own float optimum (anchor) |
|---|---|---|---|
| E1 | 10 × 0; 6 × −39.8049589797678 (= θ0 − 90°, θ0 = 50.1950410202322); 1 × +36.62378638344659 (θ7) | `phase1/shared/e1_exact.json` (t0, W polynomial; mpmath 40 digits); the rattler 9 is axis-parallel (catalogue has 2.667°, snapped) | 4.675530093604549 (basins_all.json[0]; overlap 3.8e-15) |
| Burns | 11 × 0; 6 × +39.63188122755317 | basins_all.json[1] and catalogue entries L = 4.6776483 | 4.677648294965133 (overlap 8.9e-16) |
| cross 4+1/√2 | 16 × 0; 1 × 45 | construction (12 frame squares + s(5) pattern); basins_all.json[99] | 4.707106781186546 (= 4+1/√2 to 2e-15) |
| S007 | 9 × 0; 6 × +41.92759036707054; 1 × +37.40982849298279; 1 × +21.6009612978844 | basins_all.json[7] (L = 4.68168951856181) | 4.68168951856181 (overlap 2.2e-15) |
| T4 (optional, ≤ 5 large tilts) | 13 × 0; 2 × +34.32040850610312; 2 × −34.32040850610312 | basins_all.json[155] (best entry with exactly 4 tilts > 25°) | 4.7285812997054375 |
| Trump11 (n = 11 calibration) | 6 × 0; 5 × −40.1819372903297 | phase1/C/runs/cal11*_w0.jsonl seed 200007 | 3.877083590022815 |

Signs: E1's block and square 7 have **opposite** signs in the normal form. This follows from the anchor's labels, which reproduce L = U to 2e-15 only with these signs.

## 6. Design of the wave-1 variants (b)–(e) (`variants.py`, tested by T7)

All closures plug into `Engine.closers`. They are called after propagation and before the node LP, and their outcome is `closed_variant`. Every test uses the node's FBBT box. For each square the centre box [lo_x, hi_x] × [lo_y, hi_y] is a valid outer bound of the LP region's projection. An optional exact LP box costs 4 LPs per square and could be used at shallow depth only. Wave 1 runs at L ∈ {U − 0.002, U − 1e-4}; the plan v2.1 also has 4.640020 and 4.66.

- **(b) Word closure (`WordClosure`).**
  - A type 𝒯 consists of:
    - role → class maps;
    - positional role cells (boxes);
    - word inequalities n·(c_l − c_k) ≥ h on role pairs, i.e. the type's open cells for the centre differences.
  - The node closes if a class-respecting role assignment exists (bipartite matching of boxes into role cells; one witness suffices) and every word inequality holds on the whole box (lower bound of n·Δ over the box ≥ h). Then the node region lies inside 𝒯, and the theorem closes it at L < U:
    - B3 pocket theorem (L ≥ U, equality only for the E1 family);
    - Burns word theorem (L ≥ L_B > U).
  - Applies to the E1 and Burns profiles only.
  - Data builder (wave-1 work): the E1 spec comes from B3's type definition:
    - axis frame 1, 6, 12, 14, 15, 16, 10 (automatic at fixed angles);
    - tight chain 6-corner | 3 | 8 | 0 | 14-corner;
    - struts 13, 4, 5 and sliders 15, 10;
    - pocket 7 wedged by 1, 15, 10, 8;
    - band hypothesis P7a as a positional cell.
    
    The Burns spec comes from the B4 F-words.
- **(c) Ball closure, hypothetical for r > 0.01 (`BallClosure`).**
  - The node closes if, for some C4 image of E1 (centred in [0, L]²; the mirror image belongs to the mirrored profile and is not needed at a fixed profile) and some class-respecting matching of the 13 core roles, every matched box lies in [t_k − r, t_k + r]².
  - Radii: r ∈ {0.01, 0.03, 0.05}. Only r = 0.01 is covered by LOCAL-E1, and only after matching LOCAL-E1's anchoring convention (open item). E1 profile only.
- **(d) Static charge table (`ChargeTable`).**
  - Precomputation, once per (weight set, profile class):
    - frozen weights, in the order of plan v2.1: Kleddamag v1.1.0 (download only after approval), R052-style, or the reoptimised point weights in `work/probe-profile-charging`;
    - T_a[cell] = min over centres in the cell of charge(Q(c, a)) at L = U, on a grid of side g (e.g. 1/200);
    - the fixed stage-0 angle is the angle window.
  - Node test:
    - m_i = min of T_{a_i} over the grid cells that meet square i's box. This is a 2-D sparse-table query with overlapping dyadic square blocks. Test T7d2 checks it against the brute-force minimum (2000 random boxes, 0 mismatches).
    - The node closes iff Σ_i m_i > M.
    - Fix in attempt 2: the attempt-1 code scanned the full cell range and cost 7.25× per node; the sparse-table query costs 1.39×.
  - M is the certificate budget: the total capacity of the weight system. Each weight point lies in the interior of at most one square, and boundary points are counted by the certificate's closed-boundary rule.
  - Embedding: [0, L]² is placed centred inside [0, U]², so D4 symmetry is kept.
  - Control anchor: with the native v1.1.0 weights at L = 4.640020, the root must close (17 Γ_min − M = 5629 > 0).
  - Cost: 17 lookups per node, no LP.
- **(e) Chain-first (`chain_pairs`, `Engine(branch='chainfirst', chain_order=...)`).**
  - The block-class pairs (stack/block links; 15 for E1) come first, then block ↔ axis-class pairs (60). Fail-first applies inside this priority list while any listed pair is undecided with ≥ 2 feasible faces, then plain fail-first.
  - The wave-1 refinement orders by "can form a chain along the dominant block direction": pairs whose box-feasible faces include a normal ±(cos θ_b, sin θ_b) or ±(−sin θ_b, cos θ_b) go first.
  - Measured against fail-first through the estimate ratio at equal N.

**Wave-1 CPU estimate** (`wave1_cpu.py`, `results/wave1_cpu_estimate.json`; FLOAT planning numbers).
- Configurations per L: 21 in total.
  - (a) 5 profiles;
  - (b) E1 and Burns;
  - (c) E1 × 3 radii;
  - (d) 5 profiles;
  - (e) 5 profiles;
  - plus the Trump11 calibration.
- Cost per estimate: N = 1e4 dives × measured ms/dive (worse of the two L values) × a **measured** per-dive closure overhead (`overhead.py`, `results/variant_overhead.json`; E1 at U − 0.002, 200 dives):
  - (b) 1.30, measured on a worst-case dummy spec with 17 full-container roles and 24 inequalities that never closes;
  - (c) 1.08 at r = 0.05;
  - (d) 1.39, measured on a dummy 900 × 900 table per class with M = ∞, using the sparse-table query;
  - (e) 1.18 per node but shorter dives (0.84 per dive), counted as 1.0.
- Totals with the violated-restricted rule:
  - 2 L values, R = 1: **1.13 CPU-h**;
  - 2 L values, R = 5 repeats (recommended at the binding L): **5.7 CPU-h**;
  - the plan's 4 L values (R = 5 at U − 0.002 and U − 1e-4, R = 1 at 4.640020 and 4.66): **6.8 CPU-h**.
  
  With the default rule these become 1.19 / 6.0 / 7.2 CPU-h.
- Not included: building the charge table (d) and the (b) spec data. The S2.3 cap is ≤ 29 CPU-h.

## 7. Tests (`test_engine.py`; exit code 0 iff all pass; log in `logs/batch4.log`)

- T1: octagon/square faces against polygon clipping.
- T2: symmetry rows valid on the canonical forms of random packings.
- T3a: Knuth formula (exact enumeration).
- T3b: Knuth sampling mean within 4.5 exact standard errors (SeedSequence seeds).
- T4: SS sampling mean.
- T5: regression node counts.
- T6a/b: negative control finds a verified packing; a tampered packing is rejected.
- T7: variant interfaces (b), (c), (d), (e).

Result: {{TESTS}}

## 8. What is unfinished

{{UNFINISHED}}

## 9. Files

- Code:
  - `engine.py` (engine);
  - `estimator.py` (Knuth, SS, exact moments, seeds);
  - `validate.py` (tree build, replay, controls, first-pass ratios);
  - `revalidate.py` (final table);
  - `livecheck.py` (live end-to-end check);
  - `timing.py` (per-node timing);
  - `profiles.py` → `profiles.json` (wave-1 profiles);
  - `variants.py` (variants b–e);
  - `wave1_cpu.py` (CPU estimate);
  - `overhead.py` (measured closure overheads, `results/variant_overhead.json`);
  - `assemble_result.py` (builds `RESULT.md` from `RESULT_template.md` and `result_text.json`);
  - `cases.py`, `batch3.py`, `run_batch2.sh`, `run_batch4.sh`, `make_tables.py`, `make_manifest.py`;
  - `test_engine.py`.
- Proofs: `s2_engine_lemmas.tex`, `s2_engine_lemmas.pdf`.
- Data:
  - `trees/*.npz` (parent and outcome arrays of every tree);
  - `results/*.json`, `results/validation_table.{json,md}`, `results/exact_trees.md`, `results/livecheck.json`, `results/timing*.json`, `results/opt_*.json`, `results/wave1_cpu_estimate.json`.
- Logs: `logs/*.log`; the final test run is `logs/tests_final.log`.
- Frozen copies of the code at the batch-1 launch: `frozen/`.
- SHA-256 of every file: `MANIFEST.json`.
