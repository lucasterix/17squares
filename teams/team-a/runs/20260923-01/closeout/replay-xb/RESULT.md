<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_6460ae73-908). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — closeout/replay-xb

## Summary

I replayed all 7 checkers delivered in xaudit-b-struct, xaudit-b-lp and xaudit-b-dtl at commit 8a8f82d, and all 7 reproduce. Before the runs, every file in the three directories matched its 8a8f82d blob. The struct script hashes also match the ones declared in RESULT.md. Each command ran under perl alarm 1500 with python3 -B, from the directory its replay command expects. All 7 exited 0 and printed the final line their producers declared. Both declared output files are byte-identical after the run: xa_o3_summary.json (582504e7…, the value AUDIT.md records) and check_dtlc_output.json (a7894efe…). No script wrote any file it did not declare. Nothing differed, so nothing was copied to diffs/ and nothing was restored. This is a reproducibility check only; it says nothing about whether the mathematics is correct.

## Replay table

| directory | script | command | exit | seconds | identical | note |
|---|---|---|---|---|---|---|
| xaudit-b-struct | xa_struct_check.py | `(root) perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/xaudit-b-struct/xa_struct_check.py` | 0 | 236.1 | yes (no declared outputs; no file changed) | VERDICT: PASS; declared ~80 s, slower because of host load (~55 on 10 CPUs) |
| xaudit-b-lp | xa_sat.py | `(dir) perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B xa_sat.py` | 0 | 21.6 | yes (no outputs) | 9000 instances, 0 mismatches; XA SAT CHECK PASS; declared <5 s, host load |
| xaudit-b-lp | xa_hosting.py | `(dir) perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B xa_hosting.py inputs/obstruction_certificate.532630f.json` | 0 | 6.9 | yes: xa_o3_summary.json 582504e7...a3a6ed | min = 14; own<claimed 0; XA HOSTING CHECK PASS |
| xaudit-b-lp | xa_e1_chain.py | `(dir) perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B xa_e1_chain.py inputs/e1_rational_at_V.532630f.json ../../../../../archive/legacy_workspace/candidate_data.json` | 0 | 0.1 | yes (no outputs) | XA E1/CHAIN/TOY CHECK PASS |
| xaudit-b-dtl | check_dtlc.py | `(root) perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/xaudit-b-dtl/check_dtlc.py` | 0 | 18.8 | yes: check_dtlc_output.json a7894efe...908e91 | DTLC-REPLAY: ALL EXPECTATIONS MET; declared ~4 s, host load |
| xaudit-b-dtl | check_dtl.py | `(root) perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/xaudit-b-dtl/check_dtl.py` | 0 | 2 | yes (no outputs) | DTL-CHECKS: ALL EXPECTATIONS MET |
| xaudit-b-dtl | tex_structure.py | `(root) perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/xaudit-b-dtl/tex_structure.py` | 0 | 0.1 | yes (no outputs) | TEX-STRUCTURE: OK (2 files); structural only, no TeX engine |

## Findings

- No failures: 7 of 7 checkers exited 0 and reproduced their declared final lines. There were no hangs and no missing inputs.
- Output identity: xa_o3_summary.json and check_dtlc_output.json are byte-identical before and after the runs. No undeclared writes occurred. The pre-run tree matched 8a8f82d exactly (0 differing files).
- Timing note, not a failure: three scripts ran 3-5x slower than their declared times (struct 236 s vs ~80 s, xa_sat 21.6 s vs <5 s, check_dtlc 18.8 s vs ~4 s). Host load average during the run was 52-57 on 10 CPUs. All stayed far below the 1500 s alarm.
- Documentation note: xaudit-b-lp/REPORT.md still says 'Status: IN PROGRESS'; the final record is in AUDIT.md and RESULT.md. xaudit-b-dtl/REPORT.md is the interim note; AUDIT.md holds the full record. xaudit-b-struct has only RESULT.md and RESULT.json, with no REPORT.md or AUDIT.md. None of the three directories has a claim.json.
- Environment dependency: xa_struct_check.py and tex_structure.py run git show on commits 49d4f23, 532630f and f01df2d, so they replay only in a clone that contains those objects. Several scripts read archive/legacy_workspace/candidate_data.json.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-xb/REPLAY.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-xb/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-xb/replay_driver.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-xb/replay_log.json
