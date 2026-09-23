<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_2667ff48-83f). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — wp147-merge

## Summary

The independent kernel VERIFIES the 147/32 certificate. The kernel is Team A's own and its formal non-author audit is still pending, so this is not yet an accepted bound.

Coverage and hashes:
- All 3200/3200 top tasks are CLOSED across 13 range files from 6 shards. The union is exactly 0..3199: no gap, no overlap, 0 failures, no give-up.
- Certificate sha256 b91dc884... matches PROVENANCE.json at 04b96a7, Team B's source file at 58f2fd1b, and every copy.
- All kernel file hashes and all 13 shard output hashes match.

Totals:
- 972,670 nodes.
- Minimum certified slack 166 = 83/500000000 W0, at task 1366.
- Total weight 16,973,646,912 < 17 W0; the deficit is 26,353,088.

My own checks:
- The accounting checker imports nothing from the kernel or the producer. It re-derived the certificate checks (the 8 symmetries, containment, distinctness, positivity), the top grid, and the 345 top boxes that lie wholly outside the admissible placements.
- A kernel-free exact spot check found 0 violations. This is sampling only, not coverage.
- I re-derived the kernel's load-bearing lemmas and read the code on its decision path. I found no defect, but this is not a full audit.

E1 is not excluded: its side is about 0.0818 above 147/32.

The verdict is conditional on the kernel analysis in KERNEL.txt. All replays ran the same kernel code, so their agreement shows determinism, not a third implementation.

## Report

wp147-merge -- completeness accounting of the independent 147/32 replay (Team A run 20260923-02)
(Text file: the harness refused REPORT.md for this worker. Same content as a REPORT.md.)

- Claim ID / approach family: TEAM-A-R02-WP147MERGE (candidate). This is replay evidence for Team B's WP147 (weighted unavoidable points). Queue A-20260923-005, audit prompt item 6: the merge step of wp147-kernel -> wp147-shard-0..5 -> wp147-merge.
- Producer and immutable base commit: the certificate is frozen at 04b96a7 (research/master/wp-review-20260923/inputs/WP_L1176_256.txt, sha256 b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f); Team B's source is 58f2fd1b. The kernel is Team A wp147-kernel/wp_indep.py (sha256 10a51d84be9dcf9f82e14d6c569fe547ea3bb103547c1818075d4f2684b73746). I am not an author of WP147, the kernel or any shard.
- Status: exact-replayed (merge). COMPUTED_RIGOROUS for the certificate property, CONDITIONAL on the kernel analysis (KERNEL.txt; candidate TEAM-A-R02-WPKERNEL, formal non-author audit pending). The implication s_17 >= 147/32 is also CONDITIONAL on master acceptance of Theorem W. I re-derived Theorem W here, and wp147-analytic (TEAM-A-R02-WP147A, candidate) found it SOUND.
- Domain and quantifiers: every closed unit square S(c,theta), with any centre and any angle, contained in [0,147/32]^2 has certificate weight >= W0 = 10^9. The total weight 16,973,646,912 is < 17 W0. Hence every admissible packing of PROBLEM.tex (interiors disjoint, boundary contact allowed) has L >= 147/32. The argument says nothing about a packing at L = 147/32 itself. No symmetry, contact pattern or angle restriction of any packing is assumed; the D4 reduction acts on a single square.
- Dependencies: none of RP3/RP4, MP6/MP7, CM9, TEAM-A-R01-STRUCT, RP4O1 or the fifteen-core closure. The only inputs are the kernel lemmas (conditional, as stated above) and the frozen certificate.

RESULT (details in REPLAY_VERDICT.md)
VERIFIED by the independent kernel.
- Coverage: 3200/3200 top tasks are CLOSED across 13 range files from 6 shards. The union is exactly 0..3199, with no gap and no overlap.
- Failures: 0. No task ended GAVE_UP, FAILED, COUNTEREXAMPLE, ERROR or ACCOUNTING_ERROR.
- Per-shard results (tasks, nodes, min slack at task):
    shard 0: 1374 tasks, 234,772 nodes, slack 166 at task 1366
    shard 1: 224 tasks, 160,584 nodes, slack 1114 at task 1525
    shard 2: 160 tasks, 182,392 nodes, slack 4116 at task 1662
    shard 3: 145 tasks, 149,699 nodes, slack 1329 at task 1902
    shard 4: 1129 tasks, 134,117 nodes, slack 2062 at task 1907
    shard 5: 168 tasks, 111,106 nodes, slack 7912 at task 3119
- Nodes: 972,670 = 487,498 closed leaves + 437 empty leaves + 484,735 internal nodes. The identity nodes = 2*internal + tasks holds globally and in every file. The largest task is 1519, with 39,657 nodes, far below the budget of 2,000,000.
- Minimum certified slack: 166 units = 83/500000000 W0, at task 1366.
- Total weight: 16,973,646,912 against 17 W0 = 17,000,000,000. The deficit is 26,353,088 = 411767/15625000 W0.
- Hashes all match:
  - the certificate equals PROVENANCE.json at 04b96a7, the Team B source file at 58f2fd1b, the kernel's copy and all 6 shard copies;
  - the 6 assigned kernel hashes and all 12 SHA256SUMS entries match;
  - all 13 shard output files match the hashes the shards reported.
- Certificate check (A), re-derived with my own parser: points distinct and inside [0,L']^2, weights positive, and the weighted set invariant under each of the 8 symmetries separately. The top grid was also re-derived: it tiles [1/2,L'/2]^2 x [0,1] and the index map is a bijection onto 0..3199.
- Root-EMPTY tasks: all 345 were confirmed by my own exact wall test to lie wholly outside the wall-feasible set. They are exactly the tasks with no closed leaf.
- Kernel-free exact spot check (sampling only): 0 violations. It covered 12,000 random placements, with minimum weight W0 + 4,000,017, and 15,000 placements inside the five smallest-slack task boxes. Every one of the latter had weight at least W0 plus that task's certified slack.
- The kernel's own merge (informational; same code as the shards) prints MERGE VERIFIED, exit 0.

PROOF
No new mathematics beyond the accounting. Theorem T (KERNEL.txt section 4) requires three things: every top task CLOSED, the boxes covering D, and check (A). All three are established exactly by merge_check.py, which imports nothing from the kernel or the producer.

My non-author re-derivation found no defect in Theorem W, Lemma R, Lemma C, Lemmas 3.1 and 3.2, the wall clip or the traversal invariant. The same holds for the code read of scan, ok, r_floor, top_box, run_task and cmd_run (REPLAY_VERDICT section 4). This is not a complete audit of KERNEL.txt.

REPRODUCTION (from the worktree root; M=teams/team-a/runs/20260923-02/wp147-merge)
  /Library/Developer/CommandLineTools/usr/bin/git show 04b96a7:research/master/wp-review-20260923/inputs/WP_L1176_256.txt > $M/inputs/WP_L1176_256.txt
  /Library/Developer/CommandLineTools/usr/bin/git show 04b96a7:research/master/wp-review-20260923/PROVENANCE.json > $M/inputs/PROVENANCE_04b96a7.json
  /opt/homebrew/bin/python3 $M/merge_check.py   # "MERGE ACCOUNTING: VERIFIED - 3200/3200 top tasks CLOSED, exact cover 0..3199, no overlap, 0 failures", exit 0, <1 s
  /opt/homebrew/bin/python3 $M/spot_check.py    # "SPOT CHECK: PASS (sampling only, no coverage claim)", ~27 s
File hashes (sha256):
  merge_check.py             4bbaf1840c41930855e776ff2936261e552d068fdb04df16e31c5c2d4263e9cc
  spot_check.py              2dcb8cc8d2a160581ce51d0d3cd8bb01f872f5e916c6e403a35a97adbb18de3c
  merge_check_log.txt        21f654fa1baeff5fb7d33e7ce07ad0b874a5cca72df912ca7d5377b943c62750
  spot_check_log.txt         8179834d10f0f2b0ad615d70f4a5fd3e2a720955e4cb6a381f177c63cce70aad
  kernel_merge_verdict.json  2a79028c5c6c02e756e1ba48488875f55fcc54c9b3a0f42a615962f611b832da
  inputs/WP_L1176_256.txt    b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f
  inputs/PROVENANCE_04b96a7.json  a3d9ea8e6e759160d1672c357f5671a8ab57577b9ab8b6b865483893f07ae370 (equals the MANIFEST entry at 04b96a7)
Continuum versus sampling: the kernel's cover is a continuum certificate over boxes with exact integer membership. The spot check is sampling and is labelled as such.

ADVERSARIAL CHECKS
- Independence. The shards and the author's full run use the same code, so their agreement shows determinism, not a third implementation. The producer's default run, executed by master, is a different implementation and also agrees: 2048 boxes, 0 failures. I did not run the producer.
- Negative control. E1 is an actual packing at U. Its L, read as an exact rational, is greater than 147/32 (by about 0.0818) and less than V, so it is not excluded. The kernel's E1-shift control refutes the certificate at side 19151/4096 > U, as it should. I verified the log hash but did not rerun that control, because it writes into the kernel directory.
- Relaxation witnesses are not applicable: no relaxation is claimed infeasible.
- Shards 1, 3 and 5 each had one failed launch. These were zsh argument-splitting mistakes by the shard workers, not kernel results: each exited with code 2 before any task ran and wrote no output. The ranges were then rerun in full.

COVERAGE GAINED AND REMAINING GAP
Gained: audit prompt item 6, the independent exact continuum replay of the frozen 147/32 certificate, is complete and positive. It remains conditional on the kernel analysis.
Remaining before master promotion:
 1. WP-1 against a pinned repaired producer commit. This is BLOCKED on Team B's handoff B-20260923-003. WP-1 does not refute the default positive run.
 2. Master inspection of the wp147-analytic audit (TEAM-A-R02-WP147A). That audit found the implication and the algorithm SOUND, with a presentation repair, and the frozen implementation REPAIRABLE. Its certificate verdict was conditional on the execution record, which this replay now supplies.
 3. A formal non-author audit of KERNEL.txt (TEAM-A-R02-WPKERNEL).
 4. The article: WP_THEOREM.tex lacks three result files, the certificate identity and its dependencies.
 5. Master acceptance, which would move the recorded bound from 73/16 to 147/32.
Even then, 147/32 < U, so G and Lean remain unresolved.

## remaining_before_promotion

1. WP-1 against a pinned repaired producer commit: BLOCKED on Team B's handoff B-20260923-003. WP-1 does not refute the default positive run.
2. Master inspection of the wp147-analytic audit (TEAM-A-R02-WP147A): the implication and the algorithm are SOUND with a presentation repair, and the frozen implementation is REPAIRABLE. Its verdict on the certificate was conditional on the execution record, which this replay now supplies.
3. A formal non-author audit of the kernel analysis in KERNEL.txt (TEAM-A-R02-WPKERNEL). This merge includes only a partial re-derivation.
4. The article: WP_THEOREM.tex lacks three result files, the certificate identity and its dependencies.
5. Master acceptance, which would move the recorded bound from 73/16 to 147/32. G stays unresolved because 147/32 < U.

- verified: `true`
- coverage_complete: `true`
- total_failures: `0`

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-merge/REPLAY_VERDICT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-merge/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-merge/claim.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-merge/merge_check.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-merge/merge_check_log.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-merge/spot_check.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-merge/spot_check_log.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-merge/kernel_merge_verdict.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-merge/inputs/WP_L1176_256.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-merge/inputs/PROVENANCE_04b96a7.json
