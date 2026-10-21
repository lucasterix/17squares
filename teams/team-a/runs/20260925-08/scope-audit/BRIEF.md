# Brief: scope-audit (queue A-20260925-024 revision 1: small adversarial audit of the new structural/scope claims)

You are NOT an author. Object (via git show a0672b0): `research/master/global-geometry-20260925/RESEARCH_THEOREMS.tex`,
`check_new_geometry.py`, `candidate_462_base.json`, NEW_GEOMETRY_CHECKS.json and REPORT.md (RR-082 onward).
**HARD CAP:** 20 minutes of wall time and 2 CPU minutes. One process only. No numerical search and no tree. Write
fresh output for the direct membership checks.

Verify:
1. The explicit axis-parallel five-square C5. The centres are (19/20,1/2), (41/20,1/2), (5/2,3/2), (3/2,3/2) and
   (1/2,3/2), in a 3-by-2 rectangle. Check that the centre-distance graph at the strict threshold sqrt(5)/2 is exactly
   a C5, and that the squares are a packing (contacts allowed).
2. The fixed-functional parent obstruction and its monotonicity implication. The direct membership checker uses the
   frozen candidate_462_base.json, not 46198. That example is ONE contained parent, not a seventeen-square packing.
3. The conditional clearance-transfer proof, including dihedral symmetry. This lemma is NOT a dependency of A-023.
Give exact repairs or counterexamples.

Do NOT turn an obstruction to one frozen charging functional into a statement about every weight method. Do NOT
infer a seventeen-square C5 extension.

Bounds: 461300/99853 < s_17 <= U.
