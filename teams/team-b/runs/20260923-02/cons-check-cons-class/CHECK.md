# CHECK — cons-check-cons-class (non-author replay check, rules v2)

Provenance: transcribed by the Team B spawner from the final reply of `cons-check-cons-class` (wave-5 workflow `wf_eb7965eb-8f4` (queue revision 4, 2026-09-23/24)); report `.md` writes are blocked for subagents.

**cons-check-cons-class (non-author check of `teams/team-b/runs/20260923-01/cons-class`, rules v2): final reply**

**Verdict: CONSISTENT-WITH-NOTES.** No candidate is below U. My own checker and the master verifier agree on every exact candidate, and every recorded claim I tested reproduced.

- **No L < U anywhere.**
  - 47 exact candidates (10 in `exact/`, 37 in `exact/retained/`) are all feasible and all exactly greater than U.
  - All 81 `NEAR_U/` numeric originals are exactly at or above U. The smallest float side is U + 4.45e-15.
  - There is no `FROZEN/` directory. The only FROZEN file is the synthetic negative control.
  - My own scan of the 29 v1 logs finds 0 sides below U.
- **Exact check.**
  - My checker `own_check.py` uses Fractions only. It computes each check two ways, from the vertices and from support radii, and the two must agree. It compares with U using its own root isolation (Descartes' rule after a Möbius map), not Sturm.
  - Its results match the master verifier copy (`ba22bc4`, sha256 `f81c4eab…904a`) on geometry, L, comparison with U, minimum wall margin, minimum pair gap and sha256. The master verifier exits 0, and 1 with `--require-improvement`, for all 47 candidates.
  - All producer meta/summary claims match. These are L, margins, wide counts, class checks (designated widths ≤ τ exactly) and L ≤ V.
  - The class table `logs/class_table_exact.json` reproduced exactly.
- **Replays (about 2.5 minutes).**
  - The C04 calibration gate is bit-identical with the C04 snapshot: N(11,W) seed 83 start 5 and N(10,W) seed 3001 start 28, also equal to C03 start 28.
  - The v2 runner is identical too. The only difference is the `L_bisect` field, which v1 did not log.
  - The v2 retained numeric originals are identical to the producer's `V2REPLAY_*` files.
  - The negative-control replay passes, with identical cases.
  - M03 E1V_j1 start 6 (square {5} demoted) is bit-identical, including the curve.
- **Records.**
  - For all 11 campaigns, best value, start counts and termination agree between the logs, `summary.json` and `campaign.json`.
  - The picks are identical to their log records and are the inputs of the exact exports.
  - The 37 reconstructions used exactly the retained configurations.
  - All counts in the reply reproduce: 122/1, 157, 148/0, 163, 55×3, 34, 1001, 8204, and 35 values from 16 starts.

**Notes for the master (N1 and N2 need a decision):**
- **N1.** The runner's residual-window clause adds "L ≤ U + 1e-3", which the rules text does not have. 1674 values fall outside because of it, all with L > U + 1e-3.
- **N2.** `retain()` covers stage outputs only. Rejected trial states are never retained, so the energy acceptance thresholds still act as a residual filter below U.
- **N3.** The file `logs/u_bracket_v2.json` cited by the runner does not exist. The bracket itself is correct, which I checked independently.
- **N4.** The reply says 21 starts were replayed. The log has 24, all identical.
- **Attack first:** N2, then N1.

---

**CHECK TEXT: cons-check-cons-class**

**Header**
- **Object.** `teams/team-b/runs/20260923-01/cons-class/`, an uncommitted worktree at HEAD `232503a`. I did not modify it; no file there is newer than my first write.
- **Checker directory.** `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-02\cons-check-cons-class\`
- **Independence.** No producer code is imported. The producer's runner was executed only for replays, with every output written to my `replay/` directory.
- **Tools.** Python standard library, and Node v24 only for the replays.

**1. Exact check** (`own_check.py`, `check_all.py`, output in `logs/exact_check_all.json`)
- **Self-test PASS** (`selftest_own_check.py`, `selftest_result.json`):
  - E1 control at V is feasible and greater than U.
  - Shrunk-L, overlap, 1e-30 nudge and rotated wall-violation cases are all detected.
  - Float, decimal and non-unit-norm inputs are rejected.
  - U_LO < U < U_HI, and U_LO and U_HI are adjacent doubles.
- **Comparator cross-check** (`cmp_crosscheck.py`): my Descartes comparator agrees with the master's Sturm comparator on 11 values within 1e-60 of U.
- **Results.** 47 of 47 feasible; 47 of 47 greater than U; 0 checker disagreements. The retained reconstructions have L between 4.675530093613907 and 4.675530093613909, i.e. U + about 9.4e-12. Per-file sha256 values are in the log. Exact L values:

| file | exact L |
|---|---|
| CAL_n10W | 4.675530093613909 |
| CAL_n11W | 4.677648294974494 |
| D01_E1V_j1_best | 4.677648294974494 |
| D01_E1V_j2_best | 4.707106781195969 |
| D01_E1V_j3_best | 4.707106781195967 |
| D02_F1_11_13_best | 4.677648295176659 |
| D02_S001_j1_best | 4.707106781195969 |
| D02_S001_j2_best | 4.708507510330052 |
| M03_E1V_j1_5_bestM | 4.677648295274508 |
| M04_n15M_bestM | 4.707106781195969 |
| the six M03 caphom reconstructions | 4.67560000003–4.67560000027 |

- **Class constraints.**
  - Every designated square has width ≤ τ exactly. The smallest slack is 2.18e-9, in D02_S001_j2.
  - Wide counts, the exact narrow counts, and the witness for T(8) (7 wide squares, L ≤ V) are confirmed.
  - T(1,W) matches CM9 exactly (`control/STATUS.md`: some width > 2289/2000).

**2. Rules v2 compliance** (`rules_check.py`, output in `logs/rules_check.json`)
- **Runner code.** I read the runner v2 code (`2b14ba1b…`); it has no tolerance gate.
  - FROZEN when L ≤ U_LO. U_HI is the double nearest U.
  - NEAR_U when L ≤ NEAR_HI. NEAR_HI ≥ U + 1e-6 exactly, with 1.5e-16 to spare.
  - Residual window with L ≤ RES_HI. RES_HI ≥ U + 1e-3.
  - Files are written with the `wx` flag, so they are never overwritten.
  - The M03, M04 and M05 snapshots all have sha256 `2b14ba1b…`, and the pinned hashes match the current files.
- **Retention in practice.**
  - The 5 negative-control cases agree with my exact rule.
  - All 81 NEAR_U kinds agree with my exact rule, and no required fields are missing.
  - In the v2 logs: 0 kind mismatches, 0 missing retained files, 0 values below U.
- **Retroactive scan.** My scan agrees with the producer's.
  - Using the producer's field set gives 8204 values; my wider field set gives 11672. Either way, 0 are below U.
  - The top-level values in [U, U+1e-6] are the same 35-element multiset as the producer's, from 16 starts.
  - The v1 starts with any logged side ≤ U + 1e-3 are exactly those 16, all replayed with v2. So the v1 stage residuals that were never logged are covered.
- **Labels.** Wall-clock and deterministic labels are correct. Everything is labelled a restricted experiment, and no lower-bound inference is made.
- **Notes:**
  - **N1.** The residual clause is narrower than the literal rules text ("any residual in (-1e-9, 0)"). 170 v1 values and 1504 v2 values fall outside it. All have L > U + 1e-3, mostly contact noise around -1e-16. This is harmless for U, and the producer documents it.
  - **N2.** Rejected continuation, MBH, bisection and SLP trials never reach `retain()`. The acceptance thresholds E ≤ 1e-20 or 1e-24 (maximum penetration about 1e-10 or 1e-12) therefore still filter which below-U states can be retained. This is not the old L < U − 1e-9 gate, and the producer's phrase "after every stage" is accurate.
  - **N3.** `logs/u_bracket_v2.json` is missing.
  - **N5.** `INDEX.json` calls `exact_class.py` "independent"; it is the producer's own code. The addendum still says 31 reconstructions; the index has 37.
  - **N8.** Several provenance slips:
    - The M03 `commands.txt` leaves `--demoteSets 0;3;…` unquoted, so pasting it into bash splits the command. It also names `node runner_snapshot.js`, while the launcher actually runs `$C/runner_snapshot.js`.
    - The M03 `per_sub_batch` lists "n": 10, an unused default; the records say n_class 11 or 12.
    - The seed input files are not pinned: E1V `becac6a3…`, S001 `39843c25…`, F1 `81a5f0c0…`.
  - **N9.** The campaign records C01–M01 are covered only by `PROVENANCE_ADDENDUM_v2`. C01 and C02 have no termination field.

**3. Records vs pool vs exports** (`records_check.py`, `cfg_check.py`, `compare_replays.py`)
- `pool/` is empty, so the comparison is records vs logs vs picks vs exports. All match.
- **N6.** "4 + 1/√2 = 4.707106781195967" is wrong as written: 4 + 1/√2 = 4.7071067811865475, and the witness is about 9.4e-12 above it.
- **N7.** The demotion curves are not monotone after the W point:
  - 30 of 34 curves are non-monotone.
  - In 28 of 34, the W-point side is above the final N(n,M) side, although N(n,M) ⊂ N(n,W).
  - Example, {0}: 4.7895 at 9.03°, then 4.70796 at 8.66°, final 4.70711.
  - W-point values therefore depend on the path and are not class estimates. `campaign.json` notes the collapse; the reply leaves it out.
- **N11.** The low search power at n = 11 is confirmed: 1 of 122 N(11,W) starts and 0 of 148 N(11,M) starts reached 4.6776.

**Replay:** from the checker directory:
```
python selftest_own_check.py; python check_all.py; python rules_check.py
bash replay.sh; python compare_replays.py; python records_check.py; python cfg_check.py; python cmp_crosscheck.py
```

**Remaining gap:** Every candidate is an upper bound only. G and OPT remain open.

**Files** (under `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-02\cons-check-cons-class\`):
- own_check.py
- check_all.py
- rules_check.py
- records_check.py
- compare_replays.py
- cfg_check.py
- cmp_crosscheck.py
- replay.sh
- checkpoint.json
- logs/*.json
- replay/
