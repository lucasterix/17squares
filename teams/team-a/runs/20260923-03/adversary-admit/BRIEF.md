# Brief — adversary-admit (non-author audit of TEAM-A-R02-ADMIT, the independent exact admission checker)

Object (immutable, commit `8cff644`): `teams/team-a/runs/20260923-03/admission-audit/`
(`admit_indep.py`, its modules and tests, the 75 controls, its report and
claim). This checker will decide Team B construction candidates: exact
feasibility of 17 unit squares in [0,L]^2, and a strict L < U against the
algebraic U. You authored none of it. Reference material: master's package
`git show 00050cf:research/master/open-search-20260923/` (CANDIDATE_FORMAT.md,
reference_U.json, control_packing_at_V.json) and `rc1-audit/` (reference-U
analysis).
1. Geometry: re-derive the vertices, containment and the separating-axis
   criterion for disjoint interiors with boundary equality allowed (all 136
   pairs, all four normals, both orders). Read the decision path line by
   line.
2. Guards and exit codes: exactly 17 squares; exact rationals only; positive
   denominators; exact c^2 + s^2 = 1; duplicate or unknown keys; Unicode
   digits; huge or nested inputs; exit 0/1/2 semantics. Try to make it accept
   something it should not (a false PASS), and try to make it exit 0 on an
   infeasible packing.
3. Sturm comparator versus U: unique-root isolation, sides below, inside and
   above the bracket, zero signs in the chain, and exact rational roots of
   chain polynomials. Pinning of the reference (the polynomial is embedded
   or hashed; it cannot be swapped silently).
4. Your own mutation suite, beyond the author's 75: tiny overlaps (1e-30),
   squares touching at a vertex, rotated exact contacts (Pythagorean
   angles), a square exactly on a wall, L exactly V, L rational just below U
   with an infeasible packing, L just above U, and 16 or 18 squares. Compare
   against your own brute-force exact check.
Verdict per item: SOUND / REPAIRABLE (proved repair) / FAILED (exact
counterexample).
