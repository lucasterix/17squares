# Brief: shadow-chord (A-20260925-025 revision 1, lens 1 of 2: the continuum low-chord lemma and its use)

You are a NON-AUTHOR. The object is `git show 0f87e23:research/master/collective-charge-20260925/WALL_SHADOWS.tex`, together with REPORT.md RR-092 and TEAM_A_NEXT.md in the same directory.
**Cap:** finish within 9 elapsed minutes. At most 30 CPU-s, one process, exact Fraction spot checks only.

Audit Lemma `lem:chord` and every place it is used. For each item give PROVED / REPAIRABLE / FAILED, with your own derivation:
1. The low-chord bound |z-x| <= (h/(A-h))(h-y) for EVERY orientation.
   - Edge transitions: the turning point t = As, and the s = c case.
   - Horizontal edges, i.e. the s = 0 case, which the proof defers.
   - The reflected frame (vertical-line reflection) and whether the WLOG covers both the left and the right endpoint.
   - Vertices and boundary contact (b = 0, y = b, y = h).
   - The heights actually used: h <= A/2 < A/sqrt2 <= Ac.
   - Try to construct an exact counterexample: an orientation, point and h where the nearest chord point is farther than the bound.
2. Whether the bound is used for the correct side. The claimed conclusion is an INWARD horizontal loss. Check which endpoint and which direction the shadow argument needs.
3. The augmentation step: "if both raised test points lie in one core, every other wall-contained square covering that site would overlap its parent". Derive it from the lemma exactly. Name every quantifier: h, eta, the core, a strict core, the "positive horizontal margin", and whether the other square also touches the wall.

Then read `check_shadows.py`, SHADOW_CHECKS.json and the 630 chord controls ONLY AFTER the analysis. Use them only as a sanity check. Any objection must come with a proof, an exact repair or an exact counterexample. End with a relevance section: validity stage, exact gain against ACCEPTED scopes, remaining gap, and proposed decision.
