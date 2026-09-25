# SN-REDOCK part 1: implementation and preregistration (B-20260923-004 rev 11)

Worker `snredock`, Team B run 20260925-01. Queue revision 28 (`6943f6e7f78beb3605895f4732462cd02a3b83cb`).
Brief: `research/master/construction-gate-20260925/TEAM_B_NEXT.md` (RR-075/076, finding M4).

**Status.** Code, controls and the immutable `prereg.json` are written. No stage has run: no Stage 0, no smoke,
no Stage P and no Stage W. Stage W is not authorized. The only computation was labelled unit tests of this
worker's own functions, about 5 CPU-s in total (cap 120 CPU-s); see `unit_tests/UNIT_TESTS_v1.json`.
These are functionality tools. They make no packing, bound or class claim.

- `prereg.json` sha256 `ae0d62fa31e8b0ceb58a575cfe4fe9f52ca9872f06509ebde2f49ad0a4389435`. The same value is in
  `prereg.sha256` and `checkpoint.json`.
- The controller refuses to run if this hash, or any of the 39 pins inside `prereg.json`, has changed.

## 1. Files

| File | Role |
|---|---|
| `sn_redock_v1.js` | Rigid-group engine. It calls the unchanged `inputs/core_v1.js` for the energy and the PRNG, and checks the core's sha256 when it loads. |
| `sn_classify_v1.py` | M4 classifier (exact and float) and the duplicate rule. |
| `sn_exact_expand_v1.py` | Exact (Fraction) mirror of the engine's expansion, used by the controls. |
| `sn_admit_v1.py` | Admission wiring: exact_admit_n_v2, the master verifier and Team A's checker. |
| `winjob_v1.py` | Windows Job Objects: aggregate CPU of all descendants, process limit, kill-on-close. |
| `pilot_controller_v1.py` | Controller for Stage 0, smoke, freeze and Stage P. It enforces the caps and keeps the fsync'd, hash-chained ledger. |
| `make_pieces_v1.py` → `pieces_E1V_v1.json` | E1V's six groups, recomputed exactly from the short-neighbour graph. |
| `fetch_inputs_v1.py` → `inputs/`, `inputs/INPUTS.json` | Pinned copies taken from immutable blobs. |
| `make_prereg_v1.py` → `prereg.json`, `prereg.sha256` | The preregistration, write-once. |
| `controls/` | The Stage-0 control scripts, the test plans and `core_energy_only_v1.js`. |
| `unit_tests_v1.py` → `unit_tests/UNIT_TESTS_v1.json` | Labelled unit tests. They refuse to run once the prereg exists. |

## 2. Pins (P3)

Every input is copied from an immutable blob with `git show <full commit>:<path>` and checked against its sha256.

| Copy | Commit | sha256 |
|---|---|---|
| `core_v1.js` | `e51c611d6345a95a415ab5f856ece2b05156a0ea` | `d517369f…57ce` |
| E1V | `532630f17e9535d243be44a00e4347a9252f4e56` | `80517f41…dc70` |
| W | `1a66aa9b9c36af8a87fea6fc62318bf57ac7cf9c` | `1436aff5…1628` |
| CLASS_INVARIANCE_CHECK.json | `6943f6e7…` | `8861bb7f…7a82` |
| SAC17_POSES.json | `5b7ff7463ee15f4ea31e3e4199e2ab6e5ad8f812` | `d8223b64…834f` |
| SAC17 choice minus | `2c9ec41a53775c8c9d822d9508ac9f92bd9af5e5` | `fd44a492…f79b` |
| SAC17 choice plus | `2c9ec41a53775c8c9d822d9508ac9f92bd9af5e5` | `30899520…2326` |
| exact_admit_n_v2.py | `2c9ec41a…` | `960eb2a2…1499` |
| verify_rational_packing_n_v2.py | `2c9ec41a…` | `4ff58184…e5c4` |
| retro reference_U.json | `2c9ec41a…` | `5442c892…fa47` |
| master verify_rational_packing.py | `00050cfb2c501071290a4d37526d1005927efcbd` | `f81c4eab…904a` |
| master reference_U.json | `00050cfb…` | `5442c892…fa47` |
| Team A admit_indep_R2.py | `dad9678a400cfde72101cac04a35d95831da23f1` | `6549fc62…87ae` |

- The v2 admission tools are pinned because they are the versions that actually run.
- The governing documents are pinned by commit, path and sha256 in `prereg.json` → `documents`. They include the
  proposal and the addendum at `bdf5c334`, CONSTRUCTION_RULES_v2 at `1d02937e` and M1 `ADMISSION.md` at `6943f6e7`.
- The new files of this directory are pinned by their bytes. Their source commit is the spawner's first commit
  that contains them; the controller records `git rev-parse HEAD` read-only at run time.
- kfield.py is not used: E1 enters only through the exact E1V.

## 3. Rigid parametrization and energy

The groups are E1V's six components: {0,3,4,5,7,8,13}, {1}, {2,6,9,15}, {10}, {11,12,16} and {14}.
Group q has:

- a reference centroid g_q, the mean of its member centres;
- offsets o_i = c_i − g_q;
- frame angles θ_i.

The parameters are (X_q, Y_q, φ_q) and a D4 element d_q in 0..7. The element splits into r = d & 3 quarter turns
and f = d >> 2, a reflection y → −y applied first:

- M(d) = Rot(rπ/2)·diag(1, (−1)^f). M(d)·o is exact in doubles, because it only swaps and negates coordinates.
- centre_i = (X_q, Y_q) + Rot(φ_q)·M(d_q)·o_i.
- θ_i' = φ_q + (−1)^f·θ_i.

**Why the frame formula is right.** Refl·R(θ) = R(−θ)·Refl and Refl·Q = Q, and Rot(π/2)·Q = Q. So the rπ/2 term does
not change the square, and θ' describes exactly the image of the square under the isometry. Reflections are
orientation-reversing isometries, so they preserve every distance and every separating gap.

**Redundancy.** (φ, r, f) and (φ + rπ/2, 0, f) give the same squares, and so do all 8 elements for a singleton group.
Distinct counts are therefore never taken from parameters, only from the expanded poses (section 5).

**Energy.** The rigid energy is `core_v1.energy(z(p, d), L)` on the expanded 17-square poses: the same call with
the same inputs. It is the sum of squared SAT penetrations plus squared wall violations. Energy 0 only sets the engine
flag `rigid_zero_overlap`. That flag also requires a fresh-kernel recheck with identical bits.

- The gradient is the chain rule of the core's 3N gradient.
- The L-BFGS is a generic re-implementation of the core_v1 logic: Etol = 0, and a hard evaluation budget that is
  checked before every evaluation.

**Search per start.** One L-BFGS minimization, then rigid basin hopping. The moves are:

- kick, 0.5: scale 10^U[−4,−1];
- D4 flip, 0.2;
- exchange of two centroids, 0.15;
- re-seat at a uniform point, 0.15.

A move is accepted if it lowers the energy, otherwise with probability 0.05. The run stops at energy exactly 0, at
max_evals or at max_steps. The Stage-W extras (bisection and full-DOF polish) are not implemented.

**Search side.** 4.675599 = V − 10^-6.

- Zero energy is reached on boundary-touching states.
- The established reconstruction then dilates by k ≤ 1 + 10^-12.
- Searching 10^-6 inside V lets such a state be admitted at exact side ≤ V. This makes the task harder, never easier.
- E1V fits: its float bounding box is 4.675585, and its wall slack at V is 7.48e-6.

## 4. M4 and admission

**M4.** Every ledger `start_end` records the float classification of the initial and best states:

- tilts > 1/64 with a 1e-9 margin;
- short-neighbour edges |c_i − c_j|^2 < 5/4, exact on the binary values;
- components.

Every admitted exact file carries `classify_exact`. There, k is decided exactly by alternating Taylor bounds of
sin(1/64), and the edges are exact rationals. Group labels are recorded only as the parametrization. No k = 7
statement is applied anywhere.

**Stage-P success.** A start succeeds only if all of the following hold:

- `rigid_zero_overlap`;
- exact_admit_n_v2 with reference `rat:11689/2500` finds an exactly feasible file (raw, or dilated by its lemma) where
  the own check and verifier v2 agree and the comparison is less or equal;
- the master verifier returns PASS on the same file;
- L_exact ≤ V, compared as a Fraction.

**How the tools run.**

- exact_admit_n_v2 runs in-process through `decide()`, the function its own CLI calls, after a hash check. A CLI call
  would put a third live process under the controller.
- The master verifier and Team A's checker run through their CLIs.

**The L < U route (S3).**

- When it runs: the master verifier compares an admitted file as less than U, or a zero-overlap state's float tight
  side is below U + 1e-6. In the second case the exact_admit U reference is used after translating the state to its
  bounding box.
- What it requires: master `--require-improvement` exit 0 and Team A `admit_indep_R2.py --require-improvement` exit 0.
- If the checkers disagree, S4 is set.

**Consistency flags (S4).** These are escalation flags, not determinations:

- side ≤ 461300/99853;
- fewer than 3 tilts > 1/64 at side ≤ V;
- max tilt ≤ 9° at side ≤ V.

**Forced and synthetic records.** `--force` is for controls only. Forced or synthetic records are never counted.

## 5. Duplicate rule and gate

**Distinct-success count.** A success is a packing duplicate if its expanded poses match an earlier success of
the same stage under these conditions:

- label-free matching;
- under one of the 8 container symmetries;
- |dx| and |dy| ≤ 1e-3, and the frame angle modulo π/2 within 1e-3 rad;
- ambiguous matches count as duplicates.

**Why label-free is justified.** A packing is a set of congruent squares. Label-free matching merges at least
everything a label-ordered rule would merge, or a rule that ignores labels only within identical-shape groups. So it
can never inflate the distinct count.

**Duplicate starts.** A start whose initial expanded poses equal an earlier start's, label-wise within 1e-9 with
angles taken mod π/2, is marked `duplicate_start` and counted once.

**Functionality gate.** The gate counts successful preregistered starts. Each start counts at most once, and
duplicate_start is excluded. The thresholds are P1 ≥ 80/100 and P2 ≥ 10/100:

- PASS if the successes reach the threshold;
- FAIL if the successes plus the unrun starts are below it;
- INCOMPLETE otherwise.

The distinct count is reported beside the gate. P1 re-docks to one known answer by design, so most of its successes
are expected to be duplicates.

## 6. Controller, budgets and ledger

**CPU accounting.** Every task runs in a Job Object. It is created suspended, assigned to the job and then resumed.

- Job accounting covers all descendants, including terminated ones. The controller's own process CPU is added.
- Caps are checked every 0.1 s and before each task: Stage 0 600 s, smoke 600 s, Stage P 1800 s, total 3000 CPU-s
  and 3600 s elapsed. They are cumulative across invocations.
- A backstop on job user time is also set.

**Processes.** At most 3 processes are live: the controller plus ActiveProcessLimit = 2 (serial scheduling).
KILL_ON_JOB_CLOSE ends every task if the controller dies.

**On a cap.** The job is terminated, the running start is marked UNRUN_TERMINATED and every later start is listed
UNRUN with its seed metadata.

**Costs recorded.** Three measures are kept separately:

- CPU;
- summed per-start wall time (engine plus admission);
- elapsed controller time.

**Ledger.** `ledger/pilot_ledger.jsonl` is append-only.

- Each line is fsync'd.
- Each line carries `prev_sha256`, the hash of the previous line.
- A torn tail is recorded by the next writer.
- Heartbeats are written every 5 s.

**Retention (CONSTRUCTION_RULES_v2).**

- Raw engine records are kept, write-once.
- FROZEN/ holds states with container side < U, or zero-overlap states with tight side < U.
- NEAR_U/ holds states with side in [U, U + 1e-6] or a residual in (−1e-9, 0).
- Records are copied before any exact repair.
- The best candidate per stratum is tracked.

**Final limits (freeze).** The formula uses smoke cost only:

- c_eval: the engine CPU of the 10 ceiling starts divided by their evaluations;
- c_start: the maximum over the 2 minimal starts;
- c_adm: 2 × the maximum over 3 fixed admissions of SMOKE-ID-000;
- B_P = min(1800, 3000 − used, 0.9 × (3600 − elapsed));
- b = (0.9·B_P − 200·(c_start + c_adm)) / 200;
- max_evals = min(200000, ⌊b / c_eval⌋);
- max_steps is 200 if max_evals is at the ceiling, otherwise it is scaled down in proportion;
- max_local_iter = 1000;
- Stage P runs only if max_evals ≥ 1000.

The ceilings are the proposal's Stage-W per-start caps. The limits are written to `prereg_final_limits.json`
(write-once, hashed, logged in the ledger) before any Stage-P CPU. c_eval is a cost ratio: faster-finishing starts
amortize more start-up, which makes it more conservative.

**Seeds and order.** Stage P runs P1-000, P2-000, P1-001, … P2-099. The seeds are (1001, i) for P1 and (1002, i) for
P2. The smoke uses 2001–2004 and the controls use 3001–3250. All RNG initial states are distinct; this was asserted
when the prereg was written.

**Stop rules (text in prereg).**

- S1: a Stage-0 failure stops everything.
- S2: a gate FAIL records "no demonstrated re-docking functionality".
- S3: an exact L < U stops all CPU and preserves the bytes.
- S4: a contradiction or a checker disagreement means escalation.
- S5: a cap means stopping and listing the unrun starts.

## 7. Stage-0 controls (implemented, not run)

1. `a_structure`, proposal item (a): the components of W and E1V equal M2 and have the same 13 edges. W's
   intra-component pairs are disjoint and all of W is contained. Its overlaps are exactly the ten M2 pairs. E1V is an
   exact packing.
2. `m4`: the exact rigid motion of W's {2,6,9,15} by (3/5, 4/5) with the bounding box recentred, built with
   `sn_exact_expand_v1`.
   - It must equal the master's state exactly.
   - k must go 7 → 11, by the exact classifier on both states and by the float classifier on the moved state.
   - The distances must be preserved and every square contained.
3. `c1_rigid`, control (1) and proposal item (c): 20 rigid poses with rational rotations, including reflected
   groups.
   - Energy bit-equality: engine with gradient = engine without gradient = unchanged core_v1 alone in a separate
     process, with identical IEEE-754 bits and no tolerance.
   - The float expansion is within 1e-12 of the exact expansion. Justification: fewer than 20 double operations on
     magnitudes ≤ 5.
   - Internal distances, intra-group separating gaps, unit frames and relative angles (reversed under reflection) are
     all exact.
4. `c2_admission`, control (2) and proposal item (b):
   - E1V passes at side ≤ V through the engine and the new wiring.
   - E1V exact at V is SUCCESS with 'equal'. The master verifier compares it as greater than U, and Team A gives exit 0,
     or 1 with require-improvement.
   - W and both SAC17 choices are rejected. Each first fails the engine gate. When forced, W shows the ten overlaps and
     each SAC17 choice its single named conflict; none is admitted at ≤ V. Direct checks by the master verifier,
     verifier v2 `--all-conflicts` and Team A reject them too.
5. `c3_run` + `c3_verify`, control (3) and proposal item (d): the real controller runs on a test plan.
   - It keeps the best candidate, the failed start's metadata and 2 unrun starts with seeds.
   - It retains the synthetic side U − 1e-12 in FROZEN and U + 5e-7 in NEAR_U.
   - Neither record, even with a lying zero-overlap flag, is admitted.
6. `c4_*`, control (4):
   - An injected 2 CPU-s cap terminates the running start, lists 5 unrun starts, and CPU stays ≤ cap + 1 s.
   - An abrupt kill of a controller after 4 s leaves an intact ledger that ends inside a start, and leaves no live
     child.
   - Grandchild CPU is counted.
   - A second concurrent child fails with 1816.

**Process limit in test plans.** Test plans run engine starts without admission. The reason is the process cap:
outer controller + inner controller + admission + verifier would make 4 processes. Admission is exercised by `c2` and
`c3_verify` instead.

## 8. Replay

Run these from `teams/team-b/runs/20260925-01/snredock/`, with Python 3.12 and Node 24, on Windows. Never use `-O`.

```
python fetch_inputs_v1.py --check          # 14 pinned copies
python make_pieces_v1.py                   # regenerates pieces_E1V_v1.json (sha 5680533e...)
python pilot_controller_v1.py pilot        # PART 2 ONLY, after the non-author code check
python pilot_controller_v1.py status       # counts, costs, interrupted starts
python pilot_controller_v1.py verify-ledger
node sn_redock_v1.js start stages/stageP/jobs/<id>.json /tmp/x.json   # determinism re-run of one start
```

A determinism re-run reproduces every field of the record except `cpu_us` and `wall_ms`. This holds with the same
Node binary; `Math.cos` and `Math.sin` may differ across V8 versions.

## 9. Notes for the non-author check

**Limits of this work.**

- The controller is Windows-only: it needs Job Objects and raises elsewhere.
- The integration controls have not been executed. Only unit tests of functions ran.
- The engine constants were fixed without any outcome.

**Decisions for the checker to examine.**

- Gate on successful starts, not on distinct packings.
- The search side is V − 1e-6.
- exact_admit_n_v2 runs in-process.
- The consistency flags are escalation flags.
