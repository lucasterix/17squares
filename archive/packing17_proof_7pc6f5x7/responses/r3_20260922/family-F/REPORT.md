# Family F — Two-frame coupling past 7.45° (r3_20260922)

Worker: family-F. Created 2026-09-22 as first action (R7).

## Status log
- [start] Directory created. Reading PROBLEM.tex, R3 plan, FC1/FC4 records. No results yet.

## Results
(none yet)

## Working notes (2026-09-22, session 1)
Read: PROBLEM.tex, R3 plan, family-D FIVE_CHAIN.tex + scripts (FC1/FC4), round report 17:50.
Environment: pure Python 3.14 (no numpy/scipy/sympy). All certificates will be Fraction-only.

Structural facts derived so far (to be certified before any claim):
- For tilts {0} u {beta}: A-A exact = axis boxes (side 1); T-T exact = beta-boxes (side 1);
  A-T exact = octagon O = S_0 ∩ S_beta with S_* squares of half-side (1+w)/2, whose inscribed
  axis box and inscribed beta-box both have half-side (1+b)/2, b = 1/w(beta).  So the
  "two-frame box relaxation" (axis-box disjunction AND beta-box disjunction for A-T; exact for
  A-A, T-T) loses only the eight corner regions of O outside S_0-box u S_beta-box
  (e.g. displacement (1.0, 0.3) at beta = 7.5 deg is allowed by it but the squares overlap).
- In FC1's interval graph, at L_0 every 5-chain is A T T T A with total x-slack
  eps = L_0 - 2 - 3b (1.8e-3 at 7.5 deg, 2.2e-2 at 8 deg); consecutive pairs at x-gap
  (box sum)+e then need |dy| >= (box sum) - e*cot(beta) (n-branch is the weakest of the four):
  so a tight 5-chain is a zigzag/staircase in y.
- Pure common-tilt case (no A's), container rotated by beta in the squares' frame, centre
  region R = beta-rotated square of side l = L - w(beta) with axis extent l*w: a 5-clique
  (pairwise x-overlapping, pairwise |dy| >= 1) needs y-range >= 4 inside R, hence its two
  extreme members within (l*w - 4) of R's bottom/top vertices, whose x-coordinates differ by
  l*(cos-sin) ~ 3.0 > 1: contradiction.  So omega(G_x) <= 4 (and omega(G_y) <= 4) for common
  tilt whenever l*w < 4 + small; the count then forces exactly one 5-x-chain (spine) pinned at
  R's left/right vertices and one 5-y-chain pinned at its top/bottom vertices.
  (Domain +-[7.86, 8] deg common tilt is NOT covered by the rotated-frame chain theorem R1.)

Numerics launched (discovery only): explore/twoframe_search.py — penalty descent for the
box / twoframe / exact pair models at L_0, beta = 7.5, nT in {3,6,9,12}.

## RESULT 1 — Theorem F1 (PROVED; constants COMPUTED_RIGOROUS)  [files: F1_THEOREM.md,
   certificate_F1_three_tilted.py/.out, exact_kernel.py]
At most three squares with |t| > delta, all |t| <= b, L <= L0  ==> impossible, for
  (delta, b) = (0, 8 deg) [threshold 8.289 deg], (1/2 deg, 8 and 8.1 deg) [threshold 8.141 deg],
  (1/64 rad, 7.46 and 8 deg) [threshold 8.031 deg].  8/8 checks incl. 3 negative controls; the
  window of admissible line phases c has width 9.5e-3 / 4.7e-3 / 1.1e-3.
Universal corollary: every packing with L <= L0 and all tilts in [-8, 8] deg has >= 4 squares
with |t| > 1/64 rad.  Mechanism: the tight 5-chain A T T T A pins its three T's; four
transversal lines of spacing sigma = 1/w(delta) meet every A-box; three of them meet the pinned
T's in chords > L0 - 4 sigma, so they carry <= 3 A-boxes each: 14 <= 13.
Regression vs FC4: the twenty-box witness has 8 A's and 12 T's, outside F1's hypothesis (m <= 3),
so F1 does not reject it and does not claim to; F1 is not a relaxation of the box kind.

## Numerics (DISCOVERY ONLY, explore/continuation2.py, 6 restarts each, optimizer validated
   within ~0.005 on the FC4 box model): smallest L reached for 17 squares, tilts {0, beta}:
   exact pair model: 4.90..5.00 for every nT in {3..17} at beta = 7.5, 8 deg (pure common tilt
   nT=17: 4.918); two-frame box model (A-T octagon replaced by axis-box AND beta-box
   disjunctions): 4.77..4.84.  Heuristic reading: the two-frame relaxation is probably
   INFEASIBLE at L0 by ~0.1 (no obstruction witness expected), the exact two-tilt problem by ~0.2.

## RESULT 2 — regression and relaxation bookkeeping (COMPUTED_RIGOROUS, Fraction)
regression_fc4_twoframe.py: FC4's twenty boxes pass the single-frame box model 190/190 and are
CERTAINLY rejected by the two-frame pair model at 21 pairs: 17 adjacent T-T pairs — 8 with
displacement (b_T, 0) (|n.d| <= 0.8837 < 1, |n_perp.d| <= 0.1163 < 1) and 9 with displacement
(0, b_T) (the witness's vertical T-spacing b_T < 1/cos) — and 4 A-T pairs at
near-axis displacement ((1+b)/2, 0.061) (beta-box clause fails: |n.d| = 0.9455 < 0.9456).  The A-T
two-frame model uses half-side (1+b)/2 in both frames; identity (1+w)/(2w) = (1+1/w)/2 checked.

## Numerics update (DISCOVERY ONLY): two-frame model, 12 restarts: min L reached 4.771 (nT=6,9,12
at 8 deg), 4.783 (nT=3), 4.80-4.84 at 7.5 deg.  No feasible two-frame point found at L0 (nor near
it); NO obstruction witness is claimed and none is expected: the heuristic threshold of the
two-frame relaxation is ~4.77, of the exact two-tilt problem ~4.90-5.00.

## PRECISE BOTTLENECK (R10) for the unrestricted mixed domain [-delta,delta] u +-[7.46,8] deg
1. What F1 uses beyond the boxes: a T in the interior of a tight 5-chain is pinned along the chain
   direction to within eps = L0 - 2 - 3/w(b) (3.1e-4 at 7.46 deg, 1.9e-2 at 8 deg), and any
   transversal line at distance < z(b) ~ 0.463-0.472 from its centre meets it in a chord
   > L0 - 4 sigma (0.68-0.74), which is 1/w(t) = 0.885 seen "sideways" through the square instead
   of through its box.  This kills exactly one A-slot on each of three lines.  Unpinned T's are
   invisible to the count (a fourth T can hide as two tip-chords of total (w-sigma)/(sin cos)
   ~ 1.002 on consecutive lines, each < L0 - 4 sigma), so the count 14 <= 13 becomes 13 <= 13 at
   m = 4: the line count is exactly saturated there.
2. Continuous (chord-integral) versions are hopeless: 4 lines carry 4 L0 = 18.70 of chord while 17
   squares need only ~16.9 (each A >= sigma, each T >= 1.002 in total): slack 1.85.  Only the
   integrality of A-boxes per line bites, and only where a pinned T sits.
3. For m = 4 the structure is: exactly one pinned 5-chain, lines (4,3,3,3) with every A-box met
   exactly once for every phase in the window, the fourth T either single-met by line 3 (chord
   in [1.002, 1.02]) or double-met as two tips (depths 0.040..0.098 from the tips).  A column of
   four A-boxes met by line 0 (centres x in [0.5, 1.21]) is adjacent to T1 (|dx| in [0.24, 0.96]),
   which needs |dy| >= 0.82..1.04 from each of them, i.e. one column gap >= 1.64 using 0.65 of
   the column's 0.70 y-slack; a second adjacent T is impossible (needs 4.27 > 3.68).  Closing
   m = 4 needs this column-gap bookkeeping in both directions; not done here.
4. Pure common-tilt sub-domain +-[7.86, 8] deg (no A's; not covered by the rotated-frame theorem
   since (L0 - w(b)) w(b) >= 4 there): omega(G_x) <= 4 and omega(G_y) <= 4 hold because a 5-clique
   would need two squares within (l w - 4)/2 <= 0.004 of R's bottom and top vertices, whose
   x-coordinates differ by l (cos - sin) ~ 3.0 > 1; hence exactly one x-spine and one y-spine,
   each pinned at two opposite vertices of the centre region R with interior members at
   integer coordinates (+-0.004).  17 = 5+4+4+4 in both directions.  The 4+4 transversal lines
   give only 15 <= 16; the contradiction, if any, must come from the spines' corner squares.
   Discovery numerics (nT = 17, 8 deg): 4.918.  Left open.

## ERROR-CATALOGUE HUNT
No tenth instance found in FC1/FC4 (re-derived Lemma box, chain inequality, the exactness of
2+3/w(b), the W1 overlap check).  One near-miss of my own, caught before it entered a claim:
the covering step of F1 originally required c >= L0 - 4 sigma - mu (to exclude an A-box that
contains only the fifth line), which is incompatible with the zone window at delta = 1/2 deg;
the correct condition uses bottom <= L0 - (w+1/w)/2 <= L0 - 1 and is c > L0 - 1 - 3 sigma.
A first draft of the regression script counted every A-A pair as "rejected" (wrong sign of a
boolean); fixed and rerun (21 rejected pairs: 17 T-T, 4 A-T).

## LABELS
PROVED: Theorem F1 (F1_THEOREM.md) and its corollary (>= 4 squares tilted beyond 1/64 rad when
all tilts <= 8 deg, L <= L0).  COMPUTED_RIGOROUS: all constants and the three thresholds
8.289 / 8.141 / 8.031 deg (certificate_F1_three_tilted.py, 8/8 incl. 3 negative controls;
each bisection endpoint individually certified); regression_fc4_twoframe.py.
COMPUTED (heuristic, no claim): continuation numerics.  CONJECTURED: the two-frame relaxation is
infeasible at L0 for every nT (threshold ~4.77).  NOT CLAIMED: any movement of the certified
global bound 4.5625; any exclusion of the unrestricted domain; any obstruction witness.

## FILES (all under this directory)
exact_kernel.py (independent Fraction trig kernel), certificate_F1_three_tilted.py/.out,
F1_THEOREM.md (statement + proof), regression_fc4_twoframe.py/.out,
explore/{twoframe_search.py, continuation.py, continuation2.py, run_*.txt, run2_*.txt} (float,
discovery only).
