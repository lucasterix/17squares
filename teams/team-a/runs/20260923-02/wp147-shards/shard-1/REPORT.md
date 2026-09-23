# wp147-shard-1: replay of WP147 top tasks [1374, 1597] with the non-author kernel

- Claim ID / family: WP147 (Team B candidate, weighted-unavoidable-points), audit item A-20260923-005, replay shard 1 of 6.
- Worker: wp147-shard-1 (Team A, run 20260923-02). Not an author of WP147 or of the kernel.
- Status: COMPUTED_RIGOROUS for this range. This is an exact replay of 224/3200 top tasks. It proves nothing about s_17 by itself.
- Label: exact-replayed (partial range).

## What was checked (quantifiers, domain, conventions)

Certificate: `research/master/wp-review-20260923/inputs/WP_L1176_256.txt` at commit 04b96a7
(K=14, Lint=75264, so L' = 147/32 = 4.59375; W0 = 10^9; total weight 16,973,646,912 < 17 W0; D4-invariant).
It was extracted with `git show` into `WP_L1176_256.txt` (sha256 b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f, which matches PROVENANCE.json and the kernel's `inputs/` copy byte for byte).

Statement replayed, as defined by the kernel (KERNEL.txt, sections 2-4): for every top box with index i in {1374,...,1597} of the 20x20x8 grid on
D = [1/2, L'/2]^2 x [0,1] (centre, slope m = tan theta), every placement (c,m) of a CLOSED unit square
in that box lying in Omega (the wall-feasible part) contains points of weight >= W0. Squares are closed. Membership is decided exactly in integer arithmetic.
Each task traversal ended with status CLOSED.

## Result

| sub-range | status | tasks | nodes | failures | min slack (W0=10^9) | wall | output sha256 |
|---|---|---|---|---|---|---|---|
| [1374,1450] | RANGE_VERIFIED | 77/77 | 22,241 | 0 | 12,602 (task 1437) | 19 s | 5d63e2186e6e8455559a6f7f66ab1b7171f6af6063f61cab554194e67d757f01 |
| [1451,1525] | RANGE_VERIFIED | 75/75 | 106,499 | 0 | 1,114 (task 1525) | 77 s | 71516080054de6097769e2716ba35577eaa86236009787b40dd88a11d52023c5 |
| [1526,1597] | RANGE_VERIFIED | 72/72 | 31,844 | 0 | 13,509 (task 1597) | 21 s | e9322ea620ba1389e5c2c62acea7f2653609c73f90d52e06763cea2b964e53f9 |
| **total [1374,1597]** | **all CLOSED** | **224/224** | **160,584** | **0** | **1,114 (task 1525), i.e. 1.114e-6 W0** | **117 s** | |

- The three sub-ranges cover 1374..1597 exactly, with no gap and no overlap (checked in `compare.py`).
- Each per-task list [index, status, nodes, min slack] is identical to the matching slice of `wp147-kernel/out/full_author_run.json`. The totals also match the kernel's forecast for shard 1: 160,584 nodes and minimum slack 1114 at task 1525.
- Nine tasks (1442-1447 and 1453-1455) report min slack `None`. They are CLOSED with the same entry in the author run. Presumably every leaf is EMPTY, meaning the wall clip removes the whole box. I read this from the data; I did not prove it separately.
- Failures: none. There was no COUNTEREXAMPLE, FAILED, GAVE_UP, ERROR or ACCOUNTING_ERROR.
- Timing: --procs 2, 2026-09-23 09:58:53Z to 10:00:50Z, on a shared machine.

## Replay commands (from the worktree root)

    K=teams/team-a/runs/20260923-02/wp147-kernel; D=teams/team-a/runs/20260923-02/wp147-shards/shard-1
    (cd $K && shasum -a 256 -c SHA256SUMS.txt)           # all 12 OK (includes the 6 hashes in the assignment)
    shasum -a 256 $K/wp_indep.py                          # 10a51d84...73746
    /opt/homebrew/bin/python3 $K/wp_indep.py run $D/WP_L1176_256.txt --tasks 1374 1450 --out $D/shard1_a_1374_1450.json --procs 2
    /opt/homebrew/bin/python3 $K/wp_indep.py run $D/WP_L1176_256.txt --tasks 1451 1525 --out $D/shard1_b_1451_1525.json --procs 2
    /opt/homebrew/bin/python3 $K/wp_indep.py run $D/WP_L1176_256.txt --tasks 1526 1597 --out $D/shard1_c_1526_1597.json --procs 2
    /opt/homebrew/bin/python3 $D/compare.py               # expected last lines: COVER_1374_1597 True ... min_slack 1114 task 1525 / SHARD1 PASS

Each run exits 0 with RANGE_VERIFIED. The output JSONs are deterministic apart from the `timing` block.
The sub-range files can be passed to `wp_indep.py merge` together with the other shards' files. MERGE VERIFIED requires an exact cover of 0..3199.

## Disclosures and adversarial notes

- Invocation incident, not a result: the first launch looped under zsh, which did not word-split `$r`. argparse rejected `--tasks '1374 1450 a'` with exit 2 before any computation ran, and no output file was written. That log is kept as `run_attempt0_zsh_argsplit_error.log`. The runs were then repeated under /bin/bash with the parameters unchanged.
- The kernel was not modified. The producer's checker was not read or run by this worker. `compare.py` only reads JSON; it adds no evidence about the geometry.
- A second kernel checks the certificate's arithmetic. It is not the analytic audit (`wp147-analytic`). This shard also does not check the kernel's own lemmas (Lemmas R, C, 3.1, 3.2, Theorem T).
- Negative control (E1 at U > L'): this was not rerun here. The kernel worker's `validation_log_e1.txt` covers it, and its hash was verified. A shard replay cannot exclude E1: the conclusion concerns L < L' = 4.59375 < U.

## Coverage gained and exact remaining gap

Gained: independent-kernel exact replay of 224 of the 3200 top tasks, 7.0% of the task indices and about 16% of the measured cost.
Remaining for WP147 (s_17 >= 147/32, CONDITIONAL on the full cover and the audits):
1. the other five shards and the merge (`wp147-merge`);
2. the analytic audit of Theorem W, Lemma R/C/3.1/3.2 and Theorem T (`wp147-analytic`);
3. the WP-1 resolution against a repaired producer commit, which is BLOCKED on Team B.

Even when complete, 147/32 = 4.59375 < U ≈ 4.67553, so G stays unresolved.
