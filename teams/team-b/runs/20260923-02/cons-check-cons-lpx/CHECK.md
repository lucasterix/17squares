# CHECK — cons-check-cons-lpx (non-author replay check, rules v2)

Provenance: transcribed by the Team B spawner from the final reply of `cons-check-cons-lpx` (wave-5 workflow `wf_eb7965eb-8f4` (queue revision 4, 2026-09-23/24)); report `.md` writes are blocked for subagents.

**Final reply: cons-check-cons-lpx (B-CONS, checking the object cons-lpx from run 20260923-01)**

**Verdict: CONSISTENT-WITH-NOTES.** No candidate has exact L < U. My independent checker and the master verifier agree on every one of the 933 candidates. The notes below are about records and compliance. None of them changes the exact conclusion.

**1. Exact check**
- **Candidates checked:** 268 in `exact/`, 83 in `FROZEN/exact`, 102 in `NEAR_U/exact`, 1 in `gate_a`, and 479 controls in `controls/smoke_v2b`.
- **Own checker** (`own_check.py`, Fraction arithmetic, independent of producer code): all 933 are admissible and all are Sturm-greater than U. Its self-test passes, including hair-thin overlap controls with rational rotations.
- **Master verifier** (sha256 f81c4eab…904a, copied from ba22bc4): exit 0 and PASS for all 933; `--require-improvement` exits 1 for all 933.
- **Agreement:** the two checkers agree for every candidate on the exact L, on the comparison with U, and on the minimum wall margin and minimum pair gap, which match as identical strings.
- **Closest candidate:** RETRO-0060, with L − U = 2.69e-17 > 0.
- **Class constraints:** there are no violations.
  - Every square matches a stated class exactly.
  - Narrow squares are exactly at (cos, sin) = (1, 0).
  - At every grid point the class counts and signs match the stratum label.
  - All 480 E1V-multiset records use exactly the orientation multiset of `control_packing_at_V`.

**2. Rules v2 compliance**
- The v2 runner has no tolerance gate, and every LP optimum and every final SLP state is retained.
- The negative control reproduces identically.
- Campaign records carry the hashes, seeds, budgets and stopping reasons. 112 recorded hashes match the current bytes.
- The wall-clock batches are labelled as such.
- The retroactive scan is corroborated by my own independent scan.
- No lower-bound claim is made anywhere.

**3. Replays**
- **Gate (a):** the exact outputs are byte-identical to the producer's.
- **One V2a start** (V2a-S971-p0, point 0, cold start 0): bit-identical, confirming the deterministic budget claim.
- **Stated best values:** all match the exports, except the SA5–SA7 grid values; see N1.

**Notes (most important first)**
- **N1. Export files overwrite each other.** `export_scan.py` names files without the stratum. As a result:
  - The 25 S971 grid points in S2 were overwritten by S881.
  - The 45 SA5–SA7 grid points were overwritten by SA8.
  - 2 of the 3 S971P exports were overwritten.
  - 64 index entries now point to a file with a different L.
  - The SA5, SA6 and SA7 "best exact at a grid point" values survive only as index lines, and those lines carry no sha256.
- **N2. A stated error range is false.** The report says exact L at the rational angles minus the float optimum lies in [−1e-12, +6e-11]. It does not hold for:
  - `FAM_ref_4p67764831`: exact L = 4.900964434400.
  - `FAM_ref_4p68321673`: +1.13e-7.
- **N3. Residual rule not applied.** `retain_v2.js` retains by L only, so the rules-v2 residual clause (any residual in (−1e-9, 0)) is not applied. The negative control even expects a record with residual −5e-10 not to be retained. 105 lines in the V2a logs fall in that band and were neither retained nor indexed. Practical effect: none, because all of them have L > U + 2e-3.
- **N4. One gate (b) value has no state.** The apparent value 4.67553009360453 from gate (b) s101 has no logged state. The "float-equal L" pointer in RETRO_EXACT is wrong for RETRO-0100, RETRO-0101 and RETRO-0199. That value cannot be decided exactly.
- **N5. Refined exports can leave their labelled stratum.** 16 refined exports end with a class angle outside (−45°, 45°), and some of them fall into other strata when read modulo 90°. The FAM grid columns with t2 ≥ 45.15° (21 of 49 points) are opposite-sign configurations modulo 90°.
- **N6–N9 (minor).**
  - The retained values reach U + 3.47e-12, not the U + 1.2e-13 the report states.
  - The aborted V2-S971 campaign record says "EXECUTED".
  - Catalogue positions are not stored, so the admissibility flags cannot be replayed without re-solving the LPs.
  - Grid-point angles differ from their labels by up to 1.0e-3°.

**Where an adversary should start:** N4 (the gate (b) value with no state), then N1 (SA and S971 grid candidates that were lost).

---

# CHECK: cons-check-cons-lpx (Team B, run 20260923-02)

## 0. Scope and inputs
- **Object:** `teams/team-b/runs/20260923-01/cons-lpx/`. It is the working tree and was uncommitted when I checked it, so there is no immutable commit to cite. The spawner should cite the commit that adds it.
- **My position:** I did not author it, and my checker imports no producer code.
- **Inputs from ba22bc4:**
  - `inputs/verify_rational_packing.py` (sha256 f81c4eab…904a)
  - `reference_U.json`
  - `control_packing_at_V.json` (sha256 80517f41…, identical to `e1_rational_at_V.json`)
- **Label:** this is a restricted experiment (fixed rational angles). A failed cell excludes nothing, and there is no lower-bound implication.

## 1. Exact check

**Checker.** `own_check.py` works with Fractions and no tolerance:
- It checks cos² + sin² = 1 exactly.
- It checks all 68 vertices against [0, L]², with an internal cross-check using half-extents.
- For each of the 136 pairs it applies the separating-axis test on the four edge normals (u_i, v_i, u_j, v_j), using centre projections and half-widths (|n·u| + |n·v|)/2. Contact is allowed.
- For U, it proves uniqueness on (9351/2000, 11689/2500) with its own Sturm chain, then compares using the sign of p(L).

**Self-test** (`selftest_result.json`, all_ok):
- The control is admissible and greater than U.
- A square moved onto another is flagged as overlap. L reduced by the minimum wall margin plus 1e-40 is flagged as a wall violation. A non-unit (cos, sin) is rejected, and so is a float value.
- Rotated touching pairs, where the separating axis belongs to A or to B, are accepted. The same pairs shifted by 1e-40 are rejected as overlaps.

**Results:**

| Set | n | Own checker | Master verifier | `--require-improvement` |
|---|---|---|---|---|
| exact/ | 268 | admissible, greater | exit 0 PASS, greater | exit 1 |
| FROZEN/exact | 83 | admissible, greater | exit 0 PASS, greater | exit 1 |
| NEAR_U/exact | 102 | admissible, greater | exit 0 PASS, greater | exit 1 |
| gate_a | 1 | admissible, greater | exit 0 PASS, greater | exit 1 |
| smoke_v2b | 479 | admissible, greater | exit 0 PASS, greater | exit 1 |

- **Disagreements between checkers:** 0, covering exact L, the comparison, the minimum wall margin and the minimum pair gap.
- **Record integrity:** for every record, the record's sha256, L, own_check and master fields match the candidate bytes and my reruns.
- **Candidate hashes:** the sha256 of each candidate's input bytes is in `own_*.jsonl`.
- **Closest to U** (U bracket width 5e-83):
  - NEAR_U RETRO-0060: +2.69e-17
  - RETRO-0069: +8.1e-17
  - FROZEN RETRO-0027: +1.72e-16
- **Retro reconstructions:** all 185 are (10;6;1) at E1-type angles, (−39.805°, 36.624°) or mirrored.
- **Class constraints:** there are no violations.
  - In 9 FAM refined exports, classes 1 and 2 were rationalised to the same t, so the packing is effectively (10;7@t).
- **Catalogues:** all 507 exact L values in `catalogue_A/B` are greater than U. No positions are stored, so admissibility cannot be replayed.

## 2. Rules v2 compliance
- **Tolerance gate:** none.
  - `classify` retains L < U_float strictly.
  - Every LP solve goes through `retainCheck`.
  - Intermediate SLP iterates are not retained; the producer disclosed this.
- **Residual clause:** not implemented (N3).
  - The v2 negative control keeps its "U + 2e-6" record, which carries residuals of −5e-10, out of retention.
  - `retro_residual_band_index` covers v1 only. It omits FAM-p2 lines 89 and 156, whose wall residual is in the band but whose pair residual is far below it (−0.72 at line 89).
- **Controls:**
  - The negative control replays identically (`negctrl_replay/`).
  - `retro_negctrl` has all_ok.
  - smoke_v2b retained 219 apparent and 259 near lines (478), which gave 479 reconstructions; all are greater than U.
- **Records:**
  - Numeric originals are kept separately from the reconstructions.
  - PINNED_HASHES match the current bytes, as do the 112 hashes in campaign records.
  - Each V2a record has per-start seeds, a budget and a stopping reason.
  - The v1 records are labelled wall-clock, with caveats that the bytes are not preserved.
  - The V2-S971-ABORTED record has status EXECUTED and budget_kind null (N7).
- **Retroactive scan** (`my_retro_scan.json`):
  - It corroborates the producer's retention, with one exception: RETRO-0100/0101/0199 have no reconstructable state (N4).
  - The V2 and V2a logs contain no value at or below U_float + 1e-6.
  - The retained range is [U − 2.51e-12, U + 3.47e-12] (N6).
- **Labels:** the restricted-experiment label is present, and the report makes no lower-bound inference.

## 3. Records versus exports
The following stated values match the exports exactly:
- **E1S:** grid 4.675590627196; refined L − U = 4.38e-13.
- **FAM:** grid 4.677671997225, which ties at (39.63, 41.15) and (39.63, 46.15); refined 4.677648294969.
- **SA8:** grid 4.678152073984 and 4.677648294968.
- **S971:** grid 4.677871413156; refined 4.677648294968 and 4.678574827120.
- **S881:** grid 4.681409274442; refined 4.688103392576.
- **E1S systems:**
  - Cold-start member counts are 4, 8 and 3.
  - Exact values are 4.677648294966, 4.678975417071 and 4.677656581190.
- **Totals:**
  - E1S-COLD: 90 cold starts.
  - E1S-MAP: 121 points.
  - FAM: 49 points.
  - SA: 60 starts.
  - S971-POWER: 27 starts.
  - V2a: 49 and 34 starts.

Where they do not match:
- **SA5–SA7 grid values:** index lines only (N1).
- **Exact-minus-float range:** false (N2).
- **Gate (b):** the float value 4.67553009360453 and the exact value 4.675530093604667 belong to different states (N4).

**Replays:**
- **Gate (a):** `e1v_lp.exact.json` (7ed9b901…) and its exact record are byte-identical to the producer's. Only a timing field differs in the float LP output.
- **V2a start:** bit-identical.
- **Gate (b):** a wall-clock run whose `lpx.js` bytes were not preserved, so it was not replayed.

## 4. Remaining gaps
- The state behind 4.67553009360453 is not decided exactly.
- The candidates lost when export files overwrote each other can no longer be checked.
- Catalogue admissibility is unreplayed.
- Strata that were not searched are as the producer lists them.

Files are in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-02\cons-check-cons-lpx\`:
- Checker scripts: `own_check.py`, `selftest_own_check.py`, `run_master.py`, `class_check.py`, `summarize_check.py`, `my_retro_scan.py`
- Results: `check_results.json`, `checkpoint.json` (holds the replay commands), `own_*.jsonl`, `master_*.jsonl`, `class_check.json`, `summary_check.json`, `catalogue_L_check.json`, `my_retro_scan.json`
- Replays: `replay_gate_a/`, `replay_v2a/`, `negctrl_replay/`
