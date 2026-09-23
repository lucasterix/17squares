# Brief — admission-audit (A-20260923-006: audit of the exact admission prototype plus an independent checker)

Object (immutable): master commit `00050cf`,
`research/master/open-search-20260923/verify_rational_packing.py`,
`test_verifier.py`, `CANDIDATE_FORMAT.md`, `control_packing_at_V.json`,
`CONTROL_PROVENANCE.json`, `reference_U.json` and `AUDIT_BRIEF_A.md` (binding;
items 2-5 are yours). Record the sha256 values.
1. Write YOUR OWN exact checker `admit_indep.py` (Fraction only). Do not
   import or copy the producer's code; you may read it to learn the format.
   The checker must cover:
   - input guards: exactly 17 squares; no floats or decimal strings; positive
     denominators; exact c^2 + s^2 = 1; no duplicated or missing fields;
     malformed JSON rejected with exit 2;
   - the four vertices of each unit square; containment in [0, L]^2;
   - disjoint interiors for ALL 136 pairs by the separating-axis theorem on
     the four edge normals, with boundary equality allowed, recomputing both
     orders; derive the SAT criterion yourself (the Minkowski difference
     argument);
   - your own Sturm comparator of the rational L against the algebraic U
     (unique-root isolation, and rational sides below, inside or above the
     bracket, including exact roots of Sturm polynomials and zero signs).
   Exit codes: 0 means feasible (and, with `--require-improvement`, strictly
   below U); 1 means violation or not an improvement; 2 means invalid input.
2. Audit the producer's program line by line against items 2-4: guards,
   quarter turns and signs, return codes, and the Sturm logic.
3. Controls: `control_packing_at_V.json` must be feasible, with L = V > U, so
   NOT an improvement. Mutations must fail: a tiny overlap, 16 squares, a float
   value, a non-unit rotation, a square pushed through a wall, and L below U
   with an infeasible packing. Also run Team B's exact E1 at V and Team A's E1
   data. Cross-check your checker and the producer's on every control (the
   producer is run for comparison only, not as evidence).
4. Deliver `admit_indep.py` as a reusable tool for B candidates, with a
   usage line and the sha256 of every file.
Verdict per algorithm or item: SOUND / REPAIRABLE / FAILED, with exact
counterexamples.
