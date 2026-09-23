<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_2667ff48-83f). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — wp147-shard-4

## Summary

wp147-shard-4, run 20260923-02. I replayed top tasks 1903 to 3031 (inclusive, 1129 of 3200) of the frozen WP147 certificate (L' = 147/32) with the non-author kernel wp_indep.py. Result: RANGE_VERIFIED, with 1129 of 1129 tasks CLOSED, 0 failures, 134,117 nodes and a minimum slack of 2062 weight units at task 1907 (W0 = 10^9, so the slack is 1031/500000000 of W0). Wall time was 106.5 s at --procs 2.

Before running, I checked all six kernel file hashes against the assigned list, and they all match. I extracted the certificate with git show 04b96a7. Its sha256 is b91dc884...5e3b8e, which equals PROVENANCE.json and is byte-identical to the kernel's copy. The kernel was not modified; I re-hashed it after the runs.

I ran the range as two checkpointed sub-ranges in the background:
- [1903,2400]: RANGE_VERIFIED, rc=0, 498 of 498 tasks, 64,116 nodes, minimum slack 2062 at task 1907, 46.4 s.
- [2401,3031]: RANGE_VERIFIED, rc=0, 631 of 631 tasks, 70,001 nodes, minimum slack 6280 at task 3007, 60.1 s.

Totals: 67,530 CLOSED leaves, 93 EMPTY leaves, maximum depth 22. 63 tasks are a single node whose box the wall clip leaves empty, so they have no slack value (null); they count as CLOSED at task level, as in the author run.

Determinism check: the combined per_task list has exactly the indices 1903 to 3031 and matches the corresponding slice of wp147-kernel/out/full_author_run.json entry by entry, with 0 differences. The totals also match the kernel report's prediction for shard 4.

Scope and dependencies:
- This is an exact-integer replay of one slice with the same kernel. It confirms the result is reproducible; it is not an independent analytic audit.
- The result depends on Theorems W, R, C, 3.1, 3.2 and T in wp147-kernel/KERNEL.txt. I did not audit them; that is the wp147-analytic worker's task.
- I did not rerun the negative controls (the E1 construction and WP-1). They belong to the kernel's validation logs. Since 147/32 < U, this result does not conflict with E1.

Remaining gap: the other five shards, a MERGE VERIFIED over an exact gap-free cover of 0..3199, the analytic audit and master acceptance are still needed. Even then 147/32 < U, so G stays open.

FULL REPORT TEXT is in /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-4/REPORT.md. The .md write succeeded, so the spawner does not need to materialize the report. It contains the integrity checks, the results table, sha256 values for all outputs, replay commands with expected output, dependencies and the remaining gap.

Output sha256: out_1903_2400.json b8279d878edd470bdad4c505e3b9874eaf19ff11042083e76d311d9f9acbeeae; out_2401_3031.json b5e281c57faaa4ff74155986494d6d7692b3870b6daf68dbce25a14f80f3f53b; compare_slice.py ebcfe86a43521e7d964c96063f5ee3d2be04bc3630fe7dbb08d9ee68c883e929.

Replay from the worktree root: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/wp147-kernel/wp_indep.py run teams/team-a/runs/20260923-02/wp147-shards/shard-4/WP_L1176_256.txt --tasks 1903 2400 --out <OUT> --procs 2, and the same with 2401 3031.

## failure_details

none; both sub-ranges RANGE_VERIFIED (exit 0); per_task list identical to the author-run slice (0 of 1129 entries differ)

- range: `[1903, 3031]`
- tasks_assigned: `1129`
- tasks_completed: `1129`
- failures: `0`
- nodes: `134117`
- min_slack: `"2062 (= 1031/500000000 of W0) at task 1907"`
- outputs: `["teams/team-a/runs/20260923-02/wp147-shards/shard-4/out_1903_2400.json sha256 b8279d878edd470bdad4c505e3b9874eaf19ff11042083e76d311d9f9acbeeae", "teams/team-a/runs/20260923-02/wp147-shards/shard-4/out_2401_3031.json sha256 b5e281c57faaa4ff74155986494d6d7692b3870b6daf68dbce25a14f80f3f53b"]`

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-4/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-4/WP_L1176_256.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-4/out_1903_2400.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-4/out_2401_3031.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-4/run_1903_2400.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-4/run_2401_3031.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-4/compare_slice.py
