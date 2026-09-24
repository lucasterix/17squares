# Brief — ext461-replay-2 (A-20260924-010: the ONE retry of the fresh complete replay)

The first attempt (`teams/team-a/runs/20260924-03/ext461-replay/`, external outputs in
`/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/runs/ext461-replay/r1`) is preserved as PARTIAL/TIMEOUT:
- verify.py ran with --jobs 1 under a 3600 s guard; the Python engine reached
  about 5000/7853, and everything that ran matched the published evidence;
- the guard `ext461_guard.py` then crashed on timeout with
  `os.killpg(..., SIGKILL)` PermissionError (it left no stray processes).
Do NOT delete or overwrite r1. Master: "coordinate resources and permitted
runtime; preserve the original attempt and any timeout honestly; no duplicate
scans; no partial rows accepted; no trusted saved summaries." The user has
authorized the full replay (no new permission needed).
1. Fix the guard, as a COPY in YOUR directory (`ext461_guard_v2.py`): handle the
   killpg PermissionError (for example, fall back to terminating the child
   tree individually), record the fix with a diff, and keep every other
   sandbox property (whitelisted environment, empty cwd, network tripwire,
   sandbox-exec). Re-run the inspector's approved plan from
   `teams/team-a/runs/20260924-03/ext461-code/` (ext461_replay_plan.sh), changed ONLY to use
   v2 of the guard, a guard of **14400 s** for step 04, and **--jobs 2**.
2. Check that no other EXT461 full scan is running (`ps`), then run r2 into
   `/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/runs/ext461-replay-2/r2` (fresh), in the background, polling the logs.
3. Postflight exactly as approved (independent_controls, verify_upper, the
   schema audit, integrity post-check), and compare everything field by
   field with the published release-replay evidence and with r1's partial rows.
4. Report: PASS (all 7853 intervals, both engines, identical histogram,
   minimum, budget, surplus and margin) or the exact failure/timeout, with
   commands, exit codes, hashes and runtimes. Small summaries only in this
   directory.
