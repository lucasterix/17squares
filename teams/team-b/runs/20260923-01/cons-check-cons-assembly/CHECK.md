# CHECK — cons-check-cons-assembly (non-author replay check of `cons-assembly`)

Provenance: transcribed by the Team B spawner from the checker's final reply (workflow run `wf_b1f97159-14f` (resumption after the third usage-limit stop, 2026-09-23)).

**cons-check-cons-assembly: final reply (Team B checker, B-CONS, queue B-20260923-004 rev 3)**

**Verdict: CONSISTENT-WITH-NOTES.** No export has L < U, and `FROZEN/` is empty. Both exact checkers agree on every file. I found no lower-bound inference anywhere in the delivery.

**Exact check (task 1)**
- **Own checker** `check_exact.py` (Fraction only, no producer imports):
  - checks c²+s²=1 exactly and re-derives the half-angle form of each rotation;
  - checks all 68 vertices against the four walls;
  - tests all 136 pairs by the support-function form of the SAT on the four edge normals, and cross-checks each gap exactly against vertex projections;
  - compares L with U using PL_c read from the committed `archive/legacy_workspace/root_exact3.py` (sha e09308b6…). Root uniqueness in (9351/2000, 11689/2500) is proved by the Vincent/Descartes test (1 sign variation), a different method from the master's Sturm sequence.
- **Results:**
  - All 29 exports (20 in `exact/`, 9 in `exact/final/`) are feasible with strict margins: minimum wall margin 4.5e-11, minimum pair gap 5.2e-11.
  - All 29 compare "greater" than U. The smallest excess is L − U = 4.68e-10, at L = 4675530094073/10^12 (FP-CA-00 and 15 others). The largest L is 4732050808039/10^12 (cap30 s502).
- **Master verifier** (ba22bc4 copy, byte-identical to the producer's): on the 29 exports plus the control, every file gives exit 0 plain and exit 1 with `--require-improvement`.
  - Both checkers agree exactly on L, the comparison, minimum wall margin, minimum pair gap and input sha256 for every file. The producer's stored `.verifier.json` files match.
- **Negative controls:** the V control and `e1_rational_at_V.json` are feasible and greater. Three mutations were all rejected by both checkers: a wall violation of 1e-9, a pair pulled together by 1e-9, and L set to 4675530093/10^9 < U.

**Task 2:** not applicable, since no candidate is below U.

**Records (task 3)**
- All 19 campaign records have every required field, and `lower_bound_implication` is "none" in each.
- Runner snapshot hashes match: 6bf5569e (B1), 43e2b446 (B2–B4), 53b3c020 (B5, B6).
- Candidate paths exist. Every export L is consistent with the polished float side plus 1e-10 inflation. The final pool (21 clusters; CA-00 has 107 members, CA-04 has 29) matches `exact/final`.
- Residuals are labelled as float discovery.
- Independently recounted from the raw data:
  - B6: 27,428 starts, 0 successes; lowest energies 1.759e-6, 1.765e-6 and 1.794e-6.
  - 58 ladder stages below U, 0 feasible, minimum energy 1.0e-8.
  - A scan of all 50,120 result rows and all pool files finds no float side below U except the 18 infeasible near-feasible records at Lt = 4.674 (residuals ≤ −3.6e-4). Not triggering FREEZE was correct.
- **Independence from E1:** documented in the checkpoint and in `e1_distance.py`. File timestamps show the first E1 read at 11:18 UTC, after `pool_after_B2` (11:17 UTC).

**Notes (none affects certification)**
- N1. The B6 records give `basin_hopping_moves_total` = 0 and `starts_completed` = 0. In energy mode these fields count successes only. The raw data show 2.3–2.8M moves per campaign, so the recorded budget is understated.
- N2. `energy_histogram_2sig` is silently cut to the 20 lowest bins. The "122/13/2 starts at the U-basin level" threshold is not recorded. I reproduce it only with E < 2.55e-6; with E ≤ 2.35e-6 diagband gives 12.
- N3. The B6 minima (1.759e-6) lie below the probe's squeezed U-basin energy (1.819e-6), so "same level" is approximate. The identification of these states with known basins rests on relaxation alone, as the producer's attack point 2 already says.
- N4. The reply says "s401 … 93 successes", but the record has 95 successes at Lt (93 below 4.7071; 2 had non-finite SLP results, a documented known issue). The checkpoint still says "20 clusters" where the pool has 21. s502 stopped at 67 starts, but its summary was last written at 65 (documented).
- N5. The B1–B3 records were rewritten at 13:44 local time, after the E1 read. They contain no E1-derived content, and timestamps are not immutable evidence.
- N6. E1 distance (my own float matcher): CA-00 trim-3 is 5.9e-10 on the inflated export, which confirms "E1 core up to 3 rattlers". The differences for CA-07 (0.0214 against the producer's 0.0198) come from the producer rescaling E1 to the candidate's side.

**Replay (task 4):** I re-ran three starts with copied runner snapshots whose hashes I checked: s603 start 1451, s101 start 205 and s503 start 18. All three are bit-identical to the originals in every field except `ms`.

**Replay commands** (run from `teams/team-b/runs/20260923-01/cons-check-cons-assembly/`; the full list is in `checkpoint.json`):
- `python check_exact.py out/own_check_all.json ../cons-assembly/exact/*.exact.json ../cons-assembly/exact/final/*.exact.json`
- `python run_master.py`
- `python selftest_neg.py`
- `python records_check.py`
- `python b6_counts.py`
- `python ladder_count.py`
- `python freeze_scan.py`
- `python e1_match.py`
- the three `node replay/...` commands in `checkpoint.json`, then `python replay/compare.py`

Files are in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\cons-check-cons-assembly\`:
- scripts: `check_exact.py`, `run_master.py`, `selftest_neg.py`, `records_check.py`, `b6_counts.py`, `ladder_count.py`, `freeze_scan.py`, `e1_match.py`, `replay/compare.py`
- results: `out/*.json`, `checkpoint.json`

---

# CHECK — cons-check-cons-assembly

- **Object:** `teams/team-b/runs/20260923-01/cons-assembly/`, uncommitted, base 682e78d. Checker: non-author. Policy is from ba22bc4.
- **Scope:** exact admissibility and the comparison with U for 29 exports; record consistency; a deterministic replay. This check certifies only that these 29 rational packings are admissible and do not improve on U. It proves no lower bound and excludes nothing.
- **Exact result:** all 29 are feasible, strictly and exactly. Both kernels (support-function and vertex-projection SAT) give identical gaps, and the master verifier gives identical minimum wall and pair values. All are greater than U; best L − U = 4.68e-10.
- **Discriminating power:** the mutation tests fail as expected in both checkers. The comparator gives "less" at 4.675530093 and "greater" at 4.675530094.
- **Records:** complete per CONSTRUCTION_RULES rule 4, with notes N1–N5.
- **Replay:** bit-identical, 3 of 3.
- **Remaining gap:** everything is outside the search budgets. The E1-core identification is float evidence only, but no certification depends on it. Failure statistics are not evidence that s_17 = U.
- **Attack first:** the undocumented threshold behind the B6 energy-level counts (N2), and the budget fields that understate the B6 moves (N1).
