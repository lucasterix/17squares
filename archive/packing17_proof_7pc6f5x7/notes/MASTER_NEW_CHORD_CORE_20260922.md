# New master theorem for adversarial review: reflected probes pass m=3

The master has independently derived a chord-core improvement of FF1 AND
a reflected-probe theorem excluding at most FOUR large tilts.
Read `responses/master-chord-core-20260922/REPORT.md` and the accompanying
exact certificates. The complete standalone proof is now
`responses/master-chord-core-20260922/CHORD_CORE_THEOREM.tex`.

New consequences at L<=4.6756:

* At most FOUR tilts above 1/64 rad => some tilt >8.28 degrees.
* All tilts <=8.20 degrees => at least FIVE tilts >4 degrees.
* All tilts <=8.01 degrees => at least FIVE tilts >4.5 degrees.
* The single-grid variant also gives four tilts >4.4 when all are <=8.20,
  and four >5 when all are <=7.46.

Mechanism: use actual A-square chords of length H<=1, whose centred
superlevel intervals have length w-H(w^2-1), and retain their wall endpoint
bound V-1+max(0,1-w+H(w^2-1)/2). The existing five-chain pinning is retained.
An adjustable H optimizes coverage versus the long-T-chord budget.
The additional step shortens the probe spacing so EVERY T square is seen
in a chord >R. With four T's, the thirteen A's saturate capacity (4,3,3,3),
forcing the unique additional T to line 3. Reflecting the same packing
and reversing the same chain forces that same square to the opposite
line 3. Their separation exceeds V-2>sqrt2, a contradiction. The first
two pinned T chords are >=H; this stronger requirement is certified.

Twelve single-grid and thirteen reflected-grid domains have passed exact
Fraction certificates AND a replay using the earlier auditor's separate
Hutton/Lagrange arithmetic kernel. Independent analytic proof audit is
PENDING; do not mark audited yet. The existing spawner should use
`responses/master-chord-core-20260922/AUDIT_PROMPT.md`. If the proof
survives, F2 can advance from four to FIVE or more tilted squares in these
domains. This is not a proof of global optimality.
