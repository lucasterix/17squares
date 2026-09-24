<!-- Materialized by the Team A spawner from the worker's structured final output (wf_c863bfae-48e). -->

# Result — ext461-replay-2 (r2): PASS

## Summary

EXT461 replay r2: PASS. I made the guard fix as a copy (ext461_guard_v2.py). It catches the killpg PermissionError, falls back to killing each group member, uses ps to check which processes are still alive, and always writes the sidecar record. Its self-test passes, including a case that forces the killpg PermissionError. I ran the approved plan changed only to use guard v2, a 14400 s limit for step 04 and --jobs 2, into a fresh r2 directory. Steps 02-08 all exited 0 (step 04 took 1968.8 s) and the postflight printed POSTFLIGHT PASS. The comparison with the published evidence found 42 fields equal and 0 differences. Comparing r2 with r1 and checking both engines range by range gave 0 fails. Results: all 7853 intervals, both engines with identical histograms, minimum 1000020517 (row 6237 only), budget 16998427356, surplus 1921433, margin 1/10^12. r1 is preserved untouched. The harness refused REPORT.md, so the report is REPORT.txt; REPORT.md is a stale early stub.

## Report

# ext461-replay-2: the one retry of the EXT461 fresh complete replay (A-20260924-010, run 20260924-04)

The harness refused REPORT.md, so this REPORT.txt is the report. The REPORT.md in this directory is an early progress stub (it still says IN PROGRESS). This file supersedes it.

- **Claim / family:** EXT461. This is the external claim that s_17 > 461300/99853 = 4.6197910929...
  - Source: Kleddamag/17-squares-certified-bound v1.0.0, a weighted two-of-three covering with strict cores.
  - This file is a replay record, not a new claim, so there is no claim.json.
- **Pin:**
  - External commit a499e2c739ce7853fa04c8bcdc85caf1c2b01b37 (MIT).
  - Certificate sha256 0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec.
  - Reconstructed secondary checker b145b1eb...faa4.
  - Queue revision 8 (8aa475b).
- **Status: REPLAY PASS (r2).**
  - Setup PREFLIGHT PASS.
  - Steps 02-08 all rc=0 under the sandboxed guard v2, including step 07's cmp.
  - verify.py printed PASS_TWO_COMPLETE_EXACT_REPLAYS.
  - The approved postflight printed POSTFLIGHT PASS with 0 fails.
  - Compared with the published release-replay: COMPARE_EQUAL, 42 fields equal, 0 differences, fresh=True.
  - Compared with r1 and per range across engines: R1R2_COMPARE_PASS, 0 fails.
- **Evidence level:** "our partial checks", now with a complete fresh replay of the computational premise.
  - Full acceptance still needs ext461-indep and the ledger integration with ext461-analytic (SOUND, CONDITIONAL on
    this premise).
  - Master acceptance is not reached.
- **Notation:**
  - E = /private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461
  - RUN = $E/runs/ext461-replay-2/r2
  - H = teams/team-a/runs/20260924-03/ext461-code
  - D = teams/team-a/runs/20260924-04/ext461-replay-2
- **r1 preservation:** r1 is untouched (last mtime 03:02 local, before this worker started) and was used read-only.

## 1. Guard fix

`ext461_guard_v2.py` (sha256 bef1dc7103fc5844e9fe58681c7b48c348f1d00c86e5861da8d1b4f75a589f9c) is a copy of the approved `$H/ext461_guard.py` (c9f4dcd2...091f). The diff is `ext461_guard_v2.diff`.

The only functional change is to the kill and liveness path (OBJ-R1):
- `kill_group()` catches ProcessLookupError and PermissionError from killpg and falls back to `os.kill` on each live group member, found with /bin/ps. It never raises.
- Liveness comes from ps (non-zombie members of the pgid), not from the EPERM of killpg(pgid, 0).
- The sidecar is written in a `finally` block.
- The sidecar gains three fields: guard_version, kill_log and remaining_members_after.

Everything else is unchanged: the environment whitelist, the empty cwd, the proxy tripwire, the sandbox-exec profile, the new session and the exit codes.

Self-test `guard_v2_selftest.py` (69c31f13...0b81) printed SELFTEST PASS []:

| Test | What it checks | Result |
|---|---|---|
| T1 | normal run in the sandbox | rc 0 |
| T2 | exit status passed through | rc 3 |
| T3 | timeout of a process tree that ignores TERM | rc 124; tree killed; remaining [] |
| T4 | the same, with killpg forced to raise PermissionError on every call (the r1 crash path) | rc 124; per-member kill fallback; remaining []; sidecar written |
| T5 | connect to TEST-NET 192.0.2.1 in the sandbox | refused locally with PermissionError |
| T6 | child environment | keys within the whitelist |

## 2. Plan copy

`ext461_replay_plan_v2.sh` (089bb3f8...28c2) differs from the approved plan (a96de264...d390) only as the brief orders. The diff is `ext461_replay_plan_v2.diff`.
1. The guard is v2.
2. Step 04 runs under a 14400 s limit (was 3600).
3. JOBS=2 (was 1).

The preflight (9a0cf419), postflight (763c2579) and compare_ext461.py (35c03b19) are unchanged; their hashes were checked before use.

Disclosed: --jobs 2 means 4 compute processes while both engines run. The brief's order overrides the earlier two-process amendment. The load average was 43-55.

## 3. Execution

Before starting, ps at 01:38Z showed no EXT461 verify, replay or secondary process. The ext461-indep sweeps had ended, and only the unrelated c14x_verify was running. RUN was fresh.

| Step | Command (via guard v2) | Time (UTC) | Exit | Result |
|---|---|---|---|---|
| setup | plan `setup` | 01:38:32 | 0 | PREFLIGHT PASS (venv 3.12.13, optimize 0, node v26.0.0) |
| 02 | check_integrity.py | 0.21 s | 0 | PASS, 81 files |
| 03 | prepare_secondary.py --source (offline) | 0.19 s | 0 | sha gate and cmp passed |
| 04 | verify.py --jobs 2, 14400 s limit | 01:38:39 → 02:11:27, 1968.8 s | 0 | PASS_TWO_COMPLETE_EXACT_REPLAYS; JS 1004.2 s; Python 1966.3 s |
| 05 | independent_controls.py | 364.7 s | 0 | PASS_INDEPENDENT_EXACT_CONTROLS |
| 06 | verify_upper.py | 0.20 s | 0 | PASS |
| 07 | schema audit + cmp | 0.32 s | 0 / 0 | byte-identical |
| 08 | integrity post-check | 0.15 s | 0 | PASS |
| run | whole run phase | 01:38:38 → 02:17:33 | 0 | PHASE run DONE |
| post | plan `post` | 02:17 | 0 | POSTFLIGHT PASS, fails [] |

After the run, no process of RUN remained and cwd, home and tmp were empty.

## 4. Postflight and comparisons

### Postflight

The postflight re-derived the following from the raw outputs:
- rows 0..7852, each exactly once;
- every row minimum in [1000020517, 2^53) and not a sentinel;
- slabs > 0 on every row;
- the histogram recomputed from the rows;
- the JS ranges [0,3926) and [3926,7853) contiguous, with empty escape rows;
- the two engines' histograms and minima equal;
- surplus 17*1000020517 - 16998427356 = 1921433 > 0;
- the secondary checker bytes equal our own reconstruction;
- all 81 manifest files unchanged afterwards;
- the controls counts (7853 intervals, 31412 quadratic inequalities);
- all 7 guard sidecars clean;
- slab difference 15706 = 2×7853;
- JS stderr empty.

### Output hashes

| File | sha256 |
|---|---|
| RESULT.json | 1410a3c1...1910 (byte-identical to the shipped file, which has no time field) |
| python.json | 7c351103...0fa5 |
| secondary/RESULT.json | c93d3d3b...c90f |
| controls.json | 508e1d0c...a09e |

### Against the published evidence

| Field | r2 = published |
|---|---|
| status | PASS_TWO_COMPLETE_EXACT_REPLAYS |
| bound | 461300/99853 |
| intervals | 7853 |
| minimum | 1000020517 (row 6237 only) |
| budget | 16998427356 |
| surplus | 1921433 |
| margin | 1/10^12 |
| histograms | identical; 509 distinct values; smallest (1000020517,1), (1000026556,3), (1000029055,9) |
| python slabs / cells | 124557987 / 1641130192125 |
| JS slabs | 124542281 |
| rows | all 7853 python rows equal |
| controls | all fields equal |
| upper side | 4675530093604551/10^15 |
| schema-audit bytes | equal |

Only the run times differ: 1966.3 / 1004.2 / 364.6 s here against 233.3 / 121.9 / 96.5 s published.

### Against r1 and per range (own compare_r1_r2.py, de41088f...)

- **R1:** the r2 JS result equals the r1 JS result in 9 of 9 fields.
- **R2:** the merged JS ranges equal r1's single range: 7853 rows, minimum 1000020517, slabs 124542281.
- **R3:** r1's Python engine counted 5000 rows. The r2 Python rows 0..4999 all pass need() and equal the shipped rows.
- **R4:** the per-range cross-engine histogram identity holds for all 7 range files (r2: 2, r1: 1, shipped: 4). It holds with both the fresh and the shipped Python rows.
- **R5:** all 7853 fresh Python rows equal the shipped rows.

## 5. Result

**PASS**, with label COMPUTED (external code on our machine, sandboxed and offline). All 7853 intervals were replayed by both engines, with identical histogram, minimum, budget, surplus and margin.

What this is not:
- It is not an independent algorithm and not an analytic audit.
- Residual trust remains in the local CPython, numba/llvmlite and Node.
- OBJ-6 and OBJ-7 still apply.

## 6. Adversarial checks and negative controls

- Freshness: RUN was new, and the shipped files served only as comparison targets.
- Integrity was checked before and after, and the environment was whitelisted.
- Negative control (exact Fraction check): 147/32 < 461300/99853 < 46755/10000 < U, and 461300/99853 < V = 11689/2500. So E1 and every packing at V lie outside the claimed exclusion.
- Objections:
  - OBJ-R1 is repaired and demonstrated by T4.
  - OBJ-R3 (runtime) is resolved: 1968.8 s against the 14400 s limit.
  - OBJ-R2 was not triggered and remains a tooling note.
  - No objection is raised against EXT461's code or mathematics.

## 7. Reproduction

```
/opt/homebrew/bin/python3 -B $D/guard_v2_selftest.py <fresh dir>
/bin/bash $D/ext461_replay_plan_v2.sh <NEW RUN> print|setup|run|post
/opt/homebrew/bin/python3 -B teams/team-a/runs/20260924-03/ext461-replay/compare_ext461.py $RUN $E/repo out.json
/opt/homebrew/bin/python3 -B $D/compare_r1_r2.py $RUN $E/runs/ext461-replay/r1 $E/repo out2.json
```

- Expected outputs: SELFTEST PASS []; PREFLIGHT PASS, PHASE run DONE and POSTFLIGHT PASS; COMPARE_EQUAL equal_fields=42 differences=0 fresh=True; R1R2_COMPARE_PASS fails=0 r1_python_rows=5000.
- Time: about 40 min at load 45.
- Small copies of the outputs are in r2_small/.

## 8. Coverage gained and remaining gap

Gained: a complete, fresh, sandboxed replay of both engines over all 7853 intervals. This closes the replay premise that ext461-analytic was conditional on.

Remaining:
- the ext461-indep own-algorithm check;
- the ledger integration;
- master acceptance.

If EXT461 is accepted, the lower bound rises from 147/32 to > 461300/99853 ≈ 4.61979. G (L >= U ≈ 4.67553) stays unresolved.

## Steps

- guard v2 self-test: exit 0 SELFTEST PASS []; T4 forced killpg EPERM -> per-member fallback, rc 124, remaining []
- ps check: exit 0 no EXT461 replay running
- print: exit 0 
- setup: exit 0 PREFLIGHT PASS
- 02-check_integrity: exit 0 0.206 s, PASS 81 files
- 03-prepare_secondary: exit 0 0.193 s; sha b145b1eb and cmp ok
- 04-verify: exit 0 1968.8 s; PASS_TWO_COMPLETE_EXACT_REPLAYS; JS 1004.2 s, Python 1966.3 s
- 05-independent_controls: exit 0 364.7 s PASS_INDEPENDENT_EXACT_CONTROLS
- 06-verify_upper: exit 0 PASS 17 squares
- 07-schema_audit+cmp: exit 0 byte-identical
- 08-check_integrity_post: exit 0 PASS
- run phase: exit 0 01:38:38Z-02:17:33Z
- postflight: exit 0 POSTFLIGHT PASS, fails []
- compare vs published: exit 0 COMPARE_EQUAL 42 equal, 0 differences, fresh=True
- compare vs r1 + per-range: exit 0 R1R2_COMPARE_PASS fails=0

## Matches published

yes: all fields equal (42/42 in compare_ext461.py, plus all 7853 Python rows and per-range cross-engine histograms), except run times (fresh) and the JS range split (--jobs 2 vs 4)
