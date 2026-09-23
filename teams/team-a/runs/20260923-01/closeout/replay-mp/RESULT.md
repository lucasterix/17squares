<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_6460ae73-908). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — closeout/replay-mp

## Summary

I replayed every delivered checker in mp-audit-analytic and mp-audit-replay at commit 8a8f82d, following the close-out brief. That is 11 checkers plus the self-test of the my_kernel.py library. Each ran as perl alarm 1500 /opt/homebrew/bin/python3 -B from the directory its replay command expects. All 12 runs exited 0 in under 8 s each, with empty stderr. Each run's output JSON has the same sha256 before and after. Before and after the run, git diff 8a8f82d is empty for both directories, so nothing was restored and diffs/ is empty. This is a reproducibility check only. It is not an analytic audit of MP6/MP7. G and the lower bound 4.5625 are unchanged.

Full report text (REPORT.md = REPLAY.md in /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-mp/):

# closeout/replay-mp: reproducibility replay of mp-audit-analytic and mp-audit-replay
- Task: closeout/BRIEF.md, input 8a8f82d. Status: COMPLETE. Reproducibility only.
- Pre-state: git diff --stat 8a8f82d on both directories was empty before and after the run.
## Checkers
- mp-audit-analytic (RESULT.md line 13, run from the worktree root): own_kernel_check.py, geometry_check.py, e1_control.py, tex_structure_check.py.
- mp-audit-replay (claim.json replay, run from its own directory): replay_mp.py, window_geometry_check.py, coverage_edge_cases.py, probe_dependence.py, threshold_scan.py, capacity_enum.py, e1_control.py. I also ran the __main__ self-test of my_kernel.py, which writes no files.
- Each checker writes one <name>.json next to itself, located via __file__. The random sampling uses the fixed seed 20260923.
## Table (the full columns are in replay_log.json)
Rows are listed as script (directory) | exit | seconds | outputs identical | last line:
- own_kernel_check.py (analytic) | 0 | 5.28 | yes | OWN_KERNEL ALL_PASS (203/203)
- geometry_check.py (analytic) | 0 | 4.99 | yes | GEOMETRY ALL_PASS
- e1_control.py (analytic) | 0 | 0.12 | yes | E1_CONTROL PASS
- tex_structure_check.py (analytic) | 0 | 0.06 | yes | TEX_STRUCTURE PASS
- my_kernel.py (replay) | 0 | 0.06 | n/a | printed the self-test
- replay_mp.py (replay) | 0 | 0.24 | yes | OVERALL PASS
- window_geometry_check.py (replay) | 0 | 7.21 | yes | OVERALL PASS
- coverage_edge_cases.py (replay) | 0 | 1.85 | yes | OVERALL PASS
- probe_dependence.py (replay) | 0 | 0.87 | yes | OVERALL PASS
- threshold_scan.py (replay) | 0 | 7.86 | yes | OVERALL PASS
- capacity_enum.py (replay) | 0 | 1.01 | yes | N_A <= 11 (MP6), 10 (MP7); OVERALL PASS
- e1_control.py (replay) | 0 | 0.20 | yes | OVERALL PASS
## Findings
- Nothing blocks. Every run passed and reproduced its output byte for byte.
- Documentation notes, not failures:
  - In mp-audit-replay/claim.json, only the first replay entry contains the cd. The other entries assume it persists.
  - mp-audit-replay/REPORT.md is still the early stub. Its full text is in RESULT.md, as that file's header discloses.
- A driver bug of my own made my first attempt exit 2 on a wrong root path before any checker ran. No outputs changed. The corrected run is the one reported.
## Remaining gap
This replay does not replace an analytic audit. Acceptance of MP6/MP7 remains with master review.

## Replay table

| directory | script | command | exit | seconds | identical | note |
|---|---|---|---|---|---|---|
| mp-audit-analytic | own_kernel_check.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/mp-audit-analytic/own_kernel_check.py (cwd worktree root)` | 0 | 5.28 | yes | OWN_KERNEL ALL_PASS (203/203 checks; 4 rows certified, 3 controls rejected) |
| mp-audit-analytic | geometry_check.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/mp-audit-analytic/geometry_check.py (cwd root)` | 0 | 4.99 | yes | GEOMETRY ALL_PASS |
| mp-audit-analytic | e1_control.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/mp-audit-analytic/e1_control.py (cwd root)` | 0 | 0.12 | yes | E1_CONTROL PASS |
| mp-audit-analytic | tex_structure_check.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/mp-audit-analytic/tex_structure_check.py (cwd root)` | 0 | 0.06 | yes | TEX_STRUCTURE PASS |
| mp-audit-replay | my_kernel.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B my_kernel.py (cwd mp-audit-replay)` | 0 | 0.06 | n/a (no output files) | library self-test printed pi enclosure and widths |
| mp-audit-replay | replay_mp.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B replay_mp.py (cwd mp-audit-replay)` | 0 | 0.24 | yes | OVERALL PASS |
| mp-audit-replay | window_geometry_check.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B window_geometry_check.py (cwd mp-audit-replay)` | 0 | 7.21 | yes | OVERALL PASS |
| mp-audit-replay | coverage_edge_cases.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B coverage_edge_cases.py (cwd mp-audit-replay)` | 0 | 1.85 | yes | OVERALL PASS |
| mp-audit-replay | probe_dependence.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B probe_dependence.py (cwd mp-audit-replay)` | 0 | 0.87 | yes | OVERALL PASS (seeded RNG 20260923) |
| mp-audit-replay | threshold_scan.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B threshold_scan.py (cwd mp-audit-replay)` | 0 | 7.86 | yes | OVERALL PASS |
| mp-audit-replay | capacity_enum.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B capacity_enum.py (cwd mp-audit-replay)` | 0 | 1.01 | yes | N_A <= 11 (MP6), 10 (MP7); OVERALL PASS |
| mp-audit-replay | e1_control.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B e1_control.py (cwd mp-audit-replay)` | 0 | 0.2 | yes | OVERALL PASS |

## Findings

- Nothing blocks. All 11 delivered checkers and the my_kernel.py self-test exit 0 with empty stderr, each within 8 s. Their output JSONs are byte-identical to commit 8a8f82d: the sha256 values match before and after, and git diff against 8a8f82d is empty.
- Documentation note: in mp-audit-replay/claim.json, only the first replay entry contains 'cd teams/team-a/runs/20260923-01/mp-audit-replay'. The later entries assume that cd persists. The scripts resolve their paths via __file__, so they reproduce when run from that directory.
- Documentation note: mp-audit-replay/REPORT.md is still the early IN PROGRESS stub. Its full content is in RESULT.md, as that file's spawner header discloses.
- My first driver run exited 2 on a wrong root path before any analytic checker started. That was my own driver bug. No outputs changed, and the corrected run is the one reported.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-mp/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-mp/REPLAY.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-mp/replay_driver.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-mp/replay_log.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-mp/diffs/
