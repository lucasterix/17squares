# Closeout replay — replay-xb

- Claim ID / approach family: none (closeout reproducibility replay, LAUNCH.md after-run step 1)
- Producer and immutable base commit: wave-1 directories xaudit-b-struct, xaudit-b-lp, xaudit-b-dtl @ 8a8f82d
- Status: exact-replayed (reproducibility only; no mathematical verdict)
- Exact domain: the 7 delivered replay commands in those three directories
- Statement: all 7 checkers exit 0 and reproduce their declared final lines. Both declared
  output files (xa_o3_summary.json, check_dtlc_output.json) are byte-identical after the run.
  No undeclared writes happened. The pre-run tree matches 8a8f82d exactly.
- Dependencies: git objects 49d4f23, 532630f, f01df2d (read by git show inside two checkers);
  archive/legacy_workspace/candidate_data.json.

## Proof or certified construction
Not applicable. See REPLAY.md for the table.

## Reproduction
`/opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/closeout/replay-xb/replay_driver.py` (worktree root);
writes replay_log.json. About 5 minutes under heavy host load.

## Adversarial checks
The whole directory was hashed before and after each command, and every file was compared with its 8a8f82d blob before the runs.

## Coverage gained and exact remaining gap
None mathematically. Findings: no failures. Timing notes: 3–5x slower than declared, because of host load (~55 load on 10 CPUs).
Documentation notes: the lp and dtl REPORT.md files are stale interim versions, and struct has only RESULT.md.
