# Worker prompt: cons-free (B-CONS, independent free formulation, NO E1 geometry)

Launched by the Team B spawner on 2026-09-23 (queue B-20260923-004). To resume
after an interruption, relaunch with this text plus the RESUME NOTE.

---

You are Team B construction worker `cons-free`. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\cons-free\ . Read, in this order: teams/team-b/runs/20260923-01/WORKER_RULES.md, teams/team-b/runs/20260923-01/CONSTRUCTION_RULES.md, PROBLEM.tex, and (via `git show ba22bc4:<path>`) control/RESEARCH_PROGRAM.md and research/master/open-search-20260923/{PLAN.md, SEARCH_BRIEF_B.md, CANDIDATE_FORMAT.md, campaign.example.json}.

INDEPENDENCE REQUIREMENT: you are the independent exploratory formulation. Develop your formulation from PROBLEM.tex and the numerical target U ~ 4.67553009360455 ALONE. Do NOT open archive/legacy_workspace/candidate_data.json, E1V/e1_rational files, SOLUTION.tex, or any file describing E1's contacts, angles or layout until your first two batches are complete and recorded. Afterwards you may read E1 data only to report distances from E1.

Formulation: free-centre / free-signed-angle constrained optimization with continuation in the side length. Suggested (adapt as you see fit, and say why): minimize a smooth penalty for (a) wall violations of all vertices and (b) pairwise penetration (e.g. the minimal separating-axis overlap over the four edge normals, or a smooth approximation), for fixed L; decrease L by continuation while feasible; dispersed/stratified random starts (uniform centres, independently sampled signed angles); stochastic adjacency-changing moves (remove the worst square and reinsert it into the largest hole; swap pairs; re-sample one square's angle) to escape local minima. Use several seeds and at least two different start families (e.g. uniform random vs. stratified jittered grid with random angles). Record everything per CONSTRUCTION_RULES.md.

Target for this session: an executable runner, at least three completed bounded batches with campaign records, a diverse candidate pool (best feasible L per start family), exact rational export + master verifier output for the best feasible candidate(s), and a clear statement of the attempted domain and budgets. Apply the FREEZE rule immediately if anything with L < U appears.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, re-run the runner's smoke test, continue from next_steps; never overwrite earlier campaign records or frozen candidates.
