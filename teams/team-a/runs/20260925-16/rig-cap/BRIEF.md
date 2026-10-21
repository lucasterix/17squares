# Brief: rig-cap (A-20260925-028 revision 1, lens 3: the deficient-cap lemma, the six-square obstruction and no double charging, items 3-5)

You are a NON-AUTHOR.
- Source: `git show 2a892cb:research/master/boundary-transfer-admission-20260925/ALIGNMENT_SECTION.tex`, section "Candidate accounting lemma after cancellation of deficient caps" (lem:capangle and the six-square proposition), together with BOUNDARY_APEX_SECTION.tex (admitted thm:apex) and TEAM_A_NEXT.md.
- **Budget:** finish within 20 elapsed minutes. At most ONE small exact process (<= 30 CPU-s), only after your written analysis. Do not open check_alignment.py first.

Give PROVED / REPAIRABLE / FAILED, each with your own derivation:
1. **lem:capangle.**
   - Every deficient boundary cap (squared short sides a, b in [1,2], squared boundary side c > 2, area < 1/2) has an obtuse angle opposite the boundary edge.
   - Check the Heron monotonicity on [2, a+b] and the endpoint cases.
2. **Preservation for n >= 5.**
   - Every interior centre belongs to a triangle that is not a deficient boundary cap.
   - Check boundary cycles (including collinear boundary centres), the degree-three implication, and the small-n exceptions (why n >= 5?).
3. **Elementary consequence: b <= 14 for n = 17 at L <= V, hence at least three preserved interior centres.**
   - Derive b <= 14 yourself: centres in [1/2, L-1/2]^2, consecutive boundary centres at distance >= 1, perimeter <= 4(L-1).
   - This is NOT a claim that their frames differ; check that it is not misstated.
4. **The six-square residual-disconnection control, verified independently and exactly** (your own code, not the author's):
   - axis-parallel squares at p0 = (-3,-3/20), p1 = (-1,-1/10), p2 = (0,0), p3 = (1,0), p4 = (2,1/10), p5 = (4,3/20);
   - disjointness, and containment after translation (7/2, 13/20) in [0,8]^2;
   - the boundary cycle (0,1,3,5,4,2) including collinear centres;
   - that the stated triangulation is Delaunay (exact in-circle);
   - which caps are deficient, and that deleting them leaves two nonempty components with disjoint vertex sets.
   The container is 8. Do NOT misstate it as a 17-square or near-U counterexample. Aligned frames alone do not imply E = 0.
5. **No double charging.** Confirm that E_T spent in boundary cancellation (S2-i: E_T + B_e = area(T) - 1/2) is not charged again in any later use of E. Check that G_rem is NOT assumed connected anywhere (Team B studies connectivity).

Give exact counterexamples where you can. End with a relevance section.
