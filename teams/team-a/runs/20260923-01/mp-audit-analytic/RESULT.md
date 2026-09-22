<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_b9dfe0c3-85a). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — mp-audit-analytic

## Summary

I independently audited master MP6/MP7 (ADJACENT_CHORD_THEOREM.tex at 4973931; sha256 764eca27…0b6 matches the worktree, MANIFEST.json and the commit). I re-derived every step from PROBLEM.tex before reading the producer text line by line. No producer code was imported or run; certify.py and replay.py were read as data only. I wrote four exact Fraction checkers:
- own_kernel_check: 203/203.
- geometry_check: 43,574 instances, 0 failures.
- e1_control: PASS.
- tex_structure_check: PASS.

Replay each with /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/mp-audit-analytic/<name>.py. Expected last lines: OWN_KERNEL ALL_PASS / GEOMETRY ALL_PASS / E1_CONTROL PASS / TEX_STRUCTURE PASS.

The harness refused to let this subagent write REPORT.md, VERDICTS.md and DERIVATION.md, so I did not create them. The derivations and verdicts are in this object; the spawner should copy them into those files.

## Overall

MP6 and MP7 are SOUND analytically, with no load-bearing objection, so nothing new goes into the objection ledger. The proof is independent of RP3/RP4 (no reflection, no Q*) and of MP-internal candidates. It depends only on the five-chain mechanism, which I re-derived here. Cosmetic notes only:
- a >= b is unused.
- eps < 1-E is implied by eq:weak.
- The slope-threshold step could get one explicit line.
- MP6a/MP7a are implied by MP6b/MP7b.
- Master REPORT.md's phrase 'newly excludes exactly five/six' understates the result: MP6b also excludes counts 3 and 4 at (4.8 deg, 8.17 deg), where RP4 has no row.

This is one audit. Promotion still needs master review; mp-audit-replay's third kernel should concur.

## Verdicts

### 1 lem:chain and pins (eq:pins) — SOUND

Box of side 1/w: corner·normal = (±c±s)/(2w), so |·| <= 1/2 and the box lies inside the square. Disjoint interiors imply disjoint open x- or y-projections. Greedy colouring of open intervals works because the earlier neighbours all contain (l, l+eta), so they form a clique: omega <= 4 gives 4 colours and a colour class of >= 5 (17 > 16). Summing the separations and wall bounds gives the chain; (w+1/w)/2 >= 1. Pins: c2 >= (w1+b1)/2 + b2/2 >= 1+b/2, and so on; upper pins follow the same way. Only unsigned tilt enters, endpoint types are never used, b bounds the interior sides only, and the end squares enter only through >= 1. An interior A gives cost >= 2+a+2b > V; a >= b is not needed.

Repair / gap: none

Evidence: teams/team-a/runs/20260923-01/mp-audit-analytic/geometry_check.py

### 2 lem:window (profile, strictness, t=0, BOTH wall bounds, monotonicity, E) — SOUND

Profile is 1/c on |u| <= (c-s)/2 and (w/2-|u|)/(cs) on the slope. The threshold w/2-hcs lies on the slope since (w/2-hcs)-(c-s)/2 = s(1-hc) >= 0; the text's 'h<=1<=1/c' carries this. 2cs = w^2-1 gives half-length ell_h/2. Strictness for h<1 holds on the plateau (1/c >= 1 > h) and strictly inside on the slope; t=0 is handled separately, and edge lines have chord 0. Walls: w/2 <= p <= V-w/2 and (w+ell_h)/2 = 1-e_h give alpha <= V-1+e_h and omega >= 1-e_h. Both bounds are attained exactly at p = V-w/2 and p = w/2 (G3), so both are needed and sharp. ell_h' = 1-2hw < 0. e_H'' = H > 0, e_H(1) = 0 and w is increasing, so E bounds every A width. Exact polygon clipping at 11 rational tilts x 8 signed variants x 2 axes agrees.

Repair / gap: Optional: insert the one line s(1-hc) >= 0. Not a defect.

Evidence: teams/team-a/runs/20260923-01/mp-audit-analytic/geometry_check.py, teams/team-a/runs/20260923-01/mp-audit-analytic/geometry_check.json

### 3 lem:cover (four nonuniform probes) — SOUND

K is nonempty, open and connected; if it avoids {q_j} it lies in one component of R minus {q_j}. In (-inf,q0): omega <= q0 < 1-E <= omega. In (q3,inf): alpha >= q3 > V-1+E >= alpha. In (qj,qj+1): omega-alpha <= gap < S <= omega-alpha. The cases are exhaustive and include length exactly S and endpoints on a probe; no genericity is needed. Sharpness: relaxing any strict hypothesis to equality admits a miss (G4). The old q0 < S criterion fails at MP6a (q0-S = 0.0156), so this lemma is load-bearing.

Repair / gap: none

Evidence: teams/team-a/runs/20260923-01/mp-audit-analytic/geometry_check.py

### 4 packing-dependent probes q1, q2 — SOUND

All bounds apply eq:pins to the single actual triple (u1,u2,u3). q1-q0 <= [(V-1-5b/2)+(V-1-3b/2)]/2-1+E+eps = G+E+eps; q2-q1 = (u3-u1)/2 <= M; q3-q2 <= G+E+eps. Ordering: q1 >= 1+b > q0, q2 <= V-1-b < q3, q2 > q1. Each bound equals the exact maximum over the pin box (vertex enumeration G5, all rows). No symmetry reduction is used: 'in reverse' is an explicit computation, which I checked.

Repair / gap: none

Evidence: teams/team-a/runs/20260923-01/mp-audit-analytic/geometry_check.py

### 5 gap bounds (eq:gapbounds) — SOUND

g1 <= (V-1-3b/2)-(1+b/2) = G; g2 <= (V-1-b/2)-(1+3b/2) = G; g1+g2 <= (V-1-b/2)-(1+b/2) = 2M; hence min(g1,g2) <= M. b only lower-bounds the interior sides b2..b4, which holds because all tilts are <= beta.

Repair / gap: none

Evidence: teams/team-a/runs/20260923-01/mp-audit-analytic/geometry_check.json

### 6 T chords on the probes; 1/2<R<J<H<=1 — SOUND

0 < u1-q0 <= V-2-5b/2+E+eps < L_R/2 <= ell_R(w(beta))/2 <= ell_R(w(t))/2, using R > 1/2 and w(t) <= w(beta); q3-u3 is symmetric. Middle probes: |u-q| = g/2 <= G/2 < L_R/2, and g < L_J gives chords > J. Offsets are measured along the chain axis. R = V-4H >= V-4 = 0.6756 (uses H <= 1); H-R = 5H-V and J-R = H-J = (5H-V)/2 are all > 0. Explicit five-square chain at MP6b with u1 at its upper pin: T1's chord on q0 = 0.68496 > R.

Repair / gap: none

Evidence: teams/team-a/runs/20260923-01/mp-audit-analytic/geometry_check.json

### 7 capacities (3,3,3,3) and drops to 2 — SOUND

Chords are disjoint open segments in {q}x(0,V), so their total length is <= V. R+4H = V and 2J+3H = V hold exactly, and T chords are strict. T squares have tilt > delta, so none is A; T1 and T2 are distinct chain members. n_j counts distinct A squares, and N_A <= sum n_j counts multiple hits upward.

Repair / gap: none

Evidence: teams/team-a/runs/20260923-01/mp-audit-analytic/own_kernel_check.py

### 8a six-T conclusion (M < L_J) — SOUND

min gap <= M < L_J, so one middle capacity is <= 2 and N_A <= 11, giving >= 6 tilts > delta (strict).

Repair / gap: none

### 8b seven-T conclusion (G < L_J) — SOUND

Both gaps are <= G < L_J, so N_A <= 10, giving >= 7 tilts > delta.

Repair / gap: none

### 8c four rows MP6a/b, MP7a/b and the corollary — SOUND

My own kernel (pi from Euler arctan(1/2)+arctan(1/3), Leibniz bracketing, widths computed as sin+cos and as sqrt(1+sin 2t)) verifies every displayed hypothesis for all four TeX rows. The stated minimal margins are exact: 337409/2000000000 for MP6 and 295527/1000000000 for MP7 (the strong middle condition). My own 1e-9 outward rounding reproduces all 24 constants exactly. Controls: N6 and N7 fail the strong condition; NA fails G+E+eps < S. The corollary follows from MP6b/MP7b. MP6a/MP7a are implied by them (1/64 rad < 4.8 deg): redundant, not wrong.

Repair / gap: none

Evidence: teams/team-a/runs/20260923-01/mp-audit-analytic/own_kernel_check.py, teams/team-a/runs/20260923-01/mp-audit-analytic/own_kernel_check.json

### 9 hypothesis hygiene — SOUND

Used: H <= 1; 5H > V; a <= 1/w(delta); b <= 1/w(beta); 2+a+2b > V; 0 < S <= ell_H(w(delta)) (only as the A-window length in coverage); E bound; eps > 0; the definitions of R and J; the L_R and L_J bounds; eq:gaps; eq:weak; M < L_J or G < L_J; 0 <= delta < beta <= pi/4. Unused: a >= b (as ledger L2 for RP3/RP4). Used but unlisted: only standard facts (w increasing on [0, pi/4], V-4 > 1/2).

Repair / gap: Cosmetic: a >= b can be deleted.

### 10 eps and q0, q3 in (0,V) — SOUND

eps > 0 is load-bearing: it gives the strict q0 < 1-E (G4 sharpness). eps < 1-E is implied by eq:weak together with L_R <= ell_R(1) = 1 and b <= 1: E+eps < 5-V < 1/3. q0 and q3 lie in (0,V) as a consequence, and this is not load-bearing: lines outside (0,V) meet no chords.

Repair / gap: Cosmetic: eps < 1-E is implied by eq:weak.

### 11 E1 negative control — SOUND

E1 (L = U) and Team B's exact packing at L = V (read via git show 49d4f23) each have 7 tilts > 8.17 deg, proved exactly (tan margin about 0.69), and 10 axis-parallel squares. Both lie outside both domains, so there is no conflict.

Repair / gap: none

Evidence: teams/team-a/runs/20260923-01/mp-audit-analytic/e1_control.py, teams/team-a/runs/20260923-01/mp-audit-analytic/e1_control.json

### 12 LaTeX structure — SOUND

Environments, braces, display math and $ signs are balanced; every ref is defined; the table has 4 cells and the array 7 cells per row; the 8 unreferenced labels are harmless. This is a structural check only: no TeX engine is available, so nothing was compiled.

Repair / gap: none

Evidence: teams/team-a/runs/20260923-01/mp-audit-analytic/tex_structure_check.py

## excluded_domains_if_sound

At L <= V = 11689/2500 (unrestricted positions and signs, boundary contact allowed), no admissible 17-packing has:
- all unsigned tilts <= 817/100 deg and at most five tilts > 24/5 deg (MP6b), nor at most five > 1/64 rad (MP6a);
- all tilts <= 782/100 deg and at most six tilts > 21/4 deg (MP7b), nor at most six > 1/64 rad (MP7a).

The unrestricted lower bound 4.5625 is unchanged, and G remains open.

## adversary_should_attack

The analytic chain survived every attack I tried, so the residual risk is elsewhere:
1. The transcendental enclosures behind the nine-digit constants (a, b, S, L_R, L_J are lower bounds; E is an upper bound). Two of my own width derivations agree, but a third kernel (mp-audit-replay) should confirm them.
2. Scope: these are restricted-domain exclusions that need all tilts <= 8.17 or 7.82 deg. They must not be promoted toward G or used near E1-class tilts (Team B P4).
3. Whether the text should add the one-line slope-threshold step.

## Files written

- teams/team-a/runs/20260923-01/mp-audit-analytic/own_kernel_check.py
- teams/team-a/runs/20260923-01/mp-audit-analytic/own_kernel_check.json
- teams/team-a/runs/20260923-01/mp-audit-analytic/geometry_check.py
- teams/team-a/runs/20260923-01/mp-audit-analytic/geometry_check.json
- teams/team-a/runs/20260923-01/mp-audit-analytic/e1_control.py
- teams/team-a/runs/20260923-01/mp-audit-analytic/e1_control.json
- teams/team-a/runs/20260923-01/mp-audit-analytic/tex_structure_check.py
- teams/team-a/runs/20260923-01/mp-audit-analytic/tex_structure_check.json
