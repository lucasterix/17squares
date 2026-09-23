<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_2667ff48-83f). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — wp147-kernel

## Summary

I built and validated an independent exact checker for the frozen WP147 certificate (wp_indep.py, sha256 10a51d84be9dcf9f82e14d6c569fe547ea3bb103547c1818075d4f2684b73746), and ran it myself on all 3200 top tasks: all closed, so s_17 >= 147/32 holds, conditional on KERNEL.txt's proofs; the non-author shard replay and merge have not run yet. I read the producer's wp_verify.py only for the format and statement; I did not import, copy or run it. The checker uses slope m = tan(theta) in [0,1], which covers [0, pi/4] exactly, so no T_M overshoot is needed. Its sure-inside test is exact, integer-only and uses no square roots; it rests on a proved iff lemma (Lemma 3.2). Other changes from the producer: a D4 reduction checked against all 8 symmetries, a wall clip rounded downward (the safe side), node and volume accounting checks, and certified counterexample placements when a box fails. The command line rejects every WP-1 failure mode, and the merge accepts only an exact, gap-free cover of all 3200 tasks, each closed. In my full run: 972,670 nodes, no failures, 329 s wall at 2 processes under load average 38; the merge printed MERGE VERIFIED. Validation: 37 of 37 exact tests pass. They include known-answer certificates, controls that fail for mathematical reasons (a removed orbit, a threshold set too high, L' too large), coverage controls, invalid options, and mutation tests. An E1 control also passes: the certificate shifted into a container of side 19151/4096 > U is correctly refuted by certified counterexamples, one of them a tilted E1 square. Proposed six equal-cost inclusive ranges: [0,1373] [1374,1597] [1598,1757] [1758,1902] [1903,3031] [3032,3199].

## Report

# wp147-kernel: independent exact continuum checker for the WP147 (147/32) certificate

(REPORT.txt, not REPORT.md: the harness refused the .md write, so per the run rules this report is .txt. KERNEL.txt holds the proofs.)

- Claim ID / approach family: TEAM-A-R02-WPKERNEL (candidate). Queue A-20260923-005 item 6, the WP147 cross-audit. Family: weighted unavoidable points.
- Producer and immutable base commit: the object of audit is Team B `wpoint` (source 58f2fd1b), frozen at master 04b96a7 under research/master/wp-review-20260923/. This kernel was written by Team A worker wp147-kernel in run 20260923-02 at worktree baseline c91f22d4 (codex/team-a).
- Status: kernel frozen and validated (37/37 exact tests plus the E1 control). A full run by the kernel's author closes all 3200 top tasks. The non-author shard replay and the merge have not run yet.
- Domain and quantifiers: every closed unit square, with any centre and any rotation, contained in [0,L']^2 with L' = 147/32. Boundary contact is allowed: a point on the boundary of the closed square counts. Certificate: K=14, Lint=75264, W0=10^9, n=1848, total weight 16,973,646,912 < 17 W0. Its sha256 b91dc884...588f equals the hash in PROVENANCE.json.
- Exact statement: (A) the certificate passes the exact integer checks, and (B) every closed unit square in [0,147/32]^2 contains points of total weight >= W0. By Theorem W, (A) and (B) give s_17 >= 147/32 = 4.59375.
- Dependencies: none of RP3/RP4, MP6/MP7, CM9, TEAM-A-R01-STRUCT or RP4O1. It uses only PROBLEM.tex admissibility and the lemmas proved in KERNEL.txt, which a non-author must still audit. E1 (inherited-exact) is used only as a negative control.
- Intake: I read WORKER_RULES, AGENTS, PROBLEM, STATUS, PROTOCOL, claims, the templates, PLAN and the BRIEF. At the user's request I also re-read the revised spawner prompt ("Current priorities — 23 September 2026", a9e5d06) and the dispatch item A-20260923-005 rev 1.

## Proof or certified construction (details in KERNEL.txt)

1. Theorem W (weight principle; my own derivation). Suppose a packing exists at L < L'. Dilate by lambda = L'/L > 1, then replace each dilated square by the concentric closed unit square. Each new square lies inside the interior of its dilated square, so the 17 closed squares are pairwise DISJOINT and lie in [0,L']^2. This absorbs boundary contact. Then (a) gives total weight >= 17 W0, contradicting (b). So s_17 >= L'. A packing at L = L' itself is not excluded.
2. Lemma R (D4 reduction). The weighted set is checked exactly against all 8 symmetries of the container. A symmetry g = Ax+b maps S(c,theta) to S(g(c), det(A) theta). Two reflections put the centre in [0,L'/2]^2, and the diagonal swap fixes the sign of the angle. So it suffices to take theta in [0,pi/4], i.e. slope m = tan(theta) in [0,1]. This covers [0,pi/4] exactly, so no T_M overshoot is needed. No symmetry of any packing is assumed.
3. Lemma C (wall). Containment forces c_x, c_y >= r(m) = (1+m)/(2 sqrt(1+m^2)). This function is nondecreasing on [0,1] with r(0) = 1/2. So all required placements lie in D = [1/2, L'/2]^2 x [0,1].
4. Lemma 3.1 (corners) and Lemma 3.2 (primitive). Over a box, membership reduces EXACTLY (an iff) to four tests of the form a + m b <= sqrt(1+m^2)/2 for all m in [m0,m1]. Each test is decided without square roots: check both endpoints by squaring, and check the interior maximum a - sqrt(1/4 - b^2), which is present iff b > 0 and 4b^2(1+m0^2) > m0^2 and 4b^2(1+m1^2) < m1^2. That maximum exceeds 0 iff a > 0 and 4(a^2+b^2) > 1. All comparisons are between integers at scales 2^(K+36) and 2^48. Disc shortcuts: a point within 1/2 of every centre in the box is inside every placement. A point farther than sqrt(2)/2 from every centre is dropped, which is always sound. Wall clip: floor(2^S r(m0)) is computed via isqrt.
5. Theorem T (coverage). D is split into 20x20x8 = 3200 top boxes (floor breakpoints, which cover D). Each box is processed depth-first by bisection. A box closes when the certified weight (inherited plus sure) reaches W0. A counted point is never passed down, so no weight is counted twice. If every top task ends CLOSED, then every required placement lies in a closed leaf, and (a) follows with Lemma R. Redundant exact accounting checks: nodes = 2*internal+1, nodes = closed+empty+internal, and an integer volume-partition identity.

The direction of every implication: the certificate plus the continuum check imply the lower bound. No relaxation is involved. The checker proves a statement about ALL closed unit squares. It never shows that a packing exists.

## Reproduction

Worktree root, K=teams/team-a/runs/20260923-02/wp147-kernel, Python 3.14 standard library only:
- `shasum -a 256 $K/wp_indep.py` gives 10a51d84be9dcf9f82e14d6c569fe547ea3bb103547c1818075d4f2684b73746.
- `/opt/homebrew/bin/python3 $K/wp_indep.py run $K/inputs/WP_L1176_256.txt --tasks 0 3199 --out OUT.json --procs 2` printed "range [0,3199] of 3200: RANGE_VERIFIED; completed 3200/3200, failures 0, nodes 972670, min slack 83/500000000". It took 329 s wall at load average 38. The output is out/full_author_run.json (sha256 57aad34e...cb0).
- `... wp_indep.py merge $K/inputs/WP_L1176_256.txt $K/out/full_author_run.json` printed "MERGE VERIFIED: all 3200 top tasks CLOSED exactly once; exact checks PASS; (A) and (B) hold, hence s_17 >= 147/32."
- Statistics: 487,498 closed leaves, 437 empty (clipped) leaves, 484,735 internal nodes, maximum depth 32. 1885 tasks finish at the root. Minimum leaf slack is 166 weight units (task 1366). This is the certified weight at a closing leaf, not a robustness margin. 400 random exact placements over the whole parameter space had minimum weight 1.004000 W0 (sampling only).
- Validation: `python3 $K/tests/validate.py` gives "VALIDATION SUMMARY: 37 PASS, 0 FAIL" (182 s; validation_log.txt). `tests/make_e1_control.py` then `tests/e1_witness.py` gives "E1-TARGETED-CONTROL PASS" (validation_log_e1.txt). All hashes are in SHA256SUMS.txt.
- Enclosure directions: no floating point is used in any decision. The only rounding is the floor in the wall clip, which rounds toward the safe side (<= r(m0)), and in the bisection midpoint, where the two children still cover the parent. Floats appear only in timing and in test-data generation.

## Adversarial checks

- Independence disclosure: I READ inputs/wp_verify.py for the format and the claimed statement. I did not import, copy or execute it. Some parts are shared because the geometry forces them: the four maximising corners, the disc facts, a wall clip and bisection. Everything else is different: the parametrisation, the exact primitive and its proof, the domain and grid, the split rule, the accounting, the witness certification and the CLI/merge guards. This is a second arithmetic kernel. It is not the analytic audit (wp147-analytic).
- V1/V2 (3000 + 400x12 cases): 3200 sure-in decisions were compared against the definitional slope test at 18 corner and mid placements and against the rotation-matrix test at rational Pythagorean angles. Unsound decisions: 0. Every non-sure V1 point has an exact violating slope, so the test is sharp.
- Targeted case: p-c = (81/200, 3/10) is inside at slopes 0 and 1 but outside at slope 3/4 (cos 4/5, sin 3/5). The kernel does not count it.
- V3: the clip never exceeds r(m) at 2000 exact Pythagorean angles.
- V4 known answers. Positive: L'=1 with the centre point, and L'=2 with a 3x3 grid (procs 2) are VERIFIED. Negative: L'=2 with four points returns COUNTEREXAMPLE (the 45-degree square at (1,1)), and the witness was re-checked independently. The WP-1 certificate "1 10 1 0" is NOT VERIFIED with certified weight-0 placements. P3 (a true statement with a tangency) is not closed (FAILED) and reports no false counterexample.
- V5 negative controls on the real certificate, each with a mathematically forced failure:
  - Removing one point breaks the D4 invariance, so (A) fails.
  - Removing the D4 orbit of a heavy point inside an exact placement Pi, of weight 1004000638, leaves 753795662 < W0. The task containing Pi returns COUNTEREXAMPLE.
  - With W0' = weight(Pi)+1, the kernel returns COUNTEREXAMPLE.
  - With L' increased by 2 (points shifted by 1), task 0 returns COUNTEREXAMPLE.
- E1 control: the points shifted by 670/2^14 in a container of side 19151/4096 = 4.675537109375 > U. (A) still passes. If (B) also passed, s_17 > U would follow, contradicting E1, so the check must fail. The 17 E1 squares, dilated and made rational, give exact certified counterexamples, among them the tilted square 5 (slope ~0.8333, weight 0.9858 W0). Every top task containing one (0, 80, 128, 1600, 2582, 3040) returns COUNTEREXAMPLE.
- V6 coverage and options. The merge rejects: a skipped task, overlapping ranges, a truncated per-task list, an over-claimed range, a mismatched kernel hash, a mismatched certificate and mixed inputs. A node-budget give-up leaves the range not verified. An interrupted run writes no file. 11 invalid option patterns exit with 2, including procs 0/3/-1, reversed or out-of-range tasks, grid 0 or negative, and budget 0 or negative. 7 malformed certificates exit with 2. 6 certificates that fail the exact checks exit with 1 (outside, duplicate, zero weight, asymmetric, total >= 17 W0, L' < 1).
- V8 mutation tests: every deliberately broken kernel was caught. Removing the interior test is caught by the targeted case. A wrong corner gives 84 unsound decisions. A dropped child gives ACCOUNTING_ERROR. Counting undecided points is caught by the known negative.
- Limits: range JSON files are not self-authenticating, and the replay is the check. The same code run by the shards is a reproduction, not a second independent implementation.

## Coverage gained and exact remaining gap

- COMPUTED_RIGOROUS, conditional on the KERNEL.txt proofs, which await non-author audit: the frozen certificate satisfies (A) and (B). So s_17 >= 147/32, which would raise the recorded 73/16. The author run agrees with the producer's default positive run, but independently of the producer's code.
- Proposed six equal-cost INCLUSIVE ranges of top tasks (N = 3200): [0,1373] [1374,1597] [1598,1757] [1758,1902] [1903,3031] [3032,3199]. Measured costs are 16.2-17.8% each. The expected nodes per range are 234772, 160584, 182392, 149699, 134117 and 111106. The per-task lists are deterministic: they must match out/full_author_run.json.
- Remaining before promotion:
  - the non-author shard replay and merge;
  - an adversarial audit of KERNEL.txt by a worker who did not write it;
  - the analytic audit of Team B's mathematics (wp147-analytic);
  - WP-1 against a pinned repaired producer commit (BLOCKED on Team B's handoff; this kernel neither resolves nor needs the producer CLI);
  - the final article.
- Even if accepted, 147/32 < U: G (L >= U for all packings) and the Lean objective remain unresolved. This is not an optimisation for a larger L.

## run_command_template

cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a && shasum -a 256 teams/team-a/runs/20260923-02/wp147-kernel/wp_indep.py && /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/wp147-kernel/wp_indep.py run <CERT_PATH> --tasks <FIRST> <LAST> --out <OUT.json> --procs 2    # FIRST and LAST are INCLUSIVE top-task indices (0..3199); exit 0 = RANGE_VERIFIED, 1 = not verified, 2 = invalid input. Sub-ranges are allowed; combine with: /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/wp147-kernel/wp_indep.py merge <CERT_PATH> <OUT_1.json> ... <OUT_k.json> (MERGE VERIFIED only for an exact gap-free, overlap-free cover of 0..3199). Per-task lists must equal the matching slice of wp147-kernel/out/full_author_run.json.

- n_top_tasks: `3200`
- ranges: `[[0, 1373], [1374, 1597], [1598, 1757], [1758, 1902], [1903, 3031], [3032, 3199]]`
- kernel_hashes: `["10a51d84be9dcf9f82e14d6c569fe547ea3bb103547c1818075d4f2684b73746  wp_indep.py", "b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f  inputs/WP_L1176_256.txt (certificate; must equal PROVENANCE.json)", "258922560176750873c07b2a1a660c674f0bbe09e6eee43f55f82d6c0e5f3b8e  tests/validate.py", "57725a1d2def05830162547583c7b1f35f2f26ec04df1586c47f1893eb5b852f  tests/e1_witness.py", "2a133071b899be70fb5294cd2077266da20cde8a8ba381369dae4ccfc4ff6976  tests/make_e1_control.py", "57aad34e962208fa2853fcc38b6f38f487fdaa36fc822de46929e6e0cb734cb0  out/full_author_run.json"]`
- validation_passed: `true`

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-kernel/wp_indep.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-kernel/KERNEL.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-kernel/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-kernel/claim.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-kernel/SHA256SUMS.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-kernel/validation_log.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-kernel/validation_log_e1.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-kernel/tests/validate.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-kernel/tests/e1_witness.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-kernel/tests/make_e1_control.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-kernel/tests/split_ranges.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-kernel/tests/time_sample.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-kernel/inputs/WP_L1176_256.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-kernel/controls/ (23 control certificates incl. E1_shift_L76604.txt)
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-kernel/out/full_author_run.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-kernel/out/full_author_merge.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-kernel/out/ (control result JSONs: E1_targeted_task*.json, R1-R4, P2b*, P3, budget)
