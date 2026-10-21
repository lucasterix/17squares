# Replay — closeout/replay-adv

Close-out replay (closeout/BRIEF.md) of wave-1 directories `adversary-struct` and `adversary-rp4o1`, committed at `8a8f82d`.
Reproducibility only; the mathematics is not judged here. Replayed 2026-09-23 on the Mac worktree (Python 3.14, `/opt/homebrew/bin/python3`).

## Checkers identified

- `adversary-struct` (from REPORT.md replay table, RESULT.md evidence, AUDIT.md): `check_W.py`, `check_W4_K_G.py`, `replay_witnesses.py`, `e1_control_audit.py`. `kernel.py` is an imported module with no `__main__` (not a checker).
- `adversary-rp4o1` (from RESULT.md replay commands and claim.json `replay`): `o1_audit_certificate.py`, `o1_exact_geometry_search.py`. `o1_kernel.py` is an imported module (not a checker). `_e1_rational_at_V.json` is an input (copy of Team B's file), not an output.
- All replay commands in those files run from the worktree root; each script writes its JSON next to itself (`os.path.dirname(__file__)`).

## Procedure

Runner: `run_replay.py` in this directory (`/opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/closeout/replay-adv/run_replay.py` from the worktree root). For each checker it records sha256 of the output file (a) at commit 8a8f82d (`git show`), (b) in the working tree before the run, (c) after the run, and runs
`perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B <script>` with cwd = worktree root. The six runs were executed concurrently (6 threads), so wall times include contention. Full log: `replay_log.json`.

## Results

| directory | script | command | exit | seconds | outputs identical | note |
|---|---|---|---|---|---|---|
| adversary-struct | check_W.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/adversary-struct/check_W.py` (cwd: worktree root) | 0 | 187.7 | yes | ends `ALL_PASS check_W`; producer estimate ~60 s (run here concurrently with 5 others) |
| adversary-struct | check_W4_K_G.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/adversary-struct/check_W4_K_G.py` (cwd: worktree root) | 0 | 133.3 | yes | ends `ALL_PASS check_W4_K_G`; producer estimate ~40 s (concurrent run) |
| adversary-struct | replay_witnesses.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/adversary-struct/replay_witnesses.py` (cwd: worktree root) | 0 | 83.4 | yes | ends `ALL_PASS replay_witnesses`; producer estimate ~12 s (concurrent run) |
| adversary-struct | e1_control_audit.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/adversary-struct/e1_control_audit.py` (cwd: worktree root) | 0 | 0.1 | yes | ends `ALL_PASS e1_control_audit`; reads Team B file via read-only `git show 49d4f23:...` |
| adversary-rp4o1 | o1_audit_certificate.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/adversary-rp4o1/o1_audit_certificate.py` (cwd: worktree root) | 0 | 11.7 | yes | ends `AUDIT CERTIFICATE: ALL CHECKS PASS`, `failures: []` (includes sha256 check of `_e1_rational_at_V.json`) |
| adversary-rp4o1 | o1_exact_geometry_search.py | `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/adversary-rp4o1/o1_exact_geometry_search.py` (cwd: worktree root) | 0 | 31.4 | yes | ends `EXACT SEARCH: 0 violations` |

## Output sha256 (identical at 8a8f82d, before and after the run)

- `teams/team-a/runs/20260923-01/adversary-struct/check_W.json`: `2a770c1076555fffb880eb05d7ca768263bab5654fbb4d4a90618d227a1da002`
- `teams/team-a/runs/20260923-01/adversary-struct/check_W4_K_G.json`: `170e9af20649e90e98ba8fb8c427152c702faca2185fe5d821e2ef9b649faead`
- `teams/team-a/runs/20260923-01/adversary-struct/replay_witnesses.json`: `dd5832caee73b2219ae34594417858886b9ce47d375934f3136e43f75514f556`
- `teams/team-a/runs/20260923-01/adversary-struct/e1_control_audit.json`: `95253cdc3cc13c98f4a6e00a18caed392fe6789c9bd6a6af1041bd06698fc33b`
- `teams/team-a/runs/20260923-01/adversary-rp4o1/o1_audit_certificate.json`: `d586d4c7f27f708fcda7aa3c873560ba95c97759f494cd8089f495b984d31a4c`
- `teams/team-a/runs/20260923-01/adversary-rp4o1/o1_exact_geometry_search.json`: `d61d4df25abb8d0fb0b8534bd377e2533568f31e44295d88c105497b5e5c189f`

## Findings

- No failures, no hangs (all well under the 1500 s alarm), no missing inputs. Every output file is byte-identical to its committed version at 8a8f82d, so nothing was restored and `diffs/` is empty.
- Post-run `git status --untracked-files=all` on both directories is clean (no new files; `-B` suppressed bytecode).
- Minor (documentation, not a failure): the adversary-struct REPORT.md time estimates (60/40/12 s) are lower than observed (188/133/83 s); the observed times were measured with six checkers running concurrently alongside other workers.
- Minor (documentation): adversary-rp4o1's REPORT.md/AUDIT.md are absent at 8a8f82d (the worker states the harness refused them); its replay commands were taken from RESULT.md and claim.json.
