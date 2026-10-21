<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_3258e3ad-8c7). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — resolve/xaudit-joint-lp-decide-f0

- resolution: **repair**
- severity_if_defect: statement
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-joint-lp-decide-f0/rc2.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-joint-lp-decide-f0/c2check.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-joint-lp-decide-f0/c2check.log, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-joint-lp-decide-f0/w_contain.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-joint-lp-decide-f0/w_contain.log, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-joint-lp-decide-f0/info_myR_copy.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-joint-lp-decide-f0/info_myR_crosscheck.log, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-joint-lp-decide-f0/REPORT.txt

## Derivation

Resolver xaudit-joint-lp-decide-f0: witness "C2 near-miss" (auditor verdict GAP). RESOLUTION: REPAIR (statement-level). The harness refused REPORT.md, so this text is the report; a short REPORT.txt is in the directory.

DISPUTED TEXT. The producer (joint-lp-decide, witness what_it_shows) says: "Exact R configuration with total excess 7.26e-5 in const11, F>D: refutes C2 as stated and shows SC1 is still needed for that region".

DEFINITIONS. I re-derived these from family-C REPORT sec. 1 and imported nothing.
- Constants: V=11689/2500, s=3937/4000, d=3693/5000, g=1689/2500, C_k=(ks+d,(k+1)s), H_m=[m,m+g].
- Atoms of R(r,kappa):
  - R0: container; SAT disjointness.
  - R1/R3: full rows and column pieces. Each chord lies in one H_m, and the chord sum is <= g.
  - R2/R4: missing rows and column pieces. The chord sum is <= g+1.
- Canonical partition: each band piece is cut at all vertex coordinates and all kappa breakpoints. On a knot-free (p,q) the chord endpoints are affine, so each sup is the value of the closed section at p or q (the section map of a convex polygon is continuous on its closed projection).
- One H_m per sub-interval: the H_m are 1-g apart and chords move continuously.
- Total excess is the sum over canonical atoms. I computed two gap conventions: E_max (max overshoot) and E_sum (left+right overshoot). Any coarser aggregation, such as max over atoms or sup over merged pieces, is at most this sum.
- Fat interval: on the slopes the chord is (w/2-|e|)/K. Since g*max(|sin|,cos) < 1, we get f = w - 2gK = w - g(w^2-1). For t=0 the fat interval is (x-1/2,x+1/2).

CLAUSE-BY-CLAUSE (own evaluator rc2.py, Fraction only). The configuration is: r=1, kappa==1; Q1 axis-parallel at (s+1/2,s+1/2); Q2 with m2=414211459/1e9, sigma=-1, centre (2337800113,2337799887)/1e9.
(a) The numbers are CONFIRMED.
   - 7 violated atoms; largest 1.3788e-5.
   - Canonical total 7.260710e-5 (E_sum 8.616932e-5).
   - 2*eta_lo = 0.0315136, using sqrt2 > 141421356/1e8.
   - F-D = 0.0157636.
(b) "Refutes C2 as literally stated" is VALID. C2 says: fat intervals meet missing bands => excess >= 2eta. Here both fat intervals meet the missing band C_1 in both axes (Q2 only by 6.668e-6 / 6.894e-6), and the excess is < 2eta under every convention above.
(c) "Exact R configuration" is FALSE as literally read. Take the generic probe x0 = 2s+d+1e-7. It is not a knot, and it lies in the full column C_2 (kappa = 1 != 2). There Q2's chord is 0.67561359 > g, so it fits in no H_m and atom R3 fails. The configuration VIOLATES R.
(d) "in const11" is FALSE. Q2's fat interval overshoots [s,2s+d] by 6.894e-6 (x) and 6.668e-6 (y), so the const11 fat rows fail. The configuration is of type (r=1, kappa==1), not in the LP class const11.
(e) "Shows SC1 is still needed" is NOT SHOWN; it is HEURISTIC. A configuration with positive excess does not show that R is feasible. It only bounds the margin that any R-only exclusion could certify. JOINT_BUDGET 5d's "not finer boxes" is heuristic for the same reason. Whether R is infeasible on const11 with F>D is OPEN.
(f) NEW (COMPUTED_RIGOROUS, w_contain.py): W' is the same configuration with Q2's centre moved to (2337793218,2337793218)/1e9.
   - Both fat intervals lie in [s,2s+d] in both axes (boundary contact allowed), so the const11 fat rows hold.
   - Both fat intervals meet C_1 (Q2's by 1.3563e-5).
   - F > D.
   - 5 violated atoms; canonical total 8.220137e-5 (both conventions), which is < 2eta.
   Consequences:
   - The CONTAINMENT variant of C2 is also false.
   - Family C's heuristic "proper infimum 3.135e-2" is contradicted.
   - The proved two-diamond lemma is not contradicted, because Q1 is axis-parallel.
   Caveat: Q2's fat interval in W' still lies essentially over the gap [2s,2s+d], so this is the eps gap-hiding mechanism. A variant of C2 that requires an overlap with C_1 of length >= tau, for tau well above 1.4e-5, is not addressed.
(g) Information only (disclosed, not evidence): the producer's myR.py, run on a copy (sha256 0e61862e...), gives 7/7.2607e-5 and 5/8.2201e-5. This agrees with rc2.py.

REPAIR (exact rewording; each clause is proved above):
"C2 near-miss (COMPUTED_RIGOROUS): an exact rational configuration of R's data (r=1, kappa==1, Q1, Q2 as stated) that VIOLATES R. It has 7 violated atoms, each <= 1.379e-5. Its canonical total excess is 7.2607e-5 (8.617e-5 with the sum-of-overshoots convention), which is < 2eta = 0.0315136. It has F-D = 0.01576 > 0, and both fat intervals meet C_1 in both axes (Q2 only by 6.67e-6 / 6.89e-6). It refutes family C's CONJECTURED C2 as literally worded. It is not in LP class const11, because Q2's fat interval overshoots [s,2s+d] by 6.89e-6 / 6.67e-6. The shifted configuration W' (Q2 centre (2337793218,2337793218)/1e9) satisfies the const11 fat containment, meets C_1, has F>D and has total excess 8.2201e-5 < 2eta. So the containment variant of C2 is also false, and any lower bound on R's canonical total excess over type (r=1, kappa==1) with fat containment and F>D is <= 8.2202e-5. Whether R is infeasible there is OPEN, so the need for SC1 there is HEURISTIC."
I adopt the auditor's proposed repair with one correction: "not the containment variant" must read "this witness does not refute the containment variant; W' does".

SCOPE AND IMPACT
- These are statements about the relaxation R and conjecture C2 only. No packing is excluded, so the E1 control does not apply here; E1 has 7 tilts above 1/64 and is outside the class anyway.
- Dependencies: family C's definition of R (inherited). There is no dependence on RP3/RP4/MP6/MP7/STRUCT/RP4O1.
- Theorem J (F<=D) is unaffected. JB-COR still needs SC1 for const11 with F>D.
- Remaining gap: whether R is feasible on const11 with F>D, and the thresholded C2 variant from the caveat in (f). Both are OPEN.

REPLAY. Run from teams/team-a/runs/20260923-01/resolve/xaudit-joint-lp-decide-f0/ with /opt/homebrew/bin/python3:
- c2check.py should print RESOLVER C2 CHECK OK.
- w_contain.py should print RESOLVER W' CHECK OK.
