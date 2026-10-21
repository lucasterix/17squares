<!-- Materialized by the Team A spawner from the worker's structured final output (wf_31e553d7-4f8). -->

# Result — wp2-review

## Summary

# wp2-review: non-author cross-audit of Team B's WP-2 resume repair (queue A-20260923-008)

(The harness refused REPORT.md, so this report is REPORT.txt, as WORKER_RULES allows.)

- Claim / objection: master objection WP-2. Team B's non-author WP147 checker `wp_adv_check.py` (v1) accepts DONE summaries from an external progress file under `--resume` and can then print VERIFIED. The repair under audit is `wp_adv_check_v2.py` (v2).
- Producer commit: Team B `12d1f9586f0992017f9b041754e110b9e385676e`.
  - v2 sha256 `7d59987e6ff22f92ac6df01e1b0b07a10f3fe9d607f6501e59dc6b96a14c9cac`.
  - v1 sha256 `0759458b...f3d2`, byte-identical to the master's frozen `inputs/adversary/wp_adv_check.py` at 8aa475b.
  - Master objection: `8aa475b:research/master/wp-master-audit-20260923/`.
- Auditor: Team A worker wp2-review, run 20260924-04. I did not write v1, v2 or any Team B test.
- Status of this audit: complete for tasks 1 to 6. Recommendation: **WP-2 RESOLVED for unconditional resume acceptance**, under the consumer rule stated below. The other findings are non-blocking hardening items.
- Scope. This is a tooling audit only. There is no new mathematical claim about s_17. Fresh WP147 (s_17 >= 147/32) is master-accepted and is not reopened.
  - Mandatory negative control: the E1 control (V = 11689/2500 > U, E1 an actual packing at U) is not engaged, because nothing here excludes packings at L <= V. The only geometric statement involved is WP147 at 147/32 < U, which is consistent with E1.
- Dependencies:
  - Master acceptance of v1's fresh traversal soundness (master REPORT.md, items 3-4). I use it only to transfer fresh-mode soundness from v1 to v2 in Task 3.
  - No candidate claim is used. RP3/RP4, MP6/MP7, CM9, WP147, RC1, TEAM-A-R01-STRUCT, RP4O1 and the fifteen-core closure are not used.
- Environment: Python 3.14.6 (Team B used 3.12), macOS, multiprocessing start method spawn, at most 2 worker processes. All Team B code was run on a git-show replica tree in the scratchpad, never inside the worktree.

## Verdicts

### T1. Reproduce WP-2 on v1; v2 on the same input: SOUND (reproduced; v2 never VERIFIED)

- I ran the master's `check_master_controls.py` unchanged on a scratch copy.
  - It printed `WP1_REPAIR_CONFIRMED_AND_WP2_REPRODUCED`.
  - All 7 records equal the committed `master_controls.json`: the same exit codes, and the same stdout apart from timings.
  - The forged cache record is identical.
- My own reproduction, `wp2_own_tests.py` R0 to R5:
  - R0: my record, built from my own task-grid derivation, equals the master's literal record.
    - Volume = (10*2^29)^2 * 27146*2^28.
  - R1: v1 fresh gives exit 1.
  - R2: v1 with `--resume` on the literal record gives exit 0, the line `VERIFIED: every closed unit square ...`, and "to run 0". This is WP-2.
  - R3: v2 on the literal record rejects it (signature mismatch), recomputes the task and gives exit 1.
  - R4: v2 on the record re-signed for v2 gives exit 4, CONDITIONAL-ON-CACHE and "to run 0". The JSON has mode resume and unconditional false.
  - R5: v2 in fresh mode with that file as `--progress` does not read it, recomputes and gives exit 1.

### T2. Acceptance path of v2: SOUND (proof below)

- The proof is by hand, supported by `static_acceptance_path.py`: nine AST facts S1 to S9 all hold, and a self-test flags 8 of 8 guard-weakening mutants.
- Two consumer caveats, N1 and N2, are listed under Findings.

### T3. v1 -> v2 diff: SOUND (the geometry decision path is unchanged)

`kernel_diff_own.py` performs five checks, and a self-test flags 7 of 7 kernel-altering mutants, including all four of the rebinding kinds that Team B's internal audit (F1) found invisible to Team B's `ast_identity_v2.py`:
- K1: the bytes from `import argparse` to the end of `make_tasks` are identical except for one trailing blank line.
- K2: all 27 v1 top-level statements are AST-identical and in the same order.
- K3: no new statement stores into, rebinds, deletes or imports over a kernel name. There is no global, nonlocal, star import, exec/eval/setattr, or `__code__` access.
- K4: `main` drives the kernel through the same five calls, textually: `parse_cert`, `data_checks`, `make_tasks`, `Pool(..., initializer=worker_init, ...)` and `imap_unordered(run_task, todo, chunksize=1)`.
- K5: the guard sequence of `main` in v2 is v1's eight guards, with the same conditions and codes, followed by two new guards: `a.resume` gives 4, and `require_fresh_provenance` gives 3.

Consequences:
- A v2 fresh VERIFIED implies that v1's fresh-VERIFIED conditions hold on the same computation.
- On the true legacy certificate (4.5625), v1 and v2 give identical counts (case S0): 79464 nodes, 39759 closed, 405 empty, depth 25, minimum excess 71.

### T4. Tests: SOUND

Team B's suites, rerun on the replica with `--procs 2`, for information only:
- `test_wp2_resume`: 46/46 pass in 49 s. Per-test exit codes equal the committed ones.
- `test_fresh_controls_v2`: 27/27 as expected, 3 min 59 s.
  - Exit codes equal the committed ones.
  - The N1, N3 and N4 witnesses differ from the committed ones. With a different process count, `imap_unordered` reports a different failing task first.
  - I checked all four witnesses myself in exact Fraction arithmetic (`witness_check_own.py`). Each is a closed unit square contained in [0,L']^2 with weight below W0.
- `mutation_wp2`: 11/11 mutants killed as designed, and unmutated v2 passes 44/44. The failing tests and mutant hashes equal the committed ones.

My own suite, `wp2_own_tests.py`: 48/48 cases as expected (1 min 42 s).
- Every case asserts the exact exit code and the value of `accept()`: exit 0, the VERIFIED line, a final line starting `VERIFIED (exit 0`, and this invocation's JSON with mode fresh, unconditional true, resumed 0 and fresh_tasks = tasks_done = top_tasks.
- `accept()` is true only for the seven genuine fresh runs of the true certificate.
- Cases not covered by Team B's producer tests or internal audit:
  - A2: symlinked progress file.
  - A6: duplicate JSON keys, where last-wins smuggles a valid signature or DONE status. Exit 4.
  - A8: unreadable progress file. Exit 2.
  - A9: NUL, truncated and non-UTF-8 lines plus one forged line. Exit 4.
  - A10: /dev/null as the progress file.
  - A12: `--fault-task` in resume mode.
  - A13: newline-injected path. New finding N1.
  - S1: 864 forged DONE records (1 node each) for the true certificate.
    - Resume gives exit 4 and uses the forged totals (864 nodes).
    - Fresh mode with the same file gives exit 0 with the genuine totals (79464 nodes). This proves the file is not read in fresh mode.
  - S2: another thread appends 1128 forged lines during a fresh run. The result is exit 0 with the genuine totals.
  - S3, S4, S4k: SIGINT, SIGTERM and SIGKILL of a fresh run after partial genuine writes (51, 186 and 181 records).
    - The exits are -2, -15 and -9.
    - Resume on the partial file gives exit 4 with those k records cached.
    - Fresh on the same file gives exit 0 with the genuine totals.
  - S5: an exception after 600 genuine writes (`--fault-task 600`) gives exit 1. Resume then gives 4, and fresh gives 0.
  - S6: a genuine partial run (300 tasks, exit 3) plus a forged remainder, resumed, gives exit 4 with "to run 0".
  - S7: `--progress` pointing at a copy of the true certificate, in resume mode.
    - All 864 tasks are computed in this run, and the result is still exit 4 (the static rule).
    - The appended records then make that certificate malformed: the next fresh run gives exit 2.
- Overlapping with Team B's internal audit: A1 (`--progress` equal to `--json`), A3 (directory), A4 (progress file equal to the false certificate), A5 (`--res` and `--resu`; `--resume=1` gives exit 2), A7 (`--help`), A11 (grid mismatch).

### T5. Manifest at 12d1f95: SOUND

`manifest_check_own.py` hashes the git blobs directly and does not use Team B's checker.
- All 71 manifest entries match, both raw and LF-normalised. No file contains CRLF.
- The 44 pinned files are unchanged since 106a8fa.
- The external inputs equal the master's bytes at 8aa475b. The Team B path `wpoint/certs/WP_L1176_256.txt` is absent at 8aa475b and equals the producer release 65d74da, sha256 b91dc884.
- The only unlisted files are `MANIFEST_WP2_v2.json` and `checkpoint_wp2.json`.
- No file in the checker's directory shadows a stdlib module that v2 imports.

The disclosed incident, confirmed:
- b36d461 committed an overwritten `tests_v2/results/repro_wp2_v1.json` (blob 9fb7a415).
- 12d1f95 restored blob e3f04381, sha256 d7667883...0cba. This equals the WIP snapshot bb824753 and the manifest entry.
- The overwritten and restored versions differ only in timing fields. The exit codes are identical: v1 fresh 1, v1 resumed 0, v2 with the v1 record 1, v2 re-signed 4.
- v2 at bb824753 equals the pinned v2.

Team B's `check_manifest_wp2_v2.py --check` on the replica: MANIFEST CHECK OK. Its AST gate is Team B's weaker script; my K1 to K5 check replaces it here.

### T6. Fresh positive control, 147/32 with --procs 2: SOUND

See the section "T6 result" at the end of this report.

## Proof of T2

- Setting: v2 at 12d1f95, run as a script, `sys.exit(main())`.
- Claim: suppose an invocation executes v2's own VERIFIED print, or exits with status 0 after argparse has returned (the `-h`/`--help` case is treated in N2). Then:
  - (i) `a.resume` is False;
  - (ii) `cached == {}` throughout, and the progress file is never opened for reading;
  - (iii) `fresh` has exactly the keys 0 to ntask-1, and `fresh[i]` is the object that `run_task(tasks[i])` returned in a worker of the Pool created by this invocation, with status DONE and balanced true;
  - (iv) all of v1's fresh acceptance conditions hold for these records.

Proof:
1. Exit status.
   - The only module-level executable statement is `sys.exit(main())` (S1). No other exit, `os._exit` or assert exists anywhere.
   - Every return in `main` is `return finish(v, code)`, and `finish` returns `code` (S2). The last statement of `main` is a return, so control cannot fall off the end.
   - Within `main`, SystemExit comes only from argparse: `ap.error` exits 2, and `--help` exits 0 inside `parse_args` (N2).
   - Uncaught exceptions give 1. Signals give negative statuses.
   - So status 0 after `parse_args` means that `main` returned `finish(..., 0)`. By S3 this is exactly the final `return finish('VERIFIED', EXIT_VERIFIED, unconditional=True)`.
   - By S8, v2's only VERIFIED print sits directly before it, and every other `finish` verdict starts with NOT VERIFIED or CONDITIONAL-ON-CACHE.
2. Resume mode is excluded.
   - The final statements come straight after two top-level statements of `main` (S4), and `main` is straight-line at that point.
   - The first is `if a.resume:`. Its body ends in an unconditional `return finish(..., 4)`, it contains no other return and it has no else branch. The second is the `require_fresh_provenance` try.
   - Reaching the end therefore requires `a.resume` to be False at that point.
   - `a` is bound once, by `parse_args`, and no attribute of it is ever assigned (S5); there is no `setattr`/`vars`/`globals`/`exec` call in any new code (K3). So `a.resume` was False for the whole run: this is fresh mode. This gives (i).
3. `cached` stays empty.
   - `cached` is bound only by `cached = {}` and by `load_cache(...)` inside `if a.resume:`. It is never mutated in place and only read (`dict()`, `len()`, `require_fresh_provenance`) (S6).
   - So `cached == {}` and `load_cache` never ran.
   - The only reading open of the progress path is in `load_cache`. The other opens are the certificate (read), the checker source (hashed), the progress file in append mode and the JSON file (write). This gives (ii).
4. `fresh` holds only this run's results.
   - `require_fresh_provenance` returned normally; otherwise its handler returns code 3. So `cached` is empty, `sorted(fresh) == list(range(ntask))`, and every value has status DONE and balanced true.
   - `fresh` is written only by `fresh[rec['id']] = rec` inside `for rec in pool.imap_unordered(run_task, todo, chunksize=1)`, within this invocation's `with Pool(...)` (S7).
   - `run_task` sets `'id'` to the task's own tid. Tasks come from `make_tasks` with distinct ids 0 to ntask-1, and `todo` is a sub-list of them.
   - So key i holds `run_task(tasks[i])` computed in this run, for every i. This gives (iii).
5. v1's conditions hold.
   - Before the resume guard, `main` applies v1's eight guards, with the same conditions and codes (K5), to `results = dict(cached) ∪ fresh = fresh`.
   - The kernel is v1's (K1 to K4). This gives (iv). ∎

Interrupts, exceptions after partial writes, and mixed runs:
- KeyboardInterrupt is a BaseException, not caught by `except Exception`. The `finally` block closes the progress file, the exception propagates, and the status is not 0. SIGTERM and SIGKILL terminate the process. In every case the VERIFIED print is never reached (S3/S4/S4k observed -2, -15 and -9).
- Any Exception in the traversal loop (a worker raise, or an OSError from `pf.write`) sets `crashed` and returns exit 1 (S5a, A12).
- A partial file, or one with a torn last line, is read only in resume mode, where step 2 applies.
- A resume run returns 4 whatever the numbers of cached and fresh records are (S6b, S7a).
- A later fresh run reads nothing except the certificate and the checker's own bytes (S1b, S2, S3-S5 followed by fresh).

Trust base (outside WP-2, unchanged from v1 and from the master's fresh runs): the Python interpreter, `multiprocessing`, and the checker file and stdlib on disk.
- Under spawn, workers re-import the script after it was hashed.
- `sys.path[0]` is the script's directory. No shadowing file exists there at 12d1f95.

## Findings (none blocks WP-2)

- N1 (new; my derivation and counterexample are A13). In resume mode v2 prints the raw `--progress` path (`resume mode: accepted ... from {a.progress}`).
  - A path containing a newline followed by `VERIFIED: every closed unit square contained in [0,10/2^1]^2 carries weight >= W0 ...` puts exactly that line on stdout. This happens for the false certificate `1 10 1 0` with a forged cache.
  - The exit status (4), the final line (CONDITIONAL-ON-CACHE) and the JSON (mode resume, unconditional false) all stay correct.
  - Consequence: a consumer that accepts on stdout line matching alone is spoofable. That includes Team B's test helper `unconditional_verified` and the "line starting VERIFIED:" component of the consumer rule in Team B's F4.
  - Fresh mode echoes no raw user text: paths are shown only inside OSError reprs, and tokens with `!r`.
  - Repair (optional): print `{a.progress!r}` in resume mode.
  - Required consumer rule: accept only on exit status 0 of the same invocation AND a JSON summary written by that invocation with verdict VERIFIED, mode fresh, unconditional true, resumed 0 and fresh_tasks = tasks_done = top_tasks, plus the expected `cert_sha256` and `checker_sha256`.
  - The master's `verification/check_master_review.py` already checks the JSON verdict, exit_code 0 and resumed 0 (plus tasks_done = top_tasks). With mode and unconditional added it would be complete for v2.
- N2 (known; Team B F4, my case A7). `--help` exits 0 without any VERIFIED line and without a JSON summary. So "exit 0 iff VERIFIED" in the docstring needs the qualifier "after argument parsing". The rule in N1 already excludes this case.
- N3 (known; Team B F1). Team B's `ast_identity_v2.py` misses rebinding mutants, and `check_manifest_wp2_v2.py` uses it as its AST gate, so MANIFEST CHECK OK alone does not certify the kernel. For the actual bytes, K1 (byte identity of the region) and K3 settle it. Repair: replace the gate with a byte-region identity check.
- N4. v1's `--resume` remains unsound. Cite v1 only for fresh runs; the accepted master replay was fresh, with resumed 0.
- N5. CONDITIONAL-ON-CACHE (exit 4) occurs on false certificates (R4, A6, A9, A13; Team B audit S3/S6). It is never evidence.

## Reproduction (from the worktree root; own scripts need only git show and the stdlib)

```
PY=/opt/homebrew/bin/python3; D=teams/team-a/runs/20260924-04/wp2-review
$PY $D/manifest_check_own.py            # -> OWN MANIFEST CHECK: OK (exit 0), writes manifest_check_own.json
$PY $D/static_acceptance_path.py        # -> ALL CHECKS HOLD; self-test 8/8 mutants flagged (exit 0)
$PY $D/kernel_diff_own.py               # -> GEOMETRY PATH UNCHANGED; self-test 7/7 (exit 0)
$PY $D/wp2_own_tests.py --procs 2       # -> 48/48 as expected; accept() only for 7 genuine fresh runs (~2 min)
$PY $D/wp2_own_tests.py --fast          # -> 27/27 (~6 s)
$PY $D/witness_check_own.py             # -> ALL FOUR EXACT WITNESSES VALID
# Team B suites and the master script, for information, on a replica tree:
$PY $D/extract_tree.py <SCRATCH>/tree   # 91 files, tree digest d5dc4607...876e
cd <SCRATCH>/tree; B=teams/team-b/runs/20260923-01/wp147-adv
$PY -B $B/check_manifest_wp2_v2.py --check                  # MANIFEST CHECK: OK
$PY -B $B/tests_v2/test_wp2_resume.py --procs 2             # 46/46
$PY -B $B/tests_v2/test_fresh_controls_v2.py --procs 2      # 27/27
$PY -B $B/tests_v2/mutation_wp2.py                          # 11/11, unmutated 44/44
cp -R research/master/wp-master-audit-20260923 <SCRATCH>/mc && cd <SCRATCH>/mc && $PY -B check_master_controls.py
$PY -B $B/wp_adv_check_v2.py research/master/wp-review-20260923/inputs/WP_L1176_256.txt --procs 2 --json <OUT>
```

Result files in this directory:
- `wp2_own_tests_result.json`, and the `_fast` variant
- `manifest_check_own.json`
- `teamb_suites_rerun_summary.json`
- `fresh_controls_witnesses_rerun.json`
- `positive_147_32_v2_procs2.json`

## Coverage gained and remaining gap

Gained: an independent non-author audit that closes WP-2, as far as unconditional acceptance from resumed or cached state is concerned.
- v2 prints its VERIFIED verdict or exits 0 only in fresh mode, with every top task computed in that invocation.
- In fresh mode v2 decides exactly as v1.

Remaining:
- The master still has to accept this audit and adopt the JSON-based consumer rule (N1).
- The optional hardening items N1 (repr of the path), N2 (docstring) and N3 (manifest gate) are open.
- Nothing here changes the recorded interval 147/32 <= s_17 <= U. Problem G is untouched.

## T6 result (fresh positive control, 147/32)

- Command: `wp_adv_check_v2.py research/master/wp-review-20260923/inputs/WP_L1176_256.txt --procs 2 --json OUT`, run on the replica tree.
  - Checker sha256 7d59987e...9cac. Certificate sha256 b91dc884...588f.
  - Certificate header: K 14, Lint 75264, W0 1000000000, n 1848, total weight 16973646912 < 17 W0.
- Result: VERIFIED, exit 0, 200.1 s wall.
  - Mode fresh, unconditional true, 864/864 tasks, all 864 fresh, 0 cached.
  - 738338 nodes, 369148 closed, 453 empty, 0 irrelevant, maximum depth 34, minimum excess 996.
- All 20 compared fields equal the master's fresh v1 replay (`8aa475b:.../master_independent_replay.json`), including the counts, the hashes and `volume_done_equals_domain`.
- The accept() predicate holds.
- A compact copy is in `positive_147_32_v2_procs2.json`.
- Conclusion: the repair did not break fresh acceptance. This rerun of the accepted WP147 computation does not reopen it.

## Recommendation

**WP-2 RESOLVED for unconditional resume acceptance.**
- v2 at 12d1f95 cannot reach VERIFIED or exit 0 from cached, resumed, partial or externally written progress state. The proof is in T2; the tests are the 48 own cases plus 46, 27 and 11 from Team B.
- Its fresh decisions are v1's (T3), and the fresh positive control still verifies (T6).
- Conditions for citing it:
  - cite v2, or v1 only for fresh runs;
  - consumers accept only on exit 0 plus this invocation's JSON (mode fresh, unconditional true, resumed 0, fresh_tasks = tasks_done = top_tasks), never on stdout lines (N1).
- Optional hardening: print the progress path with repr (N1), qualify the docstring for `--help` (N2), and replace the manifest's AST gate (N3).

## Overall

WP-2 RESOLVED for unconditional resume acceptance: v2 at 12d1f95 cannot reach VERIFIED or exit 0 from cached, resumed, partial or externally written progress state, and it decides fresh runs exactly as v1 does. Conditions: cite v2, or v1 only for fresh runs; consumers must accept only on exit 0 plus this invocation's JSON (mode fresh, unconditional true, resumed 0, fresh_tasks = tasks_done = top_tasks), never on stdout lines (new finding N1). Hardening items N1-N3 are optional. WP147 is not reopened; no change to 147/32 <= s_17 <= U.

### T1: reproduce the master's forged-cache objection on v1; v2 on the same input — SOUND

Ran the master's check_master_controls.py unchanged on a scratch copy: WP1_REPAIR_CONFIRMED_AND_WP2_REPRODUCED, all 7 records equal the committed ones. My own record equals the master's literal record. v1 fresh: exit 1. v1 --resume: exit 0 VERIFIED ('to run 0'). v2 on the v1-signed record: signature mismatch, recomputed, exit 1. v2 on the record re-signed for v2: exit 4 CONDITIONAL-ON-CACHE, JSON unconditional false. v2 fresh mode with that file: not read, exit 1.

Repair / gap: none

### T2: v2 prints VERIFIED / exits 0 only in fresh mode with every top task computed in this run — SOUND

Hand proof in the report. It rests on AST facts S1-S9, checked by static_acceptance_path.py; a self-test flags 8/8 guard-weakening mutants. Exit 0 after argparse is exactly the final finish(VERIFIED); the if a.resume -> exit 4 guard precedes it; a and cached are never rebound; fresh is written only from pool.imap_unordered(run_task, todo) in this invocation; require_fresh_provenance checks that every id 0..ntask-1 is present. Covers interrupts (SIGINT/TERM/KILL give -2/-15/-9), exceptions after partial writes (exit 1) and mixed runs (exit 4).

Repair / gap: Consumer caveats. N1 (new): in resume mode a newline in the --progress path injects a spoofed 'VERIFIED: every closed unit square' stdout line, while exit 4 and the JSON stay correct. Consumers must accept only on exit 0 plus this invocation's JSON; optional repair: print repr(path). N2: --help exits 0 without VERIFIED or JSON.

### T3: v1 -> v2 diff; geometry decision path unchanged — SOUND

kernel_diff_own.py: the kernel region is byte-identical apart from one trailing blank line; 27 statements are AST-identical and in the same order; new code touches no kernel name (no global, rebinding, setattr or __code__); the five kernel calls in main are identical; main's guard sequence is v1's eight plus resume->4 and provenance->3. Self-test flags 7/7 mutants, including Team B F1's rebinding kinds. v1 and v2 give identical fresh counts on the legacy certificate.

Repair / gap: N3: Team B's ast_identity_v2.py, used as the manifest's AST gate, has blind spots; replace it with a byte-region identity check.

### T4: Team B tests (46/27/11) and at least 5 own adversarial resume/cache cases — SOUND

Team B reruns with --procs 2 on Python 3.14: 46/46, 27/27 and 11/11 (unmutated 44/44); exit codes, failing tests and mutant hashes equal the committed ones. The N1/N3/N4 witnesses differ from the committed ones only in which failing task is reported first; all four were re-verified exactly by my own code. My own suite: 48/48 as expected; accept() is true only for the 7 genuine fresh runs of a true certificate. New cases: symlink, duplicate JSON keys, unreadable file, garbage/NUL lines, /dev/null, fault in resume mode, newline spoof, a full forged cache on a true certificate, a concurrent forged writer, SIGINT/SIGTERM/SIGKILL followed by resume and fresh, fault after 600 writes, mixed genuine+forged, progress file equal to the true certificate.

Repair / gap: none

### T5: manifest at 12d1f95 and the disclosed restored-file incident — SOUND

manifest_check_own.py (git blobs only): all 71 entries match raw and LF; no CRLF; the 44 pinned files are unchanged since 106a8fa; external inputs equal 8aa475b (the Team B path equals 65d74da). The restored repro_wp2_v1.json at 12d1f95 (blob e3f04381, sha256 d7667883) equals WIP bb824753 and the manifest; the overwritten b36d461 version differs only in timings, with identical exit codes 1/0/1/4. No stdlib-shadowing files. Team B's own manifest check also gives OK.

Repair / gap: none

### T6: fresh positive control, 147/32 certificate, --procs 2 — SOUND

v2 fresh on WP_L1176_256.txt (b91dc884): VERIFIED, exit 0, 200.1 s, mode fresh, unconditional true, 864/864 fresh, 738338 nodes, 369148 closed, 453 empty, depth 34, min excess 996. All 20 compared fields equal the master's fresh v1 replay at 8aa475b.

Repair / gap: none

