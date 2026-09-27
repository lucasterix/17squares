# RESULT p2-s8-kleddamag: independent re-check of Kleddamag v1.1.0 (s17 > 232001/50000)

Directory: `/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S8/s8-kleddamag`. Run on 26.09.2026, 15:36 to about 17:50 MESZ; about 1.4 CPU-h of the 3 CPU-h cap.

**Attribution.** All sites, rules and weights come from Kleddamag/17-squares-certified-bound v1.1.0 (commit 13821dd). Licence: MIT, Copyright (c) 2026 Kleddamag and contributors. The licence text is in `data/KLEDDAMAG_LICENSE` and the provenance in `data/KLEDDAMAG_PROVENANCE.md`.

**Independence.** Their code was not executed, imported or copied. We read it only to learn the data conventions:
- site index = position in the list of sorted distinct D4 images of each point orbit, in order;
- `winning_masks` are bitmasks over image positions, and the threshold is ignored for mask rules;
- receipt `cells` = sum over x-slabs of the number of y-cells in the cover.

## Gate report

replay: M=16978369232, Gamma=998727933, surplus=5629, intervals matched=2048/2048 (minima and cell counts, against the authors' Python, Node and publication receipts), own paths=A on all 2048 + B on 64/64 agreeing (incl. the 16 smallest; +EXTRA_B), neg controls=10/10 tampers rejected by both verifiers (exit 3; positive control exit 0; the "declared minimum too high" control is caught by the path-A sweep), E1 control=pass (sum 11358495095 <= M, ratio 0.669; 17 cores exactly pairwise disjoint; all D4 images charge-equal); frozen 17Gamma/M: 4.65=0.0624, U-0.002=0, U=0; cell probe at U (k=16): median cell min / (M/17)=1.0066 (pooled over 8 intervals x 256 cells).

## Result by deliverable

**(1) Budget.** VERIFIZIERT-EXAKT: two own code paths, integer arithmetic, negative controls.
- Both paths reconstruct M = 16 978 369 232 from the data, equal to `budget_units`.
- Size: 1 116 point orbits, which give 8 876 sites (all point weights 0), and 546 rule orbits with 4 328 images.
- Every rule orbit is exactly one D4 orbit without duplicates: 536 of size 8 and 10 of size 4.
  - Path A checks this as a multiset of (sites, coefficients) or of winning families.
  - Path B checks it as a multiset of minimal winning site sets.
- All 240 winning-family images have pairwise intersecting winning site sets.
- Budget by type:

| Rule type | Images | Budget share (units) |
|---|---|---|
| single-site captures | 2 216 | 8 646 880 660 |
| 2-of-3 | 1 224 | 3 799 348 860 |
| 3-of-5 | 208 | 1 274 273 224 |
| 4-of-7 | 8 | 54 285 144 |
| weighted (2,1,1,1) >= 3 | 432 | 1 114 736 304 |
| 7-site intersecting families | 240 | 2 088 845 040 |

**(2) Geometry.** VERIFIZIERT-EXAKT: both paths use exact rationals, and path B uses a different formula.
- The chain is contiguous from 0 to 207107/500000. The end passes √2 − 1 exactly: b² + 2b − 1 = 309449/250000000000 > 0.
- All 2048 midpoints satisfy t = (a+b)/2.
- All B equal (A − 10⁻¹¹)/gmax exactly. The strict margin A − B·gmax equals 1/10¹¹ for every interval.
- |δ| ≤ π/4 holds at both ends of every interval:
  - path A checks cos δ > 0 and cos δ ≥ |sin δ|;
  - path B checks the half-angle subtraction w = (t−u)/(1+tu) with (|w|+1)² ≤ 2.
- Interval half-widths are 0.0099° to 0.0116°.
- The human arguments (endpoint bound, envelope, D4, cell minimum, budget, compactness) are written out below. Status BEWIESEN.

**(3) Minimum charge.** VERIFIZIERT-EXAKT.
- Path A (Möbius rectangles, exact rank arithmetic, sqrt-decomposition sweep) on all 2048 intervals:
  - Gamma = 998 727 933 at interval 1207 (θ ≈ 27.448°, minimiser at the left wall near (0.670, 1.427));
  - 17·Gamma − M = 5 629;
  - every minimum and every cell count equals the authors' Python receipt, the three Node receipts and the publication replay (2048/2048 each);
  - second smallest: 998 797 422 on intervals 547–561 (θ ≈ 12.6°, interior minimiser near (1.543, 1.548)).
- Path B uses a different algorithm: no Möbius expansion, no range structure, direct Boolean evaluation on every run of the fine site arrangement, and FLINT fmpq geometry. It agrees with path A on 64/64 intervals, including the 16 with the smallest minima (EXTRA_B_SENTENCE).

**(4) Negative controls.** VERIFIZIERT-EXAKT; see `out/controls/controls_report.json`. Both verifiers reject each tamper with exit 3; the unmodified certificate passes both (exit 0).

| Tamper | Why it is rejected |
|---|---|
| weight +1 in orbit 1 (active at the binding minimiser) | budget mismatch: 16978369240 ≠ declared |
| delete point orbit 63 (holds site 504 of rule orbit 1) | site index out of range: the remaining indices shift |
| break one winning intersection (orbit 457) | winning subsets not pairwise intersecting |
| drop one D4 image | orbit not D4-closed; path B also finds the budget mismatch |
| drop one D4 image, budget recomputed | orbit not D4-closed (both paths) |
| remove interval 1207 | chain gap |
| remove the last interval | coverage short of √2 − 1 |
| core not strict (B := A) | core not strictly inside the parent |
| weight +1 with `budget_units` recomputed | 17·declared_min ≤ M+8 |
| `minimum_units` := Gamma + 1 | only a sweep can see it: the path-A sweep of interval 1207 finds 998727933 < declared; path-B static passes by design |

Sensitivity of the weight +1 tamper: M rises by 8, the binding minimum rises by 1 to 998 727 934, and the surplus on that interval becomes 5 638.

**E1 consistency control.** Pass.
- Setup: E1 float poses, rescaled by L/T_U with T_U = 4675530093604551/10¹⁵ ≥ U. Cores are recomputed for the parent side A_U = L/T_U.
- The 17 cores are pairwise disjoint (exact separating-axis test), and all centres lie in their envelopes.
- The charge is equal in all D4 images of each pose (4 or 8 images, which checks D4 invariance on real poses).
- Total charge 11 358 495 095 ≤ M, a ratio of 0.669.
- Per square:
  - tilted block squares: 0.987–1.149 · M/17;
  - square 7: 1.142;
  - edge squares: 0.61–0.78;
  - the four corner squares: **0**. At U the corner cores capture only 2 sites.

**(5) Charge engine for S2 (d).** `src/charge_engine.py`: `load_bundle()`, then `min_charge(bundle, T, intervals | angle_range_deg, box)`.
- Output: exact integers. Tests in `src/test_charge_engine.py` pass (exit 0):
  - receipts reproduced;
  - full box = no box;
  - 2×2 split minimum = envelope minimum;
  - rotation by π gives equal box minima;
  - sub-box monotonicity;
  - an empty box gives None;
  - monotone in T.
- Frozen weights, exact integers. These are not bounds for re-optimised weights (FROZEN).

| T | Gamma_T | 17·Gamma_T/M | intervals with min ≥ M/17 | median interval 17·min/M |
|---|---|---|---|---|
| 4.640020 | 998727933 | 1.00000033 | 2048/2048 | 1.00127 |
| 4.645 | T4645_G | T4645_R | T4645_F | T4645_M |
| 4.65 | 62306664 | 0.0624 | 0/2048 | 0.967 |
| 4.66 | 0 (5 intervals near 0°) | 0 | 0/2048 | 0.935 |
| 4.67 | 0 (11 intervals) | 0 | 0/2048 | 0.909 |
| U − 0.002 | 0 | 0 | 0/2048 | 0.892 |
| U (T_U ≥ U) | 0 | 0 | 0/2048 | 0.891 |

- Where Gamma_T collapses: always at intervals near 0°, with the core in a container corner.
  - At T = 4.64002 the corner core reaches coordinate ≈ 0.994 and captures the sites the certificate places just below that.
  - At T ≥ 4.65 the corner core ends below those sites.
- Cell probe at U (frozen weights, `out/probe_U.jsonl`): 8 intervals (0, 10, 21.6, 30, 36.62, 39.63, 39.8085 and 45°), envelope split into k × k boxes.
  - The minimum over the boxes equals the envelope minimum in 24/24 cases (exactness check).

| k | pooled median box-min / (M/17) | q25 / q75 | fraction of boxes > 1 | max |
|---|---|---|---|---|
| 1 (whole envelope) | 0.87 (intervals ≠ 0°; 0 at 0°) | — | 0 | 0.92 |
| 4 | 0.902 | 0.866 / 0.926 | 0 | 0.953 |
| 8 | 0.946 | 0.913 / 0.980 | 0.148 | 1.123 |
| 16 | 1.0066 | 0.964 / 1.080 | 0.580 | 1.391 |

**(6) What this confirms.**
- Our two own implementations (A on all 2048, B on the 64 + EXTRA intervals) agree with each other and with both of the authors' implementations.
- This is VERIFIZIERT-EXAKT for M, the geometry and Gamma = 998727933 in the sense of the task. For the 1984 intervals outside path B's sample, one independent own implementation (A) agrees with the authors' two.
- Not independent: the mathematical method (the charging argument) is theirs. We checked it in writing below and found no gap.
- There is no formalisation.
- **We may cite 4.640020 as "independently replayed by us"**: own code, exact arithmetic, two own code paths, negative controls, written check of the human steps.

## Written checks of the human steps (BEWIESEN)

**W1 Rescaling.** A packing of 17 unit squares in [0,T]², with T = 232001/50000, scales by L/T (L = 4613/1000) to 17 closed "parents".
- Each parent has side A = L/T = 32950/33143.
- The parents have disjoint interiors and lie in [0,L]².

**W2 D4 reduction.** A square's orientation is φ mod π/2. Let σ(x,y) = (y,x) be the diagonal reflection. For φ ∈ (π/4, π/2), σP has orientation π/2 − φ ∈ (0, π/4).

The charge F(K) = Σ_img w_img·f_img(sites ∩ K) satisfies F(gK) = F(K) for every g ∈ D4:
1. the site set is a union of D4 orbits, by construction;
2. every rule orbit is a D4-invariant multiset of rule functions with equal weights (verified above);
3. the point weights are D4-invariant (all 0).

Then F(gK) = Σ w_img·f_img(gX) = Σ w_img·f_{g⁻¹img}(X) = F(K). So it suffices to treat φ ∈ [0, π/4], and for other parents K_P := σ(K_{σP}).

**W3 Coverage of the fundamental sector.** The chain covers u ∈ [0, b] with b > tan(π/8), so θ = 2·atan u covers [0, π/4].

**W4 Endpoint bound on the whole interval.**
- On [a,b], δ(u) = θ(t) − θ(u) is continuous and monotone. Since t ∈ (a,b), δ(b) < 0 < δ(a).
- The exact endpoint checks give |δ(a)|, |δ(b)| ≤ π/4, hence |δ(u)| ≤ π/4 for every u in the interval.
- g(δ) = cos δ + |sin δ| is even and nondecreasing in |δ| on [0, π/4] (its derivative cos − sin is ≥ 0 there). So g(δ(u)) ≤ gmax, the endpoint maximum.
- The core's half-extent along each parent axis is (B/2)·g ≤ (B/2)·gmax < A/2, with margin 10⁻¹¹. So the closed core lies in the open parent.

**W5 Envelope.** A legal parent with orientation φ ∈ [θ(a), θ(b)] ⊂ [0, π/2) has half-extent e = (A/2)(cos φ + sin φ) in x and y.
- cos φ + sin φ = √2·sin(φ + π/4) is concave on [0, π/2], so e ≥ r = (A/2)·min over u ∈ {a,b} of (c(u) + s(u)).
- The centre therefore lies in [e, L−e]² ⊆ [r, L−r]².

**W6 Cell minimum = closed-envelope minimum.**
- Capture of site p ⟺ the rotated centre lies in the closed square Q_p (side B, centred at p). The capture set is constant on the open cells of the arrangement of the lines u_p ± B/2, v_p ± B/2.
- At a boundary point c₀, capture(c₀) ⊇ capture(σ) for every open cell σ adjacent to c₀.
- All rules are monotone with f(∅) = 0 (checked on all capture patterns of every rule shape), and all weights are ≥ 0. So F(c₀) ≥ F(σ).
- Every point of the closed convex envelope E, which has nonempty interior, has an adjacent open cell that meets int E. Hence min over E of F = min over open cells meeting int E, and each such value is attained in E.
- In a grid that contains the polygon vertices, a cell meets int E iff its y-interval meets the open y-projection of E over its slab. Paths A and B both use exactly this test (B without vertex lines, with explicit kinks and unbounded cells).

**W7 Budget.** The 17 cores are closed, pairwise disjoint and strictly inside the parents, so every site is captured at most once.
- Weighted threshold image (distinct sites, a_j ≥ 1): the firing cores capture disjoint sets, each with coefficient sum ≥ k. So at most ⌊Σa_j/k⌋ cores fire.
- Pairwise intersecting winning family: at most 1 core fires.
- Hence Σ_P F(K_P) ≤ Σ_img w_img·budget_img = M.

**W8 Contradiction and compactness.**
- By W2–W6 and the computation, F(K_P) ≥ Gamma for every parent, so 17·Gamma ≤ M; but 17·Gamma − M = 5629 > 0. So no packing exists at side T.
- A packing at side s ≤ T would also be a packing in [0,T]², so none exists for s ≤ T either.
- The configuration space is compact, and containment and interior-disjointness are closed conditions. So s(17) is attained, and therefore s(17) > T.

## Own bug found and fixed (for the record)

In the first path-A run, the sweep used the number of result slots (1) as its query count. Only the first slab of each envelope was queried.
- This produced 42 too-high minima among the first 674 intervals, while the cell counts all matched.
- Path B and the receipt comparison exposed it within minutes.
- Fixed at 15:53 (`src/engine_a.py`, `nq = q_slab.shape[0]`). The buggy output is kept in `debug/pathA_full_T464002_BUGGY_nq.jsonl`.
- Lesson: receipt matching on cell counts alone would not have caught this; the second code path did.

## Files

| Path | Content |
|---|---|
| `src/cert_a.py`, `src/engine_a.py`, `src/run_a.py`, `src/verify_a.py` | path A: parser, budget, D4, geometry; exact engine; drivers |
| `src/pathb.py` | path B: independent parser, static checks, direct evaluator |
| `src/controls.py` | negative controls |
| `src/e1_control.py` | E1 control |
| `src/geometry_report.py` | budget and geometry report |
| `src/charge_engine.py` + `src/test_charge_engine.py` | S2 (d) engine and its tests |
| `src/probe.py` | cell-resolution probe |
| `src/summarize.py` | builds the summary |
| `out/pathA_full_T464002.jsonl` | per-interval minima, cells and argmin (all 2048) |
| `out/pathB_64.jsonl`, `out/pathB_extra96.jsonl` | path B runs |
| `out/controls/` | tampered certificates and `controls_report.json` |
| `out/e1_control.json` | E1 control |
| `out/geometry_budget_report.json` | budget and geometry |
| `out/tscan_*.jsonl` | frozen-weight T-scan |
| `out/probe_U.jsonl` | cell probe at U |
| `out/argmin_locations.json` | positions of the minimisers |
| `out/summary.json` | summary of all results |
| `MANIFEST.json` | SHA-256 of every file |
| `STATE.md` | log |
