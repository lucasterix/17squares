<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_6460ae73-908). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — ff1-manuscript-audit finding 1

- resolution: **repair**
- severity_if_defect: statement
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f1/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f1/REPORT.md, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f1/complement_check.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f1/complement_check.out, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f1/REPLACEMENT_sec_complement.tex, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f1/tex_snippet_check.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f1/tex_snippet_check.out, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/ff1-manuscript-audit-f1/claim.json

## Derivation

RESOLUTION OF T3 (sec:complement, SOLUTION.tex lines 1464-1490, sha256 abaf43c9...17916): REPAIR. The auditor's objection holds. The text is sound but not exact, and two of its assertions cite results that do not imply them. I derived the repair myself and checked it with my own Fraction kernel (complement_check.py: 48 PASS, 0 FAIL, last line "ALL [CERT] CHECKS PASS").

Notation: L <= L0 = V = 11689/2500. N_d = #{tau_i > d}, with strict inequality. N = N_{1/64 rad}. FIVE means some ordered five distinct indices have cost <= L. f = w - gamma(w^2 - 1).

1. Every assertion in the current text is true.
- L < L_B implies L < L0, because U lies in (4.6755, 4.6756).
- "Two tilts > 0.895 deg": M1 plus 1/64 rad > 0.895 deg [A].
- "One tilt > 7.45 deg": cor:sevenfortyfive.
- "Five-chain inequality": thm:fivechain.
- "All tilts <= 8 deg implies four > 0.895 deg": cor:threetilted (delta = 1/64, b = 8 deg) gives N >= 4, and N_{0.895} >= N. It does not follow from the cited list, since cor:count gives only 2 + 3/w(8 deg) ~ 4.656 < L0.
- "Only two > 0.895 deg implies both > 2.40 deg and one > 18.19 deg": N_{0.895} = 2 gives N <= 2, and M1 then gives N = 2. The two squares are the same in both counts, so hyp:fifteen holds and cor:samecell applies. The cited cor:thirteen gives only 13.83 deg.
- The E1 description is correct.
So the "Collecting ..." step has a citation gap: cor:threetilted and thm:samecell/cor:samecell must be added.

2. The text is not exact. Two exact tilt vectors meet every condition in the text but are excluded by the named results [D]:
- D1: fifteen tilts of 0, w_a = 11/10, w_b = 27/20. Five-chain cost 1381/297 <= L0, but f_a + f_b - D = 29593/1000000 > 0, so SC1 excludes it.
- D2: fourteen tilts of 0 and three of 8.02 deg. Cost <= 4.65549, and FF1 at 8.0317 deg excludes it.
The text also uses 0.895 deg for 1/64 rad, 8 deg for 8.03 deg, and L < L_B for L <= L0.

3. The repair and its exactness proof. Let R be the conjunction of:
- M1: N >= 2;
- FC1: FIVE;
- SC1: N <= 2 implies f_a + f_b <= D (hyp:fifteen holds exactly when N <= 2);
- FF1 instances: N_d <= 3 implies max tau > b_d, for (d, b_d) in {(1/64 rad, 8.0317), (pi/360, 8.1416), (0, 8.2892)} degrees. My own kernel replays hypotheses (C1)-(C3) at all three, with windows 2.7e-7, 2.4e-6 and 2.7e-6 [B].

Claim: R holds if and only if FIVE holds together with one of
(a) N = 2 and f_a + f_b <= D;
(b) N = 3 and max > 8.0317 deg, with also max > 8.1416 deg if no tilt lies in (1/2 deg, 1/64], and max > 8.2892 deg if the other fourteen squares are axis-parallel;
(c) N >= 4.

Proof. Since pi/360 < 1/64, N_0 >= N_{pi/360} >= N.
- N <= 1: M1 fails.
- N >= 4: every FF1 instance and SC1 are vacuous.
- N = 3: SC1 is vacuous, and N_d <= 3 is the same as N_d = 3, which gives the stated refinements.
- N = 2: f_a + f_b <= D gives some w > 6311/5000, since 2f(6311/5000) > D and f is decreasing (2 gamma > 1). So the largest tilt exceeds 18.19 deg, and hence exceeds 8.2892 deg, so the FF1 instances are implied.
- FIVE with L <= L0 forces a tilt > 7.45 deg.
An exhaustive check of all 140163 assignments consistent with these proved implications confirms the equivalence, and that R implies the current text [C].

Load-bearing scope qualifier: the repair is exact only relative to these instances at the constants of L0.
- thm:threetilted also holds at (1 deg, 7.8 deg), verified exactly. The vector with 13 zeros, one tilt of 0.95 deg and three of 7.8 deg lies in class (c) with cost <= 4.66321, but that instance excludes it [D3].
- thm:twotilts and thm:threetilted also have instances at L < L0.
- The TKPG/pinned-gap position constraints in class (a) are not tilt-level and are not included.
The auditor's M4 wording ("leave open exactly") needs this qualifier and the precise refinements in (b). Both are in REPLACEMENT_sec_complement.tex, which I checked structurally only, since no TeX engine is available.

Side result (candidate TEAM-A-R02-FC1TWO, claim.json): FC1 implies M1. If at most one tilt exceeds d, every five-chain has two interior tilts <= d. Its cost is then at least 2 + 2/w(d) + 1/sqrt2, which is >= 4.6756183 > V at d = 0.924 deg [G]. So at L <= V at least two tilts exceed 0.924 deg. This adds no new exclusion beyond FC1.

4. Pair-witness sentence. The sentence is valid but leaves one step implicit. My exact replay [F] confirms:
- containment and disjoint interiors;
- A_1 meets only C_1, A_2 meets only C_2, and T_1 < T_2;
- A_1' = A_2' meets only C_3;
- each square avoids its 24 pinned open rectangles;
- the chord sum at y = 59/20 in C_2 is 511433/400000 > gamma.
The missing step: kappa takes the values 1 and 2, so by thm:tokens lambda is constant, and the forced row on A_1' ∩ C_3 gives lambda = 3. So row 2 is full. The chord sum stays above gamma on a neighbourhood of 59/20, and a generic row line there gives total length > 4 + gamma = L0, a contradiction. So r = 3 is forced by the witness itself, and the auditor's remark is correct and harmless. The repair replaces "every necessary condition known to us" with this explicit list.

E1 negative control: I replayed Team B's exact rational packing at L = V myself (exact frames, containment, 136 edge-normal SAT separations). It has N = 7 and five-chain minimum cost 4.130070 <= V, so it lies in class (c) and is not excluded. The E1 decimals at U give the same result (labelled). The step 3 results above are not affected.

Remaining gap: no new exclusion. The open region is still classes (a)-(c), and G is unresolved. FC1TWO needs a non-author adversary. REPORT.md is only the start-of-work stub, because the harness refused the final .md write. The full report is in REPORT.txt.
