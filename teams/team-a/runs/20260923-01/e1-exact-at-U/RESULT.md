<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_6460ae73-908). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — e1-exact-at-U

## Summary

E1 is SOUND. I checked it with my own exact verifier, written from scratch with the standard library only; no archived code was imported or run.

- **Field and roots:**
  - P_t has exactly one root t0 in (3/8, 1/2) (my own Sturm chain). I refined it to width 2^-280.
  - P_t and P_L are both irreducible over Q: each is irreducible mod 7 (distinct-degree factorisation).
  - The powers 1, L, ..., L^17 have rank 18, so Q(U) = K = Q(t0) and U has degree 18.
  - P_L(L) = 0 exactly in K, and P_L has exactly one root in (4.6755, 4.6756) (Sturm).
  - U = 4.675530093604550951634111270483146648767143855... (45 decimals, truncated).
  - U < V = 11689/2500, with V - U >= 6.99e-5.
- **Exact identities (zero mod P_t):** c^2+s^2 = 1, c7^2+s7^2 = 1, L(c+s) = 2c+3s+3, and every contact value.
- **Containment:** of the 272 vertex values, 29 are exact zeros and 243 are strictly positive (smallest >= 0.58328450468367).
- **Separation:**
  - All 136 pairs were checked on all 8 directed edge normals (4352 exact signs), and every pair is weakly separated.
  - 22 pairs are genuine contacts: 9 edge-on-edge with positive overlap, 11 vertex-on-edge, and 2 corner-to-corner.
  - 114 pairs have a strictly positive gap; the smallest is >= 0.0231613 at pair (4,5).
- **Consistency with archived data:** candidate_data.json agrees with the exact data to 4.9e-60.
- **Mutation tests:** every deliberately broken input down to 1e-40 was rejected, and the two harmless changes were accepted.
- **Team B's rational packing at V:** it is exactly admissible in [0,V]^2 with no contacts (smallest wall gap >= 7.48e-6, smallest pair gap >= 1.49e-5). It is E1 dilated by V/U, then rounded: centres within 4.94e-9 of the dilated centres, angle differences with |sin| <= 4.04e-13.

The four findings are minor and none affects the verdict:
1. The archived certificate says "24 with a contact"; the real count is 22. Pairs (1,9) and (12,14) are not in contact.
2. The two copies of exact_certificate.txt differ in one line (the final isolating interval).
3. The archived replay needs sympy, which is not in the standard library.
4. Whether E1 is Bidwell's construction cannot be checked without external sources.

The harness refused the REPORT.md write. The authoritative report is REPORT.txt; the REPORT.md in the directory is an early stub marked IN PROGRESS.

## Overall

E1 SOUND. It is an exact admissible packing in [0,U]^2, where U is the unique root of the degree-18 irreducible P_L in (4.6755, 4.6756), Q(U) = Q(t0), and U < V. So s_17 <= U is independently confirmed; this is COMPUTED_RIGOROUS with written proofs P1-P9. No failing pair. The four findings are minor and none is load-bearing. Not addressed here: the lower bound G and the Lean formalisation.

### Task 1: root isolation (P_t on [3/8,1/2]; P_L on (4.6755,4.6756)), refinement to <1e-40, irreducibility, degree 18, Q(U)=Q(t0) — SOUND

Own Sturm chain: 1 root of P_t in (3/8,1/2], 4 real roots in total. Exact dyadic bisection to width 2^-280. P_L: 1 root in (4.6755,4.6756], 4 real roots in total; U refined to width 2^-160, and that interval intersects the enclosure of L(t0). DDF mod 7: both polynomials irreducible of degree 18 (mod 3 both factor as [5,13]). Rank of the powers of L is 18, and t0 = g(U) is verified exactly. Label: COMPUTED_RIGOROUS; proofs P2, P8 and P9 in REPORT.txt.

Evidence: teams/team-a/runs/20260923-01/e1-exact-at-U/e1_exact_verify.py, teams/team-a/runs/20260923-01/e1-exact-at-U/e1_summary.json, teams/team-a/runs/20260923-01/e1-exact-at-U/t_in_terms_of_U.json, teams/team-a/runs/20260923-01/e1-exact-at-U/run_output.txt

### Task 2: exact identities mod P_t (rotations, chain identity, P_L(L)=0, contacts) and invertibility of all denominators — SOUND

c^2+s^2-1, c7^2+s7^2-1, L(c+s)-(2c+3s+3), P_L(L), t-g(L), all 29 wall zeros and all contact zeros reduce to the zero polynomial. Every denominator is invertible in K (extended Euclid, with N*N^-1 == 1 checked). The evaluation homomorphism argument (P1) needs no irreducibility. The JSON decimals match the exact data to within 4.94e-60.

Evidence: teams/team-a/runs/20260923-01/e1-exact-at-U/e1_exact_verify.py, teams/team-a/runs/20260923-01/e1-exact-at-U/run_output.txt

### Task 3a: containment of all 17 squares in [0,U]^2 — SOUND

Of the 272 vertex values, 29 are exact zeros (walls) and 243 are strictly positive, each certified by two enclosures (interval Horner and mean-value). The smallest is >= 0.58328450468367 (square 0, vertex v0, top wall), matching SOLUTION.tex (V3).

Evidence: teams/team-a/runs/20260923-01/e1-exact-at-U/e1_summary.json

### Task 3b: 136 separating axes; contact graph; minimum strict margin — SOUND

Every pair is weakly separated by an edge line; 4352 exact signs were decided. Exactly 22 contacts, proved to be genuine touchings by the 8-axis argument (P7): 9 edge-on-edge with certified positive overlap, 11 vertex-on-edge, and 2 corner-to-corner (6-9, 12-16). 114 pairs are strictly separated; the smallest gap is >= 0.02316130312971 at pair (4,5). Mutation controls reject perturbations down to 1e-40.

Evidence: teams/team-a/runs/20260923-01/e1-exact-at-U/e1_verdict.json, teams/team-a/runs/20260923-01/e1-exact-at-U/mutation_tests.py, teams/team-a/runs/20260923-01/e1-exact-at-U/mutation_output.txt

### Task 4: U < V = 11689/2500 and 4.6755 < U < 4.6756 — SOUND

L(t0) - 4.6755 > 0 and 4.6756 - L(t0) > 0 are certified; V = 4.6756 exactly; V - U >= 13981279/2e11 (about 6.99e-5).

Evidence: teams/team-a/runs/20260923-01/e1-exact-at-U/e1_summary.json

### Task 5: Team B rational packing at V (49d4f23 lp-branch/e1_rational_at_V.json) and its relation to E1 — SOUND

Checked with my own exact code. L = V exactly; cos^2+sin^2 = 1 exactly for every square; admissible in [0,V]^2 with no contacts (smallest wall value >= 7.48e-6, smallest pair gap >= 1.49e-5 at pair (3,13)). It is a rational rounding of E1 dilated by V/U: centres within 4.94e-9 of the dilated centres, |sin(dtheta)| <= 4.04e-13. It is a different object from E1, and both are actual packings, so neither may be excluded at L <= V.

Evidence: teams/team-a/runs/20260923-01/e1-exact-at-U/teamb_V_relation.py, teams/team-a/runs/20260923-01/e1-exact-at-U/teamb_V_summary.json, teams/team-a/runs/20260923-01/e1-exact-at-U/teamb_output.txt

### Producer certificate wording and provenance (exact_certificate.txt, sympy dependency) — REPAIRABLE

Cosmetic only; no effect on validity. The archived certificate says '24 with a contact', but (1,9) and (12,14) are far apart and only have the separating line passing through two vertices of the other square, so the true count is 22. The two copies of the certificate differ in the isolating-interval line. The archived replay depends on sympy.

Repair / gap: Master could reword the certificate as '24 pairs with a vertex on the chosen separating line, 22 genuine contacts' and adopt e1_exact_verify.py as the stdlib-only replay for E1. Not applied: these are shared files.

## excluded_domains_if_sound

None. This is a construction audit, not an exclusion. It confirms that E1 at U < V, and Team B's rational packing at V, are actual admissible packings; every claimed exclusion at L <= V must be consistent with both.

## adversary_should_attack

1. The transcription of the SOLUTION.tex formulas into build_data(). It is backed by the 60-digit JSON match, but an error that the JSON shares would pass.
2. Proof P7: completeness of the 8 directed normals via the Minkowski difference, and the E/P overlap computation.
3. The DDF irreducibility routine.
4. The dyadic grid step in refine_root.
5. Whether the mean-value bound requires xi > 0.

## Files written

- teams/team-a/runs/20260923-01/e1-exact-at-U/REPORT.txt
- teams/team-a/runs/20260923-01/e1-exact-at-U/REPORT.md
- teams/team-a/runs/20260923-01/e1-exact-at-U/e1_exact_verify.py
- teams/team-a/runs/20260923-01/e1-exact-at-U/teamb_V_relation.py
- teams/team-a/runs/20260923-01/e1-exact-at-U/mutation_tests.py
- teams/team-a/runs/20260923-01/e1-exact-at-U/e1_verdict.json
- teams/team-a/runs/20260923-01/e1-exact-at-U/e1_summary.json
- teams/team-a/runs/20260923-01/e1-exact-at-U/t_in_terms_of_U.json
- teams/team-a/runs/20260923-01/e1-exact-at-U/teamb_V_summary.json
- teams/team-a/runs/20260923-01/e1-exact-at-U/run_output.txt
- teams/team-a/runs/20260923-01/e1-exact-at-U/mutation_output.txt
- teams/team-a/runs/20260923-01/e1-exact-at-U/teamb_output.txt
