# Worker prompt: cons-assembly (B-CONS, structured assemblies with changing adjacency)

Launched by the Team B spawner on 2026-09-23 (queue B-20260923-004). To resume
after an interruption, relaunch with this text plus the RESUME NOTE.

---

You are Team B construction worker `cons-assembly`. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\cons-assembly\ . Read, in this order: teams/team-b/runs/20260923-01/WORKER_RULES.md, teams/team-b/runs/20260923-01/CONSTRUCTION_RULES.md, PROBLEM.tex, and (via `git show ba22bc4:<path>`) control/RESEARCH_PROGRAM.md and research/master/open-search-20260923/{PLAN.md, SEARCH_BRIEF_B.md, CANDIDATE_FORMAT.md, campaign.example.json}.

INDEPENDENCE: design your families from first principles. Do NOT open E1's data or layout (archive/legacy_workspace/candidate_data.json, E1V/e1_rational files, SOLUTION.tex) until your first two batches are complete and recorded; afterwards only to report distances from E1.

Formulation (different information from a pure random search): STRUCTURED combinatorial assemblies followed by continuous local optimization and adjacency-changing moves. Build a generator of layout families, for example: axis-parallel rows/columns along walls with an interior cluster of k tilted squares sharing one orientation (k = 1..9, several cluster shapes); staggered rows; two tilted clusters with different orientations; tilted diagonal bands; "grid minus holes plus inserted tilted squares"; blocks of 2x2 or 3x3 rotated as a unit. Instantiate each family with free parameters (cluster tilt, offsets, which wall rows are present), then run a local optimizer that minimizes L under exact-geometry penalties with ALL squares free (the family only seeds the start; it is not imposed), plus moves that change which squares neighbour each other (swap a tilted and an axis square, move a square between rows, reinsert the worst square). Explain why these families explore arrangements a uniform random start rarely reaches. Record everything per CONSTRUCTION_RULES.md, including per-family budgets and best L per family.

Target for this session: an executable generator + optimizer, at least three completed bounded batches over different families with campaign records, a diverse candidate pool (best per family), exact rational export + master verifier output for the best feasible candidate(s), and an honest attempted-domain report. Apply the FREEZE rule immediately if anything with L < U appears.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, re-run the smoke test, continue from next_steps; never overwrite earlier campaign records or frozen candidates.
