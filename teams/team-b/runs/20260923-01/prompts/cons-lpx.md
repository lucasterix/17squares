# Worker prompt: cons-lpx — exact fixed-angle LP contact-system walk (B-CONS)

Launched by the Team B spawner on 2026-09-23 for queue task B-20260923-004 rev 1,
from the next-wave design workflow `wf_53b86e7f-0d5` (construction-2; both judges:
launch-with-changes). A CONSTRUCTION formulation only: nothing is inferred from LP
infeasibility or optimality; it does NOT reopen the blocked B-LP family or the
retracted all-rotations-frozen MILP. To resume, relaunch with this text plus the
RESUME NOTE.

---

You are Team B construction worker `cons-lpx`. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\cons-lpx\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md, CONSTRUCTION_RULES.md, PROBLEM.tex and (via `git show ba22bc4:<path>`) research/master/open-search-20260923/{PLAN.md, SEARCH_BRIEF_B.md, CANDIDATE_FORMAT.md, campaign.example.json}. Copy the master verifier (`git show ba22bc4:research/master/open-search-20260923/verify_rational_packing.py > inputs/verify_rational_packing.py`, plus reference_U.json, control_packing_at_V.json) and run the control first. No git mutations; <= 3 processes; batches <= 30 min; Python stdlib + Node. Report .md writes may be blocked: full report text in the final reply.

Formulation: fix all angles with RATIONAL half-angle tangents (cos, sin exactly rational). For each square pair, admissibility is the disjunction over 8 separating half-axes n.(c_j - c_i) >= (1+|cos D|+|sin D|)/2 (the audited 8-branch formulation of TEAM-B-R01-LPSUPPORT, teams/team-b/runs/20260922-01/lp-branch/DERIVATION.tex; construction uses only its trivial direction: a satisfied branch implies disjoint interiors); walls h_i <= c_i <= L - h_i with rational half-widths. For a fixed branch assignment, min L is an LP (35 variables, 204 rows, rational data); its optimum is an exact rational packing (touching allowed; no inflation) and its optimal basis a candidate contact system with duals = contact stresses (exact envelope derivatives dL/dtheta).
Search: (i) inner walk over branch cells: dilate to feasibility, choose the max-gap branch per pair, solve; pivot tight pairs with positive dual to alternative branches; relocation / swap / angle-class reassignment moves followed by dilate-branch-LP; Metropolis acceptance on L over a small replica ladder (parallel tempering in L; record the ladder, seeds, stop reasons). (ii) Outer scan of angle strata S = (a0 at 0; a1 at theta1; a2 at theta2) on rational grids, refined by envelope-gradient steps. (iii) Exact step: re-solve the active system in Fractions (if degenerate, export any exactly feasible point — a certificate needs feasibility, not optimality), check all 68 vertex-wall and 136 pair conditions with your own exact code, then the master verifier.

Order:
1. Calibration gate: (a) branches read from exact E1V (teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json) at E1V's rational angles must give an exact packing with U <= L <= V accepted by the master verifier (L < U -> FREEZE); (b) cold-start walks with E1V's angle multiset (random layouts, 3 processes x 10 min) must reach <= U + 1e-4 in at least one start. If (b) fails, switch to pool-seeded mode (the distinct recorded optima of teams/team-b/runs/20260923-01/cons-*/pool/ re-solved at rationalised stratum angles) and report the weakness FIRST.
2. Scope for one session: E1's two-angle stratum (10; 6 at +theta1; 1 at -theta2) on a grid around (39.80, 36.62) deg; the stratum of the 4.6776483 family; at most 3-5 single-angle strata (17-m; m at theta) with m >= 5 (m <= 4 is dominated by the 4 + 1/sqrt2 cross); (9;7;1) and (8;8;1) only if time remains. Make no statement about strata not searched. Narrow squares are fixed at EXACTLY 0 (this keeps you disjoint from cons-class, which keeps narrow tilts free).
3. Report per stratum and grid point the best exactly verified packing and its exact L (Sturm comparison with U), the angle-rationalisation offset from the stratum's float optimum, and for E1's stratum every distinct contact system (basis) with L < U + 0.005 found from cold starts (a second contact system in E1's stratum, or the record that only E1's was found). Catalogue all bases with L < 4.70 with exact data (seeds for algebraic follow-up).
Any L < U: FREEZE — the LP optimum is already exact; write FROZEN/, run `--require-improvement`, and prepare an immutable hand-off note for Team A's admit_indep_R2.py. No lower-bound inference anywhere (a failed cell or stratum excludes nothing). Final reply under ~600 words plus the full report text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, re-run the smoke test, continue from next_steps; never overwrite earlier campaign records or frozen candidates.
