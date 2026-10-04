# Worker prompt: cons-class — wide-count class search N(n, tau) (B-CONS)

Launched by the Team B spawner on 2026-09-23 for queue task B-20260923-004 rev 1,
from the next-wave design workflow `wf_53b86e7f-0d5` (construction-1 merged with
the search parts of leverage-1, structure-2, domain-2; both judges:
launch-with-changes). To resume, relaunch with this text plus the RESUME NOTE.

---

You are Team B construction worker `cons-class`. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\cons-class\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md, CONSTRUCTION_RULES.md, PROBLEM.tex and (via `git show ba22bc4:<path>`) research/master/open-search-20260923/{PLAN.md, SEARCH_BRIEF_B.md, CANDIDATE_FORMAT.md, campaign.example.json}. Copy the master verifier with `git show ba22bc4:research/master/open-search-20260923/verify_rational_packing.py > inputs/verify_rational_packing.py` (plus reference_U.json and control_packing_at_V.json) and run the control first. No git mutations; <= 3 processes; batches <= 30 min; Python stdlib + Node (floats = discovery only). Report .md writes may be blocked: full report text in the final reply.

Context: Corollary M (TEAM-B-R02-H16-R3, audited by both teams) says every packing with L <= V has >= 2 squares of width > 5479/5000; CM9 (conditional, master review pending) says >= 1 square of width > W = 2289/2000. In the retained pools of cons-free/cons-assembly/cons-sym (teams/team-b/runs/20260923-01/cons-*/pool/), every record with <= 5 squares of width > W has L >= 4.7071068 (4 + 1/sqrt2), the best with exactly 6 is 4.6776483 (> V), and every record with L <= V has exactly 7 — but strata with 2-6 wide squares were never targeted. You may use these pools, E1 (archive/legacy_workspace/candidate_data.json) and E1V (teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json) as seeds: this worker is NOT an independent-of-E1 formulation (say so in every record).

Class N(n, tau): admissible packings in which n designated squares have width <= tau (the other 17-n free), for tau in {W = 2289/2000, 5479/5000}. Enforce the class BY PARAMETRISATION in EVERY stage — search, SLP/deep polish and export (theta = t_tau sin(phi) for designated-narrow squares; free theta otherwise; cons-assembly's B5 30-deg cap was invalidated by an uncapped polish, do not repeat that). Label-swap moves (which squares are designated narrow) keep adjacency free. You may adapt code from teams/team-b/runs/20260923-01/h16/discovery/h16search.js (sq17 mode is N(16, W)), cons-free, cons-assembly, cons-sym (copy into your directory with attribution; record runner hashes in every campaign record).

Order (gating first):
1. Calibration gate (<= 30 min): from NON-E1 starts, N(10, W) must reach U +- 1e-9 and N(11, W) must reach <= 4.6776483 + 1e-7. If either fails, the runner is too weak: repair it, and if it still fails report that first — class results are then uninformative.
2. E1V demotion (7 short local runs, each forcing one of E1's 7 wide squares to width <= W; then j = 2, 3 in a few combinations); also demotion of the 4.6776483 family (cons-sym S001, cons-free F1). Any class packing at L <= V is an EXACT OBSTRUCTION to the target T(k, tau) = "every packing with L <= V has >= k squares of width > tau" with k = 18 - n.
3. Main strata: n = 12 (j = 5 wide) at tau = W and 5479/5000; n = 11 (6 wide); n = 15 at 5479/5000 (actual-packing falsifier of M3); then n = 13, 14 at reduced budget. Only if budget remains: thresholds 25 and 34 deg.
4. Starts: uniform and ring-free starts are REQUIRED as controls next to structured starts (axis frame + tilted core of 17-n squares at a free common angle; shifted rows with a diagonal band; 2-6 tilted squares at gap crossings of 4x4-with-gaps layouts) and demotion starts. Record which start family produced each class best and which squares have an active cap.

Do NOT run the relaxation modes (15 narrow + Z + disk, 14 + 2Z + disk): the h16w worker owns them. Only class optima below 4 + 1/sqrt2 are informative; rows at the cross level must not be presented as new. Any "D6 / tight-core" idea may appear only as a labelled heuristic, never as a claim.

Deliverables: runner + campaign records (master campaign schema) per (n, tau); for each (n, tau) searched, the best exact rational packing in the class (master verifier geometry PASS; exact Sturm comparison with U; exact comparison with V; every designated-narrow width checked <= tau exactly via the rational half-angle tangent) = an exact upper bound on the class optimum; a status table for T(k, tau): EXACT OBSTRUCTION (verified class packing with L <= V) or "not falsified within budget" (no implication); demotion curves. FREEZE rule for any L < U (FROZEN/, exact export, `--require-improvement`, hand-off note for Team A's admit_indep_R2.py). No lower-bound inference anywhere. Final reply under ~600 words plus the full report text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, re-run the runner's smoke test, continue from next_steps; never overwrite earlier campaign records or frozen candidates.
