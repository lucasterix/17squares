# Brief: tri-global (A-20260925-026 revision 1, lens 3 of 3: the conditional global consequence and its scope)

You are a NON-AUTHOR. The object is `git show 36ab10e:research/master/triangle-ports-20260925/TRIANGLE_PORTS.tex`, section "A conditional global counting consequence" (prop:global) and "Controls and scope", together with REPORT.md. You may treat thm:main as given; separate workers audit it.
**Budget:** finish within 20 elapsed minutes. NO computation; analysis only.

Decisive question 3. Give PROVED / REPAIRABLE / FAILED with your own derivation.
1. prop:global: if n packed centres have a straight triangulation with all edges <= sqrt2, and b counts ALL boundary centres (including collinear ones), then n <= (L-1)^2 + b/2 + 1.
   - Euler count: the number of triangles is 2n - b - 2.
   - Hull area <= (L-1)^2, since the centres lie in [1/2, L-1/2]^2.
   - Degenerate triangulations, collinear boundary points, and hull vertices versus boundary centres.
   - Whether each triangle of the triangulation really satisfies the hypotheses of thm:main: three squares of the packing, pairwise distances <= sqrt2, interior-disjoint.
2. The corollary for seventeen squares at L <= 11689/2500: such a packing cannot have both such a triangulation and b <= 4. Check the arithmetic exactly by hand.
3. Missing premises. State them explicitly: existence of a triangulation with all edges <= sqrt2, and b <= 4. State why no scalar bound follows, and what E1 (the actual packing at U < V) does with respect to these premises. Use a qualitative argument from its known structure; do NOT compute a triangulation census.
4. Propose AT MOST ONE concrete next geometric implication addressing long edges or boundary populations, stated precisely with its quantifiers, without assuming a universal triangulation. This is a proposal only, not a claim.

End with a relevance section: validity stage, exact gain against ACCEPTED scopes (23099/5000 < s_17 <= U), remaining gap, and proposed decision.
