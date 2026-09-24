# Brief: sn-audit (queue A-20260924-016 revision 1: non-author audit of the universal short-neighbour skeleton)

You are NOT an author. Object: `research/master/short-neighbour-20260924/` at main a47d209. Files: SHORT_NEIGHBOURS.tex
(compiled PDF also present), REPORT.md, TEAM_A_NEXT.md, check.py, CHECKS.json, MANIFEST.json. Read the proof itself
and do not accept its author's conclusions. Author computations do not count as audit. Use your own exact code
(Fraction, and exact algebraic numbers where needed); you may read check.py but must not import it.

Claims to check (the theorem: for EVERY packing of unit squares, with no container and no tilt hypothesis, join
centres at distance strictly less than sqrt(5)/2):
1. **Caps.** Quantifiers: no container, all orientations. Disk distance. Each edge lies in one of four side-direction
   caps in the frame of EACH endpoint: signed normal projection >= 1 and |transverse| < 1/2. Check the strict cap
   diameter.
2. **Degree.** At most one neighbour per cap, so the degree is <= 4.
3. **Triangle-free.** Three mutually short edges force the three frames into a common interval of length < pi/6
   (check the argument for three circular frames in one interval). The edge labels form a consistent two-label
   colouring, and incident triangle edges need different labels, which is a contradiction.
4. **Planarity and counting.** Planarity and Euler: at most 2N-4 edges for N >= 3, including bridges and disconnected
   graphs; 3-degeneracy; at most 30 short edges for N = 17.
5. **Orientation.** Signed orientation changes along short edges are < 0.3 rad. Their sum around a cycle is an integer
   quarter-turn. Nonzero winding needs >= 6 edges and costs a total edge-length excess >= sqrt(2) - 1 per unit.
   Face lifting: components whose bounded face walks have length <= 5 admit consistent real frame lifts.
6. **Sharpness and contact controls.** At equality, legal axis-parallel examples have a triangle and degree 6. Check
   the exact contact controls, including after rational rotation.
7. **Exact controls** (recompute them yourself):
   - the explicit rational triple, and the all-angle exclusion of its 0.001 centre neighbourhood;
   - the triangle-free degree-5 star that passes the centre-disk condition;
   - E1V and the joint witness (JOINT-CEILING): the same 13 short edges and six components
     {0,3,4,5,7,8,13}, {1}, {2,6,9,15}, {10}, {11,12,16}, {14};
   - every pair within a component is fully disjoint in the joint witness, and all 10 overlaps are between components.
8. **Scope.** No general triangle-area, bipartite, independent-angle elimination or global coverage claim is licensed.
   Check that the text claims none.

For each item give a verdict SOUND / REPAIRABLE / FAILED / UNVERIFIED with your derivation. For any load-bearing
objection, give a derivation or an exact counterexample and keep it open until it is resolved. Do NOT run a numerical
area minimisation or a skeleton census. At most 2 processes. Bounds: 461300/99853 < s_17 <= U.
