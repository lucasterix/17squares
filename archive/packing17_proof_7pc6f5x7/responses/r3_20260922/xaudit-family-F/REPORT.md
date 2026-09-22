# xaudit-family-F — adversarial audit of family-F (Theorem F1)

Status: STARTED 2026-09-22. Target: family-F/REPORT.md, F1_THEOREM.md, certificate_F1_three_tilted.py/.out, exact_kernel.py, regression_fc4_twoframe.py/.out.

## Log
- [start] Created REPORT.md. Reading target files next.

## Re-derivation of Theorem F1 from the PROBLEM (my own pass, 2026-09-22)
Conventions checked (R4/R6): boxes closed, projections open, chords = open segments in interiors,
"generic" c defined (finitely many bad phases; window is a non-empty open interval). All fine.
Step 0 (FC1, cited): 5-chain exists; chain inequality  L >= (w1+h1)/2 + h2+h3+h4 + (w5+h5)/2 with
  h = 1/w(t) (inscribed axis box side), ends >= 1 by AM-GM.  OK (only necessary conditions; R3 ok).
Step 1: every square has h >= bmin; an interior A has h >= sigma > bmin; <= 2 interior T's gives
  cost >= 2 + sigma + 2 bmin > L0 >= L (C1, strict) — contradiction; so chain = A T T T A and the
  three T's are exactly the packing's T's (also covers < 3 T's and 6-chains).  OK.
Step 2: pinning p2 in [1+bmin/2, L-1-5bmin/2], p3, p4 likewise.  Uses only h >= bmin.  OK.
Step 3: chord of a line perpendicular to e at offset u: 1/cos t on |u| <= (cos-sin)/2, and
  (w/2-|u|)/(sin cos) on the tip part; z(t) = w/2 - room sin cos; z' = (cos-sin)(1/2 - room w) < 0
  for room > 1/2; z <= w/2; chord > room for all |u| < z (flat part: 1/cos >= 1 > room, and
  room < 1 is implied by 5 sigma > L0).  I VERIFIED the chord formula and the zone claim EXACTLY
  by polygon clipping with Pythagorean rotations (check_chord_formula.py: 1440/1440), including
  sharpness (chord(z) = room exactly, chord < room just above z).
Step 4: covering: box projection (alpha, alpha+h), 0 <= alpha <= L-(w+h)/2 <= L0-1, h >= sigma,
  lattice c + sigma Z with L0-1-3sigma < c < sigma: k <= -1 impossible (q_{-1} < 0), and if the
  smallest contained index were >= 4 then q_3 <= alpha <= L0-1 < q_3.  OK.  Counting: n sigma <= L0
  < 5 sigma; with a T chord > room = L0 - 4 sigma: n sigma < 4 sigma.  OK (strict where needed).
Step 5/6: window ensures |q_k - p_{k+1}| < z for all p in the pinned range; 14 <= 4+3+3+3.  OK.
Monotonicity in L: the proof runs with L0-constants directly for any L <= L0 (I re-ran it that
way; no separate monotonicity lemma is needed).
VERDICT on F1 proof: SOUND.  No R3/R4/R6 violation; no sampling/solver dependence; "generic" defined.

## Independent replays (own kernel my_kernel.py: Machin pi with tail bounds; Taylor sin/cos brackets)
replay_F1.py: 8/8 cases behave as claimed; same sigma/bmin/room/z to 9 digits; same windows
  (widths 9.494e-3, 4.746e-3, 1.079e-3, 1.393e-3, 1.967e-2); binding constraint is always
  (cover: c > L0-1-3sigma) vs (zone k=3: c < pmin_4 + z - 3 sigma).  Thresholds by my bisection:
  8.289282 / 8.141671 / 8.031708 deg (family-F: 8.28928 / 8.14167 / 8.03171).  DONE 8/8.
replay_regression.py: 190/190 box passes; 21 two-frame certain rejections = 8 TT at (b,0) + 9 TT
  at (0,b) + 4 AT (2 at |dy|=0.061, 2 at |dy|=0.0477 — family-F's "4 at (.., 0.061)" is slightly
  imprecise, count correct).  Extra: exact pair model rejects 31.  DONE 190/190.
check_chord_formula.py: 1440/1440.
Own near-miss (caught): my first pi self-anchor compared a 30-digit truncation against a 1e-55
  enclosure (endpoint-only style); fixed to a tolerance test before any result was used.

## Break attempts (all exact, Fraction)
1. Chord formula / zone lemma (Step 3): exact polygon clipping with ten Pythagorean rotations
   (angles 1.9..13 deg), 1410 offsets + 30 zone checks incl. sharpness: 1440/1440 agree.
2. Covering lemma (Step 4): 3000/3000 random exact (alpha, h, generic c) incl. alpha in {0, L0-1},
   h = sigma exactly: always some q_k, 0<=k<=3, in the OPEN projection (probe_statement_gap.py).
3. Is F1 secretly a box-only argument (which FC4 says cannot work)?  No: the single-frame box
   relaxation is FEASIBLE for 14 A + 3 T at L0, b = 8 deg (probe_box_relaxation.py: containment
   OK, 136/136 pairs; column A,T,T,T,A has height 2+3b = 4.6562 <= L0).  So the T-chord > room
   ingredient (a chord of 1/cos t or the tip formula, not the box side) is load-bearing.
4. Statement-level probe (general parametric form with ARBITRARY rational lower bounds sigma,
   bmin): the proof's Step 1 uses sigma > bmin ("interior A has h >= sigma > bmin") to bound a
   chain with two interior A's and one T by 2 + sigma + 2 bmin.  This hypothesis is NOT listed.
   EXACT WITNESS: delta = 2 deg, b = 3 deg, sigma = 47/50 (<= 1/w(2deg) = 0.96685), bmin =
   1903/2000 (<= 1/w(3deg) = 0.95151): (C1), (C4'), room > 1/2 and the window (0.8556, 0.94)
   all hold, yet 2 sigma + bmin = 2.8315 < sigma + 2 bmin = 2.8430, so the written Step-1 bound
   is invalid there.  Impact: NONE on any certified instance (sigma - bmin >= 0.093 in all five)
   and none on the conclusion anywhere (for b <= 7.45 deg FC1 universal already excludes; for
   b >= 4 deg, 5 sigma > L0 forces sigma > 0.935 > 1/w(b) >= bmin, so the omission can only bite
   inside FC1's range).  REPAIR (one line): add the hypothesis "sigma >= bmin" to Theorem F1 (or
   take sigma = 1/w(delta)_lo, bmin = 1/w(b)_lo with enclosures tight enough that sigma > bmin).

## Minor notes (no impact on claims)
- REG text says "4 A-T at ((1+b)/2, 0.061)"; exactly: 2 pairs at |dy| = 0.0610 and 2 at
  |dy| = 0.0477 (rows r=0,1 of columns 0-1 and 3-4).  Count 21 is right.
- regression_fc4_twoframe.py: the rejection clause `not axis_ok` compares against h = (1+bT)/2 with
  bT an UPPER bound of 1/w, so it is not a certain rejection in general; it never triggers on this
  witness (all A-T |dx| >= h exactly), so the 21 stands (my replay used h_lo and got 21).
- BOTTLENECK item 4 ("PROVED (structural facts)"): the argument for omega(G_x) <= 4 in the pure
  common-tilt band +-[7.86, 8] deg is right in substance (top/bottom vertex x-difference
  l (cos b - sin b) = 3.02; each extreme clique member within l w - 4 <= 0.0052 of its vertex,
  horizontal section there <= 0.0052 cot 8 deg = 0.037; 3.02 - 0.074 > 1), but the printed
  "within (l w - 4)/2 <= 0.004 of R's bottom and top vertices" is imprecise (the two distances
  SUM to <= l w - 4; individually each is <= 0.0052).  These notes carry no certificate and use
  rounded constants; they should be labelled COMPUTED / informal rather than PROVED (R9).
- The script's `max_b_deg` prints identical 5-digit values for "certified up to" and "fails at"
  (bracket width 2^-30 deg); the lower endpoint is the certified one.  Fine.
- Theorem monotonicity in L is stated via a separate remark; in fact the proof runs verbatim with
  L0-constants for every L <= L0 (no extra lemma needed).

## Error-catalogue hunt
No tenth instance in family-F's certified outputs: success is decided by booleans (ok == expect),
exit codes are meaningful, decisions are Fraction-only with outward enclosures, endpoints are
handled by the defined genericity, no substring detection, no solver.  The sigma >= bmin omission
is a statement-hygiene gap of the same family as the audited "statement repair" in the two-angle
exclusion, not a computational error.

## VERDICT
SOUND: Theorem F1 for all five certified (delta, b) instances, its universal corollary (>= 4
squares with |t| > 1/64 rad when all tilts lie in [-8, 8] deg and L <= L0), the thresholds
8.289282 / 8.141671 / 8.031708 deg (certified rational endpoints), and the FC4 regression
(190/190; 21 two-frame rejections).  One exact statement repair for the general parametric form:
add "sigma >= bmin".  Global bound 4.5625: unchanged, as family-F states.

## Files (this directory)
my_kernel.py (own enclosures), replay_F1.py/.out, replay_regression.py/.out,
check_chord_formula.py/.out, probe_box_relaxation.py/.out, probe_statement_gap.py/.out.
