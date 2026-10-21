<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_2667ff48-83f). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — wp147-shard-5

## Summary

wp147-shard-5 -- non-author replay of WP147 top tasks [3032, 3199] (run 20260923-02). Full report text (also in shard-5/REPORT.txt, since the harness refused REPORT.md):

Status: COMPUTED_RIGOROUS for this range. It is CONDITIONAL on the proofs in wp147-kernel/KERNEL.txt (Theorem W, Lemma R and the exact membership primitive), which no non-author has audited yet. WP147 remains a Team B candidate. This is a reproduction with the Team A kernel. It is not an analytic audit.

Statement replayed: take every top task t with 3032 <= t <= 3199 (inclusive, as the kernel defines them). Every closed unit square S(c,theta) that lies in [0,L']^2 (L' = 1176/256 = 147/32) and has its parameters in the region of task t has certificate weight >= W0 (W0 = 10^9 units). The check is exact, with integers and Fractions, over the whole continuum of each task region. It is not an angle sample.

Inputs: all six kernel hashes match the given list (shasum -a 256): wp_indep.py 10a51d84..., inputs/WP_L1176_256.txt b91dc884..., tests/validate.py 25892256..., tests/e1_witness.py 57725a1d..., tests/make_e1_control.py 2a133071..., out/full_author_run.json 57aad34e.... I extracted the certificate with git show 04b96a7:research/master/wp-review-20260923/inputs/WP_L1176_256.txt into shard-5/. Its sha256 is b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f, which equals the value in PROVENANCE.json.

Replay (run from the worktree root; K=teams/team-a/runs/20260923-02/wp147-kernel, D=teams/team-a/runs/20260923-02/wp147-shards/shard-5):
- /opt/homebrew/bin/python3 $K/wp_indep.py run $D/WP_L1176_256.txt --tasks 3032 3115 --out $D/shard5_a_3032_3115.json --procs 2 printed "range [3032,3115] of 3200: RANGE_VERIFIED; completed 84/84, failures 0, nodes 20790, min slack 6111/500000000, 19.4s" and exited 0.
- The same command with --tasks 3116 3199 --out $D/shard5_b_3116_3199.json printed "RANGE_VERIFIED; completed 84/84, failures 0, nodes 90316, min slack 989/125000000, 82.2s" and exited 0.
- The load average was about 34 (CPUs shared).

Operator note: my first launch attempt failed before any task ran. zsh did not split a loop variable into words, so the kernel rejected the input "--tasks '3116 3199 b'" with exit 2 (invalid input). I removed the stray log. This was my error, not a kernel result.

Results:
- Tasks completed: 168/168. Failures: 0. Nodes: 111106.
- Minimum slack is 7912 units (989/125000000 W0) at task 3119. This is the certified weight excess at a closing leaf, not a robustness margin.
- Wall time was 101 s.
- The per-task lists equal the matching slices of out/full_author_run.json exactly. The params are equal, and the certificate and kernel hashes recorded in the outputs match. The author's slice also totals 111106 nodes with minimum slack 7912 at task 3119.
- Together the two outputs cover [3032,3199] with no gap and no overlap, so they are ready for the merge.

Negative control: nothing here excludes E1. The full merge would imply s_17 >= 147/32 = 4.59375 < U, which is consistent with E1. I did not rerun the kernel author's E1-shifted control, which was outside my assigned range.

Dependencies: the KERNEL.txt proofs (not yet audited by a non-author) and the WP147 certificate (Team B candidate). No dependency on RP3/RP4, MP6/MP7, CM9 or the fifteen-core closure.

Remaining gap: the merge of all six shards (wp147-merge), a non-author adversarial audit of KERNEL.txt, and the wp147-analytic audit of Team B's mathematics. The shards run the same code as the author run, so this is a reproduction, not a second independent implementation.

## failure_details

none (the first launch attempt exited 2 on a malformed --tasks argument caused by zsh word-splitting; no task ran and it is not a kernel result)

- range: `[3032, 3199]`
- tasks_assigned: `168`
- tasks_completed: `168`
- failures: `0`
- nodes: `111106`
- min_slack: `"7912 units = 989/125000000 W0 at task 3119"`
- outputs: `["teams/team-a/runs/20260923-02/wp147-shards/shard-5/shard5_a_3032_3115.json sha256 4dd7018f3f1eccda60e4a55418564f849334f54f4d021bcc9ee93df0c6c794b6 RANGE_VERIFIED 84/84 nodes 20790 19.4s", "teams/team-a/runs/20260923-02/wp147-shards/shard-5/shard5_b_3116_3199.json sha256 2556e06848e3d9c2cdd9961d125d7f8629a2ef087e0ccfad5632e2bbbbcb949f RANGE_VERIFIED 84/84 nodes 90316 82.2s"]`

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-5/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-5/WP_L1176_256.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-5/shard5_a_3032_3115.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-5/shard5_b_3116_3199.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-5/log_a.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-5/log_b.txt
