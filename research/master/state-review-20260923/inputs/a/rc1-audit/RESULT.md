<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_eec18441-e2f). -->

# Result — rc1-audit

## Summary

The master's rational-certificate lemma (RC1) at 00050cf is SOUND. The reference U is SOUND. I found no load-bearing objection.

**RC1.** I re-derived every step from PROBLEM.tex:
- **Separation and wall margins:** the shrunken squares are pairwise disjoint and have positive wall margins. The explicit bounds are lambda-1 between squares and (lambda-1)/2 at the walls, where lambda = L'/L.
- **Rational circle points:** they are dense. All sign quadrants are reached, the point omitted by the parametrisation is itself rational, and the quarter-turn symmetry R_{pi/2}Q = Q needs no special handling.
- **Strict L < U:** it survives, because the rational side L' is fixed before any approximation and never perturbed.

**Boundary contact (item 2).** The dilate-and-keep-unit-squares step is the only place slack is created. Every contact opens to at least lambda-1, and every wall to at least (lambda-1)/2. Both bounds are tight: parallel squares in edge contact, and squares flush with a wall.

**Exact check on E1 (a control, not an improvement).** E1 has 22 contact pairs and 29 wall zeros. RC1's construction gives strict rational packings at V and at ceil(U*10^20)/10^20, both certified above U. The measured minimum gaps match the predicted floors exactly. Two deliberate mutations fail: skipping the dilation, and a side below U.

**Reference U (item 3).** The degree-18 polynomial in reference_U.json is identical to the archived one:
- It matches root_exact3.py, SOLUTION.tex and Team A's earlier E1 verifier.
- My own Fraction Sturm chain finds exactly one simple root in (9351/2000, 11689/2500). The polynomial is squarefree, and no rational number in that interval is a root.
- That root is E1's side, L(t0). This rests on E1's geometry, which Team A's earlier audit rated SOUND.
- Two comparators of my own agree on 16 test values, including a point where one element of the Sturm chain vanishes. I only read the producer's comparator code; I did not run or import it.
- Decimal forms of U lie on both sides of it: PROBLEM.tex's 4.67553009360455 is below U, and candidate_data.json's 59-digit value is above. Only exact comparison is valid.

**New candidate claim.** TEAM-A-R02-RC1REPAIR, proved:
- **RC1-Q** gives an explicit rounding budget of (L'-L)/(2L).
- **RC1-A** is an exact repair for configurations with small violations: if a rational configuration's worst violation is eps, scaling the centres by more than 1/(1-2eps) gives a strict packing.

The full report is REPORT.txt (the harness refused REPORT.md); the proofs are in RC1_AUDIT.tex.

## Overall

SOUND. RC1 and the reference-U identity pass a full non-author analytic audit with exact replays, and no load-bearing objection was raised. This is an admission lemma only: no exclusion and no improvement. The questions of G, whether s_17 = U, and the Lean objective remain open.

### RC1 theorem as a whole (00050cf RATIONAL_CERTIFICATE_LEMMA.tex, sha256 fe6aff38...) — SOUND

For all U>0, n>=1, L<U: an admissible packing at L gives, for every rational L' in (L,U), a packing with rational centres, rational (c,s) on the unit circle, pairwise disjoint closed squares inside (0,L')^2. det R'=1, so this is admissible in the PROBLEM.tex sense. Every step was re-derived.

Repair / gap: Cosmetic only. N1: state containment Q_i ⊆ [0,L]^2 explicitly in the preamble. N2: state the proven stronger form, which holds for every rational L' in (L,U).

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/rc1-audit/RC1_AUDIT.tex, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/rc1-audit/REPORT.txt

### S1-S4: dilation, compact shrunken squares, positive separation and wall margins — SOUND

The midpoint argument gives dist(S_i,S_j) >= lambda-1. S_i+B(0,(lambda-1)/2) lies in int D_i, which lies in (0,L')^2. The wall distance is compact versus closed-disjoint, so it is positive. Any eta in (0,(lambda-1)/2) works.

Repair / gap: None

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/rc1-audit/RC1_AUDIT.tex

### S5: density of rational points on the circle (signs, quarter turn) — SOUND

phi(t)=((1-t^2)/(1+t^2),2t/(1+t^2)) is a homeomorphism from R onto S^1 minus (-1,0), with inverse s/(1+c) and Lipschitz constant 2. It reaches all four quadrants and the axis points, and (-1,0) is rational. R_{pi/2}Q=Q, so a representative angle in [0,pi/2) is optional.

Repair / gap: None

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/rc1-audit/RC1_AUDIT.tex

### S6-S7 and retention of strict L<U — SOUND

The operator norm of R'-R equals |(dc,ds)| and |q| <= sqrt2/2. L' is fixed before approximation and never perturbed, so L'<U is kept. The remaining comparison of rational L' with algebraic U must be exact (item 3).

Repair / gap: None

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/rc1-audit/RC1_AUDIT.tex

### Item 2: boundary contact and the source of strict slack — SOUND

Slack is created only by dilate-and-keep-unit-squares: g' = lambda g + (lambda-1)(h_i+h_j) with h >= 1/2. Contacts open to at least lambda-1 and walls to at least (lambda-1)/2, with tight cases. Exact E1 controls: at V, min wall 7.4758e-6 and min gap 1.4952e-5 (pair 3,13); just above U, 6.30e-22 and 1.26e-21. Mutation M1 (no dilation) overlaps by 8.8e-35 and fails; mutation M2 (side below U) fails.

Repair / gap: None; RC1-Q is offered as an explicit strengthening.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/rc1-audit/rc1_construct_control.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/rc1-audit/rc1_control_output.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/rc1-audit/rc1_control_summary.json

### Item 3: reference_U.json versus the archived degree-18 definition (same polynomial, same root) — SOUND

The P_L lists in reference_U.json, root_exact3.py, SOLUTION.tex eq:PL and Team A's e1_exact_verify.py are identical, and so are the P_t lists. P_L(L(t)) vanishes mod P_t (own polynomial arithmetic). The enclosure of L(t0) has width < 4.4e-60 and lies inside the bracket. Own Sturm: exactly one simple root in (9351/2000, 11689/2500), signs -/+, P_L squarefree. No rational root in the bracket. U = 4.675530093604550951634111270483146648767143855... Depends on E1's geometry (Team A run-01 audit SOUND).

Repair / gap: Provenance note only: the two archived exact_certificate.txt copies differ in line 2, and neither contains P_L.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/rc1-audit/ref_U_sturm.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/rc1-audit/ref_U_output.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/rc1-audit/ref_U_summary.json

### Comparator (rational side versus U), including zero signs in Sturm variations — SOUND

Proved: r<U iff r <= 9351/2000, or r is inside the bracket and P_L(r)<0. My sign-based and Sturm-count comparators agree on 16 test values. At a point where a Sturm-chain element vanishes, the zero is dropped correctly, checked against independent root isolation. The producer's algorithm is correct as read (not run). Decimal forms of U fall on both sides of U.

Repair / gap: The comparator code itself is audited by the admission-audit worker.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/rc1-audit/ref_U_output.txt

### TEAM-A-R02-RC1REPAIR (RC1-Q explicit budget and RC1-A penetration repair), new auxiliary candidate — SOUND

Proved by this worker (author's own verdict; needs a non-author audit). RC1-A: exact unit-circle data with worst edge-normal or wall violation eps < 1/2 becomes a strict packing after scaling the centres by mu > 1/(1-2eps). Exercised on the M1 and M2 mutations: both repaired sides are > U (by 5.9e-21 and 1.34e-15).

Repair / gap: Status: candidate. Needs a non-author audit and master acceptance.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/rc1-audit/claim.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/rc1-audit/RC1_AUDIT.tex

