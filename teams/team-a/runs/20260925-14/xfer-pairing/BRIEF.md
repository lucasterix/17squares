# Brief: xfer-pairing (A-20260925-027 revision 1, lens 3 of 3: Euler identity, E/I/B signs, the four-square control, relevance)

You are a NON-AUTHOR. The object is `git show 9f56007:research/master/delaunay-transfer-20260925/BOUNDARY_TRANSFER.tex`, thm:transfer and "Exact controls and the unresolved optimality question", together with REPORT.md and TEAM_A_NEXT.md. You may treat lem:clip, prop:localq and lem:del as given; separate workers audit them.
**Budget:** finish within 18 elapsed minutes. At most ONE exact process, <= 30 CPU-s. Do NOT import or run the author's check_transfer.py until your own control is done. After that you may compare.

For each item give PROVED / REPAIRABLE / FAILED, with your own derivation:
1. **thm:transfer identity:** area(K) = n - b/2 - 1 + E + I + B.
   - Euler: f = 2n - b - 2 triangles, with b counting ALL boundary centres.
   - Precise definitions of E (sum of q(T) - 1/2 >= 0), I (interior-edge pairs >= 0) and B (boundary edges, no fixed sign).
   - Check that summing area(T) = q(T) + sum_e p(T,e) over all triangles regroups exactly into these terms, with no edge counted twice and no edge lost.
2. **Signs:** E >= 0 and I >= 0 (given the other lenses). B has no fixed sign; give an exact example with B < 0, or explain why the author says so.
   - If all consecutive boundary centres are at distance <= sqrt2, then B = 0, which recovers n <= area(K) + b/2 + 1 WITHOUT any interior-edge premise.
   - Check that area(K) <= (L-1)^2 still applies. The wall-frame theorem and the boundary-edge penalty are OUT OF SCOPE (Team B audits them).
3. **Four-square control, fresh and exact, without trusting the author checker.** Axis-parallel unit squares at centres (0,0), (1,-1/10), (6/5,6/5), (-1/10,1). Verify:
   - non-overlap (axis-parallel interiors disjoint) and containment after translation in some square container;
   - all four hull edges <= sqrt2 and BOTH diagonals > sqrt2, so there is no all-short triangulation;
   - the Delaunay triangulation (empty circumdisks, exact);
   - triangle areas 99/200 < 1/2 and 33/40;
   - hull area 33/25;
   - E = 1271/4125, I = 49/4125 and B = 0, and that the identity holds exactly.
4. **Relevance, precisely.**
   - Which old global premise is removed? The all-short triangulation (M1) is removed when consecutive boundary edges are <= sqrt2.
   - Which boundary problem survives? Long boundary edges, B < 0, and b (M2).
   - No scalar-bound claim and no k=7 inference.
   - What does E1 imply qualitatively for the surviving premise? No census.

End with a relevance section: validity stage, exact gain against ACCEPTED scopes (23099/5000 < s_17 <= U), remaining gap, and proposed decision.
