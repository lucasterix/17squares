# Brief: xfer-delaunay (A-20260925-027 revision 1, lens 2 of 3: Delaunay existence and the cotangent sign)

You are a NON-AUTHOR. The object is `git show 9f56007:research/master/delaunay-transfer-20260925/BOUNDARY_TRANSFER.tex`, sections "Transfer through a Delaunay triangulation" (lem:del) and the sign step of thm:transfer, together with REPORT.md. You may treat lem:clip / prop:localq as given; a separate worker audits them.
**Budget:** finish within 18 elapsed minutes. NO computation; analysis only.

For each item give PROVED / REPAIRABLE / FAILED, with your own derivation:
1. **lem:del existence, via the finite paraboloid lifting proof.** Check that it covers:
   - ALL prescribed centres as vertices, with none dropped;
   - collinear boundary centres (they must be vertices, so b counts them);
   - cocircular points, i.e. non-unique Delaunay triangulations, with an arbitrary valid refinement;
   - a non-collinear set with n >= 3.
   Check that the result is an edge-to-edge triangulation of the convex hull K.
2. **Empty circle to cotangent.** For an interior edge with opposite angles alpha and beta, the Delaunay (empty-circumdisk) property gives alpha + beta <= pi. Hence cot(alpha) + cot(beta) = sin(alpha+beta)/(sin(alpha) sin(beta)) >= 0.
   - Check the signs and the WEAK equality (cocircular: alpha + beta = pi).
   - Check nonconvex unions of the two adjacent triangles.
   - Check obtuse opposite angles.
   - Check that the lifting-based triangulation really has the local empty-circle property for EVERY interior edge, including after refining cocircular cells.
3. **Pairing coefficient.** Both triangles adjacent to an interior edge carry the SAME length coefficient (|e|^2 - 2)_+ / 4. Hence the paired interior contribution is (|e|^2 - 2)_+ / 4 * (cot(alpha) + cot(beta)) >= 0.
   - Check that the proof uses the correct opposite angle in each triangle.
   - Check the sign convention of p: q = area - sum p means the correction ADDS back to the area. Verify the direction in which I >= 0 is used.

Any objection must come with a proof, an exact repair or an exact counterexample (explicit point sets are welcome). End with a relevance section: validity stage, exact gain against ACCEPTED scopes (23099/5000 < s_17 <= U), remaining gap, and proposed decision.
