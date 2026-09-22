# Theorem F1 — at most three squares tilted beyond delta (Family F, r3_20260922)

Status: PROVED (elementary; two pages) + COMPUTED_RIGOROUS constants (certificate_F1_three_tilted.py,
Fraction only, 8/8 checks incl. 3 negative controls).  Nothing here changes the certified global
bound s_17 >= 4.5625.  L0 := 11689/2500.  w(t) = |cos t| + |sin t|, tilts modulo quarter turns
with representatives in [-45, 45] deg; all trigonometric quantities below are for |t|.

## Statement
Let 0 <= delta < b <= 45 deg, L <= L0, and let Q_1..Q_17 be an admissible packing in [0,L]^2 in
which at most three squares have |t_i| > delta and every square has |t_i| <= b.  Put
  sigma := a rational lower bound of 1/w(delta),   bmin := a rational lower bound of 1/w(b),
  room := L0 - 4 sigma,   z := w(b)/2 - room * sin b cos b  (evaluated with outward enclosures).
If
  (C1)  2 + sigma + 2 bmin > L0,
  (C4') 5 sigma > L0  and room > 1/2,
  (C5)  the open interval  ( max(L0-1-3sigma, max_k [pmax_{k+1} - z - k sigma]),
                              min(sigma,        min_k [pmin_{k+1} + z - k sigma]) )   (k = 1,2,3)
        is non-empty, where pmin_{2,3,4} = 1 + (1,3,5) bmin/2 and pmax_{2,3,4} = L0-1-(5,3,1) bmin/2,
then no such packing exists.
Certified instances (certificate_F1_three_tilted.out):
  delta = 0        : b = 8 deg (window width 9.5e-3);  threshold 8.289 deg
  delta = 1/2 deg  : b = 8 deg, 8.1 deg;               threshold 8.141 deg
  delta = 1/64 rad : b = 7.46 deg, 8 deg;              threshold 8.031 deg
Negative controls (must fail, do fail): (1/2 deg, 8.4 deg), (1/64 rad, 8.2 deg), (3 deg, 8 deg).

Corollary (universal form).  Every admissible 17-packing with L <= L0 whose tilts all lie in
[-8 deg, 8 deg] has at least FOUR squares with |t| > 1/64 rad (and at least four with |t| > 1/2 deg).
This sharpens FC1's count-restricted corollary at m = 3 (FC1: at most three tilted beyond delta
forces some tilt > 7.45 deg; F1: > 8.03 deg for delta = 1/64 rad, > 8.14 deg for delta = 1/2 deg).
It is the first exclusion of a mixed domain reaching past 7.46 deg with tilt 0 present; it is
count-restricted (m <= 3), so it does NOT exclude the unrestricted domain [-delta,delta] u +-[7.46,8].

## Proof
Conventions (R4/R6): boxes are closed, their coordinate projections are OPEN intervals; a line
"meets" a square when it meets its interior, and the chord is the open segment of the line inside
the interior; chords of two squares with disjoint interiors are disjoint open intervals.  "Generic"
below means: the finitely many phases c at which some box endpoint lies exactly on a line are
excluded (the admissible set of c is a non-empty open interval, so a generic c exists).

Step 0 (FC1, audited).  Let B_i be the inscribed axis box of Q_i (side 1/w(t_i)).  The x-overlap
graph of the open x-projections of the B_i is an interval graph, so chi = omega; since 17 > 4*4,
either omega >= 5 (five boxes pairwise x-overlapping, hence pairwise y-separated: a y-chain of
five) or a colour class has >= 5 members (an x-chain of five).  Either way a 5-chain exists,
say in direction e (the "chain direction"), with e' the perpendicular direction, and the chain
inequality holds: sum of interior box sides + end costs (w+1/w)/2 >= 1 each  <=  L <= L0.

Step 1 (types).  Call a square A if |t| <= delta and T otherwise (|t| <= b).  The box side of an A
is >= 1/w(delta) >= sigma; of a T is >= 1/w(b) >= bmin; sigma > bmin.  A 5-chain with at most two
T's among its interior members costs >= 2 + sigma + 2 bmin > L0 by (C1) (also when a T sits at an
end: the end costs >= 1 and the interior then has <= 2 T's).  Hence the 5-chain is A T T T A with
the three T's — all the T's of the packing — in its interior (in particular exactly three T's
exist; with fewer, no 5-chain exists at all and Step 0 already gives the contradiction).

Step 2 (pinning).  Order the chain by the e-coordinate p_1 < ... < p_5.  p_1 >= w(t_1)/2,
p_2 - p_1 >= (1/w(t_1) + 1/w(t_2))/2, so p_2 >= (w(t_1)+1/w(t_1))/2 + bmin/2 >= 1 + bmin/2 (AM-GM);
likewise p_3 >= 1 + 3bmin/2, p_4 >= 1 + 5bmin/2, and from the other end p_4 <= L-1-bmin/2,
p_3 <= L-1-3bmin/2, p_2 <= L-1-5bmin/2.  (Only lower bounds on box sides are used, so bmin is a
valid stand-in.)  These are the ranges [pmin_k, pmax_k].

Step 3 (zone).  Let Q have tilt t, |t| <= b, and let a line perpendicular to e pass at distance u
from its centre (distance measured along e).  Its chord in Q is 1/cos t for u <= (cos t - sin t)/2
and (w(t)/2 - u)/(sin t cos t) for (cos t - sin t)/2 <= u <= w(t)/2 (the square's e-extent is w(t),
its tip is a right angle whose sides make angles t and 90-t with the line).  Put
z(t) := w(t)/2 - room sin t cos t.  Then z(t) >= (cos t - sin t)/2 (difference sin t (1 - room cos t)
>= 0), and for every u < z(t) the chord exceeds room (on the flat part 1/cos t >= 1 > room, on
the tip part (w/2-u)/(sin t cos t) > (w/2 - z)/(sin t cos t) = room).  d z/dt = (cos t - sin t)
(1/2 - room w(t)) < 0 for room > 1/2, so z(t) >= z(b) =: z for all |t| <= b.

Step 4 (lines).  Let c be generic with L0 - 1 - 3 sigma < c < sigma and put q_k = c + k sigma,
k = 0..3 (lines perpendicular to e).  Every A-box (side h >= sigma, contained in [0,L]^2, with
e-extent (p - h/2, p + h/2) satisfying p - h/2 >= 0, p + h/2 <= L0, p - h/2 <= L0 - (w+1/w)/2
<= L0 - 1 and p + h/2 >= 1) contains some q_k with 0 <= k <= 3: it contains a member of the
family c + Z sigma because its length h >= sigma; a member with k <= -1 is <= c - sigma < 0, below
the box; and if all members it contains had k >= 4, the largest member below the box would be
some q_j with j >= 3, giving q_3 <= q_j <= p - h/2 <= L0 - 1 < q_3, a contradiction.
On a fixed line, the A-boxes it meets have disjoint open chords of length >= sigma inside (0, L),
so at most 4 of them (5 sigma > L0, (C4')); if the line also meets a T in a chord > room then
n sigma + room < L0 forces n <= 3.

Step 5 (the three T's are met in long chords).  By (C5) the window for c is non-empty and for
k = 1, 2, 3 the line q_k is at distance < z from p_{k+1} whatever the T's exact positions in their
ranges; by Step 3 its chord in T_k exceeds room.  So lines 1, 2, 3 each meet at most 3 A-boxes,
line 0 at most 4.

Step 6 (count).  The at least 14 A-boxes are each met by at least one of the four lines, so
14 <= n_0 + n_1 + n_2 + n_3 <= 4 + 3 + 3 + 3 = 13.  Contradiction.

Monotonicity in L: replacing L0 by L < L0 tightens the chain and pinning upper bounds, enlarges
the zones (room decreases) and relaxes the covering condition; so the certificate at L0 covers
all L <= L0.  QED.

## What F1 does and does not see
F1 sees the single most-lost piece of FC4 information — a T in the interior of a tight 5-chain
is met by a transversal line with a chord > room, whereas its axis box would only contribute
1/w(t) — but only through the three T's pinned by the 5-chain.  Unpinned T's are invisible to it,
which is why it stops at m = 3 (with m = 4 the count 13 = 4+3+3+3 is exactly attained and a
fourth T can hide as two tip-chords on consecutive lines; see REPORT.md).
