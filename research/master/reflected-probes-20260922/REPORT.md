# Master original research: chord cores and reflection exclude FOUR tilted squares

22 September 2026. Own work, no agents spawned, no external sources.
Status: TWO complete analytic proofs written in CHORD_CORE_THEOREM.tex;
25 exact domain certificates PASS, also replayed with a second arithmetic
kernel. Independent adversarial proof audit is PENDING. The stronger new
result uses reflected probes to pass the former m=3 counting bottleneck.

## New conclusions

For a 17-packing in side L<=V=11689/2500:

* At most FOUR tilts above 1/64 radian forces a tilt ABOVE **8.28 degrees**.
* If all tilts are at most **8.20 degrees**, at least FIVE are greater than
  **4 degrees**.
* If all tilts are at most **8.01 degrees**, at least FIVE are greater than
  **4.5 degrees**.

The preceding single-grid improvement additionally proves these domains:

* At most three tilts above 1/64 radian forces a tilt ABOVE **8.28 degrees**
  (the existing FF1 cutoff was 8.03).
* If all tilts are at most **8.20 degrees**, at least FOUR are greater than
  **4.4 degrees** (FF1 previously only forced four above 1/64 radian for
  the smaller all-tilts-at-most-8-degree domain).
* The parameterized theorem also gives exclusions for at most three
  tilts above 4.5 degrees with all tilts <=8.14 degrees, and above
  5 degrees with all tilts <=7.46 degrees. See the full certificate table.

These are restricted orientation-domain exclusions, not a larger
unrestricted lower bound. G remains unresolved. Do not promote these
claims to independently audited until the spawner has obtained a review.

## The decisive additional mechanism: visibility and reflection (RP4)

Use spacing S SHORTER than the full A-core length, so it is also at most
the length of every T square's chord-superlevel interval {chord>R}.
Thus EVERY T square has a chord >R on at least one of the four probes.
Arrange that the first two pinned T chords have length >=H, and the
third pinned T chord is >R. This is possible in all thirteen RP4 domains.

With four T's there are thirteen A's and a unique extra T square Q*,
in addition to the three interior members of the five-chain. No assumption
that the chain endpoints are A is used. The A-capacities are (4,3,3,3).
If Q* has a chord >R on line 0, capacity drops to (3,3,3,3). If it has one
on line 1 or 2, the pinned chord >=H makes that line's A-capacity at most
2, since 3H+H+R=V. Either event leaves only twelve slots for thirteen A's.
Consequently Q* must have its long chord on line 3.

Reflect THE SAME PACKING in coordinate V/2 and reverse THE SAME CHAIN.
Its three interior members and hence Q* do not change identity. The same
argument forces Q* to meet the reflected line 3 as well. These two lines
are farther apart than V-2>sqrt2, whereas a unit square's coordinate width
is at most sqrt2. Contradiction.

This bypasses the old m=4 equality 13=4+3+3+3 by enforcing simultaneous
saturation in two grids. It does not use a conjectured universal phase
barrier, local packing optimality, a numerical search, or SC1.

## Mechanism: use actual long chords of the A-squares

Let A mean tilt<=delta, T mean delta<tilt<=beta, with at most three T's.
Choose a required A-chord length H<=1 (a new optimization variable).
An A square of width w has a centred interval of line positions of length

    ell_H(w)=w-H(w^2-1)

on which its interior chords have length at least H. Its left endpoint
is at most V-1+E, where

    E=max(0,1-w(delta)+(H/2)(w(delta)^2-1)).

This endpoint bound retains the square's true wall inset. Simply using a
fixed core length and the common wall inset loses too much information.

The five-chain argument still uses the inscribed boxes to pin three T's
in an A-T-T-T-A chain. The four transversal lines now count A-chords of
length H, not their box sides. Put R=V-4H and
Z=(w(beta)-R(w(beta)^2-1))/2. A pinned T within distance Z of a line
has chord greater than R and reduces that line's A-capacity to three.
Fourteen A-squares then require 14<=4+3+3+3, a contradiction.

## Explicit sufficient criterion

Write a=1/w(delta), b=1/w(beta), S=ell_H(w(delta)), and E,R,Z as above.
The following conditions suffice (conservative rational lower bounds for
a,b,S,Z and an upper bound for E may be substituted):

    0<H<=1, 5H>V, a>=b, 2+a+2b>V,
    1/2<S<=1, S>=b,
    4S>V-1+E,
    2+(5/2)b+Z>V+E.

The last two conditions imply the entire open phase window is nonempty;
the other two pairwise endpoint comparisons follow using V>4 and S<=1.
For H=1 the last condition becomes the polynomial inequality

    5+w(beta)^2-(V+2E)w(beta)-(V-4)w(beta)^3>0.

Increasing H improves this last condition and worsens the covering
condition. This explains why H=1 is best through delta about 4.4 degrees,
and slightly smaller H gives the new domains at delta=4.5,...,5 degrees.
This is optimization of this specific template, not a cap on all proofs.

## Exact certificates

`certify_chord_core.py` uses only Fraction arithmetic and imports no worker
code. Machin/Taylor enclosures are rounded outwards; displayed constants
are conservative nine-digit rationals. `chord_core_certificate.json`
contains twelve single-grid domains and three rejected controls.
`certify_four_tilted.py` and `four_tilted_certificate.json` add thirteen
reflected-grid domains. Their spacing/phase feasibility is a rational
linear-inequality calculation, not a numerical optimizer. Two failing
parameter controls and the original oversized-spacing choice are checked.

`replay_with_independent_kernel.py` checks ALL 25 domains using the earlier
independent auditor's Hutton/Lagrange trigonometric kernel, instead of the
producer's Machin/alternating-series kernel. It also checks 350 rational
edge-intersection/chord identities and the capacity arithmetic. All PASS;
results in `independent_replay.json`. This was executed by the master and
is expressly not represented as a separate agent's analytic proof audit.

Full continuum coverage follows from the analytic proof, not an angle mesh.

## Request to the existing spawner

Use AUDIT_PROMPT.md for the bounded independent audit. In particular,
challenge the shorter-spacing visibility, the same identity of Q* under
reflection, both possible types of chain endpoints, OPEN chords, and every
strict inequality. If RP4 survives, family F2 can move to FIVE or more
large tilts and use the saturation conditions left by these two grids.
The fifteen-core complement and global optimality remain unresolved.
