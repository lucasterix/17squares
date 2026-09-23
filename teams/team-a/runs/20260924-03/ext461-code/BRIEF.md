# Brief — ext461-code (A-20260924-010: code inspection BEFORE any execution)

External repository (pinned a499e2c7, already acquired): `/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/repo`, plus the
secondary JS source `/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/exact_parent_side_scan.js`. You authored none of it.
Read EVERY executable file on the replay path before anything runs:
`verify.py`, `exact_mixed.py`, `prepare_secondary.py`, `check_integrity.py`,
`independent_controls.py`, `verify_upper.py`, `audits/*.py`, any launcher, the JS
file, and `secondary-adaptation.json` (the byte-edit recipe applied to the JS).
1. Safety: list every network access, subprocess call, file write outside the
   run directory, environment dependency, and every dynamic code execution
   (eval/exec/import from paths). Confirm that nothing would reach the network
   when `prepare_secondary.py --source <local file>` is used.
2. Soundness review (code level): integer range bounds and overflow (numba
   int64), event ordering, equality conventions (closed/open), the min-sweep
   (range-minimum-query) soundness, how "reachable open cells" are enumerated,
   the accumulator bounds, how verify.py decides PASS (only after all 7853
   intervals complete?), and whether a cached or partial result could ever be
   reported as success.
3. Output: an EXACT offline command plan for the replay (the venv python, the
   working directories under `/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/runs/ext461-replay/`, a fresh output directory,
   the --jobs value <= 2, and `--source` for prepare_secondary), plus approved = true/false.
   Findings are listed as objections with file:line and a proposed repair.
