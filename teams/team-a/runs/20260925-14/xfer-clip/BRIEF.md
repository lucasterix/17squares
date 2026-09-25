# Brief: xfer-clip (A-20260925-027 revision 1, lens 1 of 3: the metric clipping lemma and the local statement)

You are a NON-AUTHOR. The object is `git show 9f56007:research/master/delaunay-transfer-20260925/BOUNDARY_TRANSFER.tex`, section "A clipped cotangent inequality" (lem:clip, prop:localq), together with REPORT.md (RR-099) and TEAM_A_NEXT.md. Read these before check_transfer.py.
**Budget:** finish within 18 elapsed minutes. At most ONE exact process (Fraction or integer polynomial arithmetic, standard library), <= 40 CPU-s.

Definitions: p(T,e) = ((|e|^2 - 2)_+ / 4) * cot(angle opposite e), and q(T) = area(T) - sum_e p(T,e).
Claim: q(T) >= 1/2 for every nondegenerate packed centre triangle. All side lengths are >= 1 because centres of interior-disjoint unit squares are at distance >= 1.

For each item give PROVED / REPAIRABLE / FAILED, with your own derivation:
1. **Normalization.** Re-derive the cotangent/Heron normalization, including the factor four: cot(angle opposite e) = (a^2 + b^2 - c^2) / (4*area). Check the exact expression the proof uses for q(T) in side-squared variables.
2. **lem:clip.** Sides >= 1, at least one side >= sqrt2.
   - Verify all THREE clipping cases (which sides exceed sqrt2) and check that they are exhaustive.
   - Positivity of N.
   - EVERY nonnegative polynomial decomposition, checked coefficientwise and exactly by your own code. Check the domain on which each decomposition is claimed to be nonnegative.
3. **Edge cases.** Threshold equality (|e| = sqrt2), arbitrary long edges, obtuse triangles (a negative cot makes p negative: is that sign handled correctly?), and nearly degenerate triangles (area -> 0).
   - Is q(T) >= 1/2 still claimed there? Is it still true?
   - Try an exact counterexample with sides >= 1 and one side >= sqrt2 where q < 1/2. Only sides >= 1 are needed, not a packing.
4. **prop:localq.** The all-short case uses the ADMITTED TRIANGLE-AREA (distances <= sqrt2 gives area >= 1/2, and there p = 0). Check that the hypotheses match exactly, including the boundary |e| = sqrt2 and the weak-versus-strict conventions.

Any objection must come with a proof, an exact repair or an exact counterexample. End with a relevance section: validity stage, exact gain against ACCEPTED scopes (23099/5000 < s_17 <= U), remaining gap, and proposed decision.
