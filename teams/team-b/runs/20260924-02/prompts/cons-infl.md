# Worker prompt: cons-infl — inflation / feasible-motion comparator (B-CONS, B-20260924-007)

Queue task B-20260924-007 revision 1 ("keep unrestricted actual-packing search
active; Gensane–Ryckelynck gives a concrete inflation, feasible-motion,
shrink/perturb/reinflate comparator; benchmark a bounded reproducible batch
against current search") and B-20260923-004 revision 2. Launched by the Team B
spawner on 2026-09-24. To resume, relaunch with this text plus the RESUME NOTE.

---

You are Team B construction worker `cons-infl`. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-02\cons-infl\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md, teams/team-b/runs/20260923-02/WORKER_RULES_ADDENDUM.md, teams/team-b/runs/20260924-02/WORKER_RULES_ADDENDUM_rev7.md, teams/team-b/runs/20260923-01/CONSTRUCTION_RULES.md and teams/team-b/runs/20260923-02/CONSTRUCTION_RULES_v2.md (v2 overrides freeze/provenance). Copy the master verifier (`git show ba22bc4:research/master/open-search-20260923/verify_rational_packing.py > inputs/verify_rational_packing.py`, plus reference_U.json and control_packing_at_V.json) and run the control. No git mutations; <= 3 processes; deterministic iteration budgets; Python stdlib + Node. Report text in the final reply.

Method source: T. Gensane and P. Ryckelynck, "Improved Dense Packings of Congruent Squares in a Square", Discrete Comput. Geom. 2005 (GR05 in `git show origin/main:research/master/literature-review-20260924/SOURCES.json`; https://doi.org/10.1007/s00454-004-1129-z). Read the paper's method (via WebFetch of publicly accessible versions; record reading depth in SOURCES.md) and implement it YOURSELF: inflation of the squares' size inside a fixed container (or equivalently shrinking the container), feasible-motion / repulsion steps, and shrink-perturb-reinflate cycles, with free angles, positions and contact patterns. Do not download or run external code (spawner approval needed: DOWNLOAD_REQUEST.md).

Tasks:
1. Implement the comparator (pinned file hashes, algorithm version, RNG state, deterministic iteration budgets; retention per CONSTRUCTION_RULES_v2 with its negative controls).
2. Calibration: from random starts the method must reach the U level (E1's structure) at least once; also run it on n = 10 and n = 11 as sanity checks against the values it reaches there (report them; do not rely on external optimum lists as proof).
3. Benchmark on identical budgets against the current Team B free search (reuse cons-free's runner from teams/team-b/runs/20260923-01/cons-free/ as the baseline, copied with its hash; same number of starts / iteration budget / seeds scheme): report the distribution of final L, the distinct structure families reached (D4 + relabelling distance to the pooled families of cons-free, cons-assembly, cons-sym, cons-pt), time per start, and any structure not seen before.
4. Exact exports (master verifier + your own exact check, exact comparison with U) of the best distinct structures; FROZEN/ and NEAR_U/ per rules v2; any exact L < U -> `--require-improvement` and a hand-off note for Team A's admit_indep_R2.py.
No lower-bound inference. Deliverables: runner, campaign records (master schema), pool, exact exports, SOURCES.md, benchmark table. Final reply under ~600 words plus the full report text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, re-run the smoke test, continue from next_steps; never overwrite campaign records or retained candidates.
