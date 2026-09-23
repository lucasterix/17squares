# wp147-shard-3 (run 20260923-02): replay of WP147 top tasks [1758, 1902]

- Claim ID / approach family: none new. This is a replay shard of queue item A-20260923-005 (WP147 cross-audit), using the non-author kernel `wp147-kernel/wp_indep.py`.
- Producer and immutable base commit: the certificate is Team B's WP147 (`teams/team-b/runs/20260922-01/wpoint/certs/WP_L1176_256.txt` at 58f2fd1), frozen by master at `04b96a7:research/master/wp-review-20260923/inputs/WP_L1176_256.txt`. The kernel is Team A's wp147-kernel (non-author).
- Status: exact-replayed (range only). This is an arithmetic replay, not an analytic audit.
- Domain: top tasks 1758..1902 INCLUSIVE (145 of 3200) in the kernel's decomposition of Omega = {(c,m): m in [0,1], r(m) <= c_x, c_y <= L'/2}, L' = 147/32 (K=14, Lint=75264), W0 = 10^9. Closed unit squares. Continuum coverage by exact rational box bisection, not by sampling (kernel section 3-4).
- Statement (COMPUTED_RIGOROUS, conditional on the kernel's correctness): for every placement (c,m) in the union of top boxes 1758..1902, the closed square S(c, arctan m), if contained in [0,L']^2, has certificate weight >= W0. The minimum certified slack over the range is 1329/10^9 · W0 units (task 1902).
- Dependencies: the kernel's analytic lemmas (Theorem W, Lemma R, Lemma C, Lemma 3.1, clip lemma) in `wp147-kernel/KERNEL.txt`. This shard did not audit them. On its own this shard proves nothing about s_17. It contributes only as one piece of the merged cover of 0..3199.

## Inputs and hash checks (all passed before running)
- `shasum -a 256 -c SHA256SUMS.txt` in `wp147-kernel/`: all 12 entries OK (checked before and after the run). This includes wp_indep.py `10a51d84…4b73746`, tests/validate.py `2589…2f`, tests/e1_witness.py `5772…4cb0`, tests/make_e1_control.py `2a13…6ff976`, and out/full_author_run.json `57aad3…b8e`.
- The certificate was extracted with `git show 04b96a7:research/master/wp-review-20260923/inputs/WP_L1176_256.txt` to `shard-3/WP_L1176_256.txt`. Its sha256 is `b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f`, which equals PROVENANCE.json at 04b96a7 and the kernel's copy.
- No kernel file was modified.

## Reproduction
From the worktree root:
```
shasum -a 256 teams/team-a/runs/20260923-02/wp147-kernel/wp_indep.py
/opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/wp147-kernel/wp_indep.py run teams/team-a/runs/20260923-02/wp147-shards/shard-3/WP_L1176_256.txt --tasks 1758 1830 --out teams/team-a/runs/20260923-02/wp147-shards/shard-3/out/shard3_a_1758_1830.json --procs 2
/opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/wp147-kernel/wp_indep.py run teams/team-a/runs/20260923-02/wp147-shards/shard-3/WP_L1176_256.txt --tasks 1831 1902 --out teams/team-a/runs/20260923-02/wp147-shards/shard-3/out/shard3_b_1831_1902.json --procs 2
/opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/wp147-shards/shard-3/compare.py
```
Expected output (see `run_log.txt` and `compare_log.txt`):
- [1758,1830]: RANGE_VERIFIED, 73/73, failures 0, nodes 87425, min slack 12317 (task 1829), exit 0, 71.4 s.
- [1831,1902]: RANGE_VERIFIED, 72/72, failures 0, nodes 62274, min slack 1329 (task 1902), exit 0, 50.7 s.
- compare.py: the cover is exactly 1758..1902, every task is CLOSED, params equal the full author run, total nodes 149699, min slack 1329 (task 1902), and the per-task slice equals `full_author_run.json`: True.

The totals agree exactly with the kernel's predicted shard 3 figures (149,699 nodes, min slack 1329 at task 1902). Nine tasks show null slack with 1 node each. They are identical in the author run: a top box that the clip lemma removes entirely has no CLOSED leaf and therefore no slack.

Output files (sha256):
- `out/shard3_a_1758_1830.json`  9f8dcc381c73e4437bf399dce4b58def9628be0f1ca668a6373ce6d4b673fc35
- `out/shard3_b_1831_1902.json`  8260247b197dff43db5c3a8261b5021933dd752665ba2a3475d18cb77fad7d7a
- `compare.py` (final version)    a690655500170a5c16b00b88f3e82852ef819e425782f59091a46fe0b7f6dbef

Wall time: 122 s total (1790157533 → 1790157655 epoch), with --procs 2.

## Disclosure of an operator error (not a kernel failure)
My first launch used a zsh loop that passed "1758 1830 a" as one argument. The kernel rejected it as invalid input (exit 2) and never started a task. The log is kept as `run_log_attempt0_shell_error.txt`. The rerun used the same parameters with correctly split arguments. No parameters were changed. This was not a retry after a mathematical failure.

## Adversarial checks
- The negative control (E1 at V > U) is not re-run here. It is covered by the kernel's `validation_log_e1.txt`. This shard makes no exclusion claim beyond its range and does not touch L <= V packings.
- The per-task lists equal the author's full run. This is agreement between two runs of the SAME kernel (determinism), not an independent second kernel.

## Coverage gained and exact remaining gap
- Range 1758..1902 is CLOSED under the non-author kernel. The WP147 bound s_17 >= 147/32 still needs all of the following:
  1. the merge of all six shards (`wp_indep.py merge`, an exact cover of 0..3199);
  2. check (A) (D4 invariance and total weight 16973646912 < 17·10^9), which the kernel runs on each range;
  3. an analytic audit of the kernel's lemmas (wp147-analytic);
  4. master acceptance.
- WP147 remains a Team B candidate.
