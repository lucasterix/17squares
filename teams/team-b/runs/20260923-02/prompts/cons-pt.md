# Worker prompt: cons-pt (B-CONS free route: parallel tempering over the side length)

Queue task B-20260923-004 revision 2 ("preserve an unrestricted construction
route"; "no repeat of identical seed campaigns without a new mechanism"). The
mechanism (non-greedy acceptance across a ladder of container sides, and seeds
penalised near known basins) was the next experiment recommended by
cons-assembly and cons-free. Launched by the Team B spawner on 2026-09-23. To
resume, relaunch with this text plus the RESUME NOTE.

---

You are Team B construction worker `cons-pt`. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-02\cons-pt\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md, teams/team-b/runs/20260923-02/WORKER_RULES_ADDENDUM.md, teams/team-b/runs/20260923-01/CONSTRUCTION_RULES.md and teams/team-b/runs/20260923-02/CONSTRUCTION_RULES_v2.md (v2 overrides the freeze and provenance parts), PROBLEM.tex, and (via `git show ba22bc4:<path>`) research/master/open-search-20260923/{CANDIDATE_FORMAT.md, campaign.example.json}. Copy the master verifier (`git show ba22bc4:research/master/open-search-20260923/verify_rational_packing.py > inputs/verify_rational_packing.py`, plus reference_U.json, control_packing_at_V.json) and run the control. No git mutations; at most 3 processes; batches <= 30 min with DETERMINISTIC iteration budgets where possible; Python stdlib + Node. Report text in the final reply.

Formulation (FREE: all 17 centres and signed angles free; no class, tilt bound or contact pattern imposed):
- Replica ladder of container sides L_1 < ... < L_R (e.g. R = 8-12 values spanning [4.66, 4.72], denser below U); on each replica, Metropolis moves on the actual-square overlap energy E (separating-axis penetration + wall violations; E = 0 iff admissible) at a replica temperature; periodic replica-exchange swaps between neighbouring sides (accept by the standard detailed-balance rule for the joint energy/side ensemble — derive and state it); adjacency-changing moves (relocate, swap, rotate clusters, angle resample).
- Basin-penalised seeding: a repulsive term (or rejection) near the known structure families (cons-free pool/pool_all.json families, cons-assembly pool/pool_final.json, cons-sym pool/pool.json, E1) using the D4 + relabelling distance; label every batch that uses it. Also run unpenalised control ladders.
- Any replica configuration with E below a small threshold at L_r is polished (free SLP or penalty polish, versioned files) and exported as an actual 17-square configuration with full residuals.
Retention per CONSTRUCTION_RULES_v2 (no tolerance gate; FROZEN/ and NEAR_U/; numeric originals kept; separate exact reconstructions; negative controls injected into the retention path).
Calibration first: a short ladder must reach the U level (E1's structure) from random starts at least once without penalties; if it does not, report the runner as too weak before reading any other result.

Deliverables: runner (pinned hashes), campaign records (master schema; ladder, temperatures, swap rates, seeds/RNG state, iteration budgets, stopping reasons), a pool of distinct final structures with exact exports (master verifier + your own exact check; exact comparison with U), the negative-control output, and a clear attempted-domain statement with NO lower-bound inference. Any exact L < U: FROZEN + `--require-improvement` + hand-off note for Team A's admit_indep_R2.py. Final reply under ~600 words plus the full report text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, re-run the smoke test, continue from next_steps; never overwrite campaign records or frozen/near-U candidates.
