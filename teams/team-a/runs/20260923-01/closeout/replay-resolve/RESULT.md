<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_6460ae73-908). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — closeout/replay-resolve

## Summary

Replay-only closeout for the five resolve/ directories at commit 8a8f82d. The worktree was at HEAD 479b329, and those five directories were byte-identical to 8a8f82d before and after the runs. There are six checker entry points; rperp_exact.py is a library module that check_p4.py and crosscheck.py both use. Each was run from the worktree root as perl alarm 1500 /opt/homebrew/bin/python3 -B <script>, all six at the same time. Every one exited 0 and printed its documented final line. Every committed output file the checkers write came out with an identical sha256 (check_item9.json, check_X5.json, check_p4_output.json, robust_witness_E1tilts_L465.json), so diffs/ is empty and nothing had to be restored. No checker failed, hung or was missing an input. The mathematics was not judged. Full report text: 'Closeout replay - resolve/ group. Status COMPUTED (replay complete). All six delivered checker entry points exit 0 with the documented final lines, and every committed output reproduces byte-for-byte. Dependencies: python3 standard library, archive candidate_data.json, the inputs/ copies in lp-f0, and read-only git objects c91f22d4/dc6dba0/49d4f23. Wall times: rf_check 1.48 s, check_item9 7.91 s, check_resolution 1.21 s, check_p4 183.43 s, crosscheck 10.50 s, check_X5 3.57 s. Informational notes: check_item9 part G diffs against the moving HEAD. Two REPORT.md files are stale IN PROGRESS skeletons. The -B and PYTHONDONTWRITEBYTECODE conventions are mixed. The crosscheck R2 step is sampling. Remaining gap: soundness is outside the brief.'

## Replay table

| directory | script | command | exit | seconds | identical | note |
|---|---|---|---|---|---|---|
| resolve/xaudit-b-lp-f0 | rf_check.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/resolve/xaudit-b-lp-f0/rf_check.py (from worktree root)` | 0 | 1.48 | n/a (writes no files) | last line RF CHECK PASS; no FAIL lines; script sha256 e9dbfa01...45e4 matches RESOLUTION.md |
| resolve/adversary-rp4o1-f0 | check_item9.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/resolve/adversary-rp4o1-f0/check_item9.py` | 0 | 7.91 | yes (check_item9.json fe686e05...2ea4) | ITEM 9 CHECKS: ALL PASS; part G diffs against the current HEAD, so the result depends on the checkout HEAD (passed at 479b329) |
| resolve/xaudit-b-dtl-f0 | check_resolution.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f0/check_resolution.py` | 0 | 1.21 | n/a (writes no files) | 32 ok lines; X-DTL-1 RESOLUTION CHECKS: ALL EXPECTATIONS MET |
| resolve/xaudit-b-dtl-f1 | check_p4.py (+ rperp_exact.py) | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f1/check_p4.py` | 0 | 183.43 | yes (check_p4_output.json 1fa9db3e...68f8; robust_witness_E1tilts_L465.json 15b95094...6dd6) | 34 PASS; CHECK-P4: ALL EXPECTATIONS MET |
| resolve/xaudit-b-dtl-f1 | crosscheck.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f1/crosscheck.py` | 0 | 10.5 | n/a (writes no files; the f1 JSONs were unchanged) | CROSSCHECK: ALL EXPECTATIONS MET; the producer labels its R2 step as sampling only |
| resolve/adversary-struct-f0 | check_X5.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/resolve/adversary-struct-f0/check_X5.py` | 0 | 3.57 | yes (check_X5.json 1d6509c7...30ef) | ALL CHECKS PASS |

## Findings

- No checker failed, hung past the alarm or needed missing inputs: all 6 entry points exited 0 with their documented final lines.
- All 4 committed output files came out with identical sha256; diffs/ is empty and nothing was restored.
- Informational: check_item9.py part G runs 'git diff <commit> HEAD' on the O1 directory and CHORD_CORE_THEOREM.tex. Its pass/fail therefore depends on the moving HEAD (it passed at 479b329), not only on 8a8f82d.
- Record hygiene: adversary-rp4o1-f0/REPORT.md and xaudit-b-dtl-f1/REPORT.md at 8a8f82d are early skeletons still marked IN PROGRESS; the final text is in RESOLUTION.md/RESULT.json. xaudit-b-dtl-f0 has no REPORT.md.
- The documented replay commands mix -B, PYTHONDONTWRITEBYTECODE=1 and neither (check_X5). All were run with -B per the brief, and no __pycache__ was created.
- rperp_exact.py is a library module with no __main__; check_p4.py and crosscheck.py exercise it.
- The six runs were concurrent, so wall times include contention.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-resolve/REPLAY.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-resolve/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-resolve/run_one.sh
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-resolve/files_before.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-resolve/logs/
