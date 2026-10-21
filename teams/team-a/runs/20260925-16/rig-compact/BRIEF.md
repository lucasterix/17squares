# Brief: rig-compact (A-20260925-028 revision 1, lens 2: E = 0 propagation and the uniform excess eta(D, epsilon), item 2)

You are a NON-AUTHOR.
- Source: `git show 2a892cb:research/master/boundary-transfer-admission-20260925/ALIGNMENT_SECTION.tex`, section "Consequences for the total excess" (thm:alignment, thm:uniform). Also read TEAM_A_NEXT.md and REPORT.md.
- You may take thm:rigidity as given; lenses 1a and 1b audit it.
- **Budget:** finish within 20 elapsed minutes. NO computation.

Give PROVED / REPAIRABLE / FAILED, each with your own derivation:
1. **thm:alignment.**
   - E = 0 implies every q(T) = 1/2, which implies aligned frames on each triangle.
   - Propagation over a connected triangulation graph: is the graph connected, and are all vertices in some triangle? For n >= 3 non-collinear, yes; check.
   - No Delaunay assumption. The converse is not asserted.
   - Also: aligned frames alone do NOT imply E = 0. Is that stated correctly?
2. **thm:uniform: the existence of eta(D, epsilon) > 0 via compactness.** Check:
   - the closed packing constraints (the set of admissible triples is closed);
   - the compact orientation quotient (mod pi/2, d_o in [0, pi/4]);
   - translation normalization and bounded diameter D, which give compactness;
   - that q is continuous on the relevant set, and nondegeneracy on {q <= 1}: the area is bounded away from 0 there, which rules out collinear limits (check this);
   - the empty sublevel set;
   - the parameter N >= 4 or other auxiliary quantities;
   - all quantifiers.
   Is the infimum attained, positive, and >= 0 < eta? Find any topological gap: non-closed constraints, degenerate limits with q -> infinity or q undefined, or orientation-distance semicontinuity.
3. **The global consequence E >= eta(D, delta/(n-1)).**
   - Check the path-length argument: some triangle has orientation spread >= delta/(n-1).
   - Is that right along a path in the triangulation graph? Paths may have up to n-1 edges.
   - Is the spread of a triangle compared with the same d_o?
   - Does it need all triangles to have diameter <= D (the triangle diameter is <= the set diameter)?
4. **Scope.** Is it clearly stated that eta is NOT evaluated (non-effective), and that positivity alone gives no bound?

Give exact counterexamples where you can. End with a relevance section.
