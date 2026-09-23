# Team B construction family (B-CONS) — shared rules

Queue task B-20260923-004 (revision 3, master `ba22bc4`, input commit
`00050cf`). Governing policy: `control/RESEARCH_PROGRAM.md` and
`research/master/open-search-20260923/{PLAN.md, SEARCH_BRIEF_B.md,
CANDIDATE_FORMAT.md, campaign.example.json}` — read them via
`git show ba22bc4:<path>` (they are on origin/main; do NOT merge or checkout).
Also follow `WORKER_RULES.md` of this run (no web, no git mutations, only your
own directory, line-ending rule, checkpoint.json after every concrete result).

## Objective (outcome-open)

Find ACTUAL admissible packings of 17 closed unit squares in [0,L]^2 with L < U,
where U ~ 4.67553009360455 is the unique root of the archived degree-18
polynomial in (9351/2000, 11689/2500). Determine s_17; do not presume E1 is
optimal. A failed search proves NO lower bound and excludes nothing.

## Hard rules for search

1. Validate ACTUAL square geometry: all 68 vertices against the four walls and
   all 136 pairs via the separating-axis test on the four edge normals of each
   pair. Never shrink squares, allow overlap, or report cores, line budgets or
   any relaxation as a packing.
2. Pending exclusions (CM9, RP4, FRAME, ...) may be used as diagnostics but NOT
   as hard search restrictions (they are not all accepted).
3. Discovery may use floats, penalties, continuation, stochastic moves; Node.js
   v24 is available for speed. Use at most 3 CPU processes (the machine is
   shared with other workers). Bounded batches (each <= ~30 min wall); run
   several batches in your session; checkpoint between batches.
4. Every batch gets a campaign record (schema of campaign.example.json):
   campaign_id, family, runner path, seed(s), start family, uses_E1_geometry,
   free variables, imposed restrictions, actual budget (wall time, iterations,
   restarts), termination reason, candidate paths, best numerical side, minimum
   wall and pair residuals with the residual convention stated (nonnegative =
   feasible; pair residual = max over the four axes of the separation gap
   min(B)-max(A) or min(A)-max(B)), exact_check status, lower_bound_implication
   "none", next_experiment.
5. Candidate pool: keep a small diverse pool of the best feasible and
   near-feasible configurations (decimal exports with >= 17 significant digits:
   L, and for each square x, y, theta), clustered modulo relabelling and the 8
   container symmetries (state that clustering is post-hoc, not imposed).
   Report distance from E1 by an explicit metric (e.g. minimal over relabellings
   and container symmetries of max centre distance plus max folded-angle
   difference), or state the independent initialization.
6. Exact export: for the best feasible candidates build an exact rational
   candidate in CANDIDATE_FORMAT.md (rational half-angle t -> c = (1-t^2)/(1+t^2),
   s = 2t/(1+t^2); rational centres; strict margins; inflate L only as much as
   needed and only while L < U when claiming improvement) and run the master's
   exact verifier (copy it into your directory with
   `git show ba22bc4:research/master/open-search-20260923/verify_rational_packing.py > inputs/verify_rational_packing.py`,
   same for `control_packing_at_V.json`; first confirm the control passes
   geometry and FAILS `--require-improvement`). Keep numerical originals and
   exact reconstructions as separate files.
7. FREEZE rule: if any numerical candidate has L < U with feasible actual
   geometry (all residuals >= 0 up to float noise), immediately write it to
   `FROZEN/` (all data, residuals, seed, runner and source commit), attempt exact
   rational certification with `--require-improvement`, record the result, and
   report it prominently in your final reply (a certified L < U is a major
   result: it refutes G; it must go to Team A for audit). Never discard a
   pending candidate because certification failed; record why.

## Deliverables (final reply under ~800 words plus full report text)

Executable runner(s) with replay commands; completed campaign records; the
candidate pool with exact decimal data and residuals; exact rational candidates
and verifier outputs where available; the attempted domain and budget; why the
next batch explores different configurations; no lower-bound inference.
