# Brief — e1-exact-at-U (independent exact verification of the construction E1)

E1 (claims.json): `s_17 <= U`, where U is a specified degree-18 algebraic root
in (4.6755, 4.6756). The status is inherited-exact, with evidence in
`archive/legacy_workspace/root_exact2.py`, `root_exact3.py`, `exactsign.py`,
`certificates/exact_certificate.txt`, `candidate_data.json`, and
`SOLUTION.tex` §sec:constr and §sec:verif (lines ~213-457). Nobody has
re-verified it independently since the migration. It is half of the final
theorem.

Build your OWN verifier (do not import the archived code; read it only to
learn the data format, and disclose any run of a copy):
1. Extract the exact algebraic specification: the minimal or defining
   polynomial p of degree 18 and the isolating interval of U. Prove p has
   exactly one root in the interval (Sturm sequence or Descartes / Vincent
   with exact integers), and refine the interval to at least 1e-40 width.
2. Express every square's centre, cos and sin as exact elements of Q(U) (or
   of the stated algebraic extension). Verify the exact identities: cos^2 +
   sin^2 = 1 and the contact equalities, by reduction modulo p (exact
   polynomial arithmetic over Fraction).
3. Admissibility: containment of all 17 squares in [0,U]^2, and pairwise
   interior-disjointness by a separating axis for every pair (136 pairs).
   Strict margins are certified by interval evaluation at the refined root,
   with the enclosure direction proved. Zero margins (contacts) are
   certified by exact identities mod p, not by intervals. Report the contact
   graph and the minimum strict margin.
4. Confirm U < V = 11689/2500 and 4.6755 < U < 4.6756 exactly.
5. Cross-check against Team B's rational packing at V
   (`git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json`),
   which is a different object (L = V, not U): state its relation to E1.
Verdict: E1 SOUND / REPAIRABLE / FAILED with the exact failing pair. Deliverables:
report, verifier, and a small JSON summary.
