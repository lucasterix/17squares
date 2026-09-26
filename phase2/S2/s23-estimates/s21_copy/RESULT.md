# RESULT p2-s2-engine (plan item S2.1: engine and estimator validation)

Status of everything in this file: **FLOAT pilot** unless a claim says otherwise. The
engine gives no certificate. No tree-size estimate for n = 11 or n = 17 is reported here;
for those n only per-node timings appear.

Directory: `/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S2/s2-engine`.
Attempt 1 ran 13:00–13:51 and was killed by the lead's session limit. Attempt 2 (this one)
ran from 15:10 to about 16:15 CEST on 26 Sep 2026. CPU used: about 1.25 CPU-h of the 6 CPU-h cap.

## Gate report

`validation: estimator=Knuth (uniform child; Chen-SS at equal budget as cross-check), N=10000, median ratio range=[0.892, 1.036] over 33 complete trees (n=5..10, 10..834 598 nodes, R=40 repeats each; SS [0.900, 1.030]), worst quantiles q10=0.713 / q90=1.365, extremes min 0.577 / max 2.227 (all on n10_8x0_2x45_e2_v, relvar 2415); per-node ms n11=0.40 (fail-first) / 0.47 (violated-restricted fail-first) CPU at L=s11-0.002, 4.1/4.3 LP per node; n17=0.37 / 0.51 CPU at L=U-0.002 for E1, 3.7/4.2 LP per node (other n=17 profiles 0.31-0.55; wall about 1.5x CPU under load); wave-1 CPU estimate=5.7 CPU-h (21 configurations x 2 L x R=5 x N=1e4, violated-restricted rule, measured closure overheads; 1.1 CPU-h at R=1; 6.8 CPU-h for the plan's 4 L values; charge-table build not included)`

Validity limit: every ratio above is FLOAT and comes from trees with at most 8.3e5 nodes and exact relvar at most 2.4e3. §3.3 gives the regime in which a wave-1 estimate may count. Outside that regime Knuth underestimates (median 0.6 at relvar/N ≈ 1–10, 0.4 at relvar/N ≈ 10–30), which is the direction that would produce a false GO.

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

| case | profile (deg) | L | s_prof | nodes | status | branch | closed_fbbt | closed_prop | closed_lp | no_child | packing | maxdepth | CPU s | replay mism. | negative control (s+1e-3, fallback s+1e-2) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| n10_8x0_2x45_e2_v | 8x0 + 2x45 | 3.697106781 | 3.707106781187 | 834598 | complete | 340388 | 78694 | 294959 | 425 | 120132 | 0 | 24 | 214.9 | 0 | found True nodes=137375 L=3.708107 overlap=1.3e-15 |
| n10_8x0_2x45_e3_v | 8x0 + 2x45 | 3.706106781 | 3.707106781187 | 816798 | complete | 330087 | 66653 | 289618 | 1204 | 129236 | 0 | 24 | 225.6 | 0 | found True nodes=137375 L=3.708107 overlap=1.3e-15 |
| n5_2x30_e3 | 3x0 + 2x30 | 2.780088913 | 2.781088913246 | 154 | complete | 72 | 1 | 75 | 0 | 6 | 0 | 7 | 0.0 | 0 | found True nodes=28 L=2.782089 overlap=-0.0e+00 |
| n5_2x30_e3_v | 3x0 + 2x30 | 2.780088913 | 2.781088913246 | 187 | complete | 78 | 4 | 100 | 0 | 5 | 0 | 7 | 0.0 | 0 | found True nodes=25 L=2.782089 overlap=-0.0e+00 |
| n5_base_e2 | 4x0 + 1x45 | 2.697106781 | 2.707106781187 | 12 | complete | 5 | 2 | 5 | 0 | 0 | 0 | 3 | 0.3 | 0 | found True nodes=9 L=2.708107 overlap=4.4e-16 |
| n5_base_e3 | 4x0 + 1x45 | 2.706106781 | 2.707106781187 | 12 | complete | 5 | 2 | 5 | 0 | 0 | 0 | 3 | 0.0 | 0 | found True nodes=9 L=2.708107 overlap=4.4e-16 |
| n5_base_e3_v | 4x0 + 1x45 | 2.706106781 | 2.707106781187 | 10 | complete | 4 | 2 | 4 | 0 | 0 | 0 | 2 | 0.3 | 0 | found True nodes=7 L=2.708107 overlap=4.4e-16 |
| n5_mix_e3 | 2x0 + 2x20 + 1x40 | 2.804549064 | 2.805549064046 | 656 | complete | 270 | 23 | 352 | 0 | 11 | 0 | 9 | 0.1 | 0 | found True nodes=9 L=2.806549 overlap=2.2e-16 |
| n5_mix_e3_v | 2x0 + 2x20 + 1x40 | 2.804549064 | 2.805549064046 | 583 | complete | 235 | 21 | 323 | 0 | 4 | 0 | 8 | 0.1 | 0 | found True nodes=9 L=2.806549 overlap=2.2e-16 |
| n6_3x0_3x45_e2 | 3x0 + 3x45 | 3.013689271 | 3.023689270622 | 10279 | complete | 4274 | 981 | 2075 | 0 | 2949 | 0 | 14 | 2.2 | 0 | found True nodes=6169 L=3.024689 overlap=6.7e-16 |
| n6_3x0_3x45_e2_v | 3x0 + 3x45 | 3.013689271 | 3.023689270622 | 1816 | complete | 745 | 80 | 484 | 0 | 507 | 0 | 10 | 0.5 | 0 | found True nodes=902 L=3.024689 overlap=-0.0e+00 |
| n6_3x0_3x45_e3 | 3x0 + 3x45 | 3.022689271 | 3.023689270622 | 11170 | complete | 4638 | 717 | 2303 | 0 | 3512 | 0 | 14 | 2.4 | 0 | found True nodes=6169 L=3.024689 overlap=6.7e-16 |
| n6_3x0_3x45_e3_v | 3x0 + 3x45 | 3.022689271 | 3.023689270622 | 1962 | complete | 816 | 109 | 476 | 0 | 561 | 0 | 10 | 0.5 | 0 | found True nodes=902 L=3.024689 overlap=-0.0e+00 |
| n6_3x0_3x45_e5 | 3x0 + 3x45 | 3.023679271 | 3.023689270622 | 11162 | complete | 4646 | 715 | 2312 | 0 | 3489 | 0 | 14 | 2.4 | 0 | found True nodes=6169 L=3.024689 overlap=6.7e-16 |
| n6_3x0_3x45_e5_v | 3x0 + 3x45 | 3.023679271 | 3.023689270622 | 1968 | complete | 818 | 110 | 479 | 0 | 561 | 0 | 10 | 0.5 | 0 | found True nodes=902 L=3.024689 overlap=-0.0e+00 |
| n6_4x0_2x30_e3 | 4x0 + 2x30 | 2.999000000 | 3.000000000000 | 515 | complete | 249 | 62 | 148 | 0 | 56 | 0 | 10 | 0.1 | 0 | found True nodes=20 L=3.001000 overlap=1.1e-16 |
| n6_4x0_2x30_e3_v | 4x0 + 2x30 | 2.999000000 | 3.000000000000 | 74 | complete | 36 | 8 | 18 | 0 | 12 | 0 | 6 | 0.0 | 0 | found True nodes=19 L=3.001000 overlap=2.2e-16 |
| n6_axis_e2 | 6x0 | 2.990000000 | 3.000000000000 | 14 | complete | 6 | 6 | 2 | 0 | 0 | 0 | 3 | 0.0 | 0 | found True nodes=40 L=3.001000 overlap=-0.0e+00 |
| n6_axis_e2_v | 6x0 | 2.990000000 | 3.000000000000 | 14 | complete | 6 | 6 | 2 | 0 | 0 | 0 | 3 | 0.0 | 0 | found True nodes=32 L=3.001000 overlap=-0.0e+00 |
| n7_4x0_3x30_e2 | 4x0 + 3x30 | 3.137114317 | 3.147114317030 | 99368 | complete | 46087 | 6006 | 24448 | 5 | 22822 | 0 | 19 | 20.8 | 0 | found True nodes=52706 L=3.148114 overlap=2.2e-16 |
| n7_4x0_3x30_e2_v | 4x0 + 3x30 | 3.137114317 | 3.147114317030 | 12549 | complete | 5924 | 1200 | 3734 | 16 | 1675 | 0 | 16 | 2.8 | 0 | found True nodes=1340 L=3.148114 overlap=4.4e-16 |
| n7_4x0_3x30_e3 | 4x0 + 3x30 | 3.146114317 | 3.147114317030 | 108130 | complete | 50945 | 7400 | 26173 | 0 | 23612 | 0 | 20 | 23.2 | 0 | found True nodes=52706 L=3.148114 overlap=2.2e-16 |
| n7_4x0_3x30_e3_v | 4x0 + 3x30 | 3.146114317 | 3.147114317030 | 14190 | complete | 6668 | 1119 | 4558 | 15 | 1830 | 0 | 16 | 3.3 | 0 | found True nodes=1340 L=3.148114 overlap=4.4e-16 |
| n7_4x0_3x30_e5_v | 4x0 + 3x30 | 3.147104317 | 3.147114317030 | 14165 | complete | 6663 | 1126 | 4528 | 24 | 1824 | 0 | 16 | 3.3 | 0 | found True nodes=1340 L=3.148114 overlap=4.4e-16 |
| n7_6x0_1x45_e3 | 6x0 + 1x45 | 3.059660172 | 3.060660171780 | 4513 | complete | 2342 | 650 | 1332 | 0 | 189 | 0 | 18 | 0.7 | 0 | found True nodes=25 L=3.061660 overlap=2.2e-16 |
| n7_6x0_1x45_e3_v | 6x0 + 1x45 | 3.059660172 | 3.060660171780 | 504 | complete | 255 | 49 | 164 | 0 | 36 | 0 | 11 | 0.1 | 0 | found True nodes=23 L=3.061660 overlap=1.1e-16 |
| n7_axis_e2 | 7x0 | 2.990000000 | 3.000000000000 | 14 | complete | 6 | 6 | 2 | 0 | 0 | 0 | 3 | 0.0 | 0 | found True nodes=48 L=3.001000 overlap=1.8e-15 |
| n8_4x0_4x45_e2_v | 4x0 + 4x45 | 3.464873734 | 3.474873734153 | 83225 | INVALID (packing found below s: s was only an upper bound) | 37650 | 4690 | 12319 | 32 | 28533 | 1 | 20 | 28.5 | None | found True nodes=14909 L=3.475874 overlap=4.4e-16 |
| n8_4x0_4x45_e3_v | 4x0 + 4x45 | 3.473873734 | 3.474873734153 | 84967 | INVALID (packing found below s: s was only an upper bound) | 38332 | 5185 | 11578 | 68 | 29803 | 1 | 20 | 29.2 | None | found True nodes=14909 L=3.475874 overlap=4.4e-16 |
| n8_4x0_4x45fix_e2 | 4x0 + 4x45 | 3.404213562 | 3.414213562373 | 1559778 | incomplete (node/time cap) | 711579 | 107352 | 102117 | 3545 | 635185 | 0 | None | 420.1 | None | - |
| n8_4x0_4x45fix_e2_v | 4x0 + 4x45 | 3.404213562 | 3.414213562373 | 55315 | complete | 27449 | 4393 | 5976 | 271 | 17226 | 0 | 19 | 18.7 | 0 | found True nodes=57172 L=3.415214 overlap=6.7e-16 |
| n8_4x0_4x45fix_e3_v | 4x0 + 4x45 | 3.413213562 | 3.414213562373 | 55313 | complete | 27628 | 4119 | 5737 | 392 | 17437 | 0 | 19 | 20.0 | 0 | found True nodes=57172 L=3.415214 overlap=6.7e-16 |
| n8_5x0_3x20_e2 | 5x0 + 3x20 | 3.271712764 | 3.281712764112 | 52258 | INVALID (packing found below s: s was only an upper bound) | 27541 | 7220 | 12927 | 0 | 4569 | 1 | 22 | 9.9 | None | found True nodes=348 L=3.282713 overlap=4.4e-16 |
| n8_5x0_3x20_e3 | 5x0 + 3x20 | 3.280712764 | 3.281712764112 | 57493 | INVALID (packing found below s: s was only an upper bound) | 31981 | 6841 | 11719 | 0 | 6951 | 1 | 23 | 11.8 | None | found True nodes=348 L=3.282713 overlap=4.4e-16 |
| n8_5x0_3x20fix_e2 | 5x0 + 3x20 | 3.218803178 | 3.228803178497 | 298991 | complete | 152057 | 46178 | 76511 | 0 | 24245 | 0 | 24 | 53.1 | 0 | found True nodes=212534 L=3.229803 overlap=8.9e-16 |
| n8_5x0_3x20fix_e2_v | 5x0 + 3x20 | 3.218803178 | 3.228803178497 | 36264 | complete | 17708 | 4734 | 11597 | 0 | 2225 | 0 | 17 | 8.1 | 0 | found True nodes=6733 L=3.229803 overlap=4.4e-16 |
| n8_5x0_3x20fix_e3_v | 5x0 + 3x20 | 3.227803178 | 3.228803178497 | 40249 | complete | 19830 | 4759 | 13335 | 11 | 2314 | 0 | 19 | 9.1 | 0 | found True nodes=6733 L=3.229803 overlap=4.4e-16 |
| n8_axis_e2 | 8x0 | 2.990000000 | 3.000000000000 | 14 | complete | 6 | 6 | 2 | 0 | 0 | 0 | 3 | 0.0 | 0 | found True nodes=1254 L=3.001000 overlap=2.7e-15 |
| n8_rand_e2_v | 1x0 + 1x7.3 + 1x13.1 + 1x21.7 + 1x28.9 + 1x33.3 + 1x39.2 + 1x44 | 3.615626744 | 3.625626744311 | 1500000 | incomplete (node/time cap) | 541816 | 56085 | 500108 | 26 | 401965 | 0 | 25 | 388.0 | None | found False nodes=1500000 L=3.626627 overlap=nan |


Leaf types: `closed_fbbt` (FBBT infeasible), `closed_prop` (a pair with no box-feasible face), `closed_lp` (LP infeasible), `no_child` (no child survived), `packing` (a genuine packing leaf, which must be 0 below s).

## 3. Estimator validation

### 3.1 Protocol
- **Trees:** every complete tree without a packing (33 trees, 10 … 834 598 nodes, n = 5 … 10, both branching rules).
- **Estimators:**
  - Knuth: uniform child, X = 1 + d1 + d1 d2 + …; one estimate is the mean of N dives.
  - SS: Chen's heuristic sampling with types (depth, min(#children, 3)), at the **same node-expansion budget**: probes = N·E[path]/(nodes expanded per probe).
- **Repeats:** R = 40 per N, N ∈ {100, 300, 1000, 3000, 10000}, seeds from SeedSequence. The ratio reported is estimate/exact.
- **Exact single-dive relative variance:** relvar = E[X²]/T² − 1, from the bottom-up recursion (Lemma 2a). The N-dive estimate has relative s.d. √(relvar/N).
- **Integrity:** tree SHA-256 equals the value recorded at build time, and E[X] = T exactly for every tree. Both are integer checks and all passed.

### 3.2 Table (N = 10 000, the wave-1 N)

Columns: relvar is exact; E[path] is the expected number of nodes on one dive; Knuth and SS ratios are estimate/exact over R = 40 repeats; "sample relvar / exact" is the median over repeats of the relvar estimated from the N dives themselves, divided by the exact relvar (the wave-1 regime diagnostic).

| case | rule | n | nodes | relvar | E[path] | Knuth N=1e4 median | q10 | q90 | min | max | Knuth N=1e3 median | SS N=1e4 median | SS q10 | SS q90 | sample relvar / exact (median, N=1e4) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| n5_base_e3_v | viol | 5 | 10 | 0 | 3.0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | - |
| n5_base_e2 | ff | 5 | 12 | 0.139 | 3.2 | 1.000 | 0.996 | 1.003 | 0.988 | 1.005 | 0.997 | 1.000 | 0.997 | 1.003 | 1.00 |
| n5_base_e3 | ff | 5 | 12 | 0.139 | 3.2 | 1.000 | 0.996 | 1.003 | 0.988 | 1.005 | 0.997 | 1.000 | 0.997 | 1.003 | 1.00 |
| n6_axis_e2 | ff | 6 | 14 | 0.163 | 3.3 | 1.000 | 0.995 | 1.005 | 0.992 | 1.009 | 0.999 | 1.000 | 0.997 | 1.002 | 1.00 |
| n6_axis_e2_v | viol | 6 | 14 | 0.163 | 3.3 | 1.000 | 0.995 | 1.005 | 0.992 | 1.009 | 0.999 | 1.000 | 0.997 | 1.002 | 1.00 |
| n7_axis_e2 | ff | 7 | 14 | 0.163 | 3.3 | 1.000 | 0.995 | 1.005 | 0.992 | 1.009 | 0.999 | 1.000 | 0.997 | 1.002 | 1.00 |
| n8_axis_e2 | ff | 8 | 14 | 0.163 | 3.3 | 1.000 | 0.995 | 1.005 | 0.992 | 1.009 | 0.999 | 1.000 | 0.997 | 1.002 | 1.00 |
| n6_4x0_2x30_e3_v | viol | 6 | 74 | 0.652 | 4.8 | 1.000 | 0.992 | 1.010 | 0.988 | 1.014 | 0.997 | 1.000 | 0.989 | 1.014 | 1.00 |
| n5_2x30_e3 | ff | 5 | 154 | 0.874 | 5.9 | 1.001 | 0.988 | 1.011 | 0.979 | 1.024 | 1.001 | 0.999 | 0.992 | 1.012 | 1.00 |
| n5_2x30_e3_v | viol | 5 | 187 | 1.71 | 5.6 | 1.004 | 0.988 | 1.018 | 0.973 | 1.027 | 1.004 | 0.998 | 0.990 | 1.014 | 1.00 |
| n7_6x0_1x45_e3_v | viol | 7 | 504 | 4.91 | 5.9 | 1.002 | 0.979 | 1.021 | 0.944 | 1.038 | 1.005 | 0.999 | 0.988 | 1.013 | 0.99 |
| n6_4x0_2x30_e3 | ff | 6 | 515 | 3.73 | 6.2 | 1.000 | 0.973 | 1.025 | 0.950 | 1.037 | 0.982 | 1.003 | 0.985 | 1.019 | 1.00 |
| n5_mix_e3_v | viol | 5 | 583 | 6.55 | 5.4 | 1.004 | 0.975 | 1.030 | 0.966 | 1.094 | 1.009 | 0.999 | 0.976 | 1.015 | 1.01 |
| n5_mix_e3 | ff | 5 | 656 | 7.21 | 5.5 | 1.005 | 0.969 | 1.037 | 0.924 | 1.067 | 0.978 | 1.002 | 0.979 | 1.026 | 1.01 |
| n6_3x0_3x45_e2_v | viol | 6 | 1816 | 5.28 | 6.4 | 1.005 | 0.978 | 1.029 | 0.958 | 1.074 | 1.006 | 1.004 | 0.981 | 1.026 | 0.98 |
| n6_3x0_3x45_e3_v | viol | 6 | 1962 | 6.24 | 6.4 | 1.008 | 0.968 | 1.031 | 0.933 | 1.044 | 1.000 | 0.999 | 0.972 | 1.024 | 0.95 |
| n6_3x0_3x45_e5_v | viol | 6 | 1968 | 6.43 | 6.4 | 1.001 | 0.977 | 1.035 | 0.946 | 1.064 | 0.993 | 0.996 | 0.972 | 1.027 | 1.01 |
| n7_6x0_1x45_e3 | ff | 7 | 4513 | 53.3 | 6.6 | 0.980 | 0.930 | 1.048 | 0.883 | 1.137 | 0.969 | 0.993 | 0.952 | 1.049 | 0.90 |
| n6_3x0_3x45_e2 | ff | 6 | 10279 | 40 | 7.3 | 1.000 | 0.927 | 1.048 | 0.881 | 1.091 | 0.987 | 0.988 | 0.954 | 1.035 | 0.90 |
| n6_3x0_3x45_e5 | ff | 6 | 11162 | 40.6 | 7.4 | 0.988 | 0.940 | 1.077 | 0.915 | 1.161 | 0.966 | 0.998 | 0.957 | 1.048 | 0.89 |
| n6_3x0_3x45_e3 | ff | 6 | 11170 | 40.7 | 7.4 | 1.003 | 0.933 | 1.084 | 0.881 | 1.194 | 0.930 | 1.008 | 0.961 | 1.033 | 0.92 |
| n7_4x0_3x30_e2_v | viol | 7 | 12549 | 32.3 | 8.5 | 0.991 | 0.941 | 1.073 | 0.884 | 1.115 | 0.975 | 1.004 | 0.963 | 1.048 | 0.89 |
| n7_4x0_3x30_e5_v | viol | 7 | 14165 | 54.9 | 8.4 | 0.973 | 0.920 | 1.080 | 0.870 | 1.219 | 1.020 | 1.008 | 0.947 | 1.058 | 0.61 |
| n7_4x0_3x30_e3_v | viol | 7 | 14190 | 55.3 | 8.4 | 1.005 | 0.946 | 1.081 | 0.896 | 1.190 | 0.917 | 0.994 | 0.956 | 1.047 | 0.60 |
| n8_5x0_3x20fix_e2_v | viol | 8 | 36264 | 56 | 9.8 | 0.989 | 0.908 | 1.092 | 0.838 | 1.378 | 0.959 | 1.005 | 0.945 | 1.052 | 0.79 |
| n8_5x0_3x20fix_e3_v | viol | 8 | 40249 | 65.8 | 9.8 | 0.985 | 0.902 | 1.112 | 0.857 | 1.134 | 0.990 | 0.994 | 0.932 | 1.058 | 0.66 |
| n8_4x0_4x45fix_e3_v | viol | 8 | 55313 | 38.7 | 9.3 | 0.984 | 0.931 | 1.041 | 0.900 | 1.187 | 0.969 | 0.999 | 0.953 | 1.032 | 0.69 |
| n8_4x0_4x45fix_e2_v | viol | 8 | 55315 | 40.7 | 9.3 | 1.036 | 0.937 | 1.101 | 0.903 | 1.178 | 0.936 | 0.989 | 0.957 | 1.060 | 0.78 |
| n7_4x0_3x30_e2 | ff | 7 | 99368 | 812 | 10.7 | 0.935 | 0.775 | 1.342 | 0.711 | 1.804 | 0.745 | 0.983 | 0.858 | 1.195 | 0.36 |
| n7_4x0_3x30_e3 | ff | 7 | 108130 | 630 | 10.8 | 0.929 | 0.746 | 1.319 | 0.654 | 1.667 | 0.866 | 1.030 | 0.826 | 1.251 | 0.33 |
| n8_5x0_3x20fix_e2 | ff | 8 | 298991 | 143 | 12.0 | 0.990 | 0.869 | 1.105 | 0.833 | 1.303 | 0.910 | 0.973 | 0.921 | 1.093 | 0.56 |
| n10_8x0_2x45_e3_v | viol | 10 | 816798 | 2.42e+03 | 9.1 | 0.892 | 0.740 | 1.290 | 0.594 | 1.776 | 0.626 | 0.941 | 0.763 | 1.181 | 0.11 |
| n10_8x0_2x45_e2_v | viol | 10 | 834598 | 2.42e+03 | 9.1 | 0.926 | 0.713 | 1.365 | 0.577 | 2.227 | 0.624 | 0.900 | 0.745 | 1.313 | 0.11 |


### 3.3 The ratio depends on relvar/N (pooled over all trees and all N)

Only trees with at least 100 nodes are used. Each point is one tree at one N, with its R = 40 repeats.

| relvar/N bin | estimator | #(tree,N) points | median of the median ratios | range of median ratios | worst q10 | worst q90 |
|---|---|---|---|---|---|---|
| [0, 0.03) | knuth | 61 | 0.997 | [0.950, 1.036] | 0.812 | 1.270 |
| [0, 0.03) | ss | 61 | 0.998 | [0.964, 1.040] | 0.854 | 1.168 |
| [0.03, 0.1) | knuth | 21 | 0.969 | [0.902, 1.020] | 0.628 | 1.461 |
| [0.03, 0.1) | ss | 21 | 0.990 | [0.936, 1.061] | 0.722 | 1.347 |
| [0.1, 0.3) | knuth | 16 | 0.913 | [0.865, 0.986] | 0.512 | 1.901 |
| [0.1, 0.3) | ss | 16 | 0.948 | [0.879, 1.020] | 0.680 | 1.395 |
| [0.3, 1) | knuth | 16 | 0.831 | [0.738, 0.905] | 0.310 | 2.013 |
| [0.3, 1) | ss | 16 | 0.923 | [0.789, 1.022] | 0.579 | 1.867 |
| [1, 3) | knuth | 5 | 0.626 | [0.624, 0.684] | 0.424 | 2.105 |
| [1, 3) | ss | 5 | 0.809 | [0.706, 0.857] | 0.489 | 1.937 |
| [3, 10) | knuth | 4 | 0.603 | [0.494, 0.634] | 0.277 | 1.847 |
| [3, 10) | ss | 4 | 0.653 | [0.592, 0.706] | 0.362 | 1.271 |
| [10, 30) | knuth | 2 | 0.418 | [0.404, 0.433] | 0.160 | 1.856 |
| [10, 30) | ss | 2 | 0.666 | [0.617, 0.715] | 0.272 | 1.906 |

relvar grows with tree size. The fit log10 relvar = a·log10 T + b over trees with T ≥ 1000 gives failfirst: a = 0.64, b = -0.81 (7 trees); failfirst_viol: a = 0.93, b = -2.33 (12 trees) (FLOAT). Label: VERMUTUNG / FLOAT extrapolation. If this trend continued to 1e10-node trees, relvar would be far above N = 1e4, which is outside the validated regime.

### 3.4 Live end-to-end check (the wave-1 code path, `Engine.dive`, N = 10 000, R = 3)

| tree | exact nodes | exact relvar | live ratios (R = 3, N = 1e4) | live sample relvar | ms/dive (CPU) |
|---|---|---|---|---|---|
| n10_8x0_2x45_e2_v | 834598 | 2.42e+03 | 0.938, 1.069, 0.791 | 554, 284, 393 | 3.12 |
| n8_4x0_4x45fix_e2_v | 55315 | 40.7 | 0.989, 1.081, 0.976 | 21, 40, 48 | 3.93 |
| n7_4x0_3x30_e3_v | 14190 | 55.3 | 0.966, 0.943, 1.012 | 45, 22, 34 | 2.82 |
| n6_3x0_3x45_e3 | 11170 | 40.7 | 0.919, 0.898, 0.951 | 56, 23, 23 | 2.60 |

### 3.5 T3b resolution (the open item from attempt 1)
- The failing T3b configuration (seeds 12 + 7919 r on synthetic tree 1) had all 10 of 10 batch z-scores negative, combined z = −3.50.
- With fresh seeds the estimator shows no bias:
  - 1200 independent 2e4-dive estimates on the 6 synthetic trees give z-scores with mean 0.060 and s.d. 1.045;
  - 40 fresh 10-batch combined tests give mean −0.10 and s.d. 0.92.
- The formula check T3a (exact path enumeration: mean equals size) passes.
- Conclusion: a seed artefact of small consecutive-offset seeds in numba's MT19937, with p ≈ 1e-3 under the null.
- Fix: seeds now come from `numpy.random.SeedSequence` (`estimator.batch_seeds`). All ratios in this file were recomputed with the final code.

### 3.6 Adopted estimator for wave 1
**Adopted: Knuth's estimator (uniform child), N = 10 000 dives per estimate.** On every test tree the typical (median) ratio at N = 1e4 lies within [0.892, 1.036], far inside the factor-3 criterion, so no switch was required (FLOAT).

**Validated bias and spread at N = 1e4** (33 trees, R = 40):
- median ratio 0.892–1.036;
- q10 ≥ 0.713 and q90 ≤ 1.365;
- single-estimate extremes 0.577 and 2.227.

**Why N = 1e4.** Timing does not force a smaller N. At n = 17 a dive costs 5.5–11.5 ms of CPU (§4), so one estimate costs 55–115 s.

**The ratio is governed by relvar/N (§3.3), and relvar grows with tree size.**
- Slope 0.93 in log-log for the violated-restricted rule, 0.64 for the default rule (FLOAT; the extrapolation is VERMUTUNG).
- The n10 trees (8e5 nodes) already have relvar 2.4e3.
- Wave-1 trees are expected to be many orders larger. Their relvar is therefore unknown and possibly ≫ N, and the median estimate would then be biased low.

**Chen's SS at equal node budget.** Medians are the same within noise in the validated regime. SS is more robust at large relvar/N: median of medians 0.81 against Knuth's 0.63 at relvar/N ∈ [1, 3), and 0.67 against 0.42 at [10, 30). A live SS driver is wave-1 work (open item). Recommended as the cross-check at the binding L values.

**Wave-1 protocol, needed for an honest gate:**
1. Base rule `failfirst_viol`. On all 7 paired trees with ≥ 1000 nodes it gives 5.7–9.0× fewer nodes and 2.6–25× smaller relvar than `failfirst`; on the small n = 5 pairs (≤ 656 nodes) the factor is 0.8–1.2×. The per-node cost at n = 17 is 1.4× higher.
2. At L = U − 0.002 and U − 1e-4: R = 5 independent N = 1e4 estimates. Report their mean, min and max, the per-repeat maximum single-dive share, and the sample relvar/N.
3. **No-Go side** (BEWIESEN, Lemma 2b of `s2_engine_lemmas.tex`): |T| > min_r X̄_r / k with probability ≥ 1 − k^{−R}. With R = 5 and k = 2 this is 97 %. The only requirement is that the dives sample the DFS tree, which the replay test checks (0 mismatches on every tree).
4. **Go side** (FLOAT, calibrated on 125 (tree, N) points; see the observable diagnostics below): an estimate ≤ 1e10 counts only if **every** repeat has maximum single-dive share ≤ 0.10 **and** sample relvar/N ≤ 0.03, and max/min over the repeats is ≤ 3.
   - Inside this region the observed median ratio was ≥ 0.89 and q10 ≥ 0.71.
   - For a Go, require an estimate ≤ 0.7·1e10.
   - Otherwise the profile is **undecided by the estimator**, which is not a Go.
   
   Reason: the sample relvar underestimates the exact relvar more as trees grow (median sample/exact 0.9 at relvar ≈ 40, 0.35 at ≈ 700, 0.11 at ≈ 2400). A small observed spread is therefore necessary but not sufficient.

**Observable diagnostics against the outcome** (Knuth, all trees with ≥ 100 nodes, all N):

| filter on the dives themselves | points | min median ratio | worst q10 | worst q90 |
|---|---|---|---|---|
| max single-dive share ≤ 0.05 | 44 | 0.950 | 0.853 | 1.124 |
| max single-dive share ≤ 0.10 | 67 | 0.917 | 0.721 | 1.319 |
| max single-dive share ≤ 0.15 | 88 | 0.745 | 0.564 | 1.901 |
| sample relvar/N ≤ 0.01 | 49 | 0.950 | 0.844 | 1.124 |
| sample relvar/N ≤ 0.03 | 76 | 0.892 | 0.713 | 1.365 |
| sample relvar/N ≤ 0.05 | 92 | 0.745 | 0.564 | 1.901 |


## 4. Timing at n = 11 and n = 17 (per node only; `results/timing.json`, `results/timing_failfirst_viol.json`)

Settings: 300 live dives each, CPU time (`time.process_time`), machine loaded by 6 other agents and the background campaign; wall time ≈ 1.4–1.6× CPU. Profiles and angles are those of §5.

| profile | n | L | rule | ms/node (CPU) | LP solves/node | ms/dive | mean dive length |
|---|---|---|---|---|---|---|---|
| Trump11 | 11 | 3.875084 | failfirst | 0.402 | 4.08 | 7.92 | 19.7 |
| Trump11 | 11 | 3.876984 | failfirst | 0.404 | 4.10 | 8.17 | 20.2 |
| E1 | 17 | 4.673530 | failfirst | 0.370 | 3.66 | 10.33 | 27.9 |
| E1 | 17 | 4.675430 | failfirst | 0.368 | 3.65 | 10.03 | 27.3 |
| Burns | 17 | 4.673530 | failfirst | 0.366 | 3.52 | 9.38 | 25.6 |
| Burns | 17 | 4.675430 | failfirst | 0.367 | 3.52 | 9.39 | 25.6 |
| cross | 17 | 4.673530 | failfirst | 0.314 | 3.14 | 6.29 | 20.0 |
| cross | 17 | 4.675430 | failfirst | 0.316 | 3.14 | 6.33 | 20.0 |
| S007 | 17 | 4.673530 | failfirst | 0.375 | 3.81 | 11.09 | 29.5 |
| S007 | 17 | 4.675430 | failfirst | 0.377 | 3.81 | 11.05 | 29.3 |
| T4 | 17 | 4.673530 | failfirst | 0.317 | 3.17 | 6.35 | 20.1 |
| T4 | 17 | 4.675430 | failfirst | 0.310 | 3.17 | 6.22 | 20.1 |
| Trump11 | 11 | 3.875084 | failfirst_viol | 0.465 | 4.32 | 5.84 | 12.6 |
| Trump11 | 11 | 3.876984 | failfirst_viol | 0.470 | 4.33 | 5.87 | 12.5 |
| E1 | 17 | 4.673530 | failfirst_viol | 0.510 | 4.23 | 9.73 | 19.1 |
| E1 | 17 | 4.675430 | failfirst_viol | 0.520 | 4.22 | 9.90 | 19.0 |
| Burns | 17 | 4.673530 | failfirst_viol | 0.498 | 4.01 | 8.60 | 17.3 |
| Burns | 17 | 4.675430 | failfirst_viol | 0.505 | 4.02 | 8.74 | 17.3 |
| cross | 17 | 4.673530 | failfirst_viol | 0.411 | 3.31 | 5.52 | 13.4 |
| cross | 17 | 4.675430 | failfirst_viol | 0.406 | 3.31 | 5.45 | 13.4 |
| S007 | 17 | 4.673530 | failfirst_viol | 0.551 | 4.48 | 11.49 | 20.8 |
| S007 | 17 | 4.675430 | failfirst_viol | 0.541 | 4.49 | 11.20 | 20.7 |
| T4 | 17 | 4.673530 | failfirst_viol | 0.427 | 3.52 | 6.26 | 14.7 |
| T4 | 17 | 4.675430 | failfirst_viol | 0.424 | 3.52 | 6.22 | 14.7 |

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

Result: **ALL PASS, exit code 0** (`logs/batch4.log`, 8.5 s CPU):
- T1: 20 000 samples, 0 mismatches.
- T2: 30 canonical packings, maximum row violation 6.7e-16.
- T3a: exact enumeration mean equals size on 6 trees.
- T3b: within 4.5 exact standard errors.
- T4: SS unbiased.
- T5: 3 regression counts unchanged (12, 10 279, 656).
- T6a: control packing verified, overlap 6.7e-16.
- T6b: tampered packing rejected, overlap 0.95.
- T7b/c/d/e: variant interfaces behave as specified.
- T7d2: sparse-table query equals the brute-force minimum (2000 random boxes).

Final run after the charge-table fix: `logs/tests_final.log`, exit code 0.

Two more checks on every stored tree:
- integrity: tree SHA-256 equals the value recorded at build time, and E[X] = T exactly;
- determinism: live-vs-stored replay with 30 dives, 0 mismatches.

## 8. What is unfinished

- **Validation scale.** The estimator validation covers trees with ≤ 8.3e5 nodes and relvar ≤ 2.4e3 (n ≤ 10).
  - By design there are no n = 11 or n = 17 validation trees.
  - The relvar trend and its extrapolation are VERMUTUNG.
  - `bigval.py` (n = 11/17 trees far below the optimum) was not run.
- **Incomplete trees:**
  - `n8_rand` (8 distinct angles, both eps): 1.5e6-node cap, and its control did not complete either;
  - `n8_4x0_4x45fix_e2` under the default rule: 1 559 778 nodes at the 420 s cap, and its negative control was not run (batch killed at 15:50, not essential).
- **Live SS.** Only the stored-tree version exists; a live SS driver for wave 1 is still to be written.
- **Variant (b):** `WordClosure` works, but the E1 pocket-type and Burns-word spec data (role cells, word inequalities from the B3/B4 code) are not built.
- **Variant (c):** `BallClosure` uses E1 centred in [0, L]² with C4 images. It must be aligned with LOCAL-E1's anchored chart distance before r = 0.01 can be called proven.
- **Variant (d):** `ChargeTable` has the node test and the pyramid only. The table itself has not been computed (weights, grid, exact or Lipschitz minima). The Kleddamag v1.1.0 download needs the user's approval. The control anchor at 4.640020 is still open.
- **Variant (e):** implemented without the face-direction refinement.
- **Wave-1 CPU estimate:** the variant overheads were measured on dummies for (b) and (d), since the real spec and table do not exist yet. Real closures that fire would shorten dives. The dive lengths at 4.640020 and 4.66 were not measured.
- **Tree counts are not exact certificates.** The node counts are exact integers of a float engine with the tolerances of §1; `failfirst_viol` cold-starts HiGHS at every node for determinism.
- **Attempt-1 error corrected (WIDERLEGT).** The optima 3.2817127641 (5×0+3×20) and 3.4748737342 (4×0+4×45) were wrong: packings were found below them. Corrected values: 3.2288031785 and 3.4142135624 = 2+√2 (FLOAT). The four affected trees are marked INVALID in §2 and are excluded from the validation.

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
