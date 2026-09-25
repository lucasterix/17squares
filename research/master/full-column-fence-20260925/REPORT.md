# A proved-availability mechanism proposed for the near-axis regimes

Master author checkpoint, 25 September 2026; **independent audit pending**.
Baseline: 712d8a27db093b0a0297372a114c54e3363eb4c8.
New mathematical claim: FULL-COLUMN-FENCE. Review RR-20260925-061.
No global bound changes: 461300/99853 < s17 <= U.

## Exact proposed result

The standalone English proof FULL_COLUMN_FENCE.tex combines four steps:

1. **Short-gap uniqueness is stronger than previously used.** For two
   positive-size rectangles ending at one edge, a gap of height <=1 admits
   at most one avoiding unit-square centre in its adjacent open half-unit
   strip. This uses only the two incircles and the two inner corners, not
   a finite orientation sample. The earlier collective theorem only needed
   uniqueness for gaps <sqrt(3)/2; this new derivation covers <=1.
2. **Include the ends of the stack.** For vertically ordered common-edge
   rectangles, let B be container height minus the sum of their heights.
   If B<1, each internal intruder uses a distinct gap of length >sqrt(2)-1;
   there is at most one external intruder, and its end gap has length >1/2.
   Thus t(sqrt(2)-1)+e/2<B whenever t+e>0, with e<=1. At most two centres
   occur in the entire open adjacent strip. At B<=2sqrt(2)-2, at most one.
   This includes the previously untreated space above and below the stack.
3. **The required stack is available.** For A disjoint open axis cores of
   side s, with qs<=V<(q+1)s, each generic phase supplies q columns of at
   most q core probes each. At least A-q(q-1) columns are full. Each full
   column cuts q actual cores, so positive-width rectangles with a common
   edge exist there without a centre-box contraction or a geometric guess.
4. **Project consequence.** At V=11689/2500, s=3937/4000 and at least 13
   unsigned tilts <=1/64 rad, every generic phase supplies at least one
   full four-core column. Each adjacent half-unit strip has at most one
   centre other than its four owners, over the FULL container height.
   With 14/15/16 near-axis squares there are at least 2/3/4 full columns.
   Interchanging coordinates gives full rows as well. Other angles are free.

All strips are open in their transverse coordinate: 0<distance<1/2. No
centre on the line or at distance exactly 1/2 is silently included. The
four owners are excluded from the strip count because a square is not
required to avoid its own core. Both details are essential for consumers.

The argument is not specific to 17. For example, at N=11, V=39/10 and the
same s/tilt threshold, A>=7 supplies a full three-core column and at most
two other centres in each adjacent half-unit strip. This is a conditional
structural theorem; it asserts neither an optimal value nor a complete
description of eleven-square packings.

## Why this differs from the previous notch work

The original theorem assumed suitable forced rectangles. Here full columns
provide them in the entire A>=13 regime. This fills one specific
availability premise and reaches C13 with exceptional angles above 13.5
or 17 degrees as well. It uses the actual near-axis cores with their
unknown locations; it does not require narrow numerical boxes for them.

However, the result remains a necessary constraint. It has not yet closed
a new C13 or C14 residual domain, and the UNION of already admitted scopes
has not gained a demonstrated excluded domain. In particular, A=10 (the
seven-exceptional regime of the known construction) does not force a full
column by this count. The new result does not bridge O6/O7 globally.

The claim should be classified as **candidate proof ingredient with a
specific availability theorem**, pending audit. It is not a global breakthrough.
Its potential use is to couple the full-column owners to centres of other
squares before expensive angle subdivision. Merely deriving it inside an
exact model already retaining all squares would not change that model's
exact feasible set; a practical gain still needs a named consumer.

## Exact controls and scope limits

check.py uses Fraction arithmetic and the complete separating-axis test.
It verifies three actual packings, not just relaxed model witnesses:

- Five unit squares at L=97/25: three axis-parallel owners with two further
  squares of rational frame (119/169,120/169) in the same half-unit strip.
  The unused height is B=22/25<1, and all pair SAT margins are positive,
  with minimum 21/16900. This refutes extending the one-centre conclusion
  to every B<1; the two-centre conclusion can be attained.
- Five unit squares at V: four unit-square owners and one further square
  in the strip; the one-centre bound can be attained, with contacts allowed.
- The sixteen-square axis grid at V: a nonempty control with all four
  predicted full columns, with owners tracked explicitly.

These are exact finite controls for the general proof, not a proof of it
by finite verification and not new 17-square packings. The LaTeX compiles
offline with cached resources. No optimizer or discovery campaign was run.

## C13 computational integration running separately

The complete unchanged xc_cert.py and xc_trig.py at
07ea2cd881be8f42f1e3bce3b8b59029f5c4753e were read, together with the complete
original independent derivations of P3/FOLD/HM/SIDE, the extension audit and
the driver/ledger. Floats only propose witnesses; all accepted deletions
are verified by Fractions. Subdivision covers the closed parent, and
discarded site tuples remain impossible in descendants.

The first fresh root (2) closed with exactly the recorded 56,595 nodes.
The initial 45-second checkpoint had 14,058 visited nodes and 13 live
frontier nodes, satisfying the binary-tree invariant; it did not report
closure. The full eight-root admission replay is now running with the
UNMODIFIED independent kernel, at most two processes and a 4500-second
controller wall cap. All output files started absent, except root 2's
self-generated first checkpoint. No producer output is used as a resume.
This is an admission replay of the exact delivered 13.5-degree claim, not
a new 14-degree search. C13-T135 remains pending until all roots and the
complete evidence chain have been reconciled. A closed root alone is not
the full result. Runtime artifacts are held outside team checkouts.

## Incoming team receipts

Team A 09b01cc798c8abd1772b1c11a0fd566f2b72e7ae confirms A28 intake and
the existing MULTI-NOTCH audit/application launch. It has withdrawn the
overbroad NX converse in a separate erratum; no new mathematical result.
Team B 3f32fbe0e0a20118333fbff149b954c37b84ddca confirms B23 intake.
Its stage-1 mechanism was already recorded before the update; the new
instructions were added only to stage 2. No new interface verdict yet.

## Next bounded decision

Team A receives a separate non-author audit of FULL-COLUMN-FENCE, preserving
the running MULTI-NOTCH work. Audit the incircle inequality, external-gap
accounting, owner exclusion, equality conventions, full-column count and
all-angle scope. Then assess one already available unresolved domain or
state the precise missing interface. No new tiling, projection census,
contraction, XR1B-78 or 14-degree/TLS campaign follows from this candidate.
Team B keeps its independent mechanism and receives this for stage-2
comparison only. Master continues the already running C13 admission.
