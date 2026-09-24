# REPORT — cons-infl (Gensane–Ryckelynck inflation comparator, B-CONS)

Provenance: transcribed by the Team B spawner from the final reply of `cons-infl` (wave-8 workflow `wf_d3ec02fa-87e` (queue revision 8, 2026-09-24)); report `.md` writes are blocked for subagents. Excluded from Git: raw start logs, smoke runs and regenerable master-verifier outputs (`EXCLUDED_FILES_MANIFEST.json`).

No packing below U was found. The comparator reached the U level from random starts, but it is much less efficient than cons-free at doing so. Every retained or exported record was decided exactly, and all are greater than U. No lower bound is implied.

**Calibration (n = 17):** met.
- Run C1v4 used GR random starts with GR's billiard and WithPerturbations (WP) settings. Start (1703, 323) enters E1's basin, but WP stalls at 4.6756845 with GR's Na = 1000.
- Continuing with a labelled variant (Na = 10000, repeated WP) reaches **4.6755300936075885 = U_float + 3.0e-12** with the GR procedures alone, no SLP. Its exact reconstruction passes the master verifier and compares "greater".
- In stage 2b, a second start (1703, 2110), whose billiard output was only 4.686166, also reaches U.
- So 2 of 9000 random starts reach U. The full chain from that one start replays bit-identically in about a minute.
- **n = 10:** 3.707106845 (3 + 1/√2 = 3.7071067812). **n = 11:** 3.8770835903; GR report 3.87708359…

**Benchmark:** same seeds, families and starts as cons-free B1. The baseline arm replays all 300 committed B1 records bit-identically.
- Baseline: 24/300 starts at the U level, 0.404 CPU-h, about 59 U-level hits per CPU-hour.
- GR on cons-free's start families (full protocol, two-stage, two-stage with Na = 10000): **0** U-level hits in 0.78 CPU-h in total.
- GR with its own random starts: 2 hits in 0.93 CPU-h, about 25–30 times less efficient than the baseline.
- GR reaches more distinct local optima below 4.70 (14 sides per 9000 starts, against 2 in the baseline arm). All lie within trimmed D4+relabelling distance 0.063 of the pooled cons-free / cons-assembly / cons-sym / cons-pt references. **No structure not seen before.**

**Defect found and fixed:** runners v1–v3 kept orientations as unreduced reals.
- Because GR's step size is unbounded, angles reached about 1e10 (up to 4e18). Fine angular moves were then limited to about 1e-6 rad, and the exported angles were off by the same amount.
- v4 keeps angles in [−π/4, π/4] and supersedes the v2 benchmark arms.
- Exact decisions stay sound. Re-deciding the runner records from their raw data, with exact angle reduction, needs dilation of at most 1e-13.

**Retention:** 152 NEAR_U records, 0 FROZEN. All were decided with the master verifier and my own Fraction/Sturm check: PASS and "greater" in every case, and the two comparisons with U always agree. The smallest exact L is U_float + 4.7e-13. There is no `--require-improvement` success, so nothing goes to Team A.

**Attack first:**
1. The ψ/φ maximal-inflation formulas and the feasibility test (mitigated by the raw exact reconstructions).
2. The retention classification.
3. Benchmark fairness: per-start budgets differ in kind, and the GR two-stage arms used more starts and less CPU than the baseline.

**Recommendation:** no more CPU on this family. WP with Na = 10000 is useful as a derivative-free polisher.

**For you:** the harness blocked `REPORT.md`, so the full text is below for saving. The directory holds about 140 MB. `MANIFEST.json` proposes excluding 97 MB of deterministic stage-1 logs, which have compact `starts_summary.jsonl` siblings. That still leaves about 43 MB. You may also want to drop `smoke/` (v1 only) and the scratch files.

Everything is in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-02\cons-infl\` (`gr_infl_v4.js`, `SOURCES.md`, `checkpoint.json`, `MANIFEST.json`, `campaigns\`, `pool\`, `exact\`, `NEAR_U\`, `control_run\`, `tools\`).

---

# REPORT — cons-infl: Gensane–Ryckelynck inflation comparator (B-CONS; B-20260924-007 rev 1, B-20260923-004 rev 2)

## Header
- **Worker:** `cons-infl`. Resumed 2026-09-24 after a usage limit, following the rev-8 notes.
- **Source commit:** `b401b57`; the files are uncommitted.
- **Claim:** none, so no `claim.json`.
- **Status:** heuristic discovery; nothing below U; every retained or exported record decided exactly and greater than U.
- **Lower-bound implication:** NONE.

## Domain and conventions
- **Packing:** 17 closed unit squares `a_i + R(θ_i)[−½,½]²` in `[0,L]²`; centres, orientations and the common side are free.
- **Boundary:** contact allowed; interiors disjoint.
- **Residuals (floats):**
  - wall = min over the 68 vertices of min(x, y, L−x, L−y);
  - pair = min over pairs of the max over the 4 edge normals of max(min B − max A, min A − max B);
  - nonnegative = feasible.
- **Comparison with U:** exact, against the algebraic U of `inputs/reference_U.json`. U_float = 4.675530093604551 (> U) is used only for retention.

## Method (own reimplementation of GR05; see SOURCES.md)
- **Setting:** container `[0,1]²`, common side s, L = 1/s.
- **Maximised quantity:** ω = min(min ψ_ij, min φ_i), where
  - ψ_ij = 2·max(|u_i·d|, |v_i·d|, |u_j·d|, |v_j·d|)/(1+|cos Δ|+|sin Δ|) (separating-axis theorem);
  - φ_i = 2·min(x, 1−x, y, 1−y)/(|cos θ|+|sin θ|).
- **Procedures (GR05 Section 6):**
  - RandomWalking: feasible single-square moves.
  - BilliardOfSquares: eps ×2 on success, ÷2 otherwise.
  - Perturbation: unconstrained moves, then shrink.
  - WithPerturbations (WP): perturb, reinflate, keep if improved.
- **Parameters:** GR's, Billiard(0.1, 1e-8, 1000) and WP(0.1, 1e-12, 1.5, 1000).
  - Position radius eps/2, equal to GR's eps in `[−1,1]²`.
  - Caps: maxRW 4000, maxWP 1500.
  - Two-stage protocol: billiard on many starts, then WP on the best outputs.
- **Labelled variants:** Na = 10000; repeated WP.
- **Runner versions (never edited after use):**

| Version | sha256 | Used in | Change |
|---|---|---|---|
| v1 | ccc6c786…4342 | smoke | — |
| v2 | cd6f8f2b…4d08 | C1, BM1 GR arms | repair margin MU; two-stage protocol |
| v3 | df684ce6…f901 | C1S3, CAL10, CAL11 | `--wpRepeat`, `--sortKey`; bit-identical to v2 by default |
| v4 | b4099783…a57e | BM1v4, C1v4 | **defect fix**, below |

- **The v4 fix:** v1–v3 stored unreduced angles (|θ| about 1e10, up to 4e18). This quantised angular moves to ulp(θ) and made the wrapped `config` export inexact. v4 keeps θ ∈ [−π/4, π/4] via atan2, consistent with GR's θ ∈ R/(π/2)Z.
- **Start families:**
  - `gr`: centres uniform in [0,1]², angles uniform in [0, π/2).
  - cons-free's uniform/grid/insert generators, copied verbatim. For seeds 1101–1103 and k < 150, all 450 initial configurations are bit-IDENTICAL to cons-free's (`tools/check_same_starts_v1.js`).
- **Post-hoc SLP** (`tools/slp_post_v1.js`, the baseline's `slp_polish.js` unchanged): used only to identify the local optimum of outputs below 4.70, in every arm.
- **Retention (CONSTRUCTION_RULES_v2):** checked in the runner at every billiard end, every WP improvement and the final state, and on every SLP output. FROZEN if side < U_float; NEAR_U if side ∈ [U_float, U_float + 1e-6] or a residual ∈ (−1e-9, 0). Files are append-only.

## Controls
- **Master verifier control:** PASS, exit 0; `--require-improvement` exit 1.
- **Retention negative controls:** PASS for v2, v3 and v4.
- **Own exact checker self-test:** PASS. It covers the control, an overlap and a wall violation (the master verifier also says FAIL on both), and compare_U at the interval endpoints and ±1e-15 around U.
- **Baseline replay:** all 300 committed B1 records reproduced bit-identically.
- **Deterministic GR replays:** IDENTICAL, including the chain stage 1 (1703, 323) → stage 2 rank 0 → stage 3 Na 10000.

## Results

**Calibration, n = 17:**
- **C1 (v2):** 9000 billiard starts (0.895 CPU-h), then WP on the top 90 (0.098 CPU-h).
  - Best raw side 4.676327439642 from (1703, 323); SLP takes it to U.
  - 17 outputs go to F1 = 4.6776482949651.
- **C1S3 (v3, continuing from that output):** Na 1000 stalls at 4.676327439641; Na 10000 reaches 4.675530114135166 without SLP.
- **C1v4 (v4, same seeds):**
  - The same start enters E1's basin: billiard 4.6758642, WP 4.6756845.
  - Stage 3 with Na 1000 stalls at 4.6756845194.
  - Stage 3 with Na 10000 gives **4.6755300936075885** (U_float + 3.0e-12). Exact reconstruction: L_exact − U_float = 3.5e-12, PASS, greater.
- **C1v4 stage 2b (Na 10000 on the top 30, 0.372 CPU-h):** 2 reach U, (1703, 323) and (1703, 2110). The rest: 15 F1, 7 at 4.6881034, 3 at 4.68013, 2 at 4.6821, 1 at 4.678597.
- **Verdict:** met by the GR procedures alone from 2 distinct starts out of 9000, with Na = 10000 in the final stage. With Na = 1000 the basin is entered but WP stalls 1.5e-4 above U (8e-4 in v2). All U-level outputs are in E1's structure (d15 ≤ 0.015).

**Calibration, n = 10 and n = 11 (v3):** 3.707106845 for n = 10 (3 + 1/√2 = 3.7071067812); 3.8770835903 for n = 11 (GR05: 3.87708359…).

**Benchmark** (seeds 1101/1102/1103 × uniform/grid/insert; `campaigns/BM1v4/bench_table.json`):

| Arm | Starts | ms/start | CPU-h | Raw best | U-lvl (SLP) | F1 |
|---|---|---|---|---|---|---|
| cons-free baseline, k 0–99 | 300 | 4847 | 0.404 | 4.6755303523 | **24** | 5 |
| GR full v2, same starts | 300 | 4129 | 0.344 | 4.6779473514 | 0 | 2 |
| GR full v4, same starts | 300 | 2784 | 0.232 | 4.6776735317 | 0 | 1 |
| GR two-stage v2: 3000 billiard + WP top 90 | 3000 + 90 | 283 / 2289 | 0.293 | 4.6776644335 | 0 | 10 |
| GR two-stage v4: 3000 billiard + WP top 90 | 3000 + 90 | 165 / 1758 | 0.181 | 4.6776482950 | 0 | 9 |
| v4, WP Na 10000 on top 30 (labelled) | 30 | 28072 | 0.234 | 4.6776482950 | 0 | 9 |

- **U-level hits per CPU-hour:** baseline ≈ 59; GR on the same families 0; GR with its own random starts ≈ 2.1.
- **Median time per start:** baseline 4.4 s; GR full v4 1.9 s; billiard alone 0.15–0.34 s; one WP 1.2–2.7 s (Na 1000) or 25–45 s (Na 10000).
- **Distinct families below 4.70:** baseline 2 (U, F1); GR 14 in C1 and 14 in C1v4, 23 distinct sides in total.
  - Every GR cluster is within d15 ≤ 0.063 of a pooled reference (cons-free, cons-assembly, cons-sym, cons-pt), below the 0.08 "new" threshold.
  - **No new structure.** One raw, unpolished cluster is flagged at 0.081; it polishes to the known 4.6915 family.

**Retention and exact decisions:**
- 152 NEAR_U records (117 from runner WP improvements, 35 from post-hoc SLP) and 0 FROZEN.
- All are decided in `exact/INDEX.json`: 209 decisions including 57 pool representatives.
- The 117 runner records were decided again from raw data with exact angle reduction in `exact/INDEX_v2.json`: 136 decisions, dilation k−1 ≤ 1.0e-13.
- All decisions: master PASS, own PASS, greater than U; the own Sturm comparison agrees with the master's. Minimum exact L = U_float + 4.7e-13.
- No exact L < U, so no hand-off.

## Defects recorded
1. Unreduced angles in v1–v3, fixed in v4. The v2 benchmark arms were handicapped by this and are superseded by the v4 arms. Raw-mode exact decisions remove the export inexactness.
2. Cosmetic: SLP records of WP-stage inputs lack seed and family (the source file and rank identify them), and some logs print `src undefined`.
3. C1's SLP value 4.6915000505 hit the iteration cap and is not a converged optimum.

## Reproduction
- **Controls:**
  - `python inputs/verify_rational_packing.py inputs/control_packing_at_V.json` (PASS; exit 1 with `--require-improvement`);
  - `node gr_infl_v4.js --negative-control --out X`;
  - `python tools/selftest_exact_v1.py`;
  - `node tools/check_same_starts_v1.js --starts 150`.
- **GR-only U chain** (expected `L_final_raw` 4.6755300936075885):
  ```
  node gr_infl_v4.js --n 17 --seed 1703 --family gr --first 323 --starts 1 --protocol billiard --out A
  node gr_infl_v4.js --n 17 --protocol wp --from A/starts.jsonl --topK 1 --wpSeed 1711 --out B
  node gr_infl_v4.js --n 17 --protocol wp --from B/starts.jsonl --sortKey L_final_raw --topK 1 --wpRepeat 20 --Na 10000 --wpSeed 1722 --out C
  ```
- **Exact decision** (expected PASS, greater):
  ```
  python tools/exact_export_v2.py exact/RAW_NEAR_U_C1v4S3_wp_s1722_r0_0024_numeric_raw.json OUT --raw
  python inputs/verify_rational_packing.py OUT_exact.json
  ```
- **Campaign records:** `campaigns/{C1, C1S3, C1v4, BM1, BM1v4, CAL10, CAL11}/campaign.json` and `spec.json`.
- **Large logs:** per `MANIFEST.json`, as above.

## Coverage and remaining gap
- **Coverage:** excludes nothing. The attempted domain: 18 000 billiard runs from GR random starts, 6000 on cons-free's families, 600 full-protocol starts, and the WP stages listed.
- **Finding:** the GR comparator is correct and calibrated, but about 25–30 times less efficient than cons-free at reaching the U level. Its entry into E1's basin is rare. It finds more local optima below 4.70, but all are known.
- **Next step:** stop this family. Keep WP with Na = 10000 as a derivative-free polisher.
- **Attack first:**
  1. The ψ/φ formulas and the feasibility test.
  2. The retention classification.
  3. Benchmark fairness.
