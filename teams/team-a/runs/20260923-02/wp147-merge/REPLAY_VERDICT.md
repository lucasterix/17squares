# REPLAY VERDICT — WP147 (147/32) independent continuum replay, run 20260923-02

**Verdict: VERIFIED by the independent kernel.** All 3200 of 3200 top tasks are CLOSED, with
0 failures, no give-up, no gap and no overlap. The certificate is byte-identical to the one
pinned in PROVENANCE.json at `04b96a7`. Check (A) (D4 invariance, containment, distinctness,
positivity) and check (b), total weight < 17 W0, hold under my own re-derivation. There are no
failing tasks and no missing coverage.

Scope. The verdict is COMPUTED_RIGOROUS for the property "every closed unit square contained in
[0,147/32]^2 has certificate weight >= W0". It is conditional on the soundness of the Team A kernel
analysis (`wp147-kernel/KERNEL.txt`: Theorem W, Lemma R, Lemma C, Lemmas 3.1 and 3.2, the wall
clip and Theorem T). That analysis is candidate TEAM-A-R02-WPKERNEL, and its formal non-author
audit is pending. I re-derived its load-bearing lemmas and read the code on the decision path
(section 4 below) and found no defect. That review is not a full line-by-line audit.
Through Theorem W, the property gives s_17 >= 147/32 = 4.59375 for every admissible packing of
PROBLEM.tex. This remains a CANDIDATE until master accepts it. It does not resolve G, because
147/32 < U.

## 1. Identity of the inputs (all exact sha256 comparisons)

| Object | sha256 | Checked against |
|---|---|---|
| certificate `inputs/WP_L1176_256.txt` (from `git show 04b96a7:research/master/wp-review-20260923/inputs/WP_L1176_256.txt`) | b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f | PROVENANCE.json at 04b96a7; Team B source `58f2fd1b:.../wpoint/certs/WP_L1176_256.txt`; the kernel's `inputs/` copy; all 6 shard copies. All equal. |
| kernel `wp_indep.py` | 10a51d84be9dcf9f82e14d6c569fe547ea3bb103547c1818075d4f2684b73746 | assignment list, `SHA256SUMS.txt`, and the `kernel.sha256` field of all 13 range files |
| tests/validate.py, tests/e1_witness.py, tests/make_e1_control.py, out/full_author_run.json | as listed in the assignment | equal; all 12 `SHA256SUMS.txt` entries also verified |
| 13 shard range files | the hashes reported by the shards (the assignment list) | all 13 equal |

The kernel was not modified. The shards verified these hashes before their runs, and I re-verified
them after the runs.

## 2. Coverage accounting (my own `merge_check.py`; nothing imported from the kernel or the producer)

| Shard | Assigned range (inclusive) | Files | Tasks | Status | Failures | Nodes | Min slack (task) |
|---|---|---|---|---|---|---|---|
| 0 | 0–1373 | 0–686, 687–1373 | 1374/1374 | all CLOSED | 0 | 234,772 | 166 (1366) |
| 1 | 1374–1597 | 1374–1450, 1451–1525, 1526–1597 | 224/224 | all CLOSED | 0 | 160,584 | 1114 (1525) |
| 2 | 1598–1757 | 1598–1677, 1678–1757 | 160/160 | all CLOSED | 0 | 182,392 | 4116 (1662) |
| 3 | 1758–1902 | 1758–1830, 1831–1902 | 145/145 | all CLOSED | 0 | 149,699 | 1329 (1902) |
| 4 | 1903–3031 | 1903–2400, 2401–3031 | 1129/1129 | all CLOSED | 0 | 134,117 | 2062 (1907) |
| 5 | 3032–3199 | 3032–3115, 3116–3199 | 168/168 | all CLOSED | 0 | 111,106 | 7912 (3119) |
| **Union** | **0–3199** | **13** | **3200/3200** | **all CLOSED** | **0** | **972,670** | **166 (1366)** |

The following hold exactly:
- In every file: schema `wp_indep-range/1`, status RANGE_VERIFIED, `failures` 0, empty
  `failure_details`, and `tasks_completed` = `tasks_assigned` = range length. The per-task index
  list equals the declared range. Every task status is CLOSED, so no task is GAVE_UP, FAILED,
  COUNTEREXAMPLE, ERROR or ACCOUNTING_ERROR.
- All 13 files carry the same kernel hash, certificate hash and parameters (grid 20×20×8,
  S = K+36, T = 48, give-up width 2^-32, node budget 2,000,000) and N = 3200.
- The union of the ranges is exactly {0,…,3199}: 0 missing, 0 outside and 0 overlapping indices.
  No consistency check between overlapping results was therefore needed.
- Per file, the per-task node sum equals `nodes`, nodes = closed + empty + internal,
  nodes = 2·internal + #tasks, and the recorded min slack equals the minimum over the per-task list.
- Totals: 972,670 nodes = 487,498 closed leaves + 437 empty leaves + 484,735 internal nodes,
  and 2·484,735 + 3200 = 972,670. The largest single task has 39,657 nodes, far below the budget.
- Minimum slack is 166 weight units = 83/500000000 W0, at task 1366. The next smallest are
  1114 (1525), 1185 (728), 1329 (1902) and 2062 (1907). Slack is the exactly counted sure weight
  minus W0 at a closing leaf, so it is a certified lower bound, not a sample.
- 345 tasks have no closed leaf (slack null). All of them are single-node root-EMPTY tasks. My own
  exact wall test (min(x1,y1) < r(m0), with r(m) = (1+m)/(2 sqrt(1+m^2)) nondecreasing) confirms
  that each of these boxes lies wholly outside the wall-feasible set Omega. Conversely, exactly
  these 345 boxes fail that test.
- The merged per-task list equals `wp147-kernel/out/full_author_run.json` entry by entry. This is
  determinism evidence only, because it is the same code.

## 3. Certificate checks (A) and (b), re-derived with my own parser

K = 14, Lint = 75264, L' = 147/32, W0 = 10^9, n = 1848. All tokens are integers and the token
count is exactly 3n. All weights are > 0, all points lie in [0,L']^2 and all points are distinct.
The weighted set is invariant under each of the 8 symmetries of [0,L']^2, each checked separately.
Total weight is **16,973,646,912 < 17 W0 = 17,000,000,000**. The deficit is 26,353,088 =
411767/15625000 W0 (about 0.02635 W0).

The top grid was re-derived from the formula in KERNEL.txt section 4. Its breakpoints run from
1/2 to L'/2 in x and y and from 0 to 1 in m, nondecreasing, so the 3200 boxes tile
D = [1/2, L'/2]^2 × [0,1]. The map (ix·20 + iy)·8 + im is a bijection onto 0..3199.

## 4. Non-author review of the kernel's decision path (my derivation, not a full audit)

- **Theorem W.** Take a packing with L < L', set λ = L'/L and S_i = λa_i + R_{θ_i}Q. Then
  S_i ⊂ int(λQ_i) ⊂ [0,L']^2, and the closed squares S_i are pairwise disjoint. So
  w(P) ≥ Σ w(P∩S_i) ≥ 17 W0, which contradicts (b). The conclusion is s_17 ≥ L', not nonexistence
  at L'.
- **Lemma R.** For a signed permutation A, A R_θ = R_{det A·θ} A. Two reflections place the centre
  in [0,L'/2]^2, and the swap fixes the sign of the angle. Quarter-turn invariance of Q then reduces
  θ to [0, π/4], so the slope m = tan θ lies in [0,1].
- **Lemma C.** The lowest vertex gives c ≥ (cos+sin)/2 = r(m). Since r^2 = (1 + 2m/(1+m^2))/4,
  r is nondecreasing on [0,1].
- **Lemma 3.1.** I re-derived the four maximising corners: (x0,y0), (x1,y1), (x1,y0) and (x0,y1)
  for inequalities (1) to (4). They match `scan`'s `ok(...)` arguments.
- **Lemma 3.2.** φ(m) = a + mb − n(m)/2 is concave. Its interior maximum is a − sqrt(1/4 − b^2),
  attained where 2b = m/n. I checked that the integer form in `ok` multiplies each inequality by a
  positive power of two, so every sign is preserved.
- **Disc shortcuts, `r_floor` and the clip.** isqrt(floor x) = floor(sqrt x), and the clip keeps
  every required placement.
- **Traversal.** Children cover the clipped parent. Sure points are never passed down, and only the
  undecided list is inherited. A task is CLOSED only if its stack empties with no failure, and the
  node and volume identities hold. `cmd_run` marks a range verified only if the returned indices
  equal the range and every task is CLOSED.
- **Not reviewed.** I did not review the witness search (used only for failures), the tests or the
  JSON I/O. KERNEL.txt still needs its own formal non-author audit before master acceptance.

## 5. Adversarial spot check without the kernel (SAMPLING, not coverage)

`spot_check.py` places closed unit squares with exact rational centres and exact Pythagorean
rotations, over the full square and angles in [0, π/2), with no D4 reduction. It computes each
weight in integer arithmetic.
- 12,000 random admissible placements: minimum weight W0 + 4,000,017, so none is below W0.
- 3000 placements inside each top box of the five smallest-slack tasks (1366, 1525, 728, 1902,
  1907): every weight is ≥ W0 + the task's certified slack, with minima between W0 + 4.28·10^6
  and W0 + 1.76·10^7.
- 0 violations. This is consistent with the replay, but it is not evidence of coverage.

## 6. Negative control (E1)

E1 is an actual packing at U. Its 60-digit L, taken as an exact rational, exceeds 147/32 by about
0.0818 and is below V = 11689/2500. Theorem W excludes only L < 147/32, so E1 is not excluded.
The kernel's E1-targeted control (`validation_log_e1.txt`, whose hash I verified) shifts the
certificate into a container of side 19151/4096 > U. There it is refuted with certified
counterexamples, as it should be. I did not rerun that control because it writes into the kernel
directory.

## 7. What remains before master promotion of WP147

1. **WP-1 against a pinned repaired producer commit.** This is BLOCKED on Team B's handoff
   B-20260923-003. Team B must patch `wp_verify.py` with the guard list from `wp147-analytic`,
   rerun it and pin the commit. This replay does not use the producer, so it neither needs nor
   supplies that resolution. WP-1 does not refute the default positive run.
2. **Analytic audit `wp147-analytic`.** It was delivered as candidate TEAM-A-R02-WP147A: the
   implication and the continuum algorithm are SOUND with a presentation repair, and the frozen
   implementation is REPAIRABLE. It awaits master inspection. Its conclusion on the certificate was
   conditional on the producer's execution record. The present independent replay now supplies
   that item (audit prompt item 6).
3. **Non-author audit of the kernel analysis (TEAM-A-R02-WPKERNEL).** Section 4 is a partial
   contribution, not that audit.
4. **Article.** `WP_THEOREM.tex` lacks the three missing result files, the certificate identity
   (sha256 b91dc884…) and its dependencies. A standalone English statement of the 147/32 bound is
   needed. No method-ceiling claim is required.
5. **Master inspection and acceptance.** Only after that does the recorded unrestricted bound move
   from 73/16 = 4.5625 to 147/32 = 4.59375. Even then G stays unresolved (147/32 < U ≈ 4.67553)
   and Lean is not addressed.

## Replay (from the worktree root)

    M=teams/team-a/runs/20260923-02/wp147-merge
    /Library/Developer/CommandLineTools/usr/bin/git show 04b96a7:research/master/wp-review-20260923/inputs/WP_L1176_256.txt > $M/inputs/WP_L1176_256.txt
    /Library/Developer/CommandLineTools/usr/bin/git show 04b96a7:research/master/wp-review-20260923/PROVENANCE.json > $M/inputs/PROVENANCE_04b96a7.json
    /opt/homebrew/bin/python3 $M/merge_check.py   # last line: MERGE ACCOUNTING: VERIFIED - 3200/3200 top tasks CLOSED, exact cover 0..3199, no overlap, 0 failures (exit 0)
    /opt/homebrew/bin/python3 $M/spot_check.py    # last line: SPOT CHECK: PASS (sampling only, no coverage claim)  (~27 s)
    # informational, the kernel's own merge (same code as the shards):
    /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/wp147-kernel/wp_indep.py merge $M/inputs/WP_L1176_256.txt <the 13 range files> --out $M/kernel_merge_verdict.json
    #   -> "MERGE VERIFIED: all 3200 top tasks CLOSED exactly once; ...", exit 0
