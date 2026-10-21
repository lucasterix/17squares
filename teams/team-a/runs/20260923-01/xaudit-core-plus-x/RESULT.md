<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_b9dfe0c3-85a). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — xaudit:core-plus-x

## Summary

Audit of worker core-plus-x by xaudit-core-plus-x, a non-author adversary. Directory: teams/team-a/runs/20260923-01/xaudit-core-plus-x/. The harness refused REPORT.md (a report-file write), so this object is the report and the spawner should materialize it. I did not import the producer's code. The only shared item is the box-split convention that the traces are written in, re-implemented in xk.py.

Result: no statement is refuted and none has an unresolved gap. One objection concerns the replay logic, and it is repaired.

Analytic re-derivation from TOKEN_STRUCTURE.tex (cor:packing, cor:pin, lem:gaps, lem:overlap, thm:anisotropic) plus SC1:
- (C4): cor:pin, second part, plus openness.
- (C5): count argument. For generic a and x=a+ks in C_k, each full row has exactly one core containing x, and the row-r cores are pairwise disjoint in x. So count_k = 3 + [x lies in a row-r core], and k != kappa(a) holds exactly when x lies in a row-r core. cor:pin plus density and openness then gives (C5).
- JB rows: holds for every y in C_l, not only generic y. Four row-l cores give four disjoint open chords of length >= 1, so the two remaining chords sum to <= gamma. In row r, three cores give <= gamma+1.
- (AN): thm:anisotropic plus (C4), using 7071^2 < 2*5000^2.
- (C1)/(C2): from the cores.
- Both reflections preserve R_cert: x -> V-x maps C_k to C_{3-k} and B_i to B_{3-i}; y -> V-y maps r to 3-r.
- Each exact kill test is sound: S1/P1, S2, S3, S6/S7 (outer square), S4 (Cor A1), S5/P3 (the capacity count is exact, including strict ends, and ignoring cuts at component ends only over-counts), PM, P4 (sup over open bands via one-sided limits), P2 (Minkowski chord), and corner_cuts (the robust (H1')-(H4') checks were verified line by line).

Computation, all exact Fractions:
- Own replay: r=1 certificate VALID (1,236 tasks, 3,206,184 leaves, 0 repairs, 0 failures). r=0 certificate VALID (7,267 tasks, 16,750,399 leaves, 0 repairs).
- Facts F1-F7 confirmed. F5 uses a simpler exact argument than the producer's.
- Theorem A arithmetic plus 3,420 exact Lemma 6* instances and 6,000 exact Corollary A1 instances; Lemma 7 on 9,000 members.
- Point-level kill audits: 1,600 points over 800 leaves, 0 mismatches.
- Positive controls: 4 exact R_cert(noJB) witnesses (PAIR-WITNESS, its r=0 reflection, and the producer's two r=0 controls) at depths 0-22. With JB off they are never killed; with JB on they are killed only by P4.
- Mutation test: 6 of 7 injected unsound mutations are detected. A +0.1 error in P2 is not detectable, because in every known witness the two squares are about 2 apart in x.
- E1 control: E1 has exactly 10 near-axis squares and 7 larger tilts. Team B's rational E1 at L=V (49d4f23) was re-verified as admissible, with 10 near-axis squares and 7 larger tilts. So E1 is outside the class and consistent with Corollary B.
- Counterexample attempts found no R_cert witness. This is heuristic and proves nothing: the JB excess stayed at 0.40-0.60, and 0 of 800 r=1 samples were R_cert(noJB)-feasible.

Objection O1 (replay logic): bb2_verify.py never checks that a child task's own (box1, box2) equals the pair at the parent's 'U' leaf. Tree completeness therefore rested on data that was never checked. It is repaired in xverify.py, which checks every link, and all links match for both certificates.

Remaining obligations: master acceptance, and the conditional status of the inherited items (TKPG, SC1, AH1/thm:anisotropic, CF1/lem:overlap). Nothing here is a lower bound on s_17, and G stays open.

Replay commands, run from the audit directory with /opt/homebrew/bin/python3:
- xfacts.py out/xfacts.json -> XFACTS: ALL CONFIRMED
- xtheorem_a.py out/xtheorem_a.json -> XTHEOREM_A PASSED
- xlemma7.py -> XLEMMA7 PASSED
- xverify.py ../core-plus-x/cert2/r1_jb out/NEW1.jsonl --procs 6 --alarm 1100 -> XREPLAY VALID ... r=1 (re-run while it prints PAUSED)
- the same with cert2/r0_jb -> XREPLAY VALID ... r=0
- xkillaudit.py ../core-plus-x/cert2/r0_jb 400 5 2 -> XKILLAUDIT PASSED
- xcontrols.py out/xcontrols.json -> XCONTROLS PASSED
- xmutations.py -> XMUTATIONS PASSED (M4 documented)
- xe1.py -> XE1 PASSED

### TEAM-A-R02-CORE-FACTS (F1-F7) — SOUND

Replayed with my own exact evaluator (xpoint.py). The run01_copy candidate files match the run-01 originals by sha256.
- F1: PAIR-WITNESS (r=3, p=(0,7/4,92/25)) satisfies every R_core^0 atom, plus SC and AN. With JB, exactly one atom fails: JB row C2, excess 5157563/8400000.
- F2: with b=3s+d=73827/20000 it satisfies R_core+^0.
- F3: N1 and the s'-witness (at s'=12303/12500) each leave count 2 < 3.
- F4: NCORE_r1 fails exactly 9 atoms (C4 x2, C5 x4, JB row C2, JB column pieces in C1 and C2); the maximum excess is 2236627/164795400000.
- F5, own simpler proof: for a fixed x-strip, the set of b at which core 3 meets int Q_j is the open interval (lo_j-s, hi_j), where (lo_j, hi_j) is the y-shadow of int Q_j on the strip. The union of the two intervals covers [s, s+d] exactly.
- F6: (H1)-(H4) hold exactly; the width bound is 57409449/57410000.
- F7: E1 has exactly 10 near-axis squares, and the other 7 are far from the threshold (margin 0.0156 in the ratio test).
These are point facts about relaxations, not packings.

Evidence: teams/team-a/runs/20260923-01/xaudit-core-plus-x/xfacts.py, teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xfacts.json, teams/team-a/runs/20260923-01/xaudit-core-plus-x/xe1.py, teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xe1.txt

### TEAM-A-R02-CORE-CORNER (Lemma 6, Theorem A, Corollary A1) — SOUND

Lemma 6, re-derived:
- On the line x=2s, n.z increases in y. Since the line meets e_-, its lowest point P lies on e_-. Likewise the rightmost point R on the line y=2s+d lies on e_+.
- The width identity n.(R-P)=1 holds. If both segments are missed, then y_P >= 2 and x_R <= 2+gamma, so 1 <= (c+g)(gamma+d)/2 <= sqrt2(gamma+d)/2 < 1, a contradiction.

Theorem A, re-derived:
- The gap sums are sum g_i = D, and p_2 lies in [s, 2s+d].
- G_x(Q) is connected (CF1/lem:overlap) and disjoint from the cores (C2), so it lies in gap 1 or gap 2.
- Gap 2: core 2 contains (2s-e, 2s) inside C_1, so (C5) excludes {2s}xB_1 and (C4) excludes B_2x{2s+d}.
- Gap 1: core 2 contains (2s+d, 2s+d+e), so (C5) and (C4) together with the reflection x->V-x give the contradiction for Q'.

Corollary A1: I re-derived every inequality exactly (xtheorem_a.py part 1, including the angle roundings 22.7 and 13.6 degrees in the safe direction), and 6,000 exact family samples satisfy (i)-(iii).

Presentational notes, neither load-bearing:
- For r=2 the hypotheses apply to the y-reflected square. The short statement in the assignment is literal only for r=1; the claim JSON is correct.
- In the (H2) step of Corollary A1, (c-g)/2 should read (g-c)/2. The bound |c-g| <= d-2rho covers both signs.

Dependencies: (C1), (C2), (C4), (C5), which I re-derived from TKPG (cor:packing, cor:pin), and CF1.

Evidence: teams/team-a/runs/20260923-01/xaudit-core-plus-x/xtheorem_a.py, teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xtheorem_a.json, teams/team-a/runs/20260923-01/xaudit-core-plus-x/xpoint.py

### Lemma 6* / Corollary 6* (core cuts) and Lemma 7 (inner/outer squares) — SOUND

Lemma 6*:
- Reflections preserve squares, interiors and open chords.
- The primed normal is (c,g) when sx=sy and (g,c) otherwise.
- The same extreme-point argument as Lemma 6, then Cauchy-Schwarz, gives the contradiction whatever the signs of the components.
- 3,420 random exact instances satisfy the conclusion. 202 instances with width >= 1 violate it, so the inequality is load-bearing.

Corollary 6*:
- X=ks is the upper end of C_{k-1}, and X=ks+d is the lower end of C_k; the required strictness (p<X<=p+s, resp. p<=X<p+s) is correct.
- The (ylo', xhi') values map to B_m and B_i under all four sign choices, and the Y values are ends of pinned bands. (C5), (C4) and openness then give the cut.

Lemma 7:
- |R^T - R_m^T| = |n-n_m| <= |a-a_m| <= 2|t-t_m|, and the translation term is <= |c-c_m|.
- This gives the inner half-side 1/2-m and the outer half-side 1/2+m. K0 is the case h_x=0.
- 9,000 exact members pass; with m/4 the inner containment fails, so the constant is not vacuous.

Evidence: teams/team-a/runs/20260923-01/xaudit-core-plus-x/xtheorem_a.py, teams/team-a/runs/20260923-01/xaudit-core-plus-x/xlemma7.py, teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xlemma7.txt

### TEAM-A-R02-CORE-INTERIOR (Theorem B1) — SOUND

Packing implies R_cert: re-derived as in the summary, so run-01 Proposition 1 and Lemma 3 are now audited. Remaining dependencies are inherited-audited: TKPG, SC1, AH1 and CF1.

Each bb2 kill test is analytically sound in exact mode:
- Mirror WLOG x_1 <= V/2 is valid because R_cert is x-reflection symmetric and symmetric in the labels.
- The domain t in [0,1] with centres in [1/2, V-1/2]^2 covers all squares.

Own exact replay (xverify.py):
- 1,236 tasks, 3,206,184 leaves; every leaf is re-proved by my own kernel, with 0 repairs and 0 failures. The tree is complete, domain.json is the full JB domain, and every U-to-child link is checked.
- The Theorem A kill (A4) fires on 57,700 leaves, so Theorem A is load-bearing for B1.

Objection O1 (the producer's bb2_verify does not check child-task boxes) is repaired by xverify.py and passes.

Point-level kill audit: 1,400 points, 0 mismatches. Controls pass.

Repair / counterexample: Repair O1: the replay must check, for every 'U', that the pair equals both the parent's listed child and the child task's own (box1, box2), and that len(children) == len(child_ids). xverify.py implements this check, and it passes.

Evidence: teams/team-a/runs/20260923-01/xaudit-core-plus-x/xk.py, teams/team-a/runs/20260923-01/xaudit-core-plus-x/xverify.py, teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xreplay_r1_summary.json, teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xkillaudit_r1.txt, teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xcontrols.json

### TEAM-A-R02-CORE-WALL (Theorem B0) — SOUND

Own exact replay: 7,267 tasks, 16,750,399 leaves; every leaf is re-proved, with 0 repairs and 0 failures. The tree is complete and the child links are checked.

Kill counts: P3 7.51M and P4 (JB rows) 3.25M. P4 is load-bearing, which matches the controls: with JB off, the exact R_cert witnesses PAIR-WITNESS (reflected), ctl_r0_01 and ctl_r0_02 are never killed at depths 0-22, and with JB on they die only by P4. Theorem A is not used.

The same analytic soundness and dependencies as B1 apply; the y-reflection maps r=0 to r=3. Point kill audit: 800 points, 0 mismatches. Counterexample local search from the three witnesses: the JB excess stays at 0.40-0.60 (heuristic only).

Repair / counterexample: Same O1 repair as for B1; it passes on r0_jb.

Evidence: teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xreplay_r0_summary.json, teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xreplay_r0_chunk3.log, teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xkillaudit_r0.txt, teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xsearch.json, teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xmutations.json

### Corollary B — SOUND

Proof:
- At most two tilts above 1/64 means at least 15 tilts <= 1/64.
- Enlarge the container to V. cor:packing applies at s=3937/4000 < l(1/64).
- thm:tokens makes the missing row constant after transposition.
- SC1 excludes F>D.
- For F<=D, R_cert data exist, and B0/B1 exclude them for every r.

This holds for any choice of 15 selected squares and any tilts of the other two, since both lie in the certificate domain.

Notes:
- M1 is not needed: "not at most two" already means at least three tilts above 1/64.
- The corollary remains conditional on the inherited-audited items TKPG, SC1, AH1 and CF1, and needs master acceptance.
- E1 (7 tilts above 1/64, also in the rational form at L=V) is consistent.
- It is not a lower bound on s_17 and does not close G.

Evidence: teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xe1.txt, teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xreplay_r0_summary.json, teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xreplay_r1_summary.json

## Files written

- teams/team-a/runs/20260923-01/xaudit-core-plus-x/xk.py
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/xverify.py
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/xpoint.py
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/xfacts.py
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/xtheorem_a.py
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/xlemma7.py
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/xkillaudit.py
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/xcontrols.py
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/xmutations.py
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/xsearch.py
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/xe1.py
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xreplay_r1_summary.json
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xreplay_r1.jsonl
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xreplay_r1.log
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xreplay_r0_summary.json
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xreplay_r0.jsonl
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xreplay_r0_chunk1.log
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xreplay_r0_chunk2.log
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xreplay_r0_chunk3.log
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xfacts.json
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xtheorem_a.json
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xlemma7.txt
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xkillaudit_r0.txt
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xkillaudit_r1.txt
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xcontrols.json
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xcontrols.log
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xmutations.json
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xmutations.log
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xsearch.json
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xsearch.log
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/xe1.txt
- teams/team-a/runs/20260923-01/xaudit-core-plus-x/out/checker_hashes.txt
