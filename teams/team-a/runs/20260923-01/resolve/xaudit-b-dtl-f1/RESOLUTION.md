<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_b9dfe0c3-85a). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — xaudit-b-dtl finding 1

- resolution: **repair**
- severity_if_defect: statement
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f1/rperp_exact.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f1/check_p4.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f1/crosscheck.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f1/check_p4_output.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f1/robust_witness_E1tilts_L465.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f1/REPORT.md

## Derivation

RESOLUTION: REPAIR. P4 is not valid as written. The repair below is stronger than the auditor's W1 and is proved sufficient. Nothing is excluded, so E1 is not excluded. Dependencies: none on master acceptance of RP3/RP4 or MP6/MP7, since only their inference types are used.

NOTE: the harness blocked writing the final REPORT.md. The directory's REPORT.md holds only the early work log (steps 1-5). This field is the full derivation.

Conventions: closed squares, open interior chords, fold(t)=dist(t,(pi/2)Z).
- R_perp(L) = R1 (containment) + R2 (sum of chords <= section on lines with normals (1,0),(0,1),(1,1),(1,-1)) + R3 (octagons Q cap Q(-theta) have disjoint interiors).
- Every packing satisfies R_perp. R_perp implies R_box: the centred box B sits in Q and is mirror-symmetric, so B sits in O.

(b) STEP AUDIT (own re-reading of FC1, RP3/RP4 @c91f22d4, MP @4973931). Every inference follows from R_box facts, with any parameters:
- boxes, walls, five-chain colouring, pins and gaps;
- windows from the square's own chord profile;
- lattice or nonuniform coverings;
- axis-line capacities (sum of chords <= V);
- container enlargement;
- the RP4 reflection. tau O(Q) = O(tau Q), DIRS are preserved, P_k^- + P_{4-k}^+ = V, and genericity carries over.

W2 IS REAL. On any domain containing theta* or E1's tilts, a <= 1 and b <= 1/w(fold_max). So 2+a+2b <= 3+2/w = 4.420 < V, and FC1 gives at most 2+3/w = 4.130 < 93/20 (checks D1-D3). "Unchanged", the arguments claim nothing there. P4's "consequence" is really a statement about the class of arguments whose inferences hold on R_perp.

W1 IS REAL FOR theta*. Exactly, sin fold of theta*'s six squares is 2436/3805, against E1's 0.64017619 (a gap of 3.4e-5). So D0 = {all folds <= fold_max(E1)} contains E1 but no fold-variant of theta* (C1-C3).

REPAIR:
- Lemma F: R1-R3 depend only on centres and folds. Q(-t) is the mirror of Q(t); the mirror maps DIRS to DIRS up to central symmetry and quarter-turn symmetry; the octagon is symmetric.
- Lemma I: |delta| <= k implies R_{phi+delta}Q0 is inside (1+k)R_phi Q0, because |x|,|y| <= (cos delta + |sin delta|)/2.
- Robust witness W': Team B's centres and L=93/20. Tilts are 2atan(46838146/1e8) on squares 0,3,4,5,8,13, 2atan(330948675/1e9) on square 7, and 0 elsewhere.
- Exact continuum checks: W' passes R1-R3 (R2 max G -8.25e-5). Its inflation by 1+k, with k=1/200000, also passes (clearance 3.5e-4, G -3.77e-5, octagon separation 3.0e-4).

THEOREM R. Every theta with |fold theta_i - fold theta'_i| <= 5e-6 (after relabelling) gives an R_perp configuration at 93/20 and at every larger L. Proof: pick theta~ with the same folds and |theta~ - theta'| <= k. By Lemma I, the squares and octagons of theta~ lie in the inflated ones. R1, R2 and R3 are inherited, and Lemma F transfers the result from theta~ back to theta.

E1 lies in this set. Its fold distance to theta' is <= 9.6e-10 rad, using 2|atan t - atan t'| <= 2|t-t'| on the 60-digit data (F3-F5). Deflated squares overlap for all 128 sign patterns (F6), so no configuration in this set is a packing.

REPAIRED P4 WORDING: Let U be the tilt vectors whose folds are within 4e-6 rad of E1's folds (after relabelling), plus the fold class of theta*. No argument whose inferences all hold on R1-R3 can prove L >= L* > 93/20, or L > 93/20, on any domain D meeting U. In particular this covers any D containing E1's tilt vector. This class includes all arguments built from FC1/RP3/RP4/MP6/MP7 inference types, with any parameters. The written theorems' hypotheses are unsatisfiable on such D. The anchored 233/50 (R4) statement stays certified for theta* only.

Proof: such an argument would also bound all R_perp configurations, and Theorem R or W* gives a counterexample at 93/20.

CHECKS:
- Own replay of Team B's witness W* at 93/20 (A): R1 3.56e-4, R2 -4.18e-5, R3 3.06e-4. All 128 sign variants satisfy R1-R3 and none is a packing (B).
- Controls: the exact rational E1 packing at V passes R1-R3. The kernel rejects R1, R3 and R2 violations, and E9 violates R2 only.
- crosscheck.py uses separate algorithms: exact intersection areas for R3 and width tests for R1 (both complete checks), plus an R2 sampling sanity check (not a proof) that approaches -8.27e-5.

REPLAY (from repo root):
- /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f1/check_p4.py -> 34 PASS, CHECK-P4: ALL EXPECTATIONS MET (~2.5 min)
- /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f1/crosscheck.py -> CROSSCHECK: ALL EXPECTATIONS MET

REMAINING GAP:
- R4 (233/50) is not extended to E1's tilts; W*'s anchored witness has zero slack.
- Class membership is shown only for the FC1/RP/MP inference types.
- The 60-digit data stand in for E1, with a margin of about 5e-6.
- G is unaffected.
