# WP147 shard 2: non-author kernel replay of top tasks [1598, 1757]

- Claim ID / approach family: part of the WP147 replay pipeline (queue A-20260923-005; wp147-kernel -> six shards -> wp147-merge). Weighted-point lower-bound certificate. No new claim.json: this is one range of a replay, and the claim only exists after the merge.
- Producer and immutable base commit: the certificate is Team B's WP147 (source 58f2fd1b, `teams/team-b/runs/20260922-01/wpoint/certs/WP_L1176_256.txt`), frozen by master at 04b96a7 (`research/master/wp-review-20260923/inputs/WP_L1176_256.txt`, sha256 b91dc884...c18fab, equal to PROVENANCE.json). Kernel: Team A `wp147-kernel/wp_indep.py`, sha256 10a51d84...4b73746 (non-author of WP147; I am not the kernel author either).
- Status: exact-replayed (range only). COMPUTED_RIGOROUS for this range, conditional on the kernel's written soundness argument (KERNEL.txt, Lemmas R, C, 3.1, 3.2, Theorem T), which was not audited by me.
- Domain: L' = 147/32 = 4.59375, W0 = 10^9, n = 1848 points, total weight 16,973,646,912 < 17 W0. Top tasks 1598..1757 (inclusive) of the kernel's 3200-box cover of D = [1/2, L'/2]^2 x [0,1] (centre x slope m = tan theta, theta in [0, pi/4]); closed unit squares, containment in [0, L']^2, continuum boxes (not samples).
- Statement: for every placement (c, m) in the union of top boxes 1598..1757 that satisfies the wall condition (Lemma C), every closed unit square S(c, arctan m) contains certificate points of exact weight >= W0.
- Dependencies: kernel soundness (KERNEL.txt; to be audited by wp147-analytic / merge). Not dependent on RP3/RP4, MP6/MP7, CM9, TEAM-A-R01-STRUCT, RP4O1 or the fifteen-core closure.

## Proof or certified construction

No new mathematics. The kernel decides membership by exact integer inequalities (Lemma 3.2 with scales 2^(K+36), 2^48); a task is CLOSED only if every leaf of its bisection tree is CLOSED (counted weight >= W0) or EMPTY (clipped away by the wall condition). This range is one piece of Theorem T's hypothesis "every top task CLOSED"; the conclusion s_17 >= 147/32 follows only after all 3200 tasks are covered by the merge.

## Reproduction

From the worktree root, with K = teams/team-a/runs/20260923-02/wp147-kernel and D = teams/team-a/runs/20260923-02/wp147-shards/shard-2:

    shasum -a 256 $K/wp_indep.py        # 10a51d84be9dcf9f82e14d6c569fe547ea3bb103547c1818075d4f2684b73746
    (cd $K && shasum -a 256 -c SHA256SUMS.txt)   # all 12 OK
    /Library/Developer/CommandLineTools/usr/bin/git show 04b96a7:research/master/wp-review-20260923/inputs/WP_L1176_256.txt > $D/WP_L1176_256.txt
    /opt/homebrew/bin/python3 $K/wp_indep.py run $D/WP_L1176_256.txt --tasks 1598 1677 --out $D/out_1598_1677.json --procs 2
    /opt/homebrew/bin/python3 $K/wp_indep.py run $D/WP_L1176_256.txt --tasks 1678 1757 --out $D/out_1678_1757.json --procs 2
    /opt/homebrew/bin/python3 $D/compare_slice.py $D/out_1598_1677.json $D/out_1678_1757.json   # -> SLICE MATCH

Hashes verified before running (all equal to the spawner's list): wp_indep.py 10a51d84...; inputs/WP_L1176_256.txt b91dc884...; tests/validate.py 258922560...; tests/e1_witness.py 57725a1d...; tests/make_e1_control.py 2a133071...; out/full_author_run.json 57aad34e.... My extracted certificate is byte-identical to the kernel's copy. `info` reports: L' = 147/32, (A) exact checks PASS (D4 invariance, total < 17 W0).

Results (both exit 0):

| sub-range | status | tasks | nodes | failures | min slack (task) | wall |
|---|---|---|---|---|---|---|
| [1598, 1677] | RANGE_VERIFIED | 80/80 | 130,410 | 0 | 4116 (1662) | 96.8 s |
| [1678, 1757] | RANGE_VERIFIED | 80/80 | 51,982 | 0 | 19482 (1741) | 33.3 s |
| total | all CLOSED | 160/160 | 182,392 | 0 | 4116 = 1029/250000000 of W0 (task 1662) | 130.1 s |

Leaf counts: sub-range a 65,233 closed + 12 empty leaves, 65,165 internal, max depth 30; sub-range b 26,031 closed, 0 empty, 25,951 internal, max depth 24. Tasks 1602-1607 and 1613-1615 are single-node tasks whose root box is empty after the wall clip (slack "None"). Machine load average about 28-34 on shared CPUs.

Output files (sha256):
- out_1598_1677.json  7bdea38db4be79e582782be524011bd6c45d71c070bfdb76b2c11ba15a57dcfc
- out_1678_1757.json  7223297c4d956fb13c696bc0f958da2271b6bf5e8e3802dd5fd04ce157e2e256
- compare_slice.py    b3e38956735f961c497ca2d18931484f8e7e767d7782edb2f33e54ba31d6b16f
- WP_L1176_256.txt    b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f

## Adversarial checks

- The per-task lists (index, status, nodes, min slack) of both files equal the slice 1598..1757 of out/full_author_run.json entry by entry; node total 182,392 equals the author's slice and the kernel's predicted shard-2 figures (182,392 nodes, min slack 4116 at task 1662). The sub-ranges are contiguous, overlap-free and cover exactly [1598, 1757].
- A first launch attempt failed with exit 2 on both sub-ranges in 0 s due to my own zsh word-splitting bug in the loop (arguments not passed); no output file was produced, nothing ran against the certificate, and the relaunch used unchanged parameters. Disclosed for completeness; not a kernel result.
- Negative control: this range excludes nothing about L >= L' = 147/32 < U, so E1 (an actual packing at U) is untouched (Theorem W excludes only L < L'). I did not rerun the kernel's E1-targeted control (the kernel author's out/E1_targeted_task1600.json covers task 1600 in this range).
- Independence limit: same kernel as the author's full run, so agreement shows determinism and replayability, not independent correctness; the kernel's soundness is the object of the analytic audit.

## Coverage gained and exact remaining gap

160/160 assigned top tasks CLOSED, 0 failures. Remaining gap: the other five shards, the non-author merge (`wp_indep.py merge` over an exact cover of 0..3199), the analytic audit of the kernel and of Theorem W/T, and WP-1 against a repaired producer commit (blocked on Team B). Even when complete, s_17 >= 147/32 = 4.59375 does not close the gap to U ~ 4.67553.
