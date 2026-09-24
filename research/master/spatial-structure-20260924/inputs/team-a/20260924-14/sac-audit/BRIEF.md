# Brief: sac-audit (queue A-20260924-015 revision 1: non-author analytic audit of SHARED-ANGLE and SAC17)

You are NOT an author of this material. It is master-authored. Object at immutable main `7e38957` (or its input commit
`8043812`): `research/master/shared-angle-20260924/` (SHARED_ANGLE.tex, REPORT.md, TEAM_A_NEXT.md, EXACT_REPLAY.json,
SAC17_POSES.json, shared_sine.py, replay.py, probe_inputs.py and inputs/). Read them via git show. The author's replay
is not your audit. Write your OWN exact Fraction code; you may read the author's code but must not import it.

Load-bearing checks (from TEAM_A_NEXT.md):
1. **Shared-corner support signs.** Check the weighted cancellation
   2 sum lambda_i g_i >= c* sum lambda_i w_i - eps |sum lambda_i b_i|, with c* = 1 - eps^2/2. Check necessity versus
   sufficiency of the common-sine elimination, including zero b coefficients.
2. **Sign monotonicity and strict deficits.** Under g_i < w_i/2 and |b_i| c* > w_i eps, the angle sign must be opposite
   to b_i. Handle contact at alpha = 0.
3. **Inner reference-square containment** under centre and frame perturbations.
4. **Every alternative SAT separating branch in BOTH robust examples.** This includes moving-owned axes, tangent axes
   and the wrong normal direction. Selected normals are not automatically forced; never infer this from stressed
   contacts alone.
5. **All 136 pair realizations of the SAC17 fixture.**
   - Check full container containment and interior disjointness.
   - Check the different angles for the pairs (3,15) and (7,15) only.
   - Independently reconstruct centre 15 from its two rational equations.
   - Check the 136-entry directed-axis margin table (> 1/1000000) and the wall margin 187/25000000.
6. **The entire rho = 1e-8 domain.** Check exclusion by strict opposite sign demands, and survival of every pair
   realization via the fixed-axis Lipschitz bounds. Real rotation frames stay unit; component boxes alone are not frames.
7. **The general eight-branch interval kernel and the rational cosine contraction.** Empty output is a certificate;
   nonempty output is inconclusive. Check that E1V is legally retained.
8. **The at-most-eight-neighbours proof.** Check the distance endpoints (1 and sqrt 2). Check that the proof is not
   applied to a union of graphs over a box.
9. **Scope of the mandatory-piece obstruction.** It does not ban all moments or full-square constraints, and it does
   not solve the complement or k = 7.

Controls:
- Exact E1V must stay feasible.
- The elementary rho = 1/8192 fixture must be excluded.
- SAC17 at rho = 1e-8 must pass exact independent pair tests and fail the shared-angle test.

For each numbered item give a verdict SOUND / REPAIRABLE / FAILED / UNVERIFIED, with your derivation. For anything
not SOUND, give the exact corrected statement and proof, or the exact counterexample. Never vote, and never write
"routine". At most 2 compute processes. Bounds: 461300/99853 < s_17 <= U.
