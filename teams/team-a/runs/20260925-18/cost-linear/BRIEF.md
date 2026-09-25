# Brief: cost-linear (A-20260925-029 revision 1, lens 3: CAP-LINEAR-OBSTRUCTION)

You are a NON-AUTHOR.
- Object: `git show 8e161af:research/master/alignment-admission-20260925/NEW_GEOMETRY_SECTION.tex`, section "Why the parallel hypothesis cannot be dropped" (lines 261-311).
- **Budget:** finish within 18 elapsed minutes. At most ONE small exact process (<= 30 CPU-s), only after the written derivation. Do not open REPLAY.json or the master's checker first.

The family: 0 < t <= 1/10, c_t = (1-t^2)/(1+t^2), s_t = 2t/(1+t^2), x_t = (2-t)/(2(1-t^2)), v = 3/4. Squares:
- axis-parallel at the origin;
- at p = (x_t, -v) with frame angle -delta;
- at r = (-v, x_t) with frame angle +delta, where delta = 2 arctan t.

Claim: a positive cap shortfall for arbitrarily small spread, with shortfall/epsilon -> 1/32. Hence universal unrestricted compensation and a uniform O(epsilon^2) repair are false.

For each item give PROVED / REPAIRABLE / FAILED, with your own derivation:
1. **Rational frame family.** The frames (c_t, -s_t) and (c_t, s_t) are exact rational unit vectors.
2. **Every pair's non-overlap, EXACTLY.** Check all three pairs, including the p-r pair, which the proof may not state explicitly. Identify the separating normals for all t in (0, 1/10], by an analytic argument, not only samples.
3. **Deficient-cap hypotheses.** 1 <= |p-o|, |r-o| <= sqrt2, |p-r| > sqrt2, 0 < Delta < 1/2. Is it a valid deficient boundary cap configuration, and in what sense (as a cap of which hull)?
4. **Maximum angular distance.** epsilon = 2 delta (mod pi/2, <= pi/4).
5. **The shortfall** 1/2 - Delta - A_o (or whatever the proof defines). Check its exact form, its positivity for all t, and the limit coefficient 1/32 as epsilon -> 0 (series expansion).
6. **Scope.** It refutes a local quadratic repair and the unrestricted extension of PARALLEL-CAP. It does NOT refute optimality or all boundary methods. Check that it is not overstated.

A small exact Fraction control over a few rational t values is welcome after the derivation. End with a relevance section.
