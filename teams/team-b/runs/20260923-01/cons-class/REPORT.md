# REPORT — cons-class (B-CONS)

Provenance: transcribed by the Team B spawner from the final reply of `cons-class` (wave-5 workflow `wf_eb7965eb-8f4` (queue revision 4, 2026-09-23/24)); report `.md` writes are blocked for subagents. Raw per-start logs excluded from Git: see `EXCLUDED_FILES_MANIFEST.json`.

**cons-class, final reply (resumed under queue rev 4 and CONSTRUCTION_RULES_v2)**

Every class packing found in this round is above U, and none of the targets T(k, τ) for k = 2–7 was falsified. The only obstruction is trivial: E1 itself breaks T(8, τ). Nothing here implies a lower bound, and G and OPT remain open. The harness blocked `REPORT.md`, so the full report is below.

Every record is labelled as a restricted experiment (n squares designated narrow) and as not independent of E1, because runs seed from E1V, S001 and F1.

**Required rule changes, done:**
- **New runner.** `runner/class_search_v2.js` (sha256 `2b14ba1b…4b31`) is a new file. The v1 runner (`2e92c858…`) was not edited again.
- **Retention without a tolerance gate.** It runs after every stage and compares exactly in binary against U. FROZEN if L ≤ 4.67553009360455 (the largest double below U). NEAR_U if L is in [U, U+1e-6], or if a residual is in (-1e-9, 0) with L ≤ U+1e-3.
- **Negative controls PASS** (`controls/negcontrol_v2.json`): U−1e-12 was retained as FROZEN and U+5e-7 as NEAR_U; the cases that should not be retained were not.
- **Bit-identical replay.** v2 reproduced 21 v1 starts exactly (`logs/v2_replay_check.json`).
- **Retroactive scan of all v1 batches** (8204 recorded sides, exact comparison with U):
  - none is below U;
  - 35 values from 16 starts lie in [U, U+1e-6] and are retained;
  - 37 separate exact reconstructions all pass the master verifier and are greater than U.
- **Pinned hashes, budgets and labels.** Each v2 batch pins its hashes and RNG state. M03 and M05 finished their fixed start counts. M04 hit the 29-minute safety cap and is labelled a wall-clock experiment.

**Class results (exact upper bounds; table in `logs/class_table_exact.json`):**
- N(10, W/M): E1-level packing, L = 4.675530093613907 ≤ V. This is the trivial obstruction to T(8), since E1 has 7 wide squares.
- N(11, W/M): best 4.677648294974494, which is > V.
- N(12–16, W/M): best is the cross level 4 + 1/√2 = 4.707106781195967. These rows are not new.

**This session's batches:**
- **M03, cap homotopy (new mechanism, 34 demotion curves).** The cap on one or two of E1's wide squares is lowered step by step, with a local re-optimisation at each step.
  - The side rises steadily, e.g. 4.6756 at 40° → 4.706 at 31.6° → 4.79 at 9°.
  - Only E1 square 5 is cheap to demote; it leads to the 4.6776 family.
- **M04 and M05, random starts only:**
  - N(15,M): 157 starts (the stratum that would falsify M3);
  - N(11,M): 148 starts;
  - N(13,W): 163 starts;
  - N(14,W), N(14,M), N(13,M): 55 starts each.
  - All ended at or above the cross level. No new cases were retained in M04/M05 (nothing below U+1e-3); M03 retained 6 residual-window configurations at L = V, all exactly above U.

**Attack first:**
- **The searches are weak at n = 11.** Only 1 of 122 N(11,W) starts reached 4.6776, and 0 of 148 at N(11,M). "Not falsified" for k ≤ 7 therefore carries little weight.
- **The v2 retention path** (`retain()`, `retentionKind()`, and the doubles bracketing U).
- **Toward-zero rounding** of the narrow half-angles in `exact_class.py`.

---

# REPORT: cons-class (B-CONS, B-20260923-004 rev 1; resumed under queue rev 4)

**Header**
- **Approach.** B-CONS construction; labelled restricted experiment (designated-narrow classes). Not independent of E1: runs seed from E1V, S001, F1 and the pools.
- **Producer.** Team B worker cons-class; uncommitted worktree on codex/team-b at HEAD 106a8fa (the spawner commits).
- **Status.** Numerical search plus exact-replayed class packings. These are upper bounds only; no lower-bound inference.
- **Domain.** 17 closed unit squares in [0,L]²; interiors disjoint, boundary contact allowed.
- **Classes.** N(n,τ) is the set of admissible packings with at least n squares of width |cos t| + |sin t| ≤ τ.
  - τ = W = 2289/2000, tilt 9.026°.
  - τ = M = 5479/5000, tilt 5.791°.
- **Targets.** T(k,τ): "every packing with L ≤ V = 11689/2500 has at least k squares of width > τ", with k = 18 − n.
  - T(1,W) is CM9 (accepted).
  - T(2,M) is Corollary M of H16-R3 (audited by both teams, master review pending). It is cited here, not used.

## Results (exact where stated)

Each witness below is an exact rational packing that passes the master verifier (68 vertices, 136 pairs) and is compared with U by Sturm. Class membership is an exact count of widths ≤ τ in Fractions (`tools/class_membership_exact.py`).

| class | best exact L | vs U | L ≤ V | witness |
|---|---|---|---|---|
| N(10,W), N(10,M) | 4.675530093613907 | greater | yes | E1-level packing, `exact/retained/diag__n0_b__L26_L_slp.json` (also `exact/CAL_n10W.json`, 4.675530093613909) |
| N(11,W), N(11,M) | 4.677648294974494 | greater | no | `exact/CAL_n11W.json` (6 squares wider than W and M); also `exact/M03_E1V_j1_5_bestM.json` (4.677648295274508, designated squares checked ≤ M) |
| N(n,W), N(n,M), 12 ≤ n ≤ 16 | 4.707106781195967 | greater | no | `exact/D01_E1V_j3_best.json` (cross level, 1 wide square); also `exact/M04_n15M_bestM.json` (4.707106781195969, 15 designated ≤ M) |

Status of T(k,τ) for τ in {W, M}:
- **k = 8:** EXACT OBSTRUCTION, via an E1-level packing with L ≤ V. This is trivial: E1 has 7 squares wider than W and wider than M.
- **k = 2–7:** not falsified within budget; no implication. For k = 7 the best found is 4.6776483 > V. For k = 2–6 the best is the cross level, so these rows are not new.
- **k = 1:** no class packing found; CM9 is accepted.

## Work done in this session

1. **Runner v2** (`runner/class_search_v2.js`, sha256 `2b14ba1b…4b31`; v1 `2e92c858…` frozen and never edited).
   - Retention runs after every stage: prefix, mbh, near, bisect, repaired, slp, and each cap-homotopy phase.
   - Rules: FROZEN if L ≤ U_LO; NEAR_U if L is in [U, U+1e-6], or if a residual is in (-1e-9, 0) with L ≤ U+1e-3.
   - U_LO = 4.67553009360455 and U_HI = 4.675530093604551 are the doubles either side of U, decided by the verifier's Sturm comparison.
   - Retained files are never overwritten. They store all digits, the raw phi vector, RNG state, runner hash, algorithm version, batch and commit.
   - Smoke test PASS; negative controls PASS; bit-identical to v1 on 21 replayed starts.
2. **Retroactive scan** of 8204 v1 sides (`logs/retro_scan_v2.json`).
   - None is below U.
   - 35 values from 16 starts lie in [U, U+1e-6] and are in `NEAR_U/retro/`; their mbh and bisect stages are retained via v2 replays in `NEAR_U/V2REPLAY_*`.
   - The minimum retained side is 4.675530093604555.
   - 37 exact reconstructions (`exact/retained/INDEX.json`) all PASS and are greater than U.
3. **Provenance** (`campaigns/specs/PROVENANCE_ADDENDUM_v2.json`).
   - Wall-clock experiments: C03, M01, M02, M04 and diag. Only a prefix of each batch is reproducible, although each recorded start can be replayed on its own.
   - Deterministic budgets: C04, D01, D02, M03, M05.
   - Correction: the M02 record wrongly lists `launch_v2.sh`; M02 was launched with `tools/launch.sh`.
   - The first M03 and M05 records had a retention-count bug and a wording error. The corrected files are `campaign.json`; the originals are kept as `campaign.v0-*.json`.
4. **M03-caphom** (`campaigns/M03-caphom/demotion_curves_caphom.json`).
   - E1V, one square demoted: L rises steadily; square {0} gives 4.6756 at 40.2°, 4.7062 at 31.6°, 4.7895 at 9.03°.
   - Only square {5} is cheap: W point 4.67821, final N(11,M) 4.6776483.
   - Every other one-square demotion of E1V, every one-square demotion of S001, and every two-square demotion of E1V ends at or above the cross level.
5. **M04 and M05** (random starts only).
   - N(15,M): 157 starts. N(11,M): 148 starts, none reaching 4.6776. N(13,W): 163 in-class control and structured starts.
   - N(14,W), N(14,M), N(13,M): 55 starts each.
   - All ended at or above the cross level; nothing was retained.

Earlier results in this worker's directory:
- The calibration gate passed.
- The D01/D02 instant-clamp demotions show the same pattern: only E1 square 5 is cheap.
- N(12, W/M), 1001 starts across M01/M02: all ended at or above the cross level.

## Adversarial checks and weak points (attack first)

- **Low hit rate at n = 11.** 1 of 122 N(11,W) starts reached 4.6776, and 0 of 148 N(11,M) starts. "Not falsified" for k ≤ 7 therefore has weak power, and the calibration gate passed only barely.
- **Retention path.** Check `retain()`, `retentionKind()` and the U_LO/U_HI bracket. Cap-homotopy phase retentions are listed in `summary.json` (`retained_files`), not in the per-start records.
- **Exact export.** Check the toward-zero rounding of narrow half-angles in `exact_class.py`.

## Replay

```
node runner/class_search_v2.js smoke
node runner/class_search_v2.js negcontrol --cfg campaigns/C03-calib/n10W_fp_uniform/best.json --retainRoot controls/negcontrol_v2_replay --out controls/negcontrol_v2_replay.json
python tools/retro_scan_v2.py ; python tools/v2_replay_check.py ; python tools/nearu_exact.py --caphom
python runner/certify.py picks/M04_n15M_best.json exact/M04_n15M_bestM_replay --tau 5479/5000
python tools/class_membership_exact.py
```

Campaign commands are in `campaigns/*/commands.txt`; per-batch hashes are in `campaigns/*/pinned_hashes.txt`.

## Remaining gap

No class packing below the cross level was found for n ≥ 12, and none below 4.6776483 for n = 11. These are search failures, not exclusions, and they imply no lower bound. G and OPT remain open.

Everything is in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\cons-class\` (`checkpoint.json` there lists the replay commands):
- runner/class_search_v2.js
- controls/negcontrol_v2.json
- logs/retro_scan_v2.json
- logs/v2_replay_check.json
- logs/class_table_exact.json
- exact/retained/INDEX.json
- campaigns/M02-n12/campaign.json … campaigns/M05-strata-reduced/campaign.json
- campaigns/specs/PROVENANCE_ADDENDUM_v2.json
