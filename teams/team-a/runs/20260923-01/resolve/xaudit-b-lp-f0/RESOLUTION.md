<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_b9dfe0c3-85a). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — xaudit-b-lp finding 0

- resolution: **repair**
- severity_if_defect: statement
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-b-lp-f0/rf_check.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-b-lp-f0/inputs/e1_rational_at_V.532630f.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-b-lp-f0/inputs/DERIVATION.532630f.tex, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-b-lp-f0/REPORT.md

## Derivation

Status: RESOLVED BY REPAIR (proved sufficient). DELIVERY NOTE: the harness refused the full REPORT.md write ("subagents return findings as text"), so REPORT.md in the directory is only the stale initial stub, still marked IN PROGRESS. This field is the report. The exact checker and its inputs are in the directory.

Disputed step (DERIVATION.tex @532630f, blob 809d358): cor:support(iv), "If Theta contains the angle vector of E1 (or of any rigid motion or reflection of it), no certificate exists", with the proof "E1 is a packing at U<V". A certificate means thm:cover: a finite box cover Theta_m, branch-covering sets Pi_m of partial branch maps on S, and leaves verified by lem:box with a constant y>=0. Boxes are t_i=tan(theta_i/2) in [l_i,u_i] ⊆ [-1,1], and degenerate boxes are allowed.

Lemma 1 (own proof). int Q_i ∩ int Q_j = ∅ iff sigma<n,a_j-a_i> >= tau_ij for some n in N_ij={e1,e2 of th_i, th_j} and sigma=±1.
- (⇐) For any u, <u,d> >= h_i(u)+h_j(u) gives max_{Q_i}<u,.> <= min_{Q_j}<u,.>. Open sets lie in the opposite open half-planes.
- (⇒) int Q_j - int Q_i = d + int K, with K = R_iQ + R_jQ symmetric. So d ∉ int K. K is a polygon whose edge normals lie in ±N_ij, and int K = {<n,z> < h_K(n) for all n}. Some n therefore has <n,d> >= h_K(n) = tau.
- lem:box re-derived: it is correct.

Prop A (repaired core, PROVED). Suppose theta* is the angle vector of an admissible packing in [0,L]^2 with L<=V. If Theta contains a vector ≡ theta* mod pi/2 componentwise, then no certificate exists for (Theta,S), for any S.
- Proof: same squares, and walls hold at V. Lemma 1 (⇒) gives beta*. Take theta in Theta_m and pi ⊆ beta* in Pi_m. The leaf of pi is satisfied at L=V, contradicting lem:box.

Prop B (sharpness). Take S = all 136 pairs and Theta = {theta*}. A certificate exists iff no packing at V realizes theta* mod pi/2.
- Proof: if none exists, every full-beta LP is infeasible (lem:cont plus Lemma 1 ⇐).
- Farkas gives y>=0, A^T y=0, b^T y>0. Then r_i=0 and R=0, so lem:box holds.
- The rational-data variant follows by continuity. The realizable set is closed, the inequality is strict, and a small rational box with rational y' works.

Consequence for the literal clause. A rigid motion or reflection of E1 has angle vector eps·theta^E1 + psi·1; a reflection in a line of direction alpha gives 2alpha - theta.
- By A and B, the clause (on single-point boxes) is EQUIVALENT to: for every psi and eps, eps·theta^E1 + psi·1 is realizable at L=V.
- This is unproved in DERIVATION.tex and in the repository.
- It is also not refuted. A counterexample needs a fixed-angle exclusion at L=V for some psi, e.g. psi=pi/4: ten squares at 45 deg and seven at fold tilt 5.2-8.4 deg. That is a sub-problem of G, with no available theorem; I made no attempt beyond this reduction.
- So the step is invalid as written (an overclaim), no counterexample could be constructed, and the resolution is a repair.

Prop C (covered images, PROVED; (a)-(c) CONDITIONAL on claim E1, inherited-exact):
- (a) theta^E1 itself.
- (b) eps·theta^E1∘pi, i.e. all 8 container symmetries and relabellings. Rotations by k·pi/2 fix R_theta Q. The reflection M gives M R_theta M = R_{-theta} and MQ=Q; the diagonal reflection gives pi/2 - theta ≡ -theta.
- (c) Beyond the auditor's repair: eps·theta^E1∘pi + psi·1 whenever U·w(psi) <= V, in particular for dist(psi, (pi/2)Z) <= 1/70000. Rotate the image in [0,U]^2 about its centre. Since |R_psi u|_inf <= w(psi)|u|_inf, the result fits a square of side U·w(psi). Also w(delta) <= 1+delta.
- (d) Independent of E1: Team B's exact rational E1_V packing, its 8 images, and its non-dihedral rigid images by psi_B = 2atan(1e-6) (with and without reflection). All are exact packings at V.

Proposed replacement for (iv): "Let theta* be the angle vector of any admissible packing in [0,L]^2, L<=V. If Theta contains a vector congruent to theta* mod pi/2 componentwise, no certificate exists for any S. This includes E1, its images theta->±theta (mod pi/2) under the 8 container symmetries, its relabellings, and their shifts by psi·(1,...,1) whenever U(|cos psi|+|sin psi|) <= V. Nothing is asserted for other rigid motions: on a single-point box with all 136 pairs, a certificate exists iff the vector is not realizable at V."

Sufficiency: claim.json (statement, statement_as_repaired, coverage_gain "boxes containing E1's angle vector admit none"), summary item (7) and section D use only case (a). The auditor's narrower repair, (a)+(b), is also valid. Prop B shows the realizable class cannot be enlarged further.

Exact checks (Fraction, own code, no auditor or Team B imports):
- Part A (Sturm) on E1's P_L (coefficients from archive root_exact3.py, which is E1's evidence): square-free; exactly one root in (4.6755,4.6756] and exactly one in (467553009/1e8, 46755301/1e7], with a sign change. Hence U <= 46755301/1e7. The archive's 60-digit U lies in the bracket, and HI(1+1/70000) <= V.
- Part B: e1_rational_at_V (blob 961547f, SHA-1 recomputed). Exact rotations, 68 vertices contained, and 136 pairs separated (min slack 7.48e-6, min margin 1.495e-5). Same for its 8 dihedral images, with an exact check that the angles are eps·theta mod pi/2, and for the two psi_B images (slack 2.80e-6). The overlap and escape negative controls are rejected, and the Sturm self-test passes.
- Part C (float, discovery only): E1's own rotation window is |psi| ≈ 1.495e-5 ≈ V/U - 1.
- Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/resolve/xaudit-b-lp-f0/rf_check.py ; last line: RF CHECK PASS (about 0.2 s). rf_check.py sha256 e9dbfa01…45e4.

Negative control: nothing is excluded. E1 and E1_V are the witnesses Prop A uses.

Remaining gap: realizability at V of eps·theta^E1 + psi·1 for dist(psi, (pi/2)Z) > psi_0 is open, but it is not needed. TEAM-B-R01-LPSUPPORT's other verdicts are unaffected. The fix is a wording change to DERIVATION.tex only. No TeX compile was possible.
