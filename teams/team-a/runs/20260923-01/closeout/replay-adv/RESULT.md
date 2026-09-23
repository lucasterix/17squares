<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_6460ae73-908). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — closeout/replay-adv

## Summary

Close-out replay of adversary-struct and adversary-rp4o1 at 8a8f82d is complete, and all six checkers pass. Every one exited 0 with its documented PASS line, well under the 1500 s alarm. All six output JSONs are byte-identical (sha256) to the committed blobs, both before and after the run, so nothing needed restoring and diffs/ is empty. Afterwards git status showed no changes in either target directory. This checks reproducibility only; the mathematics was not judged.

Full report text (REPORT.md):

# Report — closeout/replay-adv (wave 2, run 20260923-01)
- Claim ID / approach family: none (close-out replay, LAUNCH.md after-run checklist step 1). No claim filed.
- Producer and immutable base commit: wave-1 directories adversary-struct and adversary-rp4o1 at 8a8f82d.
- Status: COMPLETE. Reproducibility only; the mathematics is not judged.
- Domain: the six delivered checkers of the two directories, as committed at 8a8f82d.
- Statement (COMPUTED): all six checkers exit 0 with their documented PASS lines, and every output JSON is byte-identical (sha256) to its committed version at 8a8f82d, before and after the run.

## Reproduction
Run /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/closeout/replay-adv/run_replay.py from the worktree root. It runs each checker as perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B <script>, with cwd = worktree root and six checkers at once. The full table and hashes are in REPLAY.md; the raw log is replay_log.json.

| directory | script | exit | seconds | identical |
| adversary-struct | check_W.py | 0 | 187.7 | yes |
| adversary-struct | check_W4_K_G.py | 0 | 133.3 | yes |
| adversary-struct | replay_witnesses.py | 0 | 83.4 | yes |
| adversary-struct | e1_control_audit.py | 0 | 0.1 | yes |
| adversary-rp4o1 | o1_audit_certificate.py | 0 | 11.7 | yes |
| adversary-rp4o1 | o1_exact_geometry_search.py | 0 | 31.4 | yes |

## Adversarial checks / findings
- No failure, hang or missing input. Nothing was restored and diffs/ is empty. Both target directories were clean afterwards (git status).
- Documentation only: the adversary-struct time estimates are lower than the observed times, which were measured under concurrent load. adversary-rp4o1 has no REPORT.md or AUDIT.md at 8a8f82d (that worker recorded a harness refusal), so its replay commands were taken from RESULT.md and claim.json.

## Coverage gained and exact remaining gap
None mathematically. A replay confirms only determinism and exit status. It is not an independent audit of STRUCT, O1 or Lemma R, and TEAM-A-R02-O1R still needs its non-author adversary.

## Replay table

| directory | script | command | exit | seconds | identical | note |
|---|---|---|---|---|---|---|
| adversary-struct | check_W.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/adversary-struct/check_W.py (cwd worktree root)` | 0 | 187.7 | yes (check_W.json sha256 2a770c10... = 8a8f82d) | ALL_PASS check_W; producer estimate ~60 s, run concurrently |
| adversary-struct | check_W4_K_G.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/adversary-struct/check_W4_K_G.py (cwd worktree root)` | 0 | 133.3 | yes (check_W4_K_G.json 170e9af2...) | ALL_PASS check_W4_K_G |
| adversary-struct | replay_witnesses.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/adversary-struct/replay_witnesses.py (cwd worktree root)` | 0 | 83.4 | yes (replay_witnesses.json dd5832ca...) | ALL_PASS replay_witnesses |
| adversary-struct | e1_control_audit.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/adversary-struct/e1_control_audit.py (cwd worktree root)` | 0 | 0.1 | yes (e1_control_audit.json 95253cdc...) | ALL_PASS e1_control_audit; reads Team B file via read-only git show 49d4f23 |
| adversary-rp4o1 | o1_audit_certificate.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/adversary-rp4o1/o1_audit_certificate.py (cwd worktree root)` | 0 | 11.7 | yes (o1_audit_certificate.json d586d4c7...) | AUDIT CERTIFICATE: ALL CHECKS PASS; failures: [] |
| adversary-rp4o1 | o1_exact_geometry_search.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/adversary-rp4o1/o1_exact_geometry_search.py (cwd worktree root)` | 0 | 31.4 | yes (o1_exact_geometry_search.json d61d4df2...) | EXACT SEARCH: 0 violations |

## Findings

- No failing, hanging or missing-input checker: all 6 exit 0 with their documented PASS lines, and all outputs are sha256-identical to 8a8f82d. Nothing was restored.
- kernel.py (adversary-struct) and o1_kernel.py (adversary-rp4o1) are imported modules with no __main__, so they are not checkers and were not run on their own.
- Documentation only: the adversary-struct REPORT.md time estimates (60/40/12 s) are below the observed 188/133/83 s. The observed times were measured with six checkers running at once.
- Documentation only: adversary-rp4o1 has no REPORT.md or AUDIT.md at 8a8f82d (that worker recorded a harness refusal), so its replay commands were taken from RESULT.md and claim.json.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-adv/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-adv/REPLAY.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-adv/run_replay.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/replay-adv/replay_log.json
