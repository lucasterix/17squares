<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_2667ff48-83f). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — wp147-shard-0

## Summary

wp147-shard-0 finished. All 1374 assigned top tasks, 0..1373 inclusive, were run in two checkpointed sub-ranges with the non-author kernel at --procs 2. Both returned RANGE_VERIFIED with exit 0. No task failed. There were 234,772 nodes and the minimum slack was 166 weight units (W0 = 10^9) at task 1366. Total wall time was 112.9 s.

Before running, I checked the hashes. All 12 kernel files in SHA256SUMS passed and all six assignment hashes matched. The certificate, extracted with git show 04b96a7, has sha256 b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f, which matches PROVENANCE.json.

The per-task lists match slice [0,1373] of wp147-kernel/out/full_author_run.json exactly. Because both came from the same kernel code, this shows only that the run is deterministic. It is not an independent analytic audit.

This covers one range only. Theorem W still needs the merge over 0..3199 and the analytic audit of the kernel, which I did not audit. Even if accepted, 147/32 = 4.59375 is below U, so E1 is not excluded and G stays open.

The harness refused REPORT.md, so the report is in REPORT.txt. Full report text:

# wp147-shard-0: replay of WP147 top tasks [0, 1373] with the non-author kernel
- Claim / family: WP147 (Team B weighted-point candidate, s_17 >= L' = 75264/2^14 = 147/32 = 4.59375); queue item A-20260923-005; replay pipeline wp147-kernel -> wp147-shard-* -> wp147-merge.
- Status: exact-replayed for range [0,1373] only. It is COMPUTED_RIGOROUS for this range and CONDITIONAL on the kernel's analytic soundness (wp147-kernel/KERNEL.txt), which this worker did not audit.
- Inputs: the certificate was extracted with git show 04b96a7:research/master/wp-review-20260923/inputs/WP_L1176_256.txt. Its sha256 b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f matches PROVENANCE.json (source 58f2fd1b teams/team-b/runs/20260922-01/wpoint/certs/WP_L1176_256.txt) and the kernel's copy. Header: K=14, Lint=75264, W0=10^9, 1848 points.
- Kernel hashes: shasum -c SHA256SUMS.txt passed for all 12 files, and all six assignment hashes matched: wp_indep.py 10a51d84...b73746, inputs/WP_L1176_256.txt b91dc884..., tests/validate.py 25892256..., tests/e1_witness.py 57725a1d..., tests/make_e1_control.py 2a133071..., out/full_author_run.json 57aad34e.... No kernel file was modified.

## Result
| sub-range | status | done | failures | nodes | min slack (W0=10^9) | min task | depth | wall |
| [0,686] | RANGE_VERIFIED | 687/687 | 0 | 77,231 | 5686 | 274 | 27 | 12.7 s |
| [687,1373] | RANGE_VERIFIED | 687/687 | 0 | 157,541 | 166 | 1366 | 30 | 100.2 s |
| total | both exit 0 | 1374/1374 | 0 | 234,772 | 166 | 1366 | 30 | 112.9 s |
Leaves: 117,780 CLOSED (38,708 + 79,072) and 293 EMPTY (251 + 42). No failures, so there is no failure data. The concatenated per-task lists match the full_author_run.json slice exactly (1374 entries, indices 0..1373), checked with compare_slice.py. The totals match the kernel's predicted shard-0 figures.

## Outputs (sha256)
- out_0000_0686.json: 6c7c02f29dc705b64242b8599e9b77a2bac3d150b2c8cf6d1f52daabddf76abd
- out_0687_1373.json: e7df6ef8671c5a96fd726bcd393c15ab1e258c83952b24b529183bd014229038
- run.log: c16f38d544157e75d872d787f9465f3bd66f4a96cece406ec16dfdd8abebe760
- compare_slice.py: 4e5450ad8c311fd7c368a088c3c5f5dde7b25a99f4a756ed5de55e9e8b1956ee

## Replay (from the worktree root)
Set K=teams/team-a/runs/20260923-02/wp147-kernel and D=teams/team-a/runs/20260923-02/wp147-shards/shard-0, then:
- shasum -a 256 $K/wp_indep.py
- /opt/homebrew/bin/python3 $K/wp_indep.py run $D/WP_L1176_256.txt --tasks 0 686 --out OUT_A.json --procs 2 (expect exit 0)
- the same command with --tasks 687 1373 (expect exit 0)
- compare_slice.py against full_author_run.json for 0 1373 (expect EQUAL)
For the merge, pass both output files together with the other shards' files.

## Scope and adversarial notes
- The replay covers placements in top boxes 0..1373 of D = [1/2, L'/2]^2 x [0,1] (m = tan theta). It shows each closed unit square in [0,L']^2 with such a placement has weight >= W0. The decisions use exact integer arithmetic over boxes, not angle sampling.
- One range proves nothing alone. Theorem W needs MERGE VERIFIED over 0..3199, plus the symmetry check (A) and the total-weight check (b).
- Dependency: soundness of wp_indep.py (Lemmas R, C, 3.1, 3.2, the disc shortcuts and Theorem T), which I did not audit. A second run of the same kernel is an arithmetic and determinism replay, not a second kernel or an analytic audit.
- No producer (Team B) code was imported or run.
- E1 negative control: E1 sits at U ~ 4.67553, above L' = 4.59375, and the bound only excludes L < L', so E1 is untouched. I did not rerun the E1 control; the kernel worker did (validation_log_e1.txt).
- The minimum slack of 166/10^9 is small but exact.

## Remaining gap
Shards 1-5, the merge, and the analytic audit of the kernel (wp147-analytic) are still open. Even if all are accepted, 147/32 < U, so G stays open.

## failure_details

none

- range: `[0, 1373]`
- tasks_assigned: `1374`
- tasks_completed: `1374`
- failures: `0`
- nodes: `234772`
- min_slack: `"166 weight units (W0=10^9; kernel prints 83/500000000 of W0) at task 1366"`
- outputs: `["teams/team-a/runs/20260923-02/wp147-shards/shard-0/out_0000_0686.json sha256 6c7c02f29dc705b64242b8599e9b77a2bac3d150b2c8cf6d1f52daabddf76abd", "teams/team-a/runs/20260923-02/wp147-shards/shard-0/out_0687_1373.json sha256 e7df6ef8671c5a96fd726bcd393c15ab1e258c83952b24b529183bd014229038"]`

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-0/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-0/WP_L1176_256.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-0/compare_slice.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-0/run.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-0/out_0000_0686.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-shards/shard-0/out_0687_1373.json
