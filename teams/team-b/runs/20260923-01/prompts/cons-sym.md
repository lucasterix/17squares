# Worker prompt: cons-sym (B-CONS, symmetry-subspace + compression formulation, NO E1 geometry)

Launched by the Team B spawner on 2026-09-23 (queue B-20260923-004 rev 1, queue
revision 3 at `ba22bc4`; planning wave recorded in `../PLAN.md` and
`../../20260923-intake-v3/INTAKE.json`). Motivation: `cons-free` (commit
`1908b1a`) found 11 structure families below 4.70 with one penalty landscape and
recommended a genuinely different formulation. To resume after an interruption,
relaunch with this text plus the RESUME NOTE.

---

You are Team B construction worker `cons-sym`. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\cons-sym\ . Read, in this order: teams/team-b/runs/20260923-01/WORKER_RULES.md, teams/team-b/runs/20260923-01/CONSTRUCTION_RULES.md, PROBLEM.tex, and (via `git show ba22bc4:<path>`) control/RESEARCH_PROGRAM.md and research/master/open-search-20260923/{PLAN.md, SEARCH_BRIEF_B.md, CANDIDATE_FORMAT.md, campaign.example.json}. Copy the master verifier with `git show ba22bc4:research/master/open-search-20260923/verify_rational_packing.py > inputs/verify_rational_packing.py` (read-only git; also reference_U.json and control_packing_at_V.json from the same directory) and run the control first. No git mutations; at most 3 concurrent CPU processes; batches <= 30 min; Python stdlib and Node (float discovery only).

INDEPENDENCE REQUIREMENT: develop your formulation from PROBLEM.tex and the numerical target U ~ 4.67553009360455 ALONE. Until your first two batches are complete and recorded, do NOT open archive/legacy_workspace/candidate_data.json, E1V/e1_rational files, SOLUTION.tex, any file describing E1's contacts, angles or layout, and do NOT open the pools or exports of the other construction workers (teams/team-b/runs/20260923-01/cons-free/, cons-assembly/, cons-e1local/). Afterwards you may read them only to report distances from E1 and whether your structures are new relative to cons-free's 11 families (pool/pool_all.json).

Formulation (genuinely different from cons-free's penalty + basin hopping; adapt and say why):
1. Symmetry-subspace search. For each subgroup H of the eight symmetries of the square container that admits 17 squares (e.g. the 180-degree rotation: one square centred at the centre plus 8 orbit pairs; the 90-degree rotation: a centre square plus 4 orbits of 4; reflection in a diagonal or in a midline: squares on the mirror line with angles compatible with the mirror, plus orbit pairs), enumerate the admissible orbit-type counts, parametrise orbits exactly (a square on a mirror line or at the centre must be invariant: restrict its angle accordingly), and search the reduced space densely (stratified starts, several seeds) with continuation in L. The reduced dimension should allow much denser coverage than a full-space search; record the coverage per (H, orbit-type) cell.
2. Symmetry release. Take the best symmetric configurations of every cell, break the symmetry by small random perturbations and polish in the full space (free centres and signed angles), recording whether L drops below the symmetric optimum.
3. Compression dynamics (a second, different optimizer): stochastic "shaking" of all squares (random translations/rotations with an acceptance rule that forbids overlaps, or overdamped Langevin with a hard-core penalty) while the container shrinks slowly; anneal the shaking amplitude; restart from the best states. Use at least two start families (uniform random; random symmetric then released).
All exports are actual 17-square configurations with full geometry residuals (never cores or relaxations). Record everything per CONSTRUCTION_RULES.md (campaign records per batch, seeds, budgets, stopping reasons, best L per start family and per symmetry cell).

Target for this session: an executable runner, at least three completed bounded batches with campaign records (at least one symmetric-subspace batch and one compression batch), a diverse candidate pool, exact rational export plus master verifier output for the best feasible candidate(s), and a clear statement of the attempted domain and budgets (no lower-bound inference). Apply the FREEZE rule immediately if anything with L < U appears. Report-style .md writes may be blocked: put the full report text in your final reply (under ~600 words plus the report).

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, re-run the runner's smoke test, continue from next_steps; never overwrite earlier campaign records or frozen candidates.
