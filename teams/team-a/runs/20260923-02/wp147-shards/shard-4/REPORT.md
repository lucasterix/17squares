# wp147-shard-4: replay of WP147 top tasks [1903, 3031] with the non-author kernel

- Claim ID / approach family: none new. This is replay evidence for the Team B candidate WP147
  (weighted points, L' = 147/32), queue item A-20260923-005, run 20260923-02.
- Producer and base: certificate from `04b96a7:research/master/wp-review-20260923/inputs/WP_L1176_256.txt`
  (source Team B `58f2fd1b`, `teams/team-b/runs/20260922-01/wpoint/certs/WP_L1176_256.txt`);
  kernel `teams/team-a/runs/20260923-02/wp147-kernel/wp_indep.py` (Team A worker wp147-kernel, not the WP147 author).
  I (shard-4) wrote no part of the kernel or the certificate.
- Status: COMPUTED_RIGOROUS for this range only, i.e. an exact-integer replay of top tasks
  1903..3031 (inclusive), 1129 of the 3200 tasks. It is not a verdict on WP147 as a whole.

## Exact statement checked (scope)

For every top task i in 1903..3031 (inclusive), the kernel's depth-first traversal of the
box i of D = [1/2, L'/2]^2 x [0,1] (centre x, centre y, slope m = tan theta), with L' = 147/32,
ends with status CLOSED: every leaf is either EMPTY after the exact wall clip or CLOSED, meaning
the exactly counted weight of certificate points lying in the closed unit square S(c, arctan m)
for all (c, m) in the leaf box is >= W0 = 10^9. Closed squares, boundary contact counted as
inside (the kernel's membership test is non-strict). The mathematical meaning (Theorems W, R, C,
T in `../../wp147-kernel/KERNEL.txt`) is the kernel's; I did not audit that analysis (that is
wp147-analytic's task) and my result depends on it.

## Integrity checks performed before running

- `shasum -a 256` of all six listed kernel files equals the assignment list:
  wp_indep.py 10a51d84...73746, inputs/WP_L1176_256.txt b91dc884...5e3b8e, tests/validate.py 25892256...cb0,
  tests/e1_witness.py 57725a1d...f2f, tests/make_e1_control.py 2a133071...6d9, out/full_author_run.json 57aad34e...8e.
- Certificate extracted by `git show 04b96a7:research/master/wp-review-20260923/inputs/WP_L1176_256.txt`
  into this directory: sha256 b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f,
  equal to PROVENANCE.json at 04b96a7 and byte-identical (`cmp`) to the kernel's inputs copy.
- Kernel was not modified; it was re-hashed after the runs (unchanged).

## Results

| Sub-range (inclusive) | Status | Tasks | Nodes | Failures | Min slack (task) | Wall |
|---|---|---|---|---|---|---|
| [1903, 2400] | RANGE_VERIFIED, rc=0 | 498/498 | 64,116 | 0 | 2062 = 1031/500000000 (task 1907) | 46.4 s |
| [2401, 3031] | RANGE_VERIFIED, rc=0 | 631/631 | 70,001 | 0 | 6280 = 157/25000000 (task 3007) | 60.1 s |
| **Total [1903, 3031]** | **both RANGE_VERIFIED** | **1129/1129** | **134,117** | **0** | **2062 (task 1907)** | **106.5 s** |

Slack is in weight units (W0 = 10^9): 2062/10^9 = 1031/500000000 of one square's weight.
Leaves: 67,530 CLOSED, 93 EMPTY; max depth 22. 63 tasks consist of a single EMPTY root node
(no slack value, reported as null); they are CLOSED at task level, as in the author run.

Cross-check against `wp147-kernel/out/full_author_run.json` (determinism): the combined per_task
list (index, status, nodes, min slack) has indices exactly 1903..3031 and equals the matching
slice entry by entry (0 differing entries of 1129). Totals equal the kernel report's prediction
for shard 4 (134,117 nodes, min slack 2062 at task 1907).

Output files (sha256):
- `out_1903_2400.json`  b8279d878edd470bdad4c505e3b9874eaf19ff11042083e76d311d9f9acbeeae
- `out_2401_3031.json`  b5e281c57faaa4ff74155986494d6d7692b3870b6daf68dbce25a14f80f3f53b
- `compare_slice.py`    ebcfe86a43521e7d964c96063f5ee3d2be04bc3630fe7dbb08d9ee68c883e929 (my comparison helper; not evidence for the geometry)
- `WP_L1176_256.txt`    b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f
- logs: `run_1903_2400.log`, `run_2401_3031.log` (start/end epoch seconds, kernel summary line, rc)

## Reproduction (from the worktree root)

    D=teams/team-a/runs/20260923-02/wp147-shards/shard-4; K=teams/team-a/runs/20260923-02/wp147-kernel
    shasum -a 256 $K/wp_indep.py        # 10a51d84...73746
    /opt/homebrew/bin/python3 $K/wp_indep.py run $D/WP_L1176_256.txt --tasks 1903 2400 --out $D/out_1903_2400.json --procs 2
    /opt/homebrew/bin/python3 $K/wp_indep.py run $D/WP_L1176_256.txt --tasks 2401 3031 --out $D/out_2401_3031.json --procs 2
    /opt/homebrew/bin/python3 $D/compare_slice.py 1903 3031 $D/out_1903_2400.json $D/out_2401_3031.json
    # merge (wp147-merge worker): wp_indep.py merge CERT <all shard outputs>  -> MERGE VERIFIED only for an exact cover of 0..3199

Expected: both runs print RANGE_VERIFIED with the numbers above and exit 0; the comparison prints
"per_task equals author slice: True" and "differing entries: 0".

## Adversarial checks and dependencies

- The kernel is a second arithmetic implementation, by a non-author of WP147; this shard is a
  deterministic replay of that same kernel on a slice, so it is NOT independent of the kernel
  author's full run (it confirms reproducibility, not correctness of the kernel's analysis).
- Negative controls (E1 at U < V must not be excluded; the WP-1 empty certificate) belong to the
  kernel validation (`validation_log*.txt`) and were not rerun here. L' = 147/32 = 4.59375 < U,
  so a verified (a),(b) does not conflict with E1.
- Dependencies: Theorems W, R, C, 3.1, 3.2, T of KERNEL.txt (unaudited here; wp147-analytic),
  and the exact check (A) of the certificate (recorded PASS in each output: D4-invariant,
  total weight 16,973,646,912 < 17 W0).

## Remaining gap

Only 1129 of 3200 top tasks are covered here. WP147 (s_17 >= 147/32) additionally needs: the
other five shards and a MERGE VERIFIED on an exact gap-free cover of 0..3199, the analytic audit of
the kernel's reduction and coverage theorem, and master acceptance. Even then 147/32 < U, so G
(s_17 = U) remains open.
