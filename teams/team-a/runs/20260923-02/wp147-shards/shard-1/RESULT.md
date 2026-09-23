<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_2667ff48-83f). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — wp147-shard-1

## Summary

wp147-shard-1 replayed WP147 top tasks [1374, 1597] with the non-author kernel. Result: RANGE_VERIFIED, COMPUTED_RIGOROUS for this range only. All 224 of 224 tasks are CLOSED, with 160,584 nodes and 0 failures. Minimum slack is 1114 weight units (W0 = 10^9) at task 1525.

- **Kernel and certificate:** all 12 kernel SHA256SUMS entries match, including the six hashes in the assignment; wp_indep.py is 10a51d84...73746.
- **Certificate:** extracted with git show from 04b96a7 (sha256 b91dc884...b3f8e), matching PROVENANCE.json.
- **Sub-ranges:**
  - [1374,1450]: 77 tasks, 22,241 nodes, 19 s
  - [1451,1525]: 75 tasks, 106,499 nodes, 77 s
  - [1526,1597]: 72 tasks, 31,844 nodes, 21 s
- **Run:** all three were run with --procs 2 on a shared machine, 117 s wall in total.
- **Cross-check:** each per-task list is identical to the matching slice of wp147-kernel/out/full_author_run.json, and the three sub-ranges cover 1374..1597 with no gap or overlap (compare.py prints SHARD1 PASS).
- **Tasks with no slack value:** nine tasks (1442-1447, 1453-1455) report min slack None. They are CLOSED and have the same entry in the author run. Presumably every leaf was clipped EMPTY, but I did not prove that.

The first launch failed on my side: zsh did not word-split the loop variable, so argparse exited 2 before any computation ran. That log is kept as run_attempt0_zsh_argsplit_error.log, and the runs were repeated under bash with the parameters unchanged.

**Scope:** this is an arithmetic replay only. It is not the analytic audit of Theorems W/T or Lemmas R/C/3.1/3.2, and it gives nothing toward the full cover without the other five shards and the merge. E1 was not rerun here and cannot be affected, since L' = 147/32 < U. G remains unresolved.

FULL REPORT (REPORT.md):
# wp147-shard-1: replay of WP147 top tasks [1374, 1597] with the non-author kernel
Status: COMPUTED_RIGOROUS for this range, from an exact replay of 224/3200 top tasks. It does not prove anything about s_17 on its own.
Certificate: research/master/wp-review-20260923/inputs/WP_L1176_256.txt at 04b96a7 (K=14, Lint=75264, L'=147/32, W0=10^9, total 16,973,646,912 < 17 W0, D4-invariant), sha256 b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f = PROVENANCE.json.
Statement replayed: for each top box i in 1374..1597 of the 20x20x8 grid on D=[1/2,L'/2]^2x[0,1] (centre, slope m=tan theta), every wall-feasible placement of a closed unit square in the box contains weight >= W0. Membership is decided with exact integer arithmetic, and every traversal ended CLOSED.
Results:
- [1374,1450]: RANGE_VERIFIED, 77/77 tasks, 22,241 nodes, 0 failures, min slack 12,602 (task 1437), 19 s, sha256 5d63e2186e6e8455559a6f7f66ab1b7171f6af6063f61cab554194e67d757f01
- [1451,1525]: RANGE_VERIFIED, 75/75 tasks, 106,499 nodes, 0 failures, min slack 1,114 (task 1525), 77 s, sha256 71516080054de6097769e2716ba35577eaa86236009787b40dd88a11d52023c5
- [1526,1597]: RANGE_VERIFIED, 72/72 tasks, 31,844 nodes, 0 failures, min slack 13,509 (task 1597), 21 s, sha256 e9322ea620ba1389e5c2c62acea7f2653609c73f90d52e06763cea2b964e53f9
- Total: 224/224 CLOSED, 160,584 nodes, 0 failures, min slack 1114/10^9 at task 1525, 117 s.
Per-task lists equal the author slice, the cover is exact, and the totals match the kernel forecast for shard 1. Nine tasks (1442-1447, 1453-1455) have slack None and are CLOSED, identical to the author run.
Replay (from the worktree root): K=teams/team-a/runs/20260923-02/wp147-kernel; D=teams/team-a/runs/20260923-02/wp147-shards/shard-1; (cd $K && shasum -a 256 -c SHA256SUMS.txt); then /opt/homebrew/bin/python3 $K/wp_indep.py run $D/WP_L1176_256.txt --tasks 1374 1450 --out $D/shard1_a_1374_1450.json --procs 2 (likewise 1451 1525 -> shard1_b_1451_1525.json, 1526 1597 -> shard1_c_1526_1597.json); then /opt/homebrew/bin/python3 $D/compare.py. Expected output: SHARD1 PASS.
Disclosures: the zsh arg-split incident above (exit 2, no computation, no output). The kernel was not modified, and the producer's checker was not read or run. compare.py only compares JSON and is not evidence about the geometry. E1 was not rerun here; the kernel worker's validation_log_e1.txt covers it, and its hash was verified.
Remaining gap: the other five shards and wp147-merge (a gap-free cover of 0..3199); the analytic audit (wp147-analytic); and the WP-1 check against a repaired producer commit, which is blocked on Team B. Even when complete, WP147 gives s_17 >= 147/32 = 4.59375 < U, so G stays unresolved.

## failure_details

None. No COUNTEREXAMPLE, FAILED, GAVE_UP, ERROR or ACCOUNTING_ERROR. The first launch died on an invocation error on my side (zsh did not word-split the loop arguments, argparse exited 2 before any computation, no file written). The runs were repeated under bash with the same parameters, and that log is kept as run_attempt0_zsh_argsplit_error.log.

- range: `[1374, 1597]`
- tasks_assigned: `224`
- tasks_completed: `224`
- failures: `0`
- nodes: `160584`
- min_slack: `"1114/1000000000 (task 1525); equals kernel forecast and author slice"`
- outputs: `["/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-1/shard1_a_1374_1450.json sha256 5d63e2186e6e8455559a6f7f66ab1b7171f6af6063f61cab554194e67d757f01 RANGE_VERIFIED", "/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-1/shard1_b_1451_1525.json sha256 71516080054de6097769e2716ba35577eaa86236009787b40dd88a11d52023c5 RANGE_VERIFIED", "/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-1/shard1_c_1526_1597.json sha256 e9322ea620ba1389e5c2c62acea7f2653609c73f90d52e06763cea2b964e53f9 RANGE_VERIFIED"]`

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-1/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-1/WP_L1176_256.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-1/compare.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-1/run.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-1/run_attempt0_zsh_argsplit_error.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-1/shard1_a_1374_1450.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-1/shard1_b_1451_1525.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-1/shard1_c_1526_1597.json
