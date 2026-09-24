<!-- Transcribed verbatim by the Team B spawner on 2026-09-24 from the cons-frame
worker's final reply (workflow wf_5dc58da1-f5f); the worker's own write of this
file was blocked by the harness. Non-author check: ../../20260924-06/cons-frame-fix-check/CHECK.md (note n1). -->

# REPORT_CORRECTIONS_v2 — cons-frame (queue B-20260923-004 rev 8, queue revision 17)

## Header
- **Worker:** cons-frame, continued producer of the frame-elimination census.
- **Prompt:** `teams/team-b/runs/20260924-06/prompts/cons-frame-fix.md`.
- **Master brief:** origin/main `research/master/spatial-structure-20260924/`, REPORT.md section "Construction and frame elimination" and TEAM_B_NEXT.md.
- **Input:** non-author check `teams/team-b/runs/20260924-05/cons-check-cons-frame/CHECK.md`, findings N1–N9.
- **Base:** codex/team-b @465dd414. No git mutation. All new files are in `teams/team-b/runs/20260924-05/cons-frame/`, and no file used by a completed batch was edited.
- **Not done, as instructed:** the census was not rerun and the 666 exports were not re-checked.
- **Kind of result:** corrections plus infrastructure repair, with controls. No new bound, no exclusion, no packing below U. Lower-bound implication: NONE.
- **Scope label (kept):** restricted — frame squares exactly axis-parallel and wall-flush during the search; count vectors near E1 unless labelled otherwise; core fold band per stratum; excludes nothing. The restriction applies to the search stage only (N6): the exact exports lose exact flushness through rounding and dilation, and SLP moves all 17 squares.

## Corrections to the rev 6 report

### C1. V2a-S971: the float-versus-exact capacity discrepancy is misdiagnosed
- **Old statements:** REPORT.md step 1, the `tools/exact_levels_v2.py` docstring and `checkpoint.json` say that "V2a-S971 has exact T-wall capacity 1, while the float census (tolerance 1e-8) reported 2."
- **Correction:** the cause is the index mapping of the census_v1 CAPCACHE, not a float-versus-exact difference.
  - `census/census_v1.py` (line 161) builds its cache key from the sorted squares rounded to 1e-3.
  - The cached block stores square indices that depend on the labelling: `core_after_relocation`, `relocatable_tilted` and `interior_axis`.
- **What happened to V2a-S971:**
  - V2a-S971 and S971P are the same L3 structure with different square labels. Centres differ by at most 1.0e-8 and sides by 4e-15.
  - The two exports shared one cache entry, and S971P was scanned first.
  - V2a's row therefore received S971P's core [9,10,11,13,14,15,16]. In V2a's own labels this set contains square 10, the one that must be relocated, and leaves out square 12.
- **With the correct core:**
  - The repaired classification (capcache_v1) gives core [9,11,12,13,14,15,16] and relocatable square [10]. The checker found the same.
  - The exact greedy then gives capacities B1 R2 T2 L1.
  - The literal census_v1 core gives B1 R2 T1 L1, which is what exact_levels_v1/v2 measured.
- **L3 realised exactly from V2a-S971:** `repair_v1/exact_levels_v3/L3_V2a-S971_core_greedy_frame_v3.json` has vector B4R4T3L3/c1111.
  - Own exact check: minimum wall margin 0 and minimum pair gap 0, so the configuration is feasible.
  - Own comparison: L > U.
  - Master verifier: geometry exit 0, and exit 1 with `--require-improvement`.
- **Scope of the defect** (`repair_v1/capcache_scope_scan_v1.json`). This is a dry rescan in census_v1's exact order that reproduces all 6,382 rows and recomputes no capacity.
  - There are 3,646 cache keys; 238 of them are shared by 1,649 rows.
  - 1,411 rows inherited another row's block. Each is physically different from the row that computed the block, by at most 9.3e-4 in sup-norm.
  - 90 of these rows are relabelled.
  - In 80 rows the literal core indices name the wrong physical squares: 79 at U and 1 at L3. In 5 of them the relocatable square is also wrong; these are the 5 rows the checker's proxy scan flagged.

  | Level | Inherited rows | Relabelled | Wrong core indices |
  |---|---|---|---|
  | U | 1,324 | 89 | 79 |
  | L2 | 51 | 0 | 0 |
  | L3 | 3 | 1 | 1 |
  | Other | 33 | 0 | 0 |

- **Consequences:**
  - The census_v1 index fields must not be reused. Their only downstream user was exact_levels_v1/v2, where only V2a-S971 was affected; S971P, S005 and S006 have literal cores equal to the v3 cores.
  - The label-free fields of the 1,411 inherited rows (feasible vectors, f_min, f_max, representatives) describe a configuration within 1e-3 of the row, not the row itself. Whether a fresh computation changes them is not decided; that needs a census rerun, which was not requested.
  - So the census premise is an empirical float classification in which 1,411 of 5,057 capacity blocks were not computed for their own configuration. It proves nothing and excludes nothing.

### C2. The 3x statement
- **Old statements:** "GATE PASS" and "3× … not statistically established; the lower limit is about 2.4×".
- **Correction:**
  - The calibration ratio is 4.6, with a conditional 90% CI of [2.23, 10.50] (95% CI [1.99, 12.34]). A 3x advantage is not established.
  - The lower 90% limit is 2.23. The value 2.42 belongs to the non-gating comparison of K1 against the full CMP1 run.
  - "GATE PASS" only means the pre-registered point-estimate rule was met. It is not an efficiency result.
- **Further reasons for caution (N4):**
  - The matched-prefix comparator rate (5.66 per 1e8) is below the full-run rate (7.55 per 1e8), which inflates the ratio.
  - The comparator has only 7 hits.
  - The start family and core band were tuned on the pilots.
  - The pooled ratio fails: 2.30, CI [1.31, 4.17], or 2.46 with C_SLP = 0.
  - Whatever advantage exists belongs to a search that knows E1's count vector.

### C3. Stale "EXT461 pending" labels
- **Old statements (REPORT.md):**
  - (a) "nothing changes WP147, EXT461 (pending) …";
  - (b) "147/32 ≤ s_17 ≤ U, with EXT461 … pending".
- **Correction:** EXT461 is admitted: s_17 > 461300/99853, after a complete external-proof audit (progress-review-20260924). WP147 remains a valid weaker bound.
- **Current gap:** 461300/99853 < s_17 ≤ U, and whether a packing with L < U exists is open.
- `SOURCES.md` mentions EXT461 without a status and needs no change.

### C4. Retention statements (N2, N3)
- **Old statement:** "retention negative controls passed for runners v2 and v3".
- **Correction:**
  - Those controls injected records at the module level (`lib/retain_v1.js`), not at the runner's call site.
  - Runners v1–v3 retained only the repaired (dilated) and SLP outputs, and only when `--retainBase` was given.
  - The raw numeric original before dilation was never retained: 151 dilated records, and 918 starts whose numeric state was NEAR_U by residual.
  - The pilots (v1 pilot0, v2 pilot1) and the CMP1 replay retained nothing.
  - The checker found no stage below U_float, and admitted the 20 unretained near-U states exactly: all are feasible and above U.
- The repair is described in R2.

### C5. Minor corrections
- **K5:** the reported "4.68198 × 32" is actually 28 starts at 4.6819799, 4 at 4.6819902 and 1 at 4.6819939 (N8, confirmed from `census1/K5/starts.jsonl`).
- **Tool label:** `exact_levels_v2.json` names `tools/exact_levels_v1.py` as its tool. It was produced by `exact_levels_v2.py` (N5).
- **Pins:** `pins.json` omits `tools/exact_levels_v2.py` (3c819005…) and `tools/ledger_v1.py` (09a5976f…). Both are now pinned in `pins_v2.json`.
- **CMP1 records:** they are git-excluded and pinned by hash in cons-obst `EXCLUDED_FILES_MANIFEST.json` @e51c611d. They are not "committed" as the `tools/gate_v1.py` docstring and `prereg_CAL1.json` say.

## Repairs (new versioned files)

### R1. Capacity cache (`lib/capcache_v1.py`, `census/census_v2.py`, `tools/exact_levels_v3.py`)
- **capcache_v1 design:**
  - Canonical labelling: squares are sorted by the exact float key (x, y, θ mod π/2, θ).
  - Every classification is computed in canonical order, so index-order tie-breaks are decided by the physical configuration.
  - Cache keys use exact floats, so a hit means an exact relabelling or an exact duplicate.
  - Indices are mapped back through the permutation only after an exact check of L and of every square. Any mismatch raises `PermutationMismatch`.
  - Unknown result fields raise an error.
- **census_v2:** the census_v1 scan unchanged, with a labelling record per row. It was not run as a census; there is only a labelled 80-file smoke test of the driver.
- **exact_levels_v3:** takes each core directly from the export through capcache_v1. All four exports pass.

### R2. Raw retention (`lib/retain_v2.js`, `fe_search_v4.js`, `comparator/cons_free_search_ret_v1.js`)
- **Mandatory retention:** it runs on every path — search, pilot, `--fixedTest` and `--retentionControl` — with default `<out>/retained`. Without a retention base the runner exits with code 2.
- **Stage lineage per start:** mbh_end → numeric (the raw original before dilation) → repaired → slp. For the comparator's fixed-mode path it is target_end → repaired → slp.
- **Classification:** every stage is classified with the retain_v1 thresholds, unchanged.
- **One record per start** goes to the most severe class and holds all stages:
  - raw values at 17 significant digits, which round-trip binary64 exactly;
  - θ not wrapped.
- `starts.jsonl` also logs `config_numeric_raw` for every start.
- **fe_search_v4** is fe_search_v3 plus this repair; `--compat v1|v2|v3` reproduces each earlier search.
- **cons_free_search_ret_v1** is the pinned comparator with only `main()` changed. The pinned file remains the CMP1 identity.

## Controls (all pass)

### Permutation control
`tools/perm_control_v1.py` → `repair_v1/perm_control_v1.json`, result: pass.
- **Test set:** 9 configurations × 9 relabellings.
  - Configurations: V2a-S971, S971P, S005, S006, E1V, and the four U-level rows the checker's proxy scan flagged (cons-e1local B8 #96, #82, #97; B4-permute #27).
  - Relabellings: identity, reverse, 4 seeded shuffles, a swap of two tilted squares, an axis/tilted swap, and a cyclic shift.
- **Results:**
  - P1, P4, P5: the physical capacity block, the row classification and the full census_v2 row are invariant under every relabelling.
  - P2: each configuration misses once and every relabelling then hits the same entry; distinct configurations get distinct keys.
  - P3: the cached result equals a fresh computation.
  - M1: a mismatched permutation is detected, 81 of 81.
  - M2: a stale permutation is detected, 72 of 72.
  - M3 and M3b: cross-configuration use is detected, including when the side is forced equal.
  - M4: a corrupted-cache alias is detected.
  - S1: an emulation of the v1 cache reproduces the defect in 65 of 81 lookups, including V2a inheriting S971P's core.
  - S2: the uncached v1 selection never differed from the canonical one on these configurations (0 cases).

### Retention control
Injections come from `tools/retention_inject_v1.py` (derived from E1V). They run through each runner's own `finishStart()` via `--retentionControl`; outputs are in `repair_v1/retention_control_v4/`.

| Case | Injected state | Result |
|---|---|---|
| A | numeric original at U_float − 1e-12, infeasible | FROZEN (repaired stage NEAR_U) |
| B | U_float + 5e-7 | NEAR_U |
| C | 4.70 with one residual of −5e-10 | NEAR_U (repaired stage not retained) |
| D | clear case | nothing written |
| E | as A, with production polish and SLP | FROZEN |

- **Checks passed for both runners** (`retention_control_v4_check`, all_ok):
  - the retained record holds mbh_end, numeric and repaired stages together;
  - the raw stages equal the injected state bit for bit;
  - the logged raw original equals the numeric stage.
- **Lineage check** (`lineage_check_v1.js`, all_ok on 9 control and 7 replay records):
  - residuals are reproduced bit for bit;
  - the repaired stage is exactly the dilation of the retained numeric original.
- **Emulation of the v1–v3 call sites** shows the old behaviour:
  - case A downgraded to NEAR_U;
  - case C lost entirely;
  - the raw original never retained.
- **`--fixedTest` path:** at U − 1e-9 the state is retained as FROZEN (labelled control state); at 4.70 nothing is retained.

### Replay regression
`tools/replay_regress_v1.py` → `repair_v1/replay_v4/`, result: all_ok.
- **Starts replayed:**
  - pilot0 start 0 (v1 compat);
  - pilot1 start 0 (v2 compat);
  - CAL1 S_E1 start 104 (v2 compat);
  - CENSUS1 K4 start 75 (v2 compat);
  - CENSUS1 K6 start 99 (v3 compat);
  - CMP1 uniform start 0 and grid start 1 (comparator ret_v1).
- **Results:**
  - All seven are identical to the recorded runs except for timing and retention fields.
  - All seven are now retained as NEAR_U with their raw originals. Of the original runs, only CAL1 104 was retained, and only as repaired and SLP records.
  - pilot1 start 0 reached a numeric side of 4.675530236, which is U + 1.4e-7.
  - Both runners exit 2 when no retention base is given.

## Replay commands
- `sh tools/run_repair_v1.sh` regenerates everything in about 1 minute, one process at a time. `repair_v1/` must not exist beforehand.
- The scope scan needs the local, git-excluded `census/census_v1.json`.
- Hashes are in `pins_v2.json`.

## Remaining gap and next decision
- 461300/99853 < s_17 ≤ U. No packing below U. The frame census is a restricted classification and excludes nothing.
- Recommendation to the master (not policy): run census_v2 only if the premise is to be reused. That run would decide whether the 1,411 inherited blocks change any feasible-vector set. Do not scale automatically.

## Attack first
1. **Exact-float keys:** two exports of the same structure that differ only by float noise now miss the cache. That is safe but uncached.
2. **Retention volume:** under rules v2, most starts become NEAR_U, because their numeric residuals lie in (−1e-9, 0).
3. **`--compat` fidelity:** it is verified by single-start replays only.

FILES: (paths relative to teams/team-b/runs/20260924-05/cons-frame/; sha256 of working-tree bytes, LF)
- 334fc59ddc686d2197c63fe2c6f8e39ce6bd470256b50deebc147d39eb3d87f0 lib/capcache_v1.py
- 541ba65b00d7eaea0b8f1d11ec216d57632c0167dc048fe553720dc06a4a3669 lib/retain_v2.js
- 7b451ad2ba4c0871abca0805d87f91cda22eae650b15784f6f827588e4daf5d6 census/census_v2.py
- a181719df44faf01b0fa31732a9d188fcffbf8ff8c9de916d0a8cc3980001c86 fe_search_v4.js
- 81242b51f977553434a4193bb1302c2e6de20a9c4f763468bda32bbee7625ca3 comparator/cons_free_search_ret_v1.js
- 0b89f66b13194fc315b9411ab934b96f3b76ccedf70499725f5c376af81f00e1 tools/perm_control_v1.py
- 7473cdf7b5be5bb8a03be255b9b73b45298ba915d30e1079ed25a5652fcce766 tools/exact_levels_v3.py
- 1a10eb54775830d8939386cc60e65ed7f17efba110801997d6207fd65fa6598e tools/capcache_scope_scan_v1.py
- b95df571e640c5c290c716b6010af4f14784ad924a05cf1f932f4017a022acf3 tools/retention_inject_v1.py
- b8d9ef6d115ede0085880fecf62acc9a3f7a346b4347b139c1a3d77506672779 tools/retention_control_v4_check.py
- 1d64c055c0174c812ad437debde700323274154b595dde1cca7fe5f89903bb01 tools/lineage_check_v1.js
- 4f1207373ceb8f5de1dcb426ac998a80e5e6362efec69e6281cf8b9ae1893b30 tools/replay_regress_v1.py
- 10743a99b158ddf8e279578b035135346f318cb301bafd68776d39ff22701812 tools/run_repair_v1.sh
- 2d502913f7bfba83a21ff205d09d8d5d650a10229fa530ea29e5f3f994239bf4 pins_v2.json
- 8396035d41b3bfee1417bf9ab0a258dd76e149c914bfdb1ae12605b4b7747615 checkpoint.json (changed)
- 31e3261866a56dabd30abcb5dcf1fc5dcc03ec43b459c410bd4f7ed0df066e59 repair_v1/capcache_scope_scan_v1.json
- 816d5659e1183f1e6c0540e6f3cb26904ad492280097956f746781cdfcd3c509 repair_v1/census_v2_smoke.json
- 62aa49d2346d7d8afc2503021ecc9407598c61d72c0ddfcfe71bcea8b616a5cf repair_v1/exact_levels_v3/L3_S971P_core_greedy_frame_v3.json
- d6c3bb2b2ad09f4b48d6c0957ee7c92587fe800ff668753db3315b0b10fb1d38 repair_v1/exact_levels_v3/L3_V2a-S971_core_greedy_frame_v3.json
- 7adeaf2475f8585f7606a84b93048fffdcc6cec65382c8f05556da1388dce1b6 repair_v1/exact_levels_v3/L4_S005_core_greedy_frame_v3.json
- 1b74fcc3aa4617978acc8bd0737686a92e4d2c77d9b38d03fabc48458c396398 repair_v1/exact_levels_v3/L5_S006_core_greedy_frame_v3.json
- cf9f83ed002f9e04d17343403b8e7991a6eebe4bf4eb49da5d49754821392fab repair_v1/exact_levels_v3/exact_levels_v3.json
- e74a1aa0d7f9d55e2cd677dc10f9ef046be0e95c2d3a31cb7d1bc77b5b1a43fd repair_v1/perm_control_v1.json
- cf7a1fb0ef3d77d89cb8498e68cd49c8b7220465783850f30a1c6353e5cf0918 repair_v1/replay_v4/cal1_SE1_104/retained/NEAR_U/RPL_CAL1_21121111_feu_5101_104.json
- 64a66d1e472ade2214d9ab50fa5c181f0bc5a846cb430d594583eddd4c3e5b32 repair_v1/replay_v4/cal1_SE1_104/starts.jsonl
- f67785f6d440c28e529273fdb0e11329260df4b2d301cadc1671116f8529e473 repair_v1/replay_v4/cen1_K4_75/retained/NEAR_U/RPL_K4_41110011_feu_6104_75.json
- 7514a3769abe69bd5fa61aecc46d3b18013fb3fa2416f00dff0d20cbc9fcaefd repair_v1/replay_v4/cen1_K4_75/starts.jsonl
- bc9ca9bf21c8cbbd10d7df7c17bca99e4232f916e78f7bf9487dfcba365280f9 repair_v1/replay_v4/cen1_K6_99/retained/NEAR_U/RPL_K6_21121111_feu_6106_99.json
- e79ad6781f737eaf15dd525768c72bef5fd32b3f6e16eff2b9dfeb1907a2d3cb repair_v1/replay_v4/cen1_K6_99/starts.jsonl
- 65514d42b8d3e6a97ba74b622dd7d20adc0776f12edeee2dbb55d446627dbdab repair_v1/replay_v4/cmp_grid1/best.json
- 56c21ed5f303ff97909606deaa4dfede1d88ffaf93ba6500ca1db1f1aec61b17 repair_v1/replay_v4/cmp_grid1/retained/NEAR_U/RPL_CMP_grid_4602_1.json
- a5ee033057a7eaba179bc2994e29149a20035c37a952fb0115145b578afa6c9c repair_v1/replay_v4/cmp_grid1/starts.jsonl
- c378fdf20fe018fe9504bd7713e62b70cb7560b83e1ef3ddc7acfc3209a82e45 repair_v1/replay_v4/cmp_grid1/summary.json
- 9d94dadbc6de76502ec215971df4601ff41e5390b9822ed7c83bfb65c1f76d6c repair_v1/replay_v4/cmp_uniform0/best.json
- 700cc24663a82972f3f223099df58bf2dc40bf255a16e1c67e0ef410bddc6944 repair_v1/replay_v4/cmp_uniform0/retained/NEAR_U/RPL_CMP_uniform_4601_0.json
- 19b8b8a0b414b650eb142407284ebd08250ab1fb0538f37ddea36528b844f0de repair_v1/replay_v4/cmp_uniform0/starts.jsonl
- 2d76b084c7e26bdaac59bff6ea4ab9a4c45b131f1935bcbffd19fc5b9c558ecf repair_v1/replay_v4/cmp_uniform0/summary.json
- 4e4674e44c72b4f53fdb64d80e5c2509428f1d1d9fbfe547832d4c99f0c71289 repair_v1/replay_v4/lineage_check_replays.json
- af03fd7806efdd750de09151e472a027e626713d91c346bc76737201537fbb5e repair_v1/replay_v4/pilot0_e1_feu_s0/retained/NEAR_U/RPL_P0_21121111_feu_990_0.json
- b70fc44eeea9db5d04d399dcb7938a54e85f7d4a63a3f8745c4fdbb0965cd139 repair_v1/replay_v4/pilot0_e1_feu_s0/starts.jsonl
- 6f5d8dcca0d57a57282c689fc6f90e64b250e5a1e7b29b6d5e7ef9cb320b7cc8 repair_v1/replay_v4/pilot1_e1_feu_s0/retained/NEAR_U/RPL_P1_21121111_feu_993_0.json
- 47553c2fba2e8ffe6dd6e54e42a550f9303bbcfe62497c8eaa87b07a36c5dd86 repair_v1/replay_v4/pilot1_e1_feu_s0/starts.jsonl
- ae194dfd2e858156e2d278e7c29d09f84436bf03e5ae6895607f004967f5830a repair_v1/replay_v4/replay_regress_v1.json
- 653db4f60c6e37e3c75861dd935dc514830ca73ba72dea91e0d747949064d047 repair_v1/retention_control_v4/E1V_float.json
- 409f8e123a3996f628e423a0a95eeb515b5da6491a69ebffeb68de5a53ff1d0f repair_v1/retention_control_v4/cons_free_search_ret_v1/retained/FROZEN/CONTROL_A_below_U.json
- 8a99a504c8b57282f46000b7a48d342d9ed91b30645a47baddb92d68447cb0dd repair_v1/retention_control_v4/cons_free_search_ret_v1/retained/FROZEN/CONTROL_E_prod_A.json
- 5dfdc3801de3c76bb18160bb0f4c129f7a4217b17ead8b5ab26838c62c97f9ca repair_v1/retention_control_v4/cons_free_search_ret_v1/retained/NEAR_U/CONTROL_B_near_U.json
- 57e92d8ed9729ac60faa85d5fecaf5de9e52a2383b88424c34ed87bf90e84a7a repair_v1/retention_control_v4/cons_free_search_ret_v1/retained/NEAR_U/CONTROL_C_residual.json
- c9eed4ded8ebcc843471ef96f9c56b2d9ec7f88e8dba629c61396d87a1d1e3ea repair_v1/retention_control_v4/cons_free_search_ret_v1/starts.jsonl
- 24aba3c50c1d37e21863737834e2e9ac6aa20a22dc754e41bf376ea8a67e627d repair_v1/retention_control_v4/fe_search_v4/retained/FROZEN/CONTROL_A_below_U.json
- dbcd0ebd7dc34f9084e5733e3f6a3d68ed4b0270d9179b80d97f85c8d46ecc6c repair_v1/retention_control_v4/fe_search_v4/retained/FROZEN/CONTROL_E_prod_A.json
- 20c6f1333a652892c01e0ee36d4918fa473fde429e8c8af4b0d94ea853f512f2 repair_v1/retention_control_v4/fe_search_v4/retained/NEAR_U/CONTROL_B_near_U.json
- ef7d7529deeb9cef3fa79e234f7e115607a1d6f0134be8670e4e3ad9029c4dc1 repair_v1/retention_control_v4/fe_search_v4/retained/NEAR_U/CONTROL_C_residual.json
- 50f3b71ab1bfa8d71180e654abb69293fd7d6d4e16d29e75a716ba259e5fb489 repair_v1/retention_control_v4/fe_search_v4/starts.jsonl
- 79ea02984ca00c18ca4b4c5f2fb52661b2fd934b3b0c3f748e18b7170be87644 repair_v1/retention_control_v4/fixedtest/fixedtest_4p70.json
- 3b15f3616a01960c3aef5d6a7d5adbe5a83fe118290c5404060082ea3a355324 repair_v1/retention_control_v4/fixedtest/fixedtest_U_minus_1e-9.json
- bf535511006bee068ec12f64f1ed66c594ba71705d855ce83a0dfc51d88d0f7c repair_v1/retention_control_v4/fixedtest/retained/FROZEN/FT_E1V_L4.675530092604551.json
- 233cdd0383697b497d7b1dced68df17235e33ef63746496c7742592f9ee52546 repair_v1/retention_control_v4/injections_v1.json
- f5d3f9e7043023794280935ffe058ca8bcb1427076a7f8c734d5c70799157d33 repair_v1/retention_control_v4/lineage_check_controls.json
- 3cf7692efc637f2bcac6026b4bed18c87d3a967b47fdaac6b2200981b1ee617c repair_v1/retention_control_v4/retention_control_v4_check.json
