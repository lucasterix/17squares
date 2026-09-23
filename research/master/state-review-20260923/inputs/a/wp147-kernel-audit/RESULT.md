<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_aa8c3eeb-e2d). -->

# Result — wp147-kernel-audit (non-author)

## Summary

wp147-kernel-audit REPORT (text copy; the harness refused the final REPORT.md write, so per WORKER_RULES this is REPORT.txt; the REPORT.md on disk is the interim checkpoint 1 only).

# Claim or experiment

- Claim ID / approach family: TEAM-A-R02-WPKAUDIT (candidate audit verdict). It is the non-author audit of TEAM-A-R02-WPKERNEL (the kernel) and TEAM-A-R02-WP147MERGE (the shard replay and merge). Queue item: A-20260923-005. Family: weighted unavoidable points.
- Producer and immutable base commit:
  - Objects of audit: teams/team-a/runs/20260923-02/{wp147-kernel, wp147-shards, wp147-merge} at 31385c8. The working tree equals 31385c8 for all three directories (git diff --stat 31385c8 is empty).
  - Certificate: research/master/wp-review-20260923/inputs/WP_L1176_256.txt at 04b96a7 (Team B source 58f2fd1b).
  - Auditor: wp147-kernel-audit. I authored none of the kernel, the shards, the merge or WP147.
- Status: independently audited (proposed). All seven brief items are SOUND. I raise no load-bearing objection; five minor notes (N1-N5) need no repair. Nothing here is master-accepted.
- Exact domain and quantifiers:
  - The check covers every closed unit square S(c,theta) = c + R_theta [-1/2,1/2]^2 with c in R^2, theta in R and S contained in [0,147/32]^2.
  - A point on the boundary of S counts as inside S.
  - The conclusion concerns every admissible packing of PROBLEM.tex: interiors disjoint, boundary contact allowed, rotations free.
  - The argument does not exclude a packing at L = 147/32 itself.
- Exact statement:
  - (a) For the frozen certificate (K=14, Lint=75264, W0=10^9, n=1848 points, integer weights), every such S carries weight >= W0.
  - (b) The total weight is 16,973,646,912 < 17 W0.
  - Hence s_17 >= 147/32 = 4.59375 (COMPUTED_RIGOROUS; candidate, pending master).
- Dependencies:
  - Used: PROBLEM.tex admissibility, the lemmas re-proved below, and exact integer or Fraction computation.
  - Not used: RP3/RP4 (Team-A-audited SOUND, not master-accepted), MP6/MP7, CM9 (unaudited), TEAM-A-R01-STRUCT, RP4O1 and the fifteen-core closure.
  - WP147 is the object of audit, not a dependency.
  - E1 appears only as a negative control.
- Pinned hashes (sha256):
  - wp_indep.py: 10a51d84be9dcf9f82e14d6c569fe547ea3bb103547c1818075d4f2684b73746.
  - Certificate: b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f. It equals PROVENANCE.json at 04b96a7 and the git show 04b96a7: blob.
  - All 12 SHA256SUMS.txt entries match.

## Verdicts (brief items)

1. Statement checked = (a)+(b), and the implication s_17 >= 147/32: SOUND.
2. Slope parametrisation m = tan(theta) in [0,1]; D4 reduction against all 8 symmetries: SOUND.
3. Exact integer "sure inside" test; Lemma 3.2 iff; bound directions; closed squares: SOUND (Lemma 3.2 PROVED, both directions).
4. Wall clip floor, top grid, 345 root-EMPTY boxes: SOUND (345 = the exact set of top boxes that contain no required placement).
5. Traversal and accounting, read line by line: SOUND.
6. Own mutation tests plus own brute-force cross-check: SOUND (23/23 mutations fail as required; 0 disagreements in 1.29M node decisions).
7. Replay of shard ranges incl. task 1366: SOUND (6 ranges identical). In addition, my OWN kernel-free full replay: 3200/3200 CLOSED, and every per-task row equals the kernel's.

## Proof (own derivations)

Item 1: Theorem W.
- Suppose s_17 < L' = 147/32. By the definition of the infimum, an admissible packing Q_i = a_i + R_i Q exists in [0,L]^2 for some L < L'.
- Put lambda = L'/L > 1. Then Q = [-1/2,1/2]^2 lies in (-lambda/2, lambda/2)^2 = int(lambda Q).
- Hence S_i := lambda a_i + R_i Q lies in lambda a_i + R_i int(lambda Q) = int(lambda Q_i). Here I use that rigid motions and dilations are homeomorphisms.
- Also S_i lies in lambda Q_i, which lies in [0,L']^2.
- The open sets int(lambda Q_i) = lambda int(Q_i) are pairwise disjoint, so the 17 CLOSED unit squares S_i are pairwise disjoint. Boundary contact is absorbed here.
- The weights are positive, so w(P) >= sum_i w(P cap S_i) >= 17 W0 by (a). This contradicts (b).
- The code matches: NSQ = 17 is fixed (line 49), W0 >= 1 and w_i >= 1 are enforced (lines 87, 105), and the total is compared with 17 W0 exactly (lines 126-131).
- The kernel therefore checks exactly (a) and (b). The certificate identity was confirmed independently by audit_statement S1-S2.

Item 2: parametrisation and D4 reduction.
- tan is a bijection from [0, pi/4] onto [0,1]. With n = sqrt(1+m^2): u = (1,m)/n = (cos, sin) and v = (-m,1)/n.
- For g(x) = Ax + b with A a signed permutation matrix mapping [0,L']^2 onto itself: gS(c,theta) = S(gc, det(A) theta). This holds because AQ = Q and A R_theta A^-1 = R_{det(A) theta}. I checked the second identity exactly for all 8 matrices at 50 Pythagorean angles (S4).
- The certificate is invariant under each of the 8 maps separately. My S3 generates the 8 maps from signed permutation matrices, not from a hand-written list.
- Reduction:
  - Reduce theta mod pi/2 into (-pi/4, pi/4].
  - Reflect x -> L'-x if c_x > L'/2, and y -> L'-y if c_y > L'/2. Each reflection changes the sign of the angle.
  - If the angle is negative, swap (x,y) -> (y,x). This keeps the centre in [0,L'/2]^2 and gives an angle in [0, pi/4].
- Weight and containment are preserved at every step.
- Wall lemma:
  - For m in [0,1] the x-half-extent of S is (cos+sin)/2 = (1+m)/(2n) =: r(m).
  - r(m)^2 = (1 + 2m/(1+m^2))/4 is nondecreasing on [0,1], and r(0) = 1/2.
  - So every required placement lies in Omega = {c_x, c_y in [r(m), L'/2], m in [0,1]}, a subset of D = [1/2, L'/2]^2 x [0,1].
- The reduction is valid for every single square. No symmetry of any packing is assumed.

Item 3: membership, exact and uniform over a box.
- p lies in S(c, arctan m) iff |d.u| <= 1/2 and |d.v| <= 1/2, where d = p - c. Equivalently, the four inequalities alpha + beta m <= n/2 hold for (alpha,beta) in {(d_x,d_y), (-d_x,-d_y), (d_y,-d_x), (-d_y,d_x)}.
- Lemma 3.1 (corners). For fixed m >= 0, the c-coefficients (-1,-m), (1,m), (m,-1) and (-m,1) have m-independent signs. The maximising corners are therefore (x0,y0), (x1,y1), (x1,y0) and (x0,y1).
  - I recomputed a_k, b_k and matched them to the calls at lines 284-285: ok(px-x0,py-y0), ok(x1-px,y1-py), ok(py-y0,x1-px), ok(y1-py,px-x0).
- Lemma 3.2. phi(m) = a + mb - n(m)/2 is strictly concave (n'' = n^-3 > 0), and phi'(m) = b - g(m)/2 with g(m) = m/n strictly increasing.
  - Soundness (<=). Suppose E0, E1 and (I) hold, yet phi > 0 somewhere. Then the maximiser m* lies strictly inside (m0,m1), so 2b = g(m*) lies in (g(m0), g(m1)), and b > 0.
  - Squaring gives the two strict bracket inequalities.
  - From g(m*) = 2b: n(m*) = (1-4b^2)^(-1/2), so phi(m*) = a - sqrt(1/4 - b^2).
  - phi(m*) > 0 then gives a > 0 and 4(a^2+b^2) > 1. The bracket of (I) holds: contradiction.
  - Completeness (=>) follows by the reverse construction of m* = g^-1(2b).
- Boundary cases are consistent. If 2b = g(m_i), the maximum is at an endpoint, which E_i tests. If 4(a^2+b^2) = 1, then phi(m*) = 0, which is accepted. Every non-strict comparison accepts equality, as closed squares require.
- Integer transcription (lines 238-258):
  - With A = 2^S a, B = 2^S b and M = 2^T m, each test is the rational inequality multiplied by a positive power of two.
  - Q_i = 2^(2S)(2^(2T) + M_i^2), I_i = M_i^2 2^(2S), and SS2 = 2^(2S). All box coordinates, points and slopes are integers at these scales, so no rounding occurs.
- Disc shortcuts:
  - (in, lines 279-283): the farthest-corner distance is <= 1/2, so p lies in the inscribed disc of every placement.
  - (out, lines 265-278): the distance to the rectangle is > sqrt(2)/2 >= |d| for every point of any placement. Dropping a point only lowers the counted weight.
- Independent confirmation. My own method (indep_exact.py) does not use Lemma 3.2.
  - It tests all 4 corners x 4 sides, 16 tests in all.
  - On J = {s(m) > 0} it tests the quadratic q(m) = 4 s(m)^2 - (1+m^2) at the endpoints of cl(J) and at its vertex; at a root endpoint q < 0.
  - It agrees with the kernel on every decision (see Reproduction).

Item 4: clip, grid and empty boxes.
- r_floor (lines 220-226) returns isqrt(floor(x)) = floor(sqrt(x)) = floor(2^S r(m0)). This rounds downward, which is the safe direction.
  - My S6 asserts R^2 den <= num < (R+1)^2 den exactly.
  - My own traversal instead finds R by exact binary search.
- Since r is nondecreasing, every required placement of a box has c >= r(m) >= r(m0) >= R/2^S. Clipping therefore loses no required placement.
- The breakpoints lo + floor(i (hi-lo)/g) run from lo to hi and are nondecreasing, so the 3200 closed boxes cover D. The index map is a bijection (S5).
- The kernel's root-EMPTY set equals the author run's 1-node, no-slack tasks (345 of them). It also equals my exact set of top boxes with x1 < r(m0) or y1 < r(m0), i.e. the boxes that meet Omega in no placement (S6).
- My own full replay also reproduces the 437 EMPTY leaves (345 at the root, 92 deeper) with its own clip.

Item 5: traversal, read line by line (run_task 357-456, cmd_run 524-590, merge 593-657).
- Break paths:
  - GAVE_UP (380-383), COUNTEREXAMPLE (406-412) and FAILED/COUNTEREXAMPLE (424-430) each set status before they break.
  - So status CLOSED implies the while loop exited with an empty stack. Lines 446-448 re-check this, together with nodes = 2*internal+1 = closed+empty+internal and the integer volume identity.
- Children [lo,h] and [h,hi] with h = floor((lo+hi)/2) cover the clipped box (434-445).
- Both children receive und, a fresh list built by scan (262-289). It contains no counted and no dropped point, and they inherit tot = inh + sure (399). No point is counted twice on a root-to-leaf path. Points counted at ancestors lie in every placement of the descendant boxes, because child boxes lie inside the parent's clipped box.
- A COUNTEREXAMPLE requires an exact admissible witness of weight < W0 (placement_admissible, placement_weight with Fractions, lines 295-318). It never produces an acceptance.
- Exceptions become ERROR (463-472).
- cmd_run:
  - It accepts only if (A) passes, the returned task list equals FIRST..LAST in order (imap preserves order), and every task is CLOSED (552-557).
  - It writes the file atomically at the end.
  - Invalid grid, budget, procs and tasks, and a missing output directory, raise InputError, giving exit 2 (148-162, 528-536).
- merge accepts only if all of the following hold: the schema, the kernel and certificate hashes, (A), identical parameters, per-task lists equal to the declared ranges, all tasks CLOSED, no overlap, and union = 0..N-1 (593-657). There is no maxfail and no path that stops the result loop early.
- Theorem T (coverage) then follows:
  - A required placement lies in a top box and survives every clip.
  - In a CLOSED task, every split node's two children were processed, so the descent ends at a CLOSED leaf.
  - The distinct counted points there lie in the placement and weigh >= W0.

## Reproduction

From this directory, with /opt/homebrew/bin/python3 (Python 3.14, standard library only). At most two processes were used; the machine load average was 38-64. Each command is followed by its expected output and its scope.
- audit_statement.py -> "AUDIT-STATEMENT PASS (15 checks, 0 fail)" [exact]
- audit_membership.py -> "AUDIT-MEMBERSHIP PASS", ~190 s [exact comparison; Part C is sampling]
- audit_ie_selftest.py -> 15000 cases, 0 disagreements [exact]
- audit_traversal.py 1366 -> 24,501 nodes, slack 166, equals author [exact]
- own_full_replay.py run 0 1757 own_replay/own_0000_1757.jsonl; own_full_replay.py run 1758 3199 own_replay/own_1758_3199.jsonl; own_full_replay.py merge own_replay/own_0000_1757.jsonl own_replay/own_1758_3199.jsonl -> "OWN-REPLAY VERIFIED", 1937 CPU-s [exact continuum coverage]
- audit_replay.py -> "AUDIT-REPLAY PASS" [exact]
- audit_merge_accounting.py -> "ACCOUNTING VERIFIED" [exact]
- find_light.py, then audit_mutations.py -> "AUDIT-MUTATIONS PASS (0 fails)" [exact witnesses; the search itself is discovery]

Results in detail:
- audit_membership (items 3, 6).
  - Part A: 30,000 adversarial decisions in three modes (random, tight, interior-maximum). The kernel's sure set equals my exact sure set: 8,337 each, 0 unsound, 0 missed.
  - All 21,663 not-sure decisions carry an exact violating placement, rechecked with the definitional test.
  - 2,066 points violate only at an interior slope. The kernel rejects all of them.
  - Part B: the kernel's own scan was wrapped inside run_task on 15 real tasks, including 1366, 728 and 1525. At 8,766 nodes and 1,263,525 point decisions it agrees with my exact method in every case, and each und list is a sub-list of the candidates.
  - Part C (LABELLED SAMPLING, no coverage claim): 12,544 exact placements inside those node boxes, 1,854 of them at Pythagorean rotations in rotation-matrix form. Each contains every kernel-sure point: 0 failures.
- Own full replay. own_full_replay.py imports nothing from the kernel.
  - It uses its own clip (binary search), its own sure test (integer transcription, checked against the Fraction version) and no inscribed-disc shortcut.
  - Result: all 3200 tasks CLOSED; 972,670 nodes; 487,498 closed and 437 empty leaves; minimum slack 166 at task 1366.
  - Every per-task (status, nodes, slack) row equals out/full_author_run.json: 0 differ.
- Kernel replays (item 7).
  - Ranges: [1360,1373] (includes 1366, slack 166), [1896,1902] (1902, slack 1329), [0,60], [3032,3115], [1519,1519] (the most expensive task, 39,657 nodes) and [1655,1665] (1662, slack 4116).
  - All are RANGE_VERIFIED, and their per-task rows equal both the shard files and the author run.
  - Output hashes are in audit_replay_out.json.
- Accounting.
  - 13 range files cover 0..3199 exactly once; all tasks are CLOSED.
  - Kernel, certificate and parameters are identical across files. The node identities hold per file.
  - 972,670 nodes. The file hashes are listed in audit_merge_accounting_out.json.

Continuum versus sampling: the kernel's cover and my own replay are exact continuum certificates over boxes. Only Part C and find_light.py are sampling or discovery, and both are labelled as such.

Housekeeping disclosure.
- My first import of the kernel module (audit_membership.py, importlib) created a git-ignored bytecode cache, wp147-kernel/__pycache__/wp_indep.cpython-314.pyc (12:20). That is a write outside my directory.
- I deleted it. The tracked files of wp147-kernel are unchanged, and git diff 31385c8 is still empty.
- I then added sys.dont_write_bytecode = True to audit_membership.py and audit_mutations.py. That line is the only change since their full runs. The --quick rerun passes and writes no cache.
- Replay with python3 -B for extra safety.

Checker sha256 (final):
- audit_ie_selftest.py 45e9c43e86079fffd515ef2a02af2453cf794b928ee4def5eaa6caaa5774c32a
- audit_membership.py 1a257e90eb7c9c2e150da7cd488043841962b8d101d6ebe3a3d49ccde87a7e97
- audit_merge_accounting.py e8e3300e4f927cdd655a1fa8b06165a2e08449165a51a5a3015670c2207e27a2
- audit_mutations.py 1b78ff639fe440fd6dd195cd6df7131091111efc4cceb674a5eeacee508d7f23
- audit_replay.py ec65c066618a7da29188fcb733057f8084055d5718ca763beee047cd2b9bee2a
- audit_statement.py ab6a149da81c782db548b5eab0b4851479f5fa0db4d4be49b1ad4380ea40bfa6
- audit_traversal.py 402c179fb341445e9bf41f79e48cc150d9f5d48a6a3d7c2502d2a769e0063a7f
- certtools.py 4171c8030da0d598a9851552cea1e9038f173034a2a67c20ad9e0ad8b7d2c75b
- find_light.py 904d366198624af6e567123b8c8177f7f649a65dda835af454d8936fa953a162
- indep_exact.py 59582eee9edf72d92a43ea477452f14a2d33615bf189661cf285e7ce51ed4385
- own_full_replay.py 6e7ffc1bb89a9a2fff4c264c253042bea3f2ad0dd3540f7c915e89705356cb37
- own_replay/own_0000_1757.jsonl 90d95ed4...; own_replay/own_1758_3199.jsonl ae1d6d8f...; own_full_replay_merge.json 033e984c...

## Adversarial checks

Independence disclosure.
- I read KERNEL.txt, the kernel code (the object of audit), WP_THEOREM.tex (statement only) and wp147-analytic/RESULT.md.
- I did not read or run the producer's wp_verify.py.
- audit_membership.py loads the hash-checked kernel only to compare its decisions with mine.
- My own replay copies the kernel's documented split heuristic only so that node counts can be compared; soundness does not depend on it.
- Structure shared with the kernel, each part proved independently above: the D4 reduction, the slope domain, the wall lemma and bisection.

Mutation tests (23/23 as required; exact witnesses rechecked by my own code).
- Certificate mutations:
  - M1 (remove one point) and M2 (move one point off its orbit): (A) fails, exit 1.
  - M3: W0' = w(Pi)+1 = 1,004,001,699, where Pi is an exact light placement in task 2009. The task returns COUNTEREXAMPLE with a witness of weight 1,004,001,611.
  - M4: L' enlarged by shift d = 65/2^14, giving L'' = 37697/8192. The corner square then has weight 100,987,234, and task 0 returns COUNTEREXAMPLE.
  - M5: the orbit of (31744,28096) is removed, so w(Pi) = 878,591,880. Task 2009 returns COUNTEREXAMPLE.
  - M6 (E1 control, stretch variant, L'' = 19151/4096 > U): the 17 rational dilated E1 squares are all admissible. Squares 13, 4 and 5 have weight < W0. Task 3118 returns COUNTEREXAMPLE with a witness of weight 899,396,004.
- Coverage mutations:
  - The 13 shard files merge VERIFIED (positive control).
  - Each of the following is rejected: an omitted file, a truncated list, an over-claimed range, one task FAILED, a duplicate file, a wrong kernel hash, task 1366 skipped via two consistent sub-range files, and a node-budget GAVE_UP range.
  - 9 invalid option patterns and 6 malformed certificates exit 2 with no output. The WP-1 certificate "1 10 1 0" is refuted.
- Kernel-code mutants, each caught:
  - K1 (no interior test): 207 unsound decisions out of 3000.
  - K2 (wrong corner): 107 unsound decisions out of 3000.
  - K3 (double counting), K4 (clip too high by 2^-12) and K5 (failure reported CLOSED) each falsely CLOSE a task that contains an exact counterexample, so the forced controls expose them.

Negative controls.
- E1 is an actual packing at U > 147/32, so the claimed bound does not exclude it.
- Any certificate at L'' > U must fail, and M6 does fail.
- No relaxation is claimed infeasible, so PAIR-WITNESS, N1, s' and NCORE_r1 do not apply.

Notes (not load-bearing; no repair required).
- N1: range JSON files are not self-authenticating. The replay is the check, and both my replays and my own full run supply it.
- N2: the kernel hash is computed when the output is written (line 562), not at start. A mid-run edit would be misattributed. Suggestion: hash at start and compare at the end. The recorded run is unaffected: all 13 files carry the frozen hash, and the file is unchanged since 31385c8.
- N3: validate_params accepts JSON booleans as integers (Python bool is an int). This is reachable only from forged files.
- N4: the kernel is sound but incomplete: tangent true cases can end FAILED, never falsely accepted.
- N5: the "iff" claimed in KERNEL.txt section 3 is proved, and empirically exact.

## Coverage gained and exact remaining gap

Gained.
- The Team A replay kernel and its sharded replay are independently audited SOUND.
- A second, kernel-free exact implementation (mine) closes all 3200 top tasks with identical per-task results.
- The frozen 147/32 certificate therefore satisfies (a) and (b) by two independent exact implementations (COMPUTED_RIGOROUS). By Theorem W, s_17 >= 147/32.
- This supplies AUDIT_PROMPT item 6 for WP147 and removes the condition "pending non-author kernel audit" from TEAM-A-R02-WPKERNEL and TEAM-A-R02-WP147MERGE.

Remaining.
- WP-1 against a pinned repaired producer commit is BLOCKED on Team B. It concerns the producer program, not this certificate.
- The WP147 article gaps listed by wp147-analytic.
- Master inspection and acceptance. The recorded bound stays 73/16 until then.
- 147/32 < U, so G (L >= U for all packings) and the Lean objective remain unresolved. This audit is not an optimisation for a larger L.

## Overall

SOUND. The WP147 replay kernel wp_indep.py (sha256 10a51d84...), KERNEL.txt, the 13 shard range files and the merge at 31385c8 pass all seven brief items, and I have no load-bearing objection. A second, kernel-free exact implementation of my own also closes all 3200 top tasks, with per-task results identical to the kernel's. The frozen 147/32 certificate therefore satisfies (a) and (b), and s_17 >= 147/32 is COMPUTED_RIGOROUS. It remains a candidate: master has not accepted it, and the recorded bound stays 73/16. WP-1 against a repaired producer commit is still blocked on Team B, the WP147 article gaps remain, and G is unresolved because 147/32 < U.

### 1. Statement and implication: the kernel checks exactly (a) every closed unit square in [0,147/32]^2 has weight >= W0, and (b) total < 17 W0; Theorem W then gives s_17 >= 147/32 — SOUND

Own proof by dilation plus the concentric closed unit squares, which are pairwise disjoint; boundary contact is absorbed there. The code matches: NSQ = 17 is fixed and W0, w_i >= 1 are enforced. Certificate identity and the values L' = 147/32, total 16,973,646,912 < 17e9 were re-derived independently.

### 2. Parametrisation m = tan(theta) in [0,1] and the D4 reduction against all 8 symmetries — SOUND

tan is a bijection from [0,pi/4] onto [0,1]. The 8 maps were generated from signed permutation matrices and invariance checked under each one. The rule A R A^-1 = R_{det A theta} was checked exactly at 50 angles. The reduction is valid per square; no packing symmetry is assumed.

### 3. Exact integer sure-inside test, Lemma 3.2 iff, bound directions, closed squares — SOUND

Lemma 3.2 PROVED in both directions; the integer transcription is exact and equality is accepted. An own independent method (all 4 corners x 4 sides, a quadratic on the positivity interval) matches the kernel on 30,000 adversarial decisions, including 2,066 cases decided only by an interior maximum, and on 1,263,525 decisions at 8,766 real nodes. There are 0 disagreements, and every not-sure decision has an exact violating placement.

### 4. Wall clip rounded down, top grid, and the 345 top boxes outside the admissible placements — SOUND

The clip R is exactly floor(2^S r(m0)) and r is nondecreasing. The breakpoints tile D, and the index map is a bijection. The kernel's 345 root-EMPTY boxes equal the exact set of top boxes that contain no required placement. The own replay reproduces all 437 EMPTY leaves.

### 5. Traversal and accounting (decision path read line by line) — SOUND

Every break path sets a non-CLOSED status, so CLOSED implies an empty stack. Children cover the clipped box, and no point is counted twice. cmd_run and merge require every task to be CLOSED exactly once. Invalid options exit 2. There is no maxfail-type early exit.

### 6. Own mutation tests and brute-force cross-check — SOUND

23 of 23 mutations fail as required. Removing a point, moving a point off its orbit, raising W0 to w(Pi)+1, enlarging L' by 130/2^14, removing an orbit and the E1 stretch to 19151/4096 each give (A) FAIL or COUNTEREXAMPLE with an exact witness. A skipped task, a truncated range, an over-claimed range, a FAILED task, a duplicate file, a wrong hash and a GAVE_UP range are each rejected by merge. The kernel mutants K1-K5 are all caught. Brute force at rational and Pythagorean rotations (labelled sampling): 12,544 placements, 0 failures.

### 7. Replay of shard ranges including minimum-slack task 1366 — SOUND

Six ranges were replayed: [1360,1373], [1896,1902], [0,60], [3032,3115], [1519,1519] and [1655,1665]. Their per-task rows are identical to the shard files and to the author's run. Own accounting over the 13 files gives exact cover 0..3199 with all tasks CLOSED. Beyond the brief, my own kernel-free exact implementation closes all 3200 tasks: 972,670 nodes, minimum slack 166 at task 1366, 0 rows differing.

