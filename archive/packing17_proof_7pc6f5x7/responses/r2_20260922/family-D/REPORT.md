# Family D — report (round r2_20260922) — FINAL for this round

Worker directory: /Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/r2_20260922/family-D
All decisions in every script use fractions.Fraction only; floats are printed for the eye.
NOTHING HERE CHANGES THE CERTIFIED GLOBAL BOUND s_17 >= 4.5625.  V := 11689/2500.

## HEADLINE
PROVED (elementary, two pages, FIVE_CHAIN.tex): the FIVE-CHAIN BOUND
    all tilts |t_i| <= b  (i = 1..17)   ==>   L >= 2 + 3/w(b),   w = cos + sin.
Certified consequence: every admissible 17-packing with L <= V has a tilt > 7.45 deg.
This supersedes delta* = 5.3116 deg of the tilt lemma (L2) (whose 1 + 4/w(delta) is strictly
below 2 + 3/w(delta) for delta > 0) and strictly dominates all four gap-band certificates
A-D without needing a gap or any bound on the number of tilted squares:
A 4.691994 > 4.685136, B 4.691994 > 4.678204, C 4.684689 > 4.677880, D 4.710578 > 4.682206.
Domain removed (new): every orientation domain contained in [-7.45, 7.45] deg (mod 90),
e.g. [-3,3] u +-[6,7] (delta = 3 deg, asked for), [-2,2] u +-[5,7.4], the full interval.

## THE MECHANISM (PROVED) — genuinely different from the grid pigeonhole
1. Inscribed box (Lemma box). Q_i contains the centred axis-parallel closed box B_i of side
   b_i = 1/w(t_i). Disjoint interiors of squares give disjoint interiors of boxes, i.e.
   |dx| >= (b_i+b_j)/2 or |dy| >= (b_i+b_j)/2; containment gives coordinates in
   [w(t_i)/2, L - w(t_i)/2]. (This is exactly the typed l_inf relaxation with ADDITIVE radii
   1/(2w(t)); the audited pair bound p(t,t') is >= this sum, equality when one tilt is 0.)
2. Chain inequality. An x-chain (pairwise disjoint open x-projections) of m boxes satisfies
   L >= cost := sum_k b_k + mu(t_first) + mu(t_last), mu(t) = (w - 1/w)/2. Same for y-chains.
3. Interval-graph coupling (the new part). G := x-overlap graph of the open projections is an
   interval graph, hence chi(G) = omega(G). Cliques are y-chains, colour classes are x-chains.
   If every 5-tuple has cost > L then omega <= 4, classes <= 4, N <= 16.
4. Minimisation: b(t) + mu(t) = (w + 1/w)/2 >= 1 (AM-GM, = iff t = 0); interior terms >= 1/w(b).
   Minimum 5-chain cost = 2 + 3/w(b), attained by (0, b, b, b, 0) = "A T T T A".
Boundary conventions (R6): closed boxes, open projections, non-strict separation; boundary
contact permitted throughout. Tilt representatives in [-45,45] deg; w even and increasing.

## COUNT-RESTRICTED COROLLARY (PROVED)
At most m squares with |t| > delta, all |t| <= b:  L >= 2 + min(m,3)/w(b) + (3-min(m,3))/w(delta).
Certified (count_restricted_certificate.py, 4/4 instances incl. one negative control):
  K1 fifteen tilts <= 1/64 rad ==> one of the other two has tilt > 11.7 deg (bound 4.676767 > V).
     (Consistent with, and weaker than, the master's pending TA1 value 13.826 deg; independent.)
  K2 at most two tilts > 3 deg ==> some tilt > 10 deg (4.677942 > V).
  K3 at most two tilts > 1 deg ==> some tilt > 11.5 deg (4.678926 > V).
  K4 control: delta = 1/64, m = 2, b = 12 deg gives 4.670991 < V (correctly not excluded).

## ROTATED-FRAME VARIANT (PROVED, small reach)
All tilts in [a,b] SAME SIGN, phi = (a+b)/2, eta = (b-a)/2: if (L - w(a)) w(phi) < 4/w(eta)
then N <= 16 (same proof in the phi-frame; boxes of side >= 1/w(eta); centre regions are
phi-rotated squares of side L - w(t)). Certified (rotated_frame_certificate.py, 3/3):
R1 [7.3, 7.6] deg excluded at V (3.987775 < 3.989569) — the only piece beyond 7.45 deg obtained;
R2 [3,6] excluded (consistency); R3 control [6,8] not excluded (3.985762 vs 3.931976).
Opposite-sign pairs break it (rotated pair bound ~0.909), so it does not extend to +-[a,b].

## EXACT OBSTRUCTIONS (COMPUTED_RIGOROUS witnesses; box_relaxation_witnesses.py)
W1 typed box relaxation, domain [-1/2,1/2] u +-[6,7.5], L = V: 20 boxes (8 A at 0 deg, 12 T at
   7.5 deg) satisfy every constraint of Lemma box (190/190 pairs, containment). Hence for
   b >= 7.46 deg the typed l_inf relaxation — and therefore EVERY single-frame argument built
   on it (grid, chain, Hall/assignment, cell occupancy) — is FEASIBLE at L = V. The five-chain
   theorem is the EXACT threshold of that relaxation (2 + 3/w(b) <= L iff the 20-box family fits).
   OVERLAP check: in W1 two tilted squares sit at displacement (b_T, 0) = (0.891289, 0);
   |n.d| <= 0.883663 < 1 and |n_perp.d| <= 0.116337 < 1, so their INTERIORS INTERSECT. The lost
   information is exactly the part of a square outside its inscribed axis box: tilted squares may
   touch at the diagonal displacement (+-b, +-b) but not at the axis displacement (b, 0).
W2 typed, domain A, L = 4692/1000: 20 boxes feasible (190/190). With the theorem's 4.691994 this
   pins the typed relaxation's threshold on domain A to within 1e-5. REFUTES the producer's
   heuristic "l_inf relaxation infeasible until L ~ 4.80 on domain A / 0.12 headroom": the
   uniform-constant relaxation used by the grid theorem has threshold exactly 1 + 2beta + 2q =
   4.685238 (its own grid bound, binding chain A T T T A), the typed one 4.691994.
   Negative control W2': the same 20-box family at L = V, b = 7 deg fails containment (as the
   theorem demands).
W3 uniform relaxation (five constants alpha,beta,q,rho,eps as in TYPED_CELL_AUDIT), domain
   [-3,3] u +-[6,7], L = V: 23 points feasible (253/253). So no argument using only the five
   uniform constants can exclude delta = 3 deg, whereas the typed five-chain theorem does
   (2 + 3/w(7) = 4.691994 > V). Reason: uniform bounds let a T enjoy the wall inset of tilt a
   and the pair bound of tilt b simultaneously; the inscribed box ties both to one tilt.

## PRECISE BOTTLENECK (for the coordinator; R10-compliant)
1. Beyond b = 7.45 deg with unrestricted counts NO single-frame l_inf/box mechanism can work
   (W1 is an exact witness at b = 7.5). Beyond b ~ 7.85 deg (where (5 + sin 2b)/w(b) <= U)
   even all-tilted 5-chains of boxes fit. Any exclusion of a band reaching 8 deg must couple
   two frames: the T-T constraint is the b-rotated box (side ~1), the A-A constraint the axis
   box; a mixed A/T pair is separated along one of FOUR directions, so the interval-graph
   argument (which needs "x-overlap => y-separated") fails for mixed families.
2. Isolated crux, stated exactly: for all-tilted same-sign bands the rotated-frame chain theorem
   dies as soon as (U - w(a)) w(phi) >= 4/w(eta) (e.g. [6,8]: 3.9856 >= 3.9320): in the rotated
   frame the centre region is a rotated square whose axis extent exceeds 4 box widths; the
   interval-graph count then gives only N <= 17 (one 5-chain through two opposite vertices).
   Deciding whether 17 unit squares of common tilt 8 deg fit in [0,U]^2 is open here
   (float search in explore/ was inconclusive: DISCOVERY ONLY, no claim).
3. The zigzag is real: A T T T A columns/rows with T-steps (+-b_T, b_T) are genuine packings
   locally; the waste is the width 2 b_T + w(b) consumed by a zigzag column. A per-line chord
   budget integrates to an area-type bound and cannot see this waste; a hitting/probe argument
   in the rotated frame has ~25 probes (no 4x4 resonance) and gives nothing.

## ERROR-CATALOGUE HUNT (tenth instance)
Candidate #10 (heuristic, not a proof step): the coupled-lp producer's statement that the l_inf
relaxation on domain A is infeasible until L ~ 4.80 (0.12 unclaimed headroom). Exact witness
W2: feasible at 4.692 (typed) — the grid bound is in fact exactly tight for the uniform
relaxation. Had it steered effort ("strengthen the relaxation by 0.12"), it would have wasted
the round. No error found in TYPED_CELL_AUDIT.tex: its derivative (2 sin delta - cos t + sin t)
re-derived by hand; its four values reproduced by my independent kernel to 1e-6.

## COVERAGE / DONE-TOTAL
five_chain_certificate.py: C1 1/1 (margin 5.85e-5 over V; > U as well), C2 8 values + 4 domain
comparisons all PASS, C3 mesh sanity 1048576/1048576 (NOT a proof ingredient; 0 violations).
box_relaxation_witnesses.py: W1 190/190 pairs PASS + overlap PASS; W2 190/190 PASS + overlap;
W2' control FAILS as required; W3 253/253 PASS. count_restricted_certificate.py 4/4.
rotated_frame_certificate.py 3/3. All exit 0. Outputs saved as *.out.

## LABELS
PROVED: five-chain theorem; count-restricted corollary; rotated-frame variant (FIVE_CHAIN.tex).
COMPUTED_RIGOROUS: C1, C2, K1-K3, R1-R2 (Fraction enclosures, Machin pi, alternating series).
COMPUTED_RIGOROUS (witnesses): W1, W2, W3 and the overlap checks.
REFUTED: "0.12 headroom / infeasible until 4.80" heuristic.
CONJECTURED: none. CONDITIONAL: none (TA1 is not used).
NOT CLAIMED: any improvement of the certified global bound 4.5625; any exclusion of bands with
b >= 7.46 deg for mixed domains (only the same-sign all-tilted sliver [7.3,7.6]).

## FILES
exact_trig.py (independent Fraction trig kernel), five_chain_certificate.py/.out,
box_relaxation_witnesses.py/.out, count_restricted_certificate.py/.out,
rotated_frame_certificate.py/.out, FIVE_CHAIN.tex (not compiled: no TeX engine),
explore/ (float heuristics, discovery only, no claims).
