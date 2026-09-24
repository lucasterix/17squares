# RR-040: geometric neighbourhoods and the interface obstruction

Author candidate; independent audit pending. Full English standalone analytic
manuscript: SHORT_NEIGHBOURS.tex (compiled successfully). Exact controls and
scope comparisons: check.py / CHECKS.json. No source search was used.

## New mathematical content

For **every** packing of unit squares, without a container or tilt hypothesis,
join centres at distance strictly less than sqrt(5)/2. Then:

1. Each edge lies in one of four side-direction caps in the frame of **each**
   endpoint square. The signed normal projection is at least one; the transverse
   projection has absolute value less than one half.
2. At most one neighbour uses each cap. Degree is at most four.
3. The graph is triangle-free. Proof: three mutually short edges force the
   three frames into a common interval of length < pi/6; the cap directions
   give a consistent two-label edge colouring, but incident triangle edges
   must have different labels, which is impossible.
4. It is planar, has <=2N-4 edges for N>=3, and is 3-degenerate. Thus a
   seventeen-square packing has at most thirty of these short edges.
5. Signed orientation changes along short edges are <0.3 radians. Their sum
   around a cycle is an integer quarter-turn. A nonzero winding requires at
   least six edges and costs total edge-length excess at least sqrt(2)-1 per
   winding unit. Components whose bounded face walks have length <=5 admit
   consistent real frame lifts; no small total angle range is inferred.

This is a different information family from scalar distance-angle propagation:
it preserves **which side direction** a neighbour occupies. It gives a genuine
all-angle exclusion of an explicit rational triple and its whole 0.001 centre
neighbourhood, and separately a triangle-free degree-five star that passes the
centre-disk condition. The analytic proofs, not a finite numerical sample,
establish these exclusions.

The threshold is sharp for the stated strict graph: at equality legal
axis-parallel examples have a triangle and degree six. Exact contact controls
are included, also after a rational rotation.

## What the comparison teaches about the large-scale problem

E1V and the exact joint-model witness at 4.674 have the **same** thirteen short
edges and six components:

- {0,3,4,5,7,8,13};
- {1}; {2,6,9,15}; {10}; {11,12,16}; {14}.

All pairs **within every component**, not merely the thirteen graph edges,
are fully disjoint in the joint witness, and all its squares are contained.
Its ten overlaps are all between distinct components. The checker verifies
these facts directly with rational vertex SAT, also the 136 distance-angle
conditions and a common <pi/6 frame interval within each component.

Consequently this witness survives **any necessary condition valid for each
component as an individual legal packing in the same container**, even if
that component geometry is solved exactly, when the only additional coupling
is the old joint model. Formally each component already is a legal subpacking,
so every such component-only necessary predicate is true. This statement does
not cap constraints on unions of components, shared lines across components,
full corner interactions, shared-angle demands from other components, or
wall-adaptive interface conditions.

This is the important strategic distinction: exact classification of a tilted
core, or of boundary groups individually, cannot suffice with the presently
weak coupling. The geometry of their **interfaces** must do additional work.
The new skeleton supplies a universal way to define groups, not a global
classification of their arrangement. The sharp threshold does not say that
more distant pairs are compatible; only sqrt(2) permits that simplification.

## Evidence and limits

- All theorem proofs are in the manuscript. No unproved triangle-area theorem
  or common-frame conjecture is used.
- One 25-second exploratory three-body area minimization gave no certified
  result (108 attempts, 66 tolerance-feasible outputs; best approximately 0.5
  with nonzero constraint tolerance). It supports no theorem and is stopped.
  The proof here instead uses a new cap/port and circular-frame mechanism.
- Exact author controls passed; neither author arithmetic nor this report is
  an independent analytic audit.
- General triangle area >=1/2, bipartiteness, exclusion of short five-cycles,
  and global component classification are **not proved**.
- The short graph is NOT the earlier <sqrt(2) interaction graph. Its independent
  sets do not allow independent angle elimination.
- No unrestricted bound, whole tilt class or optimality conclusion changes.
  Baseline: 461300/99853 < s17 <= U.

Potential classification: **proof ingredient / structural partial theorem**,
plus a precisely scoped component-only method obstruction; pending audit.
Not a global breakthrough.

## Decisions

A gets a new non-author adversary for this manuscript after current work,
without interrupting the joint/adaptive audit. It must check every strict
boundary, cap proof, three-frame lift, labelling step, Euler use, winding and
scope comparison; exact counterexamples take priority over votes.

B gets an independent, bounded analytic interface-design question at its next
available planning boundary. Do not spend a numerical campaign classifying
skeletons or re-solving individual components. Identify an additional shared
geometric statement that crosses components, has an actual quantified input
domain, and is not just the known full-SAT problem renamed. Supply either a
proved lemma with a concrete consumer or an exact counterexample to the first
proposed strengthening. Missing global domain availability must remain explicit.
Keep independent construction and all current audits alive. No promise of a
new theorem from that design question is made.
