<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_b9dfe0c3-85a). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — xaudit-b-dtl

## Summary

Team A cross-audit of three Team B objects: the DTL-DRAFT audit (532630f), TEAM-B-R01-DTLCOMMON (532630f) and TEAM-B-R01-DTLC with remark P4 (f01df2d). I also read the internal audits 6714775 and 3979743. All checks use my own exact Fraction kernel. I imported and ran no Team B or master code. The results:
(1) DTL lemma. I re-derived the chord profile for a general direction. It depends on the SIGNED fold(theta-phi), and the window must be shifted by m_Q. My checker compared the profile formula and its windows with exact polygon chords: 3925 comparisons, 0 mismatches. The unsigned reading mismatches in 1135 of them. I reproduced C3 exactly: lambda(2a,1)=61839641/104060401 < 99/100, and the best chord on a lattice line is 0.997205 < 1. Reading the archived cert_e1_univ.py confirms that Part A uses the one-sign set {0, 36.62, 39.80} deg, not E1's set.
(2) The no-go is a closed-form proof, not a search. The identity h(sqrt2-h)(g-16) = 17h^2 - 17sqrt2 h + L^2 - 2L gives N >= 17 whenever L^2-2L >= 17/2, i.e. L >= 1+sqrt(19/2) ~ 4.0822. The tilt-spread variant certifies 4091/1000 with discriminant -0.0168.
(3) DTLCOMMON. I re-derived the proof. All four pairs pass exactly (margins 1.10e-3, 1.05e-3, 1.33e-3, 2.69e-4), and FC1 does not already cover them. E1, the rational E1 packing at V and the E1V packing all lie outside every domain: max |sin 2 dtheta| is 0.98360, against sin 4eps = 0.00960.
(4) DTLC. I proved and implemented my own continuum R2 breakpoint argument, an exact R3 and packing decision via Minkowski-difference facets, and an R4 reduction to one-sided limits. Witness 1 at L=93/20 passes R1-R3 and fails R4 (slack -0.100213). Witness 2 at L=233/50 passes R1-R4. Neither is a packing in any of the 128 sign variants. Both tilt vectors are within 0.0186 deg of E1's. The E1 packings at L=V pass R1-R4, as they must.
(5) P4. A step-by-step table shows that every inference of FC1, RP3, RP4, MP6 and MP7 holds even on the weaker relaxation R1 + axis-line R2 + disjoint centred boxes.
Files: AUDIT.md, rperp_kernel.py, check_dtlc.py (+check_dtlc_output.json), check_dtl.py, tex_structure.py, inputs/. The harness blocked the final REPORT.md write, so REPORT.md still holds the interim note from early in the run. The full report content is in AUDIT.md and in this object.

## Overall

Team B's three DTL objects hold up. The DTL lemma, the no-go and DTLCOMMON are SOUND, and the two DTLC witnesses replay SOUND in my own exact continuum kernel. The two wording points are REPAIRABLE: remark P4 and the 'unsigned reading is FALSE' sentence each need a scope repair. Both repairs are written out explicitly, and neither refutes a theorem. DTLCOMMON removes only a thin near-common-tilt tube. DTLC removes nothing: it blocks proofs above 93/20 (233/50 with anchoring) on domains containing theta*. G remains open. E1 is never excluded.

## Verdicts

### DTL-DRAFT audit: repaired lemma (chord profile in a general direction with SIGNED angles, window shift by m_Q, open/closed conventions, Facts 2-3, container profile, DTL theorem, Phi corollary) — SOUND

I re-derived the chord profile: it depends only on fold(theta-phi) of the signed angle and |r|. The exact polygon comparison had 3925 checks and 0 mismatches, including the window endpoints and points 1e-9 outside them. The unsigned reading fold(fold(theta)-phi) mismatches 1135 times. Counterexamples C1 and C2 follow immediately from the definitions. Monotonicity gives min_a lambda(a,h) = min(1, sqrt2-h). The archived cert_e1_univ.py Part A computes its relative angles from the unsigned set {0, 36.62, 39.80}, so it does not certify E1's set {0, 36.62, -39.805}, and its 'sanity at L_0' is not a negative control.

Repair / gap: None to the lemma. Team B's parts E (diagonal) and G (E1 brackets, L>3.57) were not re-derived here: UNVERIFIED, not load-bearing.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/AUDIT.md, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/check_dtl.py

### DTL-DRAFT audit: 'unsigned reading is FALSE' (counterexample C3) — REPAIRABLE

I reproduced C3 exactly: lambda(2a,1)=61839641/104060401 < rho=99/100, and the best lattice chord is 0.997205 < h=1. So the unsigned covering and admissibility step fails, and the unsigned proof is invalid. C3 does not refute the unsigned BOUND. By the diagonal reflection Phi(Theta)=Phi(-Theta), so one-sign sets (including every single-square case) cannot give a counterexample to the bound. A counterexample would need a mixed-sign packing below the one-sign DTL bound, and none is known.

Repair / gap: Wording repair (X-DTL-1): 'the unsigned admissibility/covering statement is false (C3), so the unsigned proof is invalid; whether the unsigned bound fails for some packing is open and immaterial.' No dependent claim changes.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/AUDIT.md, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/check_dtl.py

### DTL-DRAFT audit: single-direction no-go (cannot certify L >= 4.0822 universally; tilt-spread set Phi <= 4.1) — SOUND

This is a proof, not a search. I re-proved the Riemann lemma. For universal parameters (h<=1, rho<min(1,sqrt2-h)) the identity h(sqrt2-h)(g-16) = 17h^2 - 17sqrt2 h + L^2 - 2L >= L^2 - 2L - 17/2 holds, and the regime h <= sqrt2-1 reduces to the switch point by monotonicity. So N >= 17 for every direction and offset once L >= 1+sqrt(19/2). The identity was checked exactly in Q(sqrt2); 40823/10000 passes the threshold and 40822/10000 does not. For the spread set {k pi/34} (with delta <= 22/476 and k_lo = 1-2(22/476)^2) the discriminant is -3.79 at 41/10 and -0.0168 at 4091/1000. Both values are below the area bound sqrt17.

Repair / gap: 4.0822 is the limit of this proof technique, not DTL's exact reach.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/AUDIT.md, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/check_dtl.py

### TEAM-B-R01-DTLCOMMON (near-common signed tilt excluded at L <= V; four certified pairs) — SOUND

I re-derived the proof independently: phi=theta0, h=1, rho in (F(beta)/5, lambda(eps,1)), and the explicit t0 gives N(V) <= 16. The case beta=0 is handled separately. The four Pythagorean pairs satisfy F(beta2) < 5 lambda(eps,1) exactly (margins 1.098e-3, 1.046e-3, 1.329e-3, 2.689e-4) and V < 5 cos beta2. The FC1 bound at each beta2 is below V, so the exclusion is new. A labelled sanity run of the explicit lattice gives N(V) <= 16 in 84/84 sampled cases. Removed domain: packings with L<=V whose 17 signed angles lie within eps of some theta0 with F(fold theta0) < 5 lambda(eps,1). This is a thin tube around common tilt 7.45-7.86 deg, radius at most about 0.17 deg. E1 and both exact E1 packings at V lie outside every domain (0.98360 > 0.00960).

Repair / gap: The coverage_gain wording overstates the certified set (for example fold 7.8 deg with eps 0.1 deg is not covered). Replace it with 'the region F(fold theta0) < 5 lambda(eps,1)' (X-COMMON-1). Complement: every configuration not near a common tilt, including all E1-like mixed configurations.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/AUDIT.md, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/check_dtl.py

### TEAM-B-R01-DTLC witnesses (R_perp feasible at L=93/20; R1-R4 at L=233/50; not packings) — SOUND

This is my own exact continuum replay. For R2 I evaluate one-sided limits on every breakpoint interval in all four directions and prove that breakpoints themselves are dominated. R3 and the packing test are decided exactly by Minkowski-difference facet separation. R4 is reduced to one-sided limits of an affine difference-constraint system and decided by exact greedy placement. Witness 1 passes R1 (clearance 3.56e-4), R2 (max G with S>0 is -4.18e-5) and R3, and fails R4 (slack -0.100213 on y~3.04481). Witness 2 passes R1-R4. Both witnesses have an overlapping pair in 128/128 sign variants. Max index-matched angle difference to E1 is at most 0.0186 deg (certified). E1-derived exact packings at L=V pass R1-R4. Three checker negative controls are rejected.

Repair / gap: Removes no configurations (obstruction only). COUPLED Lemma 11, Theorem 12, Proposition 15 and the internal adversary's offset-rule counterexample were not re-derived: UNVERIFIED, not used in these verdicts.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/check_dtlc.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/rperp_kernel.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/check_dtlc_output.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/AUDIT.md

### Remark P4: FC1 and the complete RP3/RP4/MP6/MP7 arguments cannot prove a bound above 93/20 on domains containing E1-class tilts — REPAIRABLE

Step audit (AUDIT.md 3.3). Every inference is valid on all R_perp configurations, even on the weaker relaxation R1 + axis-line budgets + disjoint centred boxes: centred box inside the octagon (the box is mirror-symmetric), wall bounds from R1, five-chain colouring, pins and gap bounds, windows from the square's own profile, lattice or nonuniform covering, T-visibility, capacities from the sum of chords <= V on axis lines, enlargement to V, the RP4 reflection (R_perp is reflection-invariant, tau O(Q) = O(tau Q)), and the Q_* width contradiction. So the scope statement is logically correct. It does not contradict Team A's RP4_AUDIT_VERDICT, since those theorems claim only tilts <= 8.28 deg.

Repair / gap: W1: 'domain containing theta* (or one of its 128 sign variants)', not 'E1-class tilts'. A domain containing E1's exact tilts but not theta* is not covered between 93/20 and U. W2: 'arguments whose inferences are of FC1/RP3/RP4/MP6/MP7 type', not 'unchanged/as written', because the written hypotheses (2+a+2b>V, beta<=8.28 deg) are false on such domains. Proposed wording is in AUDIT.md 3.3.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/AUDIT.md

## excluded_domains_if_sound

Only via DTLCOMMON: all admissible packings with L <= V = 11689/2500 whose 17 signed angles (mod pi/2) lie within eps of a common theta0 with F(fold theta0) = V w(fold theta0) - sin 2 fold theta0 < 5 lambda(eps,1) and V < 5 cos(fold theta0). Certified rows are (beta2, eps) ~ (7.495, 0.1375), (7.689, 0.0573), (7.792, 0.0115) and (7.849, 0) deg. The part not already covered by FC1 is a thin tube with fold theta0 in about (7.45 deg - eps, 7.856 deg). DTLC excludes nothing; it is an obstruction for arguments valid on R_perp, on domains containing theta*. E1 lies in no excluded domain.

## adversary_should_attack

(1) The breakpoint arguments in rperp_kernel.py: in R2, whether G at a breakpoint is really dominated by its right limit; in R4, whether the item set, anchor order and affine constraints are constant on each open interval, including anchors of zero length at the limits. (2) The P4 step table. Look for any RP3/RP4/MP6/MP7 inference that uses more than centred boxes, axis-line chord sums, own-profile windows, containment or reflection. (3) The claim Phi(Theta)=Phi(-Theta), used to show that C3 does not refute the unsigned bound. (4) The rigour of the angle-offset bound (0.0186 deg), which uses pi > 3.14159 and arcsin s <= s/sqrt(1-s^2).

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/AUDIT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/rperp_kernel.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/check_dtlc.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/check_dtlc_output.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/check_dtl.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/tex_structure.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/inputs/witness_E1class_L465.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/inputs/witness_E1class_anchored.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/inputs/e1_rational_at_V.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/xaudit-b-dtl/inputs/e1v_certificate.json
