# SN-REDOCK pilot report (B-20260923-004 rev 11, part 2)

Worker `snredock`, Team B run 20260925-01, 2026-09-25. Queue revision 28 (`6943f6e7`), brief
`research/master/construction-gate-20260925/TEAM_B_NEXT.md`. Written per `control/RESULT_REVIEW.md`.

- **Preregistration.** `prereg.json` has sha256 `ae0d62fa…9435`, and all 39 pins were re-verified before any CPU.
- **Final limits.** `prereg_final_limits.json` has sha256 `dbd86172…bf0b`.
- **Ledger.** `ledger/pilot_ledger.jsonl`: 1169 events, sha256 `8a0d6d58…1e55`, hash chain intact.
- **Code check.** The non-author code check `../snredock-codecheck/CHECK.md` (sha256 `e8f6749f…31f9a4`) returned PASS.

## 1. Result card

**SN-REDOCK functionality pilot. Category: no_demonstrated_gain (Kein belegter zusätzlicher Gewinn), with
infrastructure (Technischer Fortschritt) as a secondary contribution. Validity stage: reported (author run; the
non-author pilot check is pending).**

- **Before and after.** Before the pilot, the rigid-group engine, the admission wiring and the controller were only
  implemented and code-checked. Now:
  - Stage 0 passed: 11 of 11 controls.
  - P1 (mild) had 100 successes out of 100: gate **PASS**.
  - P2 (scrambled) had 0 successes out of 100: gate **FAIL**.
  - Therefore S2 applies: **no demonstrated re-docking functionality.**
- **Contribution to OPT: none.** No bound, class, coverage or packing statement changes, and
  461300/99853 < s17 <= U is unchanged. Every exact file admitted here is E1V re-docked, at side 4.675599…,
  which lies between U and V. The master verifier compares every one of them as "greater" than U.
- **Still open.** Hypothesis H-SN of the proposal is neither proved nor refuted.
- **Proposed decision (the master decides).** Stop SN-REDOCK at this pilot and run no Stage W. Reopen only with new
  information or a new mechanism under a new queue entry (proposal section 7).

## 2. What ran

There was one invocation, `python pilot_controller_v1.py pilot`, from 01:31:09Z to 01:34:02Z UTC. It ran Stage 0,
checked the S1 gate, then ran the smoke, the freeze and Stage P. The invocation exited with code 0, wrote nothing to
stderr and was never relaunched.

- **Environment.** Python 3.12.10, Node v24.15.0, Windows 11.
- **Git (read-only).** HEAD was `f90b7b1e`. At run time `snredock/` was still untracked: the spawner had not
  committed it as the code check asked. All code was bound by the byte pins in the prereg (see section 9).

| Budget | Cap | Used |
|---|---|---|
| Stage 0 CPU | 600 s | 14.97 s |
| Smoke CPU | 600 s | 8.70 s |
| Stage P CPU | 1800 s | 129.02 s |
| Total CPU (all subprocesses, including the controller's own 3.14 s) | 3000 s | **153.02 s (2.55 min)** |
| Elapsed controller time | 3600 s | **173.66 s** |
| Summed per-start wall time (engine + admission) | none | smoke 8.11 s; Stage P 142.02 s |
| Processes | 3 | at most 3: the controller plus a job with ActiveProcessLimit 2. No spawn failure and no lingering process. |

**Operational gate: PASS.** There was no overrun, no cap event, and no start was unrun or interrupted.

## 3. Stage 0: all PASS (S1 not triggered)

| Control | Result (exact where stated) | CPU s |
|---|---|---|
| a_structure, item (a) | W and E1V have the same 13 edges, and their components equal M2. W's intra-component pairs are disjoint, all of W is contained, and its overlaps are exactly the ten M2 pairs. E1V is an exact packing. | 0.11 |
| m4 | The master's state is reproduced exactly. k goes from 7 to 11 (exact and float), edges from 13 to 24, distances are preserved and every square is contained. | 0.11 |
| c1_rigid, item (c) | On 20 rigid poses, including reflected ones, the energy has identical IEEE bits across the engine with gradient, the engine without gradient and the unchanged core_v1. The float expansion is within 1e-12 of the exact one, and the internal geometry is exact. | 0.41 |
| c2_admission, item (b) | See the admitted control records below. | 4.52 |
| c3_run + c3_verify, item (d) | The retention/negative control passed; the details follow this table. | 0.48 + 1.67 |
| c4 (cap, kill, grandchild, spawn_two, verify) | The details follow this table. | 7.55 |

**c3_run + c3_verify, item (d):**
- The best candidate and the failed/unrun metadata were kept.
- A synthetic record at U − 1e-12 went to FROZEN, and one at U + 5e-7 went to NEAR_U.
- No false admission occurred, including with a lying zero flag.

**c4 (cap, kill, grandchild, spawn_two, verify):**
- An injected 2 s cap stopped the run at 2.08 CPU-s. The running start was terminated and the rest were listed as unrun.
- After an abrupt kill, the ledger was intact and no process survived.
- Grandchild CPU was counted.
- A second concurrent child failed with error 1816.

**Admitted and rejected control records (`controls/c2/`):**

| Record | File (sha256) | Side | Outcome |
|---|---|---|---|
| E1V through the engine | `C2-E1V-ENGINE_config_raw_exact.json` (`ac9a4868…`) | 4675599/1000000 | SUCCESS; master verifier PASS, "greater" than U |
| E1V at V | `C2-E1V-AT-V_config_raw_exact.json` (`ce91c1b8…`) | 11689/2500 | SUCCESS, "equal"; master verifier PASS, "greater" |
| E1V, direct check | `inputs/e1_rational_at_V.json` (`80517f41…`) | 11689/2500 | Master verifier PASS "greater"; v2 PASS; Team A exit 0, and exit 1 with `--require-improvement` |
| W | `inputs/WITNESS_SIMPLE.json` | — | Rejected. See below. |
| SAC17 choices | `sac17_choice_minus.json` and `sac17_choice_plus.json` | — | Rejected. See below. |

- **W.** The engine gate gives FAILURE_NO_RIGID_ZERO. The forced run fails at side > V, with the ten M2 overlaps. The
  master's direct check fails with an overlap at (0,10).
- **SAC17.** Each choice is rejected with its single conflict: (7,15) for minus and (3,15) for plus. The master,
  verifier v2 and Team A all reject both.

## 4. Smoke and freeze

The smoke had 13 starts using 8.70 CPU-s. It measured costs only:

- c_eval = 4.2393e-6 s per evaluation, from 3.953 s over 932,494 evaluations;
- c_start = 0.09375 s;
- c_adm = 2 × 0.5 = 1.0 s.

The preregistered formula gives:

- B_P = 1800 s;
- a per-start budget of 7.006 s;
- max_evals = 200000 (at the ceiling), max_steps = 200 and max_local_iter = 1000.

These limits were frozen in `prereg_final_limits.json` (`dbd86172…`) before any Stage-P CPU. No outcome entered the
freeze and no threshold was changed.

## 5. Stage P: counts per stratum (order P1-000, P2-000, …, P2-099)

| Stratum | Preregistered | Success | Of which packing duplicates | Distinct | Failure | Unrun | Duplicate start | Gate (threshold) |
|---|---|---|---|---|---|---|---|---|
| P1 mild | 100 | **100** | 99 (all of P1-000, container symmetry 0) | 1 | 0 | 0 | 0 | **PASS** (>= 80) |
| P2 scramble | 100 | **0** | 0 | 0 | 100 | 0 | 0 | **FAIL** (>= 10; 0 + 0 unrun < 10) |

The gate counts preregistered successful starts, and the distinct packing count is reported beside it (the
preregistered rule). Counting distinct packings instead would give P1 1/100, but the outcome would not change: P2
fails either way.

**Every P1 success:**
- is rigid zero overlap, re-checked with identical bits on a fresh kernel;
- was reached by the initial local minimization alone: 0 basin-hopping steps and 38–96 evaluations;
- was admitted exactly (exact_admit_n_v2 at rat:V, with the own check and v2 agreeing), with master PASS on the same
  file and L_exact <= V;
- has side 4675599/1000000 raw in 96 cases and a dilation to about 4.6755990000009 in 4 cases (P1-005, P1-029,
  P1-035, P1-081).

P1 therefore exercises the local descent and the admission path only, not the discrete moves.

**P2 (float, discovery diagnostics only):**
- Every start stopped at a preregistered ceiling: max_steps 54 times and max_evals 46 times.
- The best final energy was 0.0248 (P2-019), the median 0.0523 and the maximum 0.160. No state came near zero.
- The tight sides of the best states were 4.733–4.995.
- All four move types produced new best states: kick 1191, reseat 269, exchange 252 and flip 240.
- The best state was found at median step 139.5, and at step >= 150 in 44 of 100 starts.
- The engine CPU per start was 0.52–0.81 s.

## 6. M4 (class is recomputed, never assumed)

k and the short-neighbour graph were recomputed from the actual poses for every one of the 213 start records, in the
initial and best states (float).

- **P1 initial states:** k from 8 to 17, with 13–15 edges. The mild group rotations tilt the axis-parallel squares.
- **P1 outputs:** k = 7, 13 edges, 6 components, float and exact. This is E1V's class.
- **P2 initial states:** k = 17 in 86 cases.
- **P2 best states:** k from 1 to 17, 15–23 edges, 1–4 components.
- **Exact files:** the classification was recomputed exactly and equals the stored one in all 106 admitted files
  (`post_scope_flags_v1.json`).
- No k = 7 statement is applied to any state.

## 7. Retention, S3, S4

- FROZEN and NEAR_U are empty in the smoke and Stage P: no state had side < U + 1e-6 or a residual in (−1e-9, 0).
- The best record per stratum is kept: `stages/stageP/BEST_P1.json` (P1-083) and `BEST_P2.json` (P2-019, E 0.0248).
- **S3:** no exact L < U anywhere.
- **S4:** no flag and no checker disagreement.
- No STOP event occurred.

## 8. Code-check notes N1–N5 and provenance

- **N1.** No abrupt controller death occurred and there was no resume, so the heartbeat accounting gap never arose.
- **N2.** The controller was invoked once. There was no STOP_S3 or STOP_S4, and no stage will be re-invoked.
- **N3** (partly addressed by NEW files; the prereg is unchanged). `post_scope_flags_v1.py` → `post_scope_flags_v1.json`
  applies exact checks to the 106 admitted exact files (6 from the smoke, 100 from Stage P):
  - EXT461: L > 461300/99853;
  - F15: its hypothesis fails, because 17 − k = 10;
  - C13-T135: its hypothesis is impossible, because k = 7 ≠ 4;
  - CM9: 7 tilts are proved > 9°, via min(|c|,|s|) > 0.15708 > sin(π/20);
  - H16W105: 7 widths are > 21/20.

  No file raises a flag. S1J-78, WALL-ADAPTIVE-CORE, MULTI-NOTCH, FULL-COLUMN-FENCE, UNIT-CHORD-FENCE, THREE-CORE and
  SI20 are **not** encoded; they are left to the pilot check.
- **N4.** Recorded: the master verifier runs as a subprocess of `sn_admit_v1` inside the job, so there are still at
  most 3 processes.
- **N5.** Recorded: Team A's pin is dad9678a. Team A's checker ran only in the Stage-0 c2 control, because there was no
  L < U claim.
- **Provenance deviation.** The worker directory was uncommitted at run time. Every new file is bound by the prereg's
  sha256 pins, which the controller verified (39/39) at invocation start, and by `MANIFEST_pilot_v1.json`. The source
  commit is the spawner's first commit that contains these bytes.

## 9. What the outcome means and does not mean

**What it means:**
- The implementation works as specified on known objects: every Stage-0 control passed, and E1V passes while W and
  SAC17 are rejected through the new path.
- Local rigid descent plus exact admission re-docks E1V from mild perturbations of at most 0.05, every time.
- From 100 preregistered scrambled starts, at the per-start caps of the proposal's own Stage W (200 steps, 2e5
  evaluations), the engine produced **no** zero-overlap state. Its best residual energy was 0.0248.
- The binding constraint was the per-start ceiling, not the CPU budget: Stage P used 129 of 1800 CPU-s.
- A Stage W on this engine at these caps would run the same per-start effort in its scramble arm.

**What it does not mean:**
- It is no theorem, bound, exclusion, coverage or class statement, and no evidence about U, G or s17.
- It is no statement that W's components cannot be re-docked below U.
- It is not a detection probability, and there is no comparison with the pinned route or the CMP1 population.
- It does not show that larger caps would or would not succeed. The late-improvement count (44/100) is descriptive
  only.
- The P1 pass says nothing about the discrete moves, because no P1 start used a basin-hopping step.
- Admitted files at side >= U are E1-class packings and carry no new mathematical content.

## 10. Stage-W recommendation

**None.** The gate failed (S2), and a recommendation is allowed only after a passed gate. Stage W stays unauthorized
and unrun. Measured costs are recorded for the master only: an engine start at the ceiling costs about 0.7 CPU-s, and
a P1 start about 0.06 s of engine plus 0.5 s of admission.

Any change to the caps, the moves or the seeds is now informed by these outcomes. It would need new information, a
new queue entry, a new prereg and a non-author check (proposal section 7). It must never be a rerun of this pilot.

## 11. What an adversary should attack first

1. **Is the P2 failure an implementation fault?**
   - Check the P2 start generator against the prereg distribution: centroid U[0,L]², φ U[0,π/2), d uniform on D4.
   - Check that a reseat stays inside the preregistered range.
   - Check the flip semantics: the parity is always toggled, with a random quarter turn.
2. **The counts.** Recount them from the ledger with `pilot_summary_v1.py`; the recount matches the logged counts.
3. **The duplicate verdicts** of the 99 P1 duplicates.
4. **The CPU accounting** against the per-task sums.

## 12. Replay (from this directory; never -O)

```
python pilot_controller_v1.py verify-ledger     # integrity, counts, costs (read-only)
python post_scope_flags_v1.py                   # write-once; move the old output away first
python pilot_summary_v1.py                      # write-once: PILOT_SUMMARY_v1.json, MANIFEST_pilot_v1.json
node sn_redock_v1.js start stages/stageP/jobs/P2-019.json <tmp>.json   # determinism re-run of one start
```

The pilot itself is not rerun, because the ledger refuses it.
