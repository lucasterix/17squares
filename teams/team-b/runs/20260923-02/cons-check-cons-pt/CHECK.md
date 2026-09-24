# CHECK — cons-check-cons-pt (non-author replay check, rules v2)

Provenance: transcribed by the Team B spawner from the final reply of `cons-check-cons-pt` (wave-5 workflow `wf_eb7965eb-8f4` (queue revision 4, 2026-09-23/24)); report `.md` writes are blocked for subagents.

Verdict: **CONSISTENT-WITH-NOTES**. No exact candidate has a side below U, and my own checker and the master verifier agree on all 421 files. The report could not be saved as a .md file (harness policy), so the full check text is below for the spawner to save.

**FINAL REPLY (cons-check-cons-pt, object `teams/team-b/runs/20260923-02/cons-pt/`, run 20260923-02)**

**Headline:** L < U: **NONE.** No file needs to go to Team A's `admit_indep_R2.py`. Lower-bound implication: none.

**1. Exact check** (my own Fraction checker plus the master verifier from `ba22bc4`, sha256 `f81c4eab…904a`, identical bytes)
- 421 files were checked: all 418 `*_exact.json` files in `exact/records` and `exact/pool`, plus 3 test files in `tests/out`.
- **413 are feasible and greater than U.** These are the 392 NEAR_U records, the 12 pool representatives, the 7 dilated negative controls and 2 E1 test files.
- **8 are infeasible.** The 7 undilated negative controls fail and compare less than U; one undilated E1 test file fails and compares greater.
- **Agreement:** the verdicts, the exact L strings and the minimum wall-margin strings match exactly between the two checkers. `--require-improvement` exits 1 for all 421.
- **Producer's `INDEX.json`:** its 418 decisions are reproduced exactly (feasibility, comparison with U, L, and the float minimum residuals). Every check-file hash matches the current bytes.
- **Numeric originals:** all 399 FROZEN/NEAR_U lines were compared exactly with the algebraic U.
  - The 7 FROZEN lines are the synthetic negative controls: side below U, residual about −2.6e-13.
  - The 392 NEAR_U lines all have sides greater than U.
  - Re-deriving the class of every line gives no mismatches.
- **Faithfulness of the exact files to the numeric originals:** positions agree to within 1.05e-26, angles to within 1.05e-15 rad, and the dilation factor minus 1 is at most 5.01e-13.
- **Class constraints:** none are claimed. This is the free route.

**2. Rules v2 compliance: met, with notes.**
- The retention class is a strict `L < U_FLOAT` test and is identical in v1–v4. The float value of U is above the exact U, so every smaller float side is exactly below U.
- The negative controls for v1–v4 are present. My replay of the v4 control is byte-identical to the producer's.
- Pins match for all 6 campaigns. Each campaign record has seeds, RNG states, deterministic sweep budgets and the stopping reason `sweep_budget`. No batch is wall-clock limited.
- The B2/B3 penalty is labelled as a search bias, and the report draws no lower-bound inference.

**3. Records vs pool vs exports: match.**
- Totals match: 1909 polishes, 310 clusters, 215 distinct representative sides, and a minimum L − U_float of 1.15e-14.
- 135 clusters lie outside the 0.08 balls, and the smallest side among them is 4.677976.
- The U-level counts and first sweeps match for every process. The 12 lowest clusters are the ones exported.
- The workload totals match: 124,500 sweeps, 2,365,682 quenches, 8.70e8 evaluations and 1909 polishes.
- **Deterministic replays** used byte-identical pinned copies in my `replay/` directory:
  - CAL3 p1, p3 and p2 were run to 300, 830 and 1060 sweeps with v3.
  - B1-CTRL p3 was run to 410 sweeps with v4.
  - In every case the `polish.jsonl` records and the trace lines (excluding `wall_s`) are identical to the originals.
  - The first U-level polish comes at sweeps 297, 826, 1059 and 407 respectively, as claimed.

**Notes** (none affects an exact decision)
- N1: "U level: 373 members" counts cluster 0, which spans sides from 4.6755300936 to 4.6767837. Only 337 polishes are within 1e-9 of U.
- N2: the polish budget ran out on the 4.685 replica in B2, CAL1 and CAL3 as well, not only in B1. No replica below U came close to its budget.
- N3: "E1 holds the replicas 4.665–4.677" is overstated. Several final or best states of replicas 1–3 polish to 4.6776483 in every B1 process.
- N4: two parts of the retention scope need master approval (details in §2 of the check text).
- N5: there are minor provenance gaps (details in §2 of the check text).
- N6: the manifest calls the exact files regenerable and suggests leaving them out of Git. Commit the 418 `*_exact.json` files (3.2 MB) and `INDEX.json`.
- N7: `NEAR_U/CAL1_p2.jsonl` line 29 has float residuals ≥ 0 but a high-precision residual of −4.3e-17. The dilated exact file passes.

**Attack first:** the retention-scope interpretation in N4, which is a policy question and not arithmetic.

---

# CHECK — cons-check-cons-pt (non-author replay check, construction rules v2)

- **Object:** `teams/team-b/runs/20260923-02/cons-pt/`. Uncommitted working copy; its `MANIFEST.json` lists 1508 files, all hashes match.
- **Checker:** cons-check-cons-pt. I did not author the object and imported none of its code.
- **Writable directory:** `teams/team-b/runs/20260923-02/cons-check-cons-pt/`.
- **Inputs:** `git show ba22bc4:research/master/open-search-20260923/{verify_rational_packing.py, reference_U.json, control_packing_at_V.json}` → `inputs/` (sha256 `f81c4eab…904a`, `5442c892…fa47`, `80517f41…dc70`). These equal the producer's copies.

## 1. Exact decisions

**Checker:** `own_exact_check_v1.py` (Python stdlib; sha256 `5b5614fa…8681`).
- **Input:** only integer or p/q strings are accepted, and `cos²+sin²=1` must hold exactly.
- **Containment:** all 68 vertices `c ± a ± b` (a = (cos, sin)/2, b = (−sin, cos)/2) are compared with the closed walls.
- **Pairs:** all 136 pairs, with no pre-filter. On each of the four unit edge normals, the check uses the support-radius form `|Δ·n| − (|a_i·n|+|b_i·n|) − (|a_j·n|+|b_j·n|)`, not vertex enumeration. The pair is admissible iff the maximum over the four normals is ≥ 0 (separating-axis theorem; contact allowed).
- **U:** isolated by my own Vincent/Descartes transform `(1+t)^18 p((a+bt)/(1+t))` on (9351/2000, 11689/2500). It has exactly 1 sign variation, so there is exactly one root in the interval. L is compared by the sign of p(L); there is no Sturm sequence or bisection bracket.
- **Selftest (PASS):**
  - U = 4.67553009360455095163411127048…
  - The control packing at V passes and compares greater.
  - The control with L reduced by 1e-5 fails (wall margin −2.52e-6).
  - The control with two coincident squares fails.

**Results** (`out/own_exact.jsonl`, `out/master_verifier.jsonl`)

| Set | Files | Own checker | Master verifier | `--require-improvement` |
|---|---|---|---|---|
| NEAR_U, dilated | 392 | feasible, greater | PASS, greater | exit 1 |
| pool, dilated | 12 | feasible, greater | PASS, greater | exit 1 |
| FROZEN negative controls, dilated | 7 | feasible, greater | PASS, greater | exit 1 |
| FROZEN negative controls, undilated | 7 | infeasible, less | FAIL | exit 1 |
| `tests/out` E1 files | 3 | 2 feasible and greater; 1 undilated fails and compares greater | same | exit 1 |

- **Disagreements between the checkers:** 0, including identical exact L strings and minimum-wall strings.
- **Smallest feasible exact side:** 4.675530093605485 (`NEAR_U__B1-CTRL_p1__L26_dil_exact.json`), which is greater than U.
- **Producer's `INDEX.json`:** all 418 decisions reproduced exactly.

**Numeric originals** (`out/own_numeric.jsonl`; exact decimal L versus the algebraic U; 60-digit Decimal residuals)
- The 7 FROZEN lines are exactly below U. They are the synthetic controls at U − 1e-12, with residuals −1.5e-13 (wall) and −2.6e-13 (pair).
- The 392 NEAR_U lines are exactly above U, in the range 4.6755300936045625 to 4.675530950435662.
- Re-deriving the retention class of every line gives 0 mismatches.
- The high-precision residuals agree with the stored floats to within 8.3e-16. One record (CAL1_p2 line 29) is at −4.3e-17 in high precision (see N7).
- **Faithfulness** (`faithfulness_v1.py`): all 418 exact files match their numeric originals, with positions within 1.05e-26, angles within 1.05e-15 rad and dilation factor minus 1 at most 5.01e-13. All 399 `*_numeric.json` files are content-identical to their source lines.
- **Dilation lemma:** `exact_export_v1.py` only uses it to choose k; the new gap ≥ kg + (k−1) holds because H ≥ 1, and the new wall slack ≥ kw + (k−1)/2. The decision rests on the exact recomputation, which I re-did independently.

## 2. Rules v2 compliance

**Retention class** (`classify`, identical text in v1–v4)
- APPARENT_IMPROVEMENT iff L < U_FLOAT; NEAR_THRESHOLD iff L ≤ U_FLOAT + 1e-6 or some residual lies in (−1e-9, 0).
- U_FLOAT = 4.675530093604551 is above the exact U, and the next float down is below it, so the float class boundary is exact.
- There is no side tolerance: PASS.
- **Scope note (N4):**
  - Chain states at L_r < U are submitted to retention only if their quenched energy E ≤ 1e-16.
    - The energy sums up to 204 squared violations, so a state with every residual in (−1e-9, 0) could reach about 2e-16.
    - The E ≤ 1e-16 threshold is therefore not strictly implied by the residual rule.
  - SLP trial iterates whose repaired residuals stay negative are discarded without retention.
  - The producer discloses both as an interpretation. Retaining literally every chain state is infeasible. The master should accept or amend the interpretation.

**Energy** (ptcore_v1/v2)
- H = ½ + (|cos φ|+|sin φ|)/2 is the same on all four normals.
- E = 0 iff the configuration is admissible under the separating-axis theorem.
- The pair skip at |Δ| ≥ √2(1+m) is valid. Consecutive normals of the Minkowski difference are at most 90° apart, so the gap is at least dist/√2 ≥ |Δ|/√2 − 1.
- SLP accepts a step only if the repaired float residuals are ≥ 0 and L decreases.
- In the logs: 0 of the 1909 polishes have a negative float residual, and 0 are below U_FLOAT.

**Negative controls**
- Present for v1–v4: U − 1e-12 goes to FROZEN, U + 5e-7 to NEAR_U, and U + 2e-6 is not retained. The residual unit cases are correct.
- My replay of `node pt_runner_v4.js --negative-control` produces output identical to `control_run/negative_control_pt_runner_v4.json`, and the FROZEN line is identical.

**Provenance**
- `pins.json` of all 6 campaigns matches the current bytes.
- All runner records carry file hashes matching the current files.
- Each `final.json` has the seed, RNG state, sweeps and `termination_reason = sweep_budget`. Per-process wall times are recorded; no batch is wall-clock limited.
- The B3 reduction from 12,000 to 10,000 sweeps was recorded in `pins.json` before the start.
- **Gaps (N5):**
  - Negative-control records carry only the algorithm string, with no file hashes.
  - The v1 and v4 control files contain appended lines from 2 and 3 runs, while `control_run/` keeps only the last output.
  - The 47 post-hoc NEAR_U records name `identify_v1.js` without a hash; its hash `89eae3c6…` appears only in `MANIFEST.json`.
  - CAL3 p1 `final.json` is labelled RECOVERED and has no file hashes or wall seconds; `pins.json` covers the bytes.

**Retroactive near-U scan**
- `pool_v1.json` covers all 1909 runner polishes.
- The post-hoc identification ran 144 polishes; 47 were retained, which matches the rule, and none is below U.
- My scan of the smoke run and test runs (`smoke/run1` and 4 runs under `tests/`) finds nothing at or below U + 1e-6.

**Labelling**
- The free route has no geometric restriction.
- B2/B3 rejection is labelled "SEARCH BIAS (not a restriction)".
- The lower-bound implication is "none" everywhere.

## 3. Records vs pool vs exports

- **Polish logs:**
  - 1909 outputs in total.
  - U-level polishes (within 1e-9) per process:
    - CAL1: 36/31/42, first at sweeps 493/941/179.
    - CAL2: 1/5/1, first at 952/492/2046.
    - CAL3: 16/7/13, first at 297/1059/826. CAL3 p1 has 17 NEAR_U records because one is within 1e-6 but outside 1e-9.
    - B1: 57/52/23, first at 729/1625/407.
    - B2: 2/32/19, first at 9017/759/457.
    - B3: 0.
  - The NEAR_U file counts equal what the rule requires.
- **Pool:**
  - 1909 records, 310 clusters, 215 distinct representative sides, 0 below U, minimum L − U_float of 1.15e-14.
  - 135 clusters outside 0.08, with smallest side 4.677976438.
  - The input hashes match. The exported set is exactly the 12 lowest clusters, with identical configurations.
- **Report statements that match:**
  - Best polished sides: B1/B2 4.6755300936045625, B3 4.707106781186558.
  - Best E at 4.66: B1 1.6673e-4, 1.6666e-4, 1.6659e-4; B2 2.37e-4, 2.52e-4, 2.35e-4; B3 7.40e-4.
  - Penalty rejections: B2 12,087–19,614 moves and 7,177–11,071 swaps; B3 5,152–6,509 moves and 459–569 swaps.
  - Workload: 124,500 sweeps, 2,365,682 quenches, 8.70e8 evaluations. Wall ranges match. Post-hoc sides are 4.6776483 for B1 at 4.66, 4.6801253 for B2, and 4.7071068 for all of B3.
- **Report statements that are loose:**
  - N1: the 373 members of the "U level" cluster include sides up to 4.676784.
  - N2: the replica at 4.685 ran out of polish budget in B2, CAL1 and CAL3 too.
  - N3: the B1 statement "E1 holds 4.665–4.677" is overstated.
- **Calibration-gate replays** (`compare_replay_v1.py`, `out/replay_compare.jsonl`): CAL3 p1 to 300 sweeps, p3 to 830 and p2 to 1060 (v3), and B1-CTRL p3 to 410 (v4). In every case the polish records and trace lines (excluding `wall_s`) are identical, and the first U-level polish comes at sweeps 297, 826, 1059 and 407 as claimed.

## Replay

Run from `teams/team-b/runs/20260923-02`:
- `python cons-check-cons-pt/own_exact_check_v1.py selftest`
- `python cons-check-cons-pt/own_exact_check_v1.py exact cons-check-cons-pt/out/own_exact.jsonl $(cat cons-check-cons-pt/exact_list.txt)`
- `python cons-check-cons-pt/run_master_verifier_v1.py cons-check-cons-pt/out/master_verifier.jsonl cons-check-cons-pt/exact_list.txt`
- `python cons-check-cons-pt/own_exact_check_v1.py numeric cons-check-cons-pt/out/own_numeric.jsonl cons-pt/FROZEN/*.jsonl cons-pt/NEAR_U/*.jsonl`
- `python cons-check-cons-pt/{records_vs_pool_v1,provenance_scan_v1,faithfulness_v1}.py cons-pt`
- Then, in `cons-check-cons-pt/replay`:
  - `node pt_runner_v3.js --spec ../../cons-pt/campaigns/CAL3/spec_p1.json --out CAL3_p1_300 --maxSweepsThisRun 300`
  - `python ../compare_replay_v1.py ../../cons-pt/campaigns/CAL3/p1 CAL3_p1_300 300`
  - Repeat for the other three replays listed in §3.
  - `node pt_runner_v4.js --negative-control`

**Verdict:** CONSISTENT-WITH-NOTES. No exact discrepancy; notes N1–N7 are open.

Files are in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-02\cons-check-cons-pt\`:
- `checkpoint.json`
- `own_exact_check_v1.py`
- `run_master_verifier_v1.py`
- `records_vs_pool_v1.py`
- `provenance_scan_v1.py`
- `faithfulness_v1.py`
- `compare_replay_v1.py`
- `exact_list.txt`
- `inputs/`
- `out/`
- `replay/` (1.1 MB, regenerable)
