# Brief — rc1-audit (A-20260923-006: non-author ANALYTIC audit of RC1)

Object (immutable): master commit `00050cf`,
`research/master/open-search-20260923/RATIONAL_CERTIFICATE_LEMMA.tex`, with
`AUDIT_BRIEF_A.md` (binding; items 1 and 4 are yours), `PLAN.md`,
`CANDIDATE_FORMAT.md`, `reference_U.json` and `MANIFEST.json`. Record the
sha256 values.
1. Re-derive RC1 from PROBLEM.tex. If some admissible packing has side L < U,
   then there is an exact RATIONAL certificate (rational centres, rational
   cos/sin with c^2 + s^2 = 1, rational side L' < U) of an admissible packing.
   Check: separation of compact shrunken squares, positive wall margins,
   density of rational points on the circle (the signs, and the
   quarter-turn/sign handling), and that a strict L < U survives rational
   approximation. What does RC1 NOT assert (a rational optimum, completeness
   of any search, existence of an improvement)?
2. Boundary contact: the original packing may touch. Show exactly where the
   shrinking creates the strict slack the approximation needs.
3. The reference U: the archived degree-18 definition
   (`archive/legacy_workspace/root_exact2.py`, `exact_certificate.txt`, and
   Team A's independent E1 verification in
   `teams/team-a/runs/20260923-01/e1-exact-at-U/`) versus `reference_U.json`:
   the same polynomial and the same root, with the isolating interval
   (9351/2000, 11689/2500) containing exactly one root. Verify with your own
   Sturm sequence (Fraction).
Verdict per lemma or step: SOUND / REPAIRABLE (with a complete repair) / FAILED
(with an exact counterexample).
