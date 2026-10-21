<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_2667ff48-83f). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — wp147-shard-2

## Summary

WP147 shard 2 (worker wp147-shard-2, run 20260923-02): replayed top tasks [1598, 1757] (inclusive) of the frozen 147/32 certificate with the non-author kernel. Result: RANGE_VERIFIED, with all 160 of 160 tasks CLOSED and 0 failures. The range took 182,392 nodes. Minimum slack is 4116 weight units (1029/250000000 of W0), at task 1662. Wall time was 130.1 s (96.8 + 33.3) on shared CPUs, load average about 28-34.

Checks done first: every kernel hash matched the spawner's list, and `shasum -c SHA256SUMS.txt` passed all 12 entries. I extracted the certificate with `git show 04b96a7:research/master/wp-review-20260923/inputs/WP_L1176_256.txt`. Its sha256 is b91dc884...c18fab, equal to PROVENANCE.json, and it is byte-identical to the kernel's copy. `info` reported L' = 147/32, (A) PASS, total weight 16,973,646,912 < 17 W0.

The per-task lists (index, status, nodes, min slack) equal the author slice of out/full_author_run.json entry by entry, checked with compare_slice.py (SLICE MATCH). Nine tasks (1602-1607 and 1613-1615) are single-node tasks whose root box is empty after the wall clip, so their slack is None.

Disclosure: my first launch failed with exit 2 in 0 s because of my own zsh word-splitting bug in the loop, so the arguments were never passed. No output was produced. I relaunched with the same parameters.

Scope: this is replay of the same kernel the author ran on all 3200 tasks. It shows the run is deterministic and replayable, not that the kernel is independently correct. The kernel's soundness is conditional on KERNEL.txt, which the analytic audit covers. The result excludes only L < 147/32 < U, so E1 is untouched. Remaining: the other shards, the non-author merge over 0..3199, the analytic audit, and WP-1 against a repaired producer commit (blocked on Team B).

REPORT.md (full text):
# WP147 shard 2: non-author kernel replay of top tasks [1598, 1757]
- Certificate: WP147 (Team B 58f2fd1b), frozen at 04b96a7, sha256 b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f. Kernel wp_indep.py 10a51d84be9dcf9f82e14d6c569fe547ea3bb103547c1818075d4f2684b73746.
- Status: exact-replayed (range only). COMPUTED_RIGOROUS for this range, conditional on the kernel's soundness argument (not audited by me). No claim.json: the claim exists only after the merge.
- Domain: L' = 147/32, W0 = 10^9, n = 1848. Top boxes 1598..1757 of the 3200-box cover of [1/2, L'/2]^2 x [0,1] (slope m = tan theta). Closed unit squares; continuum boxes, not samples.
- Statement: every wall-admissible placement in these boxes contains exact weight >= W0.
- Dependencies: the kernel only. Not RP3/RP4, MP6/MP7, CM9, TEAM-A-R01-STRUCT, RP4O1 or the fifteen-core closure.
Replay: run --tasks 1598 1677 / 1678 1757 --procs 2, then compare_slice.py, which prints SLICE MATCH.
Results: [1598,1677] RANGE_VERIFIED 80/80, 130,410 nodes, min slack 4116 (task 1662), 96.8 s. [1678,1757] RANGE_VERIFIED 80/80, 51,982 nodes, min slack 19482 (task 1741), 33.3 s.
Output sha256: out_1598_1677.json 7bdea38db4be79e582782be524011bd6c45d71c070bfdb76b2c11ba15a57dcfc; out_1678_1757.json 7223297c4d956fb13c696bc0f958da2271b6bf5e8e3802dd5fd04ce157e2e256; compare_slice.py b3e38956735f961c497ca2d18931484f8e7e767d7782edb2f33e54ba31d6b16f.
Checks: matches the author slice exactly (182,392 nodes, as predicted). E1 is not affected, since only L < 147/32 is excluded. Same-kernel replay is not independent correctness.
Gap: the other shards, the merge, the analytic audit and WP-1. Even when complete, 147/32 = 4.59375 does not close the gap to U ~ 4.67553.

## failure_details

none. There were no kernel failures. The only incident was my own first launch: a zsh word-splitting bug in my loop made both sub-ranges exit 2 in 0 s with no output and no certificate work. I relaunched with the same parameters.

- range: `[1598, 1757]`
- tasks_assigned: `160`
- tasks_completed: `160`
- failures: `0`
- nodes: `182392`
- min_slack: `"4116 (= 1029/250000000 of W0), task 1662"`
- outputs: `["/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-2/out_1598_1677.json sha256 7bdea38db4be79e582782be524011bd6c45d71c070bfdb76b2c11ba15a57dcfc RANGE_VERIFIED", "/Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-2/out_1678_1757.json sha256 7223297c4d956fb13c696bc0f958da2271b6bf5e8e3802dd5fd04ce157e2e256 RANGE_VERIFIED"]`

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-2/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-2/WP_L1176_256.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-2/compare_slice.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-2/out_1598_1677.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-2/out_1678_1757.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-2/run_1598_1677.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-2/run_1678_1757.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-2/runs.log
