# Brief: cost-angle (A-20260925-029 revision 1, lens 1: ANGLE-COST)

You are a NON-AUTHOR.
- Object: `git show 8e161af:research/master/alignment-admission-20260925/NEW_GEOMETRY_SECTION.tex`, section "New author proof: an explicit orientation bound" (thm:anglecost, lines 62-168).
- Context: GEOMETRIC_CONTINUATION.tex. The admitted results available are TRIANGLE-AREA, lem:clip, prop:localq, CLIPPED-ETA and ALIGNMENT-RIGIDITY.
- **Budget:** finish within 18 elapsed minutes. At most ONE small exact process (<= 30 CPU-s), only after the written derivation.

Definitions: m(v) = (1 + cos v + sin v)/2 and f = m^2 on [0, pi/4]. epsilon is the maximum pairwise orientation distance mod pi/2.
Claims:
- q(T) >= sqrt(4 f(epsilon) - 1)/4 for every packed non-collinear triple;
- clipped triples satisfy q >= sqrt(1 + 3 f(epsilon))/4;
- spread >= pi/8 gives q - 1/2 > 1/52 on ALL triangles, including all-short faces.

**First derive independently**, then compare with the proof. For each item give PROVED / REPAIRABLE / FAILED:
1. **Concavity of f**, or of whatever function the proof needs, on [0, pi/4]. Check the direction in which concavity is used.
2. **The quotient orientation triangle inequality.**
   - If the maximum pairwise distance is epsilon, which pairs, at which centre distances, must have orientation distance >= epsilon/2 or >= epsilon?
   - Is the SAT distance bound |c_i - c_j| >= m(d_o) applied with the right d_o?
3. **Simultaneous side-length lowering in Heron's polynomial.**
   - Is H monotone in each squared side on the region used?
   - Can all three sides be lowered simultaneously to their lower bounds without leaving the monotone region (the obtuse/acute boundary)?
   - Check ties: two sides at the same bound.
4. **The clipped cases and ties.** How does the clipped bound sqrt(1 + 3f)/4 follow from lem:clip / CLIPPED-ETA? Check the case split and the endpoints.
5. **The constants.** Check exactly that f(pi/8) gives sqrt(4f - 1)/4 - 1/2 > 1/52, using rigorous rational bounds for cos(pi/8) and sin(pi/8), for example via sqrt(2 +- sqrt2)/2.
   - Is the claim's all-short coverage genuine, i.e. does the bound hold for all-short triangles with spread >= pi/8?
   - Is the monotonicity in epsilon used correctly for spread > pi/8?
6. **Scope.** The small-spread all-short case is not quantified. Say what the explicit gain is compared with CLIPPED-ETA (which covers only clipped triangles).

Give exact counterexamples where possible. End with a relevance section: validity stage, exact gain against ACCEPTED scopes (23099/5000 < s_17 <= U), the named global consumer, remaining gap, and proposed decision.
