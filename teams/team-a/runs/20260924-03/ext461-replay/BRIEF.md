# Brief — ext461-replay (A-20260924-010: fresh complete replay, after code inspection)

Execute ONLY the command plan approved by `../ext461-code/` (its report and
structured output are given to you). Environment: the venv `/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/.venv`, the repo
`/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/repo` (pinned a499e2c7), and offline execution. Run in a FRESH output
directory under `/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/runs/ext461-replay/`. Never reuse the repo's evidence/ or
.replay-runs, and never report a cached summary as a result.
Steps (as approved): check_integrity; prepare_secondary with --source (offline);
the full verify.py sweep (both the Python/Numba geometric engine and the
JavaScript BigInt secondary, all 7853 intervals); independent_controls;
verify_upper; the schema audit. Record for each: command, start/end time,
exit status, and output hashes. Record the histogram, the exact minimum, the
budget, the surplus and the strict containment margin, and compare them with
the published evidence (release-replay) field by field.
Save small summaries and hashes in THIS directory; keep large outputs in
`/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/runs/ext461-replay/`. Long runs go in the background, with checkpoints.
Report exactly what passed, what failed and what was not run.
