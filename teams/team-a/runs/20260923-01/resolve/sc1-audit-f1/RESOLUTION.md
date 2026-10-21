<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_6460ae73-908). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — sc1-audit finding 1

- resolution: **repair**
- severity_if_defect: cosmetic
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f1/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f1/RESULT.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f1/sc1f1_kernel.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f1/check_controls.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f1/continuum_045.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f1/leaf_sample_rectfree.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f1/scan_rectfree.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f1/e1_control.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f1/producer_controls_copy.out, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f1/producer_copy/exact_core.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f1/producer_copy/controls.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f1/out/check_controls.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f1/out/check_controls.out, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f1/out/continuum_045.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f1/out/leaf_sample_rectfree.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f1/out/scan_rectfree.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/sc1-audit-f1/out/e1_control.json

## Derivation

RESOLVER sc1-audit-f1: REPAIR. Severity is cosmetic for SC1: no proof step uses the controls. Full text is in teams/team-a/runs/20260923-01/resolve/sc1-audit-f1/REPORT.txt; the harness refused REPORT.md.

Object: the control sentence in family-B REPORT Sec. 3 and the S6 row. It says that with the 24 rectangles disabled the test FAILS at (18,18) deg in cell (1,1) and at (0,45) deg in cell (0,0) (-9.8e-6), "i.e. the test is not vacuous".

0. Kernel. The relaxation of cell (k,r) is:
- (I1) containment, [w/2, V-w/2]^2;
- (I2) eq:box;
- (I3) the 24 open octagons R (+) int Q;
- (I4) the Lemma-2 quadrants, only in cells with k,r in {1,2}.
Each region is a closed box minus open convex polygons, so it is a union of arrangement faces. Linear maxima are therefore attained at arrangement vertices that lie in the region. sc1f1_kernel.py enumerates all pairwise line intersections exactly and keeps all 24 octagons. At each exact Pythagorean orientation it computes the 8 SAT branch margins c_n - (max sigma n.z1 - min sigma n.z2). All margins > 0 is equivalent to exclusion. A margin <= 0 yields an explicit pair, which is re-verified independently by exact clipping (zero overlap area, containment, eq:box).

1. (18,18) in cell (1,1): FALSE as written. At the producer's centre u = 9039/57070, F - D = 0.00308 > 0.
- Rectangles off, Lemma 2 kept: exact margin +0.0391957. The point is excluded.
- Rectangles and Lemma 2 both off: -0.0835173. The explicit separated pair is verified, and both squares double-poke.
- Rectangles on: +0.338509.
The archived exact_core keeps the Lemma-2 quadrants when class_rects is disabled. A disclosed copy run of controls.py prints excluded=True with +0.03916. This point therefore controls the box-only relaxation, not the rectangles alone. The "TA1 slack 0.069" parenthetical is eye-level only: the exact value is 0.0663, and the grid supremum is about 0.068.

2. (0,45) in cell (0,0): an enclosure artefact.
- Exact surd analysis at (0, pi/4): R1 = [1/2, D-1/2]^2, R2 = [sqrt2/2, D-(sqrt2-gamma)/2]^2, and c_n = (1+sqrt2)/2.
- The minimal branch margin is 3/2 - (21213/20000)sqrt2, about 1.4385e-5. It is > 0 because 30000^2 - 2*21213^2 = 17262. The other four margins are positive.
- TA1's excess F + 2p12 - 2D equals sqrt2 times this margin (2.03e-5). So TA1's box mechanism alone excludes the point.
- On the producer box (u-half-width 1/200000), my own implementation of the SAME_CELL.tex bounds gives: centre margin 1.438339e-5, minus (3/4)(eps1+eps2) = 1.390166e-5, minus eps_n*Dg = 1.030320e-5, which equals -9.821467e-6. This is the producer's figure. The auditor's +4.1e-6 still contains the eps_n*Dg term.
- COMPUTED_RIGOROUS: a 16x16 tiling of the whole producer box certifies all 256 sub-boxes excluded without rectangles (min 1.287e-5). This also refutes the old xaudit remark that this control demonstrates the rectangles are load-bearing.
- The third control, (1,-44) in cell (0,1), is excluded without rectangles too (+0.0040877). No producer control shows that the rectangles are needed.

3. The auditor's proposed repair is insufficient. Robust-leaf FAIL counts (142 in cell (0,0), 580 in (0,1), 16 in (1,1)) do not certify that the weaker relaxation is non-empty. I ran exact rectangle-free tests at every OK leaf's centre and four corners (discovery). The leaves with exact witnesses number 0, 2 and 0 respectively; the minimum sampled margins are 1.4385e-5 in (0,0) and 0.0409 in (1,1). A 41x41 exact grid finds rectangle-free failures only in (0,1): 6 of 581 points. So the counts measure how much the certificate at its leaf sizes relies on the rectangles, not whether the rectangles are logically necessary.

4. REPAIR. Replace the sentence with exact controls.
(i) Rectangle non-vacuity, cell (0,1), u = (-1/6, -7/48):
- F - D = 1061762560623/151592354420000 > 0.
- z1 = (35456673/27380000, 31202719/13690000) and z2 = (2927/4706, 31476982769/22146436000) satisfy (I1) and (I2).
- The squares are interior-disjoint, with gap 55561895030079/5608917113540000 (about 0.0099) along (-s1, c1).
- They hit the rectangles C1xB1 and B0xC2 (Q1) and B0xC0 (Q2).
- With the 24 rectangles, every branch margin is > 0 (minimum 0.346289).
(ii) (18,18) in cell (1,1) as the box-only control, with the values from item 1.
(iii) (0,45) as TA1's eps-thin case, with the exact margin from item 2; the -9.8e-6 is slack.
Sufficiency: (i) shows that dropping (I3) makes the relaxation genuinely non-empty at a point in the regime. The witness is verified twice, by SAT and by zero clipping area. The full test excludes that same orientation pair exactly. So a test that dropped or mis-coded the rectangles would output FAIL there; the robust box controls cannot detect such a fault.

Scope: these are statements about the SC1 relaxation of the fifteen-near-axis class (L <= V; interiors disjoint, boundary contact allowed; open octagons, closed boxes). They are not packing exclusions. E1 and Team B's packing at V each have 7 certified tilts > 1/64, so both lie outside the class (e1_control PASS). SC1's lemmas, certificate and corollaries are unaffected.

Replay: check_controls.py gives PASS 29/29; continuum_045.py gives PASS; leaf_sample_rectfree.py 00 01 11, scan_rectfree.py and e1_control.py also run.

Gap: whether the corner and interior cells are rectangle-free-empty on the whole regime is undecided (heuristic evidence only) and does not bear on SC1. G is unresolved.
