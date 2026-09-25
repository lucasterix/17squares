# A-027: attack the new global clipping and Delaunay transfer

TRIANGLE-AREA is now admitted after A026 and master integration. A026 closes;
do not repeat its eight-branch audit. Read the new sections of the frozen
BOUNDARY_TRANSFER.tex before the author's check_transfer.py.

This is a new mathematical mechanism, not a request to prove that all
interior triangulation edges are short. They need not be short. Every
packed centre triangle is claimed to have the clipped value q(T)>=1/2,
and signed corrections pair nonnegatively across Delaunay interior edges.

Concrete audit obligations:

1. Re-derive the cotangent/Heron normalization, including the factor four.
   Independently verify all three metric-clipping cases, positivity of N,
   and every nonnegative polynomial decomposition. Check threshold equality,
   arbitrary long edges, obtuse and nearly degenerate triangles. The all-short
   case may use the admitted triangle theorem, with no repeat of its proof.
2. Check Delaunay existence with all prescribed centres, collinear boundary
   centres, cocircular points and nonconvex adjacent-triangle unions. The
   empty-circle-to-cotangent argument must retain signs and weak equalities.
3. Check the Euler identity and edge pairing: E>=0, I>=0, B has no fixed
   sign. Check the actual four-square control, which has NO all-short
   triangulation and one deficient triangle. Verify it without trusting
   the author checker. No scalar-bound or full k=7 inference is licensed.

Use independent mathematical lenses dynamically; assign a non-author
adversary to any substantive new repair. Return explicit derivations,
exact objections or certified counterexamples. No vote can close an objection.
Do not funnel workers into trying to prove the same missing global boundary
estimate. Team B separately audits the wall-frame and boundary penalty.

Total cap: 40 elapsed minutes, 3 aggregate CPU minutes, at most two CPU
processes. All author checks, adversaries and any resolvers share these
caps. No automatic reset; a cap leaves an explicit unresolved item.
No nonlinear scan, triangulation census, interval tree, repeat E1 sweep,
or application campaign. Existing tasks and STOP conditions remain.

Deliver validity and relevance separately. If sound, explain precisely
which old global premise is removed and which boundary problem survives.
No further research assignment follows automatically from a positive verdict.
