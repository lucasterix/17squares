# REPORT — cons-lpx (B-CONS)

Provenance: transcribed by the Team B spawner from the final reply of `cons-lpx` (wave-5 workflow `wf_eb7965eb-8f4` (queue revision 4, 2026-09-23/24)); report `.md` writes are blocked for subagents. Raw per-start logs excluded from Git: see `EXCLUDED_FILES_MANIFEST.json`.

**cons-lpx final reply (B-20260923-004, resumed at queue revision 4)**

No exact packing with L < U was found. Nothing was frozen as an improvement, and no hand-off to Team A's `admit_indep_R2.py` was triggered. This is a LABELLED restricted experiment: all angles are fixed rational half-angle tangents per stratum, and narrow squares are at exactly 0. Nothing here is exhaustive and it implies no lower bound.

**Rev-4 compliance (CONSTRUCTION_RULES_v2)**
- **Retroactive retention.** `retain_scan_v2.py` read every float side value in all 43 completed logs and outputs.
  - 99 apparent improvements (float side < U_float = 4.675530093604551) are in `FROZEN/retro_apparent.jsonl`.
  - 107 near-threshold cases are in `NEAR_U/retro_near.jsonl`.
  - The 841 records whose residual lies in (−1e-9, 0) are indexed.
  - Every retained value is within [U − 2.6e-12, U + 1.2e-13]. Each belongs to the E1 value: SLP-refined float-angle states, or LP states at E1V's angles.
  - Exact decision, kept in separate files (`FROZEN/RETRO_EXACT.json`): 185 rational reconstructions (max_den 1e6 and 1e9).
    - All 185 are Sturm-greater than U. All pass my own exact check and the master verifier's geometry check.
    - `--require-improvement` exits 1 in every case.
    - The closest is RETRO-0060, with exact L − U ≈ 2.7e-17.
- **Old freeze gate.** My v1 runners had no tolerance gate. Their limit was logging: only the first occurrence of each 9-decimal L key was logged, which is disclosed.
  - `freeze_scan.py` from the first attempt was never run. It had a real bug: its threshold was one ulp below U_float, so it would have missed the value 4.67553009360455, which occurs in the logs. It is superseded.
- **Versioned runner.** New files `retain_v2.js`, `walkcore_v2.js` and `scan_v2.js`; the v1 files are untouched.
  - Every LP optimum and every final SLP state goes through retention.
  - Budgets are deterministic, with a recorded seed per start. Hashes are pinned in `PINNED_HASHES.json`.
- **Negative controls: all pass.**
  - Synthetic records at U − 1e-12 and U − 1 ulp are retained as apparent; U + 5e-7 and U_float are retained as near; U + 2e-6 is not retained. The same holds for the retro scanner.
  - Positive control `controls/smoke_v2b`: 219 apparent and 259 near real E1V-angle states were retained. All 479 exact reconstructions are greater than U.
- **Provenance caveats.** Gate (b) ran on an `lpx.js` older than the current file, and E1S-MAP on an older `scan.js`. Those bytes are not preserved. All v1 batches are labelled as wall-clock experiments that can only be replayed up to a prefix.

**New batches (deterministic)**
- V2a-S971: 9 points, 49 starts.
- V2a-S881: 6 points, 34 starts.
- Zero states were retained in either. Best exact results: grid points 4.677871413156 (S971) and 4.681409274442 (S881); refined systems 4.677648294968 and 4.678574827120.
- A first launch (V2-S971) was aborted after one start per process because the per-start cost would have exceeded the 30-minute batch limit (`runs/v2_s971/ABORTED.json`).

**E1 stratum from cold starts (L* < U + 0.005)**
- Three distinct L* values: U (E1's value), 4.6776482950 and 4.6789754171.
- The third is a second opposite-sign system (exact 4.678975417071, angles −40.530°, 42.029°).
- Seeded runs add 4.6776565812.
- The gate-(b) record at 4.685158142 refines to 4.6776482950.
- These groupings are post-hoc float invariants. I make no claim about E1's active set.

**Where an adversary should start**
1. Completeness of the v2 retention hook (intermediate SLP iterates are not retained).
2. Independence of `exact_lpx.check_packing` from the master verifier.
3. `export_scan.py` removes duplicate refined systems by rounding L* to 1e-8, which could merge distinct systems.
4. The 9-decimal logging limit of the v1 runners.

**Remaining gap.** Same-sign (9;7;1) and (8;8;1), the S881 39.8° row, and pool-seeded mode were not searched. v1 SA5–8 and S2 had weak budgets. I make no statement about strata that were not searched.

---

# REPORT — cons-lpx (Team B, B-CONS, B-20260923-004), resumed at queue revision 4

## 0. Scope and label
LABELLED restricted experiment. The fixed-angle branch LP from TEAM-B-R01-LPSUPPORT (8 separating half-axes per pair; only the trivial direction is used) runs inside exact rational angle strata. Narrow squares are fixed at exactly 0, and class counts are fixed.
- Discovery uses floats (Node).
- Every packing is re-solved exactly with Fractions (`exact_lpx.py`), then checked by my own exact actual-square check (68 vertex–wall conditions, 136 pairs by the separating-axis test on edge normals).
- Every packing is then run through the master verifier (sha256 f81c4eab…904a, copied from ba22bc4).
- Comparison is with the algebraic U by the Sturm test.
- A failed cell or stratum excludes nothing. Lower-bound implication everywhere: none.

## 1. Smoke test on resume
- Control packing at V: exit 0; with `--require-improvement`: exit 1.
- `gate_a.py`: exact 4.675530093604667 > U, master PASS, V − L ≈ 7.0e-5.
- `test_slp.js`: converges to E1's angles (logged in `logs/test_slp_resume.txt`).
- U = 4.6755300936045509516…; the nearest double U_float = 4.675530093604551.

## 2. Calibration gates (first attempt, unchanged)
- **(a) PASS.** E1V branches at E1V's angles give the exact LP optimum 2385185156470758799783378264176179627201311940/510142188953780410183402374183418186712983407 ≈ 4.675530093604667. This lies in [U, V]; master PASS.
- **(b) PASS.** 24 cold starts (3 processes × 600 s, seeds 101–103); 3 starts reached the E1 system. Its float value is 4.67553009360453; exact value 4.675530093604667 > U.

## 3. Batches and exact results
All exact values below are Sturm-greater than U and master geometry PASS. Full per-point data is in `exact/*_index.json` and `analysis/summary_final.json`.

| Stratum | Batches / budget | Best exact at a grid point | Best refined system (exact; float-optimum angles) |
|---|---|---|---|
| E1S (10;6@−t1;1@+t2), E1's stratum | E1S-MAP: 121 points, 1° grid 34.8–44.8 × 31.62–41.62, 9 s seeded each. E1S-COLD: 9 points, 90 cold starts (3 × 1412 s) | 4.675590627196 at (39.80, 36.62) | 4.675530093605 (L − U ≈ 4.4e-13) at (−39.80496°, 36.62379°) |
| FAM (10;6@+t1;1@+t2) | 49 points, 36.63–42.63 × 41.15–47.15; 10 s seeded + 20 s cold | 4.677671997225 at (39.63, 46.15) | 4.677648294969 (39.632°). SLP also reached the E1 value by moving class 2 to 53.376° ≡ −36.624° (it left the stratum) |
| SA5 (12;5@t) | 10°–45° in 2.5° steps; weak (about 1 time-truncated start per point) | 4.707106781187 at 45° | — |
| SA6 (11;6@t) | same | 4.707106781187 at 45° | — |
| SA7 (10;7@t) | same | 4.683028753197 at 42.5° | SLP from this point reaches 4.677648295 (removed as a duplicate under SA8) |
| SA8 (9;8@t) | same | 4.678152073984 at 40° | 4.677648294968 at 39.63188° |
| S971 (9;7@−t1;1@+t2) | v1 S2: 25 points (weak). S971-POWER: 1 point, 27 cold starts. V2a: 9 points, 49 deterministic starts | 4.677871413156 at (39.8, 34.62) | 4.677648294968; 4.678574827120 at (−40.40629°, 36.13856°) |
| S881 (8;8@−t1;1@+t2) | v1 S2: 25 points (weak). V2a: 6 points, 34 starts | 4.681409274442 (41.8 row) | 4.677648294968; 4.688103392576 |

Rationalisation offsets (max_den 1e6): at most about 1e-9°. Exact L at the rational angles minus the float optimum lies in [−1e-12, +6e-11].

In several strata one class's refined angle is not fixed: the same L* occurs at different angles. This is consistent with an unstressed square. It is an observation, not a claim.

**Catalogue.** `analysis/catalogue_A.json` (480 records below 4.70) and `catalogue_B.json` (27 records). Each entry is an exact re-solve with its exact basis, stress rows, cell data and own check. All are admissible; the minimum is 4.675530093604667; none is below U.

## 4. E1 stratum: contact systems found from cold starts
Data: `analysis/e1s_systems_cold.json` (E1S-COLD plus gate b); seeded runs in `e1s_systems_map_seeded.json`.

| L* | Records | Exact value | Notes |
|---|---|---|---|
| U (E1's value) | 4 | E1 | 2 distinct 16-row stressed sets, from float dual degeneracy; no active-set assertion |
| 4.6776482950 | 8 | 4.677648294966 | includes the gate-(b) 4.685158142 record |
| 4.6789754171 | 3 | 4.678975417071 | second opposite-sign system at (−40.530°, 42.029°) |
| 4.6776565812 | seeded only | 4.677656581190 | from E1S-MAP |

Grouping uses post-hoc float invariants: L* to 1e-8, class signature, and the sorted multiset of stresses (duals). It is not an exact proof of distinctness.

## 5. Rev-4 retention and provenance
`FROZEN/`, `NEAR_U/`, `controls/`, `campaigns/*` (records made by `campaign_record_v2.py`, plus `ERRATA_rev4.json` for the gate-(b) move total of 53200), and `PINNED_HASHES.json`. Details are as in the reply above.

## 6. Gaps
- Not searched: same-sign (9;7;1) and (8;8;1), the S881 39.8° row, and pool-seeded mode.
- The SA and S2 v1 batches had weak budgets.
- Nothing is exhaustive.

## 7. Files
All paths are under `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\cons-lpx\`:
- Runners and tools: `retain_scan_v2.py`, `retain_exact_v2.py`, `retain_exact_batch_v2.py`, `retain_v2.js`, `walkcore_v2.js`, `scan_v2.js`, `campaign_record_v2.py`, `e1s_systems.js`, `final_summary_v2.py`, `pin_manifest_v2.py`, `controls/retro_negctrl.py`
- Configs: `configs/V2a-*.json`
- Logs: `runs/v2a_s971/`, `runs/v2a_s881/`
- Exact exports: `exact/{V2a-S971,V2a-S881,S2,S971P}_index.json`
- Analysis: `analysis/`
- `checkpoint.json`

For the spawner:
- `controls/smoke_v2b` is about 9 MB and about 1,400 files. It can be replayed; its index holds the sha256 of each candidate.
- Do not commit the `__pycache__` directories.
