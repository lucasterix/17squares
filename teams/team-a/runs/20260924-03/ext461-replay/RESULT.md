<!-- Materialized by the Team A spawner from the worker's structured final output. -->

# Result — ext461-replay r1 (PARTIAL / TIMEOUT)

## Summary

The EXT461 replay did not complete, so under the approved plan's own rule it does not count; the replay is still pending.
- **Step 04 (verify.py --jobs 1):** it hit the plan's hard 3600 s timeout. The machine was heavily shared, with load average 30-54 on 10 CPUs.
- **JavaScript BigInt engine:** it finished all 7853 intervals, freshly and offline in the sandbox, in 2689 s, and passed. Its minimum is 1000020517, which occurs exactly once. The budget is 16998427356 and the counting surplus is 1921433. center_slabs is 124542281. Its histogram (509 distinct values) is identical to both published histograms, the JS one and the Python one.
- **Python/Numba engine:** it had passed 5000 of 7853 rows (rows 0-4999, inferred from the single worker processing rows in order) when it was killed. It produced no python.json, so verify.py wrote no RESULT.json.
- **Other steps:** 02, 03 (sha gate and cmp), 05 (independent controls), 06 (upper packing), 07 (schema audit, byte-identical to the shipped file) and 08 (integrity) all exited 0. Every field except run time matches the published evidence (20 of 20 comparisons equal).
- **Postflight:** it crashed because python.json was missing.
- **Deviation (disclosed):** after the scripted run phase aborted, I ran steps 05-08 one by one, with the same guard invocations and arguments the dry run printed.
- **Objections, all about our own tooling or the plan, none about EXT461:**
  - OBJ-R1: the guard crashes with an uncaught EPERM from killpg at ext461_guard.py:97 when a timeout fires, so no sidecar was written for step 04.
  - OBJ-R2: the postflight crashes when python.json is missing instead of recording a failure.
  - OBJ-R3: the 3600 s timeout is too short at this load. A re-approved r2 run needs a step-04 timeout of at least 14400 s, or a load below about 10.
- **Negative control:** 147/32 < 461300/99853 < 4.6755 < U < V, so E1 is not excluded. EXT461 would not close G.

## Report

# ext461-replay: fresh offline replay of EXT461 (task A-20260924-010, run 20260924-03)

- Claim ID / approach family: EXT461, the external claim s_17 > 461300/99853 = 4.619791...
  Source: Kleddamag/17-squares-certified-bound v1.0.0, weighted two-of-three covering with strict cores.
- Producer and immutable base commit: external commit a499e2c739ce7853fa04c8bcdc85caf1c2b01b37 (MIT).
  - global-certificate.json sha256 0288aaac...9cec.
  - Upstream JS source sha256 63e858e2...ed14.
  - Reconstructed secondary checker sha256 b145b1eb...faa4.
  - Our worktree base is c5e9ba0 (queue revision 7). This is a replay record, not a new claim, so there is no claim.json.
- Status: REPLAY INCOMPLETE. The approved plan did NOT pass.
  - Step 04 (verify.py) hit the plan's hard 3600 s timeout. The Python/Numba engine had finished 5000 of the 7853 rows.
  - The JavaScript BigInt engine COMPLETED all 7853 rows, freshly, and passed.
  - Steps 02, 03, 05, 06, 07 (with its cmp) and 08 all exit 0.
  - The approved postflight did not pass: it aborts because python.json is missing.
  - verify.py therefore produced no RESULT.json (PASS_TWO_COMPLETE_EXACT_REPLAYS). By the plan's own rule, this
    replay does NOT count.
- Evidence level (SOURCE_POLICY c5e9ba0) is "our partial checks":
  - reached: a complete fresh run of ONE engine (JS), plus fresh controls, upper packing, schema audit and integrity;
  - not reached: a complete two-engine replay, "our full acceptance" and master acceptance.
- The harness refused REPORT.md, so this REPORT.txt is the report.
- Environment:
  - venv CPython 3.12.13 with numpy 2.3.5, numba 0.67.0, llvmlite 0.49.0;
  - Node v26.0.0 (Cellar binary sha256 08dad058...c164);
  - the release recorded Python 3.12.14 and Node 25.6.1, a version difference noted in OBJ-7.
- Notation: E = /private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461,
  RUN = $E/runs/ext461-replay/r1, H = ../ext461-code.

## 1. What was executed (exactly the approved plan; one disclosed deviation in sequencing)

Plan-script hashes were checked before use and equal the approved ones in the ext461-code REPORT section 5:

| File | sha256 |
|---|---|
| ext461_replay_plan.sh | a96de264...d390 |
| ext461_guard.py | c9f4dcd2...091f |
| ext461_preflight.py | 9a0cf419...d722 |
| ext461_postflight.py | 763c2579...9a51 |

RUN was new; it did not exist before setup. No repo evidence/ or .replay-runs outputs were read as results.

| Step | Command (via ext461_guard.py: sandbox on, whitelisted env, proxy tripwire) | UTC start → end | Exit | Result |
|---|---|---|---|---|
| print | `bash $H/ext461_replay_plan.sh $RUN print` | 23:55 | 0 | dry run, nothing executed |
| setup | `... $RUN setup`: mkdir; `/bin/cp -Rp $E/repo $RUN/src`; node symlink; own preflight | 23:55:33 | 0 | PREFLIGHT PASS (81 manifest files + MANIFEST.json byte-exact; venv isolated; optimize=0; yaml not importable; bin = {node}; node v26.0.0) |
| 02 | `$E/.venv/bin/python $RUN/src/check_integrity.py` (300 s) | 23:55:41 → 23:55:41 (0.08 s) | 0 | "PASS: 81 release files match their SHA-256 manifest." |
| 03 | `... prepare_secondary.py --source $E/exact_parent_side_scan.js` (300 s) | 23:55:41 (0.14 s) | 0 | checker sha b145b1eb...faa4; the plan's sha gate and `cmp` with $E/runs/ext461-code/secondary_mixed_scan.reconstructed.js both passed |
| 04 | `... verify.py --jobs 1 --output $RUN/out/verify` (3600 s) | 23:55:41 → 00:55:41 | TIMEOUT (killed; guard then crashed, exit 1) | JS engine complete PASS at 2688.8 s; Python engine at 5000/7853 rows (3522.7 s) when the group was killed; no python.json, no RESULT.json |
| (script) | the plan's `run` phase aborted after 04 (set -e) | 00:55:41 | 1 | 05-08 were not run by the script |
| 05 | same argv as the plan: `independent_controls.py $RUN/src/global-certificate.json --output $RUN/out/controls.json` (1800 s) | 00:56:05 → 01:02:18 (373.5 s) | 0 | PASS_INDEPENDENT_EXACT_CONTROLS |
| 06 | `verify_upper.py $RUN/src/upper-packing-certificate.json` (300 s) | 01:02:18 (0.2 s) | 0 | PASS: 17 exact unit squares; side 4675530093604551/10^15 |
| 07 | `audits/audit_candidate_schema.py $RUN/src/global-certificate.json` (600 s), then `cmp` with $E/repo/audits/... | 01:02:19 (0.25 s) | 0 / cmp 0 | PASS_INDEPENDENT_CANDIDATE_SCHEMA_D4_BUDGET; byte-identical to the shipped file |
| 08 | `check_integrity.py` (300 s) | 01:02:19 (0.13 s) | 0 | "PASS: 81 release files match ..." |
| post | `bash $H/ext461_replay_plan.sh $RUN post` | 01:03 | 1 | postflight crashed: FileNotFoundError out/verify/python.json; no 09-postflight.json and no 10-output-hashes.txt |

Deviation (disclosed):
- After the scripted `run` phase aborted, I ran steps 05, 06, 07 (+cmp) and 08 individually. Each used the identical
  guard invocation and argv that the dry run printed, in the same RUN. No other command was run.
- These steps do not depend on step 04's output. Their results are informational, and they do not make the replay
  count.
- I did not start an r2 attempt. The approved fallback (nosandbox) applies only to a sandbox start-up failure, which is
  not what happened. An r2 run with the same 3600 s limit at the same load would time out again; see section 5.

After the kill, `ps` showed no leftover process of this run: no venv python, no node on secondary_mixed_scan.js.

## 2. Fresh results vs published evidence (release-replay), field by field

Own checker: `partial_check_r1.py`. It is stdlib only, reads outputs only and runs no EXT461 code. Its output is
`r1_partial_check.json` (sha256 80d3d56f...fcf): PARTIAL_CHECKS_PASS with 20/20 comparisons equal, and
replay_complete = false.

JS BigInt engine (fresh; `out/verify/secondary/RESULT.json` sha256 e311c8fb...99ad; `range-0-7853.json`
16367fff...ccd1; stderr empty):

| Field | Fresh | Shipped | Equal |
|---|---|---|---|
| status | PASS_FULL_EXACT_BIGINT_REPLAY | same | yes |
| certificate_sha256 | 0288aaac...9cec | same | yes |
| parent_side | 99853/100000 | same | yes |
| range | [0,7853] | same | yes |
| budget_units | 16998427356 | same | yes |
| minimum_units | 1000020517 | same | yes |
| center_slabs | 124542281 | same | yes |
| escape_rows | [] | same | yes |
| histogram | 509 distinct values, sum 7853 | same | yes, identical as integer maps |
| per-range fields | atoms 8988, thresholds 2008, measure base | same | yes |
| ranges | [[0,7853]] (--jobs 1) | 4 ranges (--jobs 4) | not compared (split only) |
| seconds | 2688.79 | 121.93 | differs (freshness) |

- The fresh JS histogram is identical to the SHIPPED Python-engine histogram, and the fresh JS minimum equals the
  shipped Python minimum.
- The global minimum 1000020517 has multiplicity 1 in the histogram. The three smallest values are
  (1000020517, 1), (1000026556, 3) and (1000029055, 9).
- Counting surplus from the fresh JS minimum (my own exact arithmetic): 17*1000020517 - 16998427356 = 1921433 > 0.

Python/Numba engine: INCOMPLETE.
- python.log reached "REPLAY 5000 of 7853 seconds 3522.7" (sha256 285ca401...7667). Wall time was about 0.66 s per
  row, against about 0.12 CPU-s per row in the release.
- Each row raises ValueError in `need(z >= 1000020517)` (integer_sweep.need is an explicit raise, not an assert)
  before it is counted. So 5000 rows passed the row test. With one pool worker and imap_unordered's in-order task
  queue these are rows 0-4999; I infer this from the CPython Pool semantics and have not confirmed it separately,
  because the per-row output was lost at the kill.
- Rows 5000-7852 were NOT checked by the Python engine.
- NOT reproduced by the Python engine: the Python histogram, Python slabs (124557987), cells (1641130192125) and the
  cross-engine identity check.

Values that were NOT re-derived by any fresh output of this replay:
- strict_core_margin / minimum_containment_margin 1/10^12. Only python.json and RESULT.json report it, and neither
  was produced. It was computed independently earlier by ext461-code's cert_facts.py, which is not a replay output.
- The final verdict PASS_TWO_COMPLETE_EXACT_REPLAYS.

Independent controls (fresh; controls.json sha256 0cde63fa...d45b):
- PASS_INDEPENDENT_EXACT_CONTROLS for 7853 intervals and 31412 = 4*7853 quadratic containment inequalities.
- The minimum positive quadratic numerator is
  6042294182550478202848514746385152302481/4403012567040000000000000000000000000000000000000000.
- 3403 sampled centres; minimum sampled charge 1002070341 >= 1000020517.
- Every field except seconds (373.4 fresh, 96.5 shipped) equals the shipped
  evidence/average4-global-independent-controls.json.
- Scope, per its own text: a sampled control, "not a replacement for all-centre sweep".

Upper packing:
- PASS for 17 unit squares, 68 vertices and 136 pairs. The side 4675530093604551/1000000000000000 and the certificate
  sha 24e296f5...45f7 equal evidence/upper-replay.json.
- The printed decimal clearances are 5.2e-18 (wall) and 1.0e-17 (pair). These are display only; the PASS decision is
  exact.
- This is the release's own rational packing and is not load-bearing for the lower bound.

Schema audit:
- The output (sha256 e25101ab...51f) is byte-identical to the shipped audits/ and evidence/ copies.
- Values: sites 8988, triples 2008, minimum 1000020517, budget 16998427356, surplus 1921433, absolute signed weight
  26431672460.

Post-run integrity (own check):
- All 81 manifest files in RUN/src are unchanged.
- The only extra release-tree file is .cache/secondary_mixed_scan.js, which equals our own reconstruction from the
  pinned source and recipe (b145b1eb...).
- There is no __pycache__.
- The copied .git is byte-identical to $E/repo/.git (diff -rq).

Guard sidecars (02, 03, 05, 06, 07, 08): rc=0, sandbox=true, no timeout, no stray processes. Step 04 has no sidecar
(see OBJ-R1).

## 3. Objections raised by this worker (own derivation; repair)

- OBJ-R1 (our tooling, error path only): ext461_guard.py:97 crashes on timeout.
  - What happened: after SIGTERM to the group and p.wait(), `group_alive(pgid)` maps the PermissionError of
    `killpg(pgid, 0)` to "alive". The following `os.killpg(pgid, SIGKILL)` then raised PermissionError (EPERM),
    uncaught.
  - On Darwin, killpg can return EPERM for a group whose remaining members cannot be signalled, for example zombies
    not yet reaped. ps confirmed that no process remained.
  - Consequences: the guard exited 1 instead of 124 and wrote no 04 sidecar. No external computation was affected,
    and the kill itself worked.
  - Repair: wrap every SIGKILL `killpg` in `try/except (ProcessLookupError, PermissionError)`; write the sidecar in a
    `finally` block; confirm termination with `ps -g <pgid>`.
  - Status: diagnosed and repaired in outline; the fix is not applied, because the file belongs to ext461-code.
- OBJ-R2 (our tooling, fail-closed): ext461_postflight.py:66 does `json.load(open(python.json))` with no existence
  check.
  - On an incomplete replay it crashes and writes no record. This is safe, since nothing passes, but uninformative.
  - Repair: check that the file exists, record FAIL, and continue with the remaining sections, as partial_check_r1.py
    does.
- OBJ-R3 (plan resource bound; the cause of the failure): the plan's 3600 s limit for step 04 is too small under the
  current shared-CPU load.
  - Load average was 30-54 on 10 CPUs, with about 14-20 other compute processes.
  - Measured: JS 2689 s for all rows; Python about 0.66 s per row, about 5200 s projected for 7853 rows.
  - ext461-code's "about 16 min" estimate assumed an idle machine.
  - Repair, needing re-approval by the inspector: the same plan in a NEW RUN_DIR (r2) with a step-04 timeout of at
    least 14400 s, or a run when the load is below about 10. Keep --jobs 1 (two processes). Apply the OBJ-R1 and
    OBJ-R2 fixes first.
  - Status: OPEN. The replay stays pending.
- No objection is raised against EXT461's mathematics or code from this run.
  - Every executed external check passed.
  - The only failure was resource and time, and it tells us nothing about the certificate.

## 4. Negative controls (project rules)

- EXT461 claims exclusion only for L <= 461300/99853 = 4.6197910929...
- Exact check (Fraction): 147/32 < 461300/99853 < 46755/10000 < U, and 461300/99853 < V = 11689/2500.
- E1, an actual packing at U, and anything at V lie outside the claimed exclusion. Nothing at L in (4.6198, U] is
  claimed.
- If accepted, EXT461 is compatible with WP147 and would raise the lower bound from 147/32 to > 461300/99853. It does
  NOT close G.

## 5. Reproduction

- Replay (the approved plan): `/bin/bash $H/ext461_replay_plan.sh $RUN {print|setup|run|post}` with a NEW RUN.
- The full logs are in $RUN/logs: guard logs and sidecars, 01-preflight.json, python.log, and the secondary outputs
  in $RUN/out/verify.
- Consoles: $E/runs/ext461-replay/r1-run.console, r1-steps05-08.console and r1-post.console.
- Own partial check (stdlib, about 2 s):
  `/opt/homebrew/bin/python3 -B partial_check_r1.py $RUN $E/repo $E/exact_parent_side_scan.js r1_partial_check.json`
  Expected output: `PARTIAL_CHECKS_PASS replay_complete=False comparisons=20 all_equal=True`
  (partial_check_r1.py sha256 243ee08b...e144).
- compare_ext461.py (sha256 35c03b19...b53f): a field-by-field comparator for a COMPLETE replay, including the Python
  engine and RESULT.json. It is prepared but NOT run, because the inputs do not exist. Use it after a successful r2:
  `/opt/homebrew/bin/python3 -B compare_ext461.py $RUN2 $E/repo <out.json>`.

## 6. Coverage gained and exact remaining gap

Gained (evidence level "our partial checks"):
- A fresh, offline, sandboxed, complete run of the independent JS BigInt all-centre sweep over all 7853 intervals.
  Its minimum is 1000020517 > 16998427356/17, and its histogram is identical to the published one for both engines.
- The Python engine passed rows 0-4999 (count-based).
- Fresh exact controls, schema audit and upper-packing replay, identical to the published values.
- The release tree was unmodified before and after (manifest).

Remaining:
- A complete Python/Numba engine replay, i.e. rows 5000-7852 and the full histogram.
- The verify.py two-engine verdict and the postflight.
- The margin 1/10^12 as a replay output.
- Then the ext461-analytic proof-chain audit, the ext461-indep own-algorithm check and master acceptance.
- EXT461 remains an external CONDITIONAL candidate. Recommendation: STILL_PENDING (replay), and re-run as r2 under an
  amended, re-approved timeout (OBJ-R3).


all_passed: False

## Steps

- print (dry run): exit 0 nothing executed
- setup + preflight: exit 0 PREFLIGHT PASS; fresh copy byte-exact; node v26.0.0; 23:55:33Z
- 02 check_integrity: exit 0 81 files match manifest; 0.08 s
- 03 prepare_secondary --source: exit 0 sha b145b1eb...faa4; sha gate and cmp with ext461-code reconstruction passed
- 04 verify.py --jobs 1: exit 124 TIMEOUT at 3600 s (23:55:41Z to 00:55:41Z). The guard itself exited 1 after an uncaught EPERM (OBJ-R1). JS engine complete PASS at 2688.8 s (min 1000020517, slabs 124542281, histogram identical to shipped). Python engine at 5000/7853 rows; no python.json and no RESULT.json.
- run phase (script): exit 1 aborted after 04 by set -e
- 05 independent_controls (run individually, same argv): exit 0 PASS_INDEPENDENT_EXACT_CONTROLS; 373.5 s; all non-time fields equal the shipped file
- 06 verify_upper: exit 0 PASS; side 4675530093604551/10^15 equals shipped
- 07 schema audit + cmp: exit 0 byte-identical to shipped
- 08 check_integrity post: exit 0 81 files unchanged
- post (approved postflight): exit 1 FileNotFoundError python.json; no POSTFLIGHT PASS; no output-hash file
- own partial check: exit 0 PARTIAL_CHECKS_PASS; replay_complete=False; 20/20 comparisons equal

## Matches published

PARTIAL. Everything that ran matches the published release-replay evidence field by field, except run times, which differ as expected for a fresh run:
- JS engine: status, sha, parent side, range, budget, minimum 1000020517, center_slabs 124542281, escape_rows and the 509-value histogram. The histogram is also identical to the published Python histogram.
- Independent controls, upper-packing side and schema audit bytes.

Not compared, because they were never produced: the Python-engine histogram, slabs and cells, the 1/10^12 containment margin as a replay output, and RESULT.json with PASS_TWO_COMPLETE_EXACT_REPLAYS.
