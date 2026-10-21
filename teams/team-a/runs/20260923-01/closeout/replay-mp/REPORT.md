# closeout/replay-mp — reproducibility replay of mp-audit-analytic and mp-audit-replay

- Task: closeout/BRIEF.md (LAUNCH.md after-run checklist step 1). Input: commit 8a8f82d on codex/team-a.
- Status: COMPLETE. Scope: reproducibility only. This report makes no mathematical judgement
  of MP6/MP7 or of the audits. MP6/MP7 stay unaudited by master, and G is unchanged.
- Pre-state: `git diff --stat 8a8f82d -- mp-audit-analytic mp-audit-replay` was empty before
  and after the run. So the "before" sha256 values are the committed versions.

## Checkers identified
- mp-audit-analytic (RESULT.md line 13, run from the worktree root):
  own_kernel_check.py, geometry_check.py, e1_control.py, tex_structure_check.py.
  Expected last lines: OWN_KERNEL ALL_PASS / GEOMETRY ALL_PASS / E1_CONTROL PASS / TEX_STRUCTURE PASS.
- mp-audit-replay (claim.json "replay", run from `teams/team-a/runs/20260923-01/mp-audit-replay`):
  replay_mp.py, window_geometry_check.py, coverage_edge_cases.py, probe_dependence.py,
  threshold_scan.py, capacity_enum.py, e1_control.py. I also ran the library my_kernel.py's
  `__main__` self-test (it writes no files).
- Each checker writes exactly one `<name>.json` next to itself, via `Path(__file__)`.
  probe_dependence.py and geometry_check.py use seeded RNGs (seed 20260923).

## Replay table
Command form: `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B <script>`.
Driver: `/opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/closeout/replay-mp/replay_driver.py`
(from the worktree root). Full log: `replay_log.json`.

| directory | script | cwd | exit | seconds | outputs identical | note (last line) |
|---|---|---|---|---|---|---|
| mp-audit-analytic | own_kernel_check.py | root | 0 | 5.28 | yes (own_kernel_check.json) | OWN_KERNEL ALL_PASS (203/203 checks; 4 rows certified, 3 controls rejected) |
| mp-audit-analytic | geometry_check.py | root | 0 | 4.99 | yes (geometry_check.json) | GEOMETRY ALL_PASS |
| mp-audit-analytic | e1_control.py | root | 0 | 0.12 | yes (e1_control.json) | E1_CONTROL PASS |
| mp-audit-analytic | tex_structure_check.py | root | 0 | 0.06 | yes (tex_structure_check.json) | TEX_STRUCTURE PASS |
| mp-audit-replay | my_kernel.py | dir | 0 | 0.06 | n/a (no outputs) | pi enclosure / width self-test printed |
| mp-audit-replay | replay_mp.py | dir | 0 | 0.24 | yes (replay_mp.json) | OVERALL PASS |
| mp-audit-replay | window_geometry_check.py | dir | 0 | 7.21 | yes (window_geometry_check.json) | OVERALL PASS |
| mp-audit-replay | coverage_edge_cases.py | dir | 0 | 1.85 | yes (coverage_edge_cases.json) | OVERALL PASS |
| mp-audit-replay | probe_dependence.py | dir | 0 | 0.87 | yes (probe_dependence.json) | OVERALL PASS |
| mp-audit-replay | threshold_scan.py | dir | 0 | 7.86 | yes (threshold_scan.json) | OVERALL PASS |
| mp-audit-replay | capacity_enum.py | dir | 0 | 1.01 | yes (capacity_enum.json) | N_A <= 11 (MP6) 10 (MP7); OVERALL PASS |
| mp-audit-replay | e1_control.py | dir | 0 | 0.20 | yes (e1_control.json) | OVERALL PASS |

stderr was empty for all twelve runs. No output differed, so `diffs/` is empty and nothing was
restored. For the analytic JSONs, I also confirmed the git blob hashes after the run against
`git rev-parse 8a8f82d:<path>`: all four are equal.

## Findings
- None blocking. All 11 delivered checkers, plus the kernel self-test, exit 0 within 8 s each.
  Their outputs are byte-identical to 8a8f82d.
- Minor documentation note (not a failure): in mp-audit-replay/claim.json, only the first
  replay entry has the `cd`. The other six entries depend on that `cd` persisting. The scripts
  resolve paths through `__file__`, and the ones I ran from the directory pass.
  mp-audit-replay/REPORT.md is still the early stub (IN PROGRESS). Its full text is in RESULT.md,
  as that file's header discloses.
- Driver incident (my own error, not a producer finding): my first driver run used a wrong
  root path, so the four analytic scripts exited 2 on a missing path before they executed.
  No outputs changed, and hashes were identical. The corrected run is the one reported above.

## Remaining gap
This is reproducibility only. It is not an independent analytic audit. MP6/MP7 acceptance
remains with master review. The unrestricted lower bound stays 4.5625 and G is unresolved.
