# Brief: cost-pcap (A-20260925-029 revision 1, lens 2: PARALLEL-CAP and its consumer)

You are a NON-AUTHOR.
- Object: `git show 8e161af:research/master/alignment-admission-20260925/NEW_GEOMETRY_SECTION.tex`, section "exact compensation for parallel caps" (thm:parallelcap, lines 169-231, and the consumer proposition, lines 232-260).
- Context: the admitted BOUNDARY-APEX (thm:apex, BOUNDARY_APEX_SECTION in GEOMETRIC_CONTINUATION.tex, around line 782).
- **Budget:** finish within 18 elapsed minutes. NO computation; analysis and exact hand arithmetic only.

Claim: a deficient cap formed by three PARALLEL interior-disjoint unit squares, with 1 <= |p-o|, |r-o| <= sqrt2, |p-r| > sqrt2 and 0 < Delta < 1/2, satisfies Delta + A_o >= 1/2, sharply. Here A_o is the actual area of the apex square beyond the line pr.

**First derive independently**, then compare. For each item give PROVED / REPAIRABLE / FAILED:
1. **Bracketing.** Do the endpoint centres p, r bracket the ENTIRE section of 2Q (Q = the apex square) by the line parallel to pr? Check the claim that each square contains the open unit disk, and whether "2Q" is the right object.
2. **The obtuse-apex / perpendicular-foot step.** Does the foot of the perpendicular from o to line pr lie between p and r (by the admitted obtuse-apex lemma)? Check the h >= support contradiction.
3. **The section length w(t)** = 1/c for 0 <= t <= (c-s)/2, and so on.
   - Check the section concavity on [0, a], including at the kink.
   - Check how concavity turns the triangle deficit into actual cap area.
   - Check the sharpness case.
4. **Actual square cap area versus the former strip lower bound 1/2 - mh.**
   - Is A_o >= the old bound, so that the new estimate is never worse?
   - Is it a replacement rather than an addition?
5. **The consumer proposition.**
   - Distinct interior apices give disjoint area charges.
   - Wall subtraction: (A_o - f_o)_+ inside C.
   - No overlap with boundary-centred squares.
   - No repeated charge of E_T.
   - Is the claimed per-cap contribution <= f_o correct "with no additional condition on its long edge"?
   - Check that the parallel hypothesis is used exactly where needed.

Give exact counterexamples where possible. End with a relevance section: validity stage, exact gain against ACCEPTED scopes (BOUNDARY-APEX in particular), the named consumer, remaining gap, and proposed decision.
