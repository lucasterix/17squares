# Brief: reconcile46198 (queue A-20260925-023 revision 1: non-author reconciliation of the FULL independent replay)

You are neither the author of the certificate (master) nor the runner of the replay (spawner).

**Object.** The spawner's fresh full replay in `teams/team-a/runs/20260925-08/replay46198/`:
- `run_replay.sh`;
- `out/run_meta.txt` (hashes, Python version, pids, exit codes, elapsed and CPU time, row counts);
- `out/progress.log` (watchdog samples);
- `out/fullA.jsonl` and `out/fullB.jsonl` (one JSON row record per line);
- `out/fullA.log` and `out/fullB.log`;
- `inputs/candidate_46198.json` and `inputs/indep_sweep.py`.

**Primary outputs to reconcile against:**
- `git show a0672b0:research/master/global-geometry-20260925/global_gate/range-0-3926.json`
- `git show a0672b0:research/master/global-geometry-20260925/global_gate/range-3926-7853.json`
- Plus `RUN.json`, the `*.run.json` files and GLOBAL_CANDIDATE_CHECKS.json.

**Cap:** fresh exact reconciliation only, with no re-sweep, one process, and at most 2 CPU minutes. Never run python -O.

**Checks.** Each one is PASS/FAIL, with exact counts:
1. Hashes: the local certificate and kernel equal the pinned sha256 values.
   - Certificate: 55bd4599a2b343456f375b977f82bac71fa1800d5803b4139f33e7036b610056, which must equal the blob at a0672b0.
   - Kernel: 46da35473a7ca416e60ea60ac40dc6fb5af11f9192dfcb1a3bbdebd476a049df, which must equal the admitted EXT461 independent kernel.
   - Every row record's sha256 prefix matches.
2. Invocation: `--spot 0`, fresh output (rm before run), no cache or resume path. Read the kernel's argument handling: which range semantics (half-open or closed) apply to `--range 0 3927` and `--range 3927 7853`?
3. Coverage: every row id 0..7852 appears EXACTLY once across A and B. There are no duplicates, no gaps, no extra rows and no malformed lines. The row count equals the number of entries in the certificate.
4. Per-row validity. For each row, the kernel's own success fields hold (as defined in the kernel code; cite the lines), for example argmin_verified and the containment check. Report any row where a success field is false or missing.
5. Exact agreement: the independent min_units equals the primary minimum_units for all 7853 rows. List every mismatch; zero is expected. Agreement means integer equality, not closeness.
6. Threshold: every row's value is >= minimum_units (999907492, from the certificate). Check that 17*minimum_units > budget_units exactly. Check that the global minimum is 1000020517, and name its row(s). Recompute 17*1000020517 - M = 1921433.
7. Termination and cost. Both processes exited 0, and the watchdog did not fire (the words "CAP REACHED" are absent).
   - Record the actual aggregate CPU and wall time from run_meta and progress.log. Budget: 100 CPU minutes and 120 min wall time.
   - If the run is incomplete, report exactly the proved prefix and say INCOMPLETE. Never PASS.
8. Scope of what this shows: agreement of two independent implementations on the same exact finite catalogue. Say what it does NOT show. The analytic interface is audited in `../audit46198` and `../resolve/`; cite those, but do not redo them.

End with a relevance section: validity stage, exact gain against ACCEPTED scopes (461300/99853), remaining gap, and proposed decision (admission recommendation for EXT46198 or not, with conditions).
