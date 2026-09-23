<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_2667ff48-83f). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — wp147-shard-3

## Summary

wp147-shard-3 (run 20260923-02) replayed top tasks [1758,1902] of the frozen WP147 certificate with the non-author kernel. Status: RANGE_VERIFIED. This is an arithmetic replay only, not an analytic audit.

Checks before the run: all 12 entries of wp147-kernel/SHA256SUMS.txt were OK, including wp_indep.py 10a51d84...4b73746 and full_author_run.json 57aad3...b8e. The certificate was extracted with git show 04b96a7:research/master/wp-review-20260923/inputs/WP_L1176_256.txt. Its sha256 is b91dc884...fb163094d0dccad32d2d43f41054e9125d588f, which equals PROVENANCE.json and the kernel's copy. No kernel file was modified. The hashes were checked again after the run.

Two sub-ranges, each run with --procs 2:
- [1758,1830]: RANGE_VERIFIED, 73/73 tasks, 0 failures, 87,425 nodes, min slack 12317 (task 1829), exit 0, 71.4 s.
- [1831,1902]: RANGE_VERIFIED, 72/72 tasks, 0 failures, 62,274 nodes, min slack 1329 (task 1902), exit 0, 50.7 s.

Totals: 145/145 tasks CLOSED, 149,699 nodes, min slack 1329 weight units at task 1902 (W0 = 10^9). Total wall time is 122 s. These match the kernel's predicted shard-3 figures exactly.

compare.py confirms that the tasks form an exact gap-free cover of 1758..1902 and that the parameters equal the full author run. The per-task lists equal the matching slice of out/full_author_run.json. That agreement shows the same kernel is deterministic; it is not independent evidence. Nine tasks have null slack with 1 node each, the same as in the author run: their top box is clipped away entirely, so there is no CLOSED leaf and no slack to report.

Operator-error disclosure: my first launch passed "1758 1830 a" as a single argument because of zsh word splitting. The kernel rejected it as invalid input (exit 2) before any task ran. The log is kept as run_log_attempt0_shell_error.txt. I reran with the same parameters and correctly split arguments. This was not a retry after a mathematical failure.

Remaining gap: the WP147 bound s_17 >= 147/32 still needs:
- the six-shard merge (an exact cover of 0..3199);
- an analytic audit of the kernel lemmas (wp147-analytic);
- master acceptance.
WP147 remains a Team B candidate. This shard makes no exclusion claim at L <= V, and E1 is untouched.

Full report text is in REPORT.md. Its key content is the paragraphs above, plus replay commands and output hashes: shard3_a_1758_1830.json sha256 9f8dcc381c73e4437bf399dce4b58def9628be0f1ca668a6373ce6d4b673fc35; shard3_b_1831_1902.json sha256 8260247b197dff43db5c3a8261b5021933dd752665ba2a3475d18cb77fad7d7a; compare.py sha256 a690655500170a5c16b00b88f3e82852ef819e425782f59091a46fe0b7f6dbef.

## failure_details

none; all 145 tasks CLOSED. The only non-zero exit was an operator shell-quoting error (exit 2, invalid input, no task run), which is disclosed in the report and kept in run_log_attempt0_shell_error.txt.

- range: `[1758, 1902]`
- tasks_assigned: `145`
- tasks_completed: `145`
- failures: `0`
- nodes: `149699`
- min_slack: `"1329/1000000000 of W0 (1329 weight units, task 1902)"`
- outputs: `["/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-3/out/shard3_a_1758_1830.json sha256 9f8dcc381c73e4437bf399dce4b58def9628be0f1ca668a6373ce6d4b673fc35", "/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-3/out/shard3_b_1831_1902.json sha256 8260247b197dff43db5c3a8261b5021933dd752665ba2a3475d18cb77fad7d7a"]`

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-3/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-3/WP_L1176_256.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-3/compare.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-3/compare_log.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-3/run_log.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-3/run_log_attempt0_shell_error.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-3/out/shard3_a_1758_1830.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-3/out/shard3_b_1831_1902.json
