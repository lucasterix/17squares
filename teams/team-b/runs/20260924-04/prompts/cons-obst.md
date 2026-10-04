# Worker prompt: cons-obst — obstacle-first construction screening (B-CONS)

Queue task B-20260923-004 revision 3 (master `e4cc84d`, queue revision 9; brief
`research/master/progress-review-20260924-late/TEAM_B_NEXT.md`: "Adopt the
proposed obstacle-first construction experiment with a finite, reproducible
budget, followed by actual-square placement and exact admission. Preserve a
free-pose comparator."). Launched by the Team B spawner on 2026-09-24. To resume,
relaunch with this text plus the RESUME NOTE.

---

You are Team B construction worker `cons-obst`. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-04\cons-obst\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md, teams/team-b/runs/20260923-02/WORKER_RULES_ADDENDUM.md, teams/team-b/runs/20260924-02/WORKER_RULES_ADDENDUM_rev7.md, teams/team-b/runs/20260923-01/CONSTRUCTION_RULES.md and teams/team-b/runs/20260923-02/CONSTRUCTION_RULES_v2.md (v2 overrides freeze/provenance). Copy the master verifier (`git show ba22bc4:research/master/open-search-20260923/verify_rational_packing.py > inputs/verify_rational_packing.py`, plus reference_U.json and control_packing_at_V.json) and run the control. No git mutations; <= 3 processes; DETERMINISTIC iteration budgets; Python stdlib + Node. Report text in the final reply.

Accepted facts to respect (queue revision 9): 461300/99853 < s_17 <= U (EXT461 accepted); every packing with L <= V has tau1 > 9 deg (CM9), tau2 > 5.79 deg (H16-R3), tau3 > 1/64 rad (F15); H16W/M3 (tau3 > t(21/20) ~ 2.9416 deg) is audited by both teams, pending master. So any packing below U has at least three substantially tilted squares; E1 has seven (tilts near 36.6 and 39.8 deg) and ten axis squares.

Geometry to reuse (read, do not re-audit): the master's centre-capacity route (research/master/new-routes-20260924/NEW_ROUTES.tex, REPORT.md) and Team B's exact implementations: teams/team-b/runs/20260924-01/er6-audit/ (er6_lib.py: available-centre region = container minus open Minkowski sums, half-open strips, exact greedy capacities), teams/team-b/runs/20260924-03/er6-plus/ (erp_kernel.py), teams/team-b/runs/20260924-01/rti-flow/ (strip/flow bound). Copy code with attribution; the screening is discovery, not a proof.

Experiment (finite, reproducible):
1. Obstacle sets: choose k in {3, ..., 8} tilted obstacle squares with frames and positions drawn from (a) perturbations and re-arrangements of E1's tilted cluster (different subsets, mirror/rotation of the cluster, shifted along walls), (b) the tilted parts of the other recorded low structure families (cons-free/cons-assembly/cons-sym/cons-pt pools: e.g. the 4.6776483 family), and (c) a stratified random family of tilted groups at common or two angles in [10, 45] deg placed in corners/along walls. Record the exact generation rule and seeds.
2. Screening: for each obstacle set at a target side L_t slightly below U (e.g. U - 1e-4 and U - 1e-3) compute the exact (or conservative) available-centre capacity for the remaining 17-k near-axis squares (axis cores, and also cores for small tilt bounds); keep only sets whose capacity (strip sums in both directions, and the flow bound) is >= 17-k. This is a NECESSARY-condition screen only — positive capacity is not a packing.
3. Placement: for every surviving set, solve actual-square placement of all 17 squares (obstacles free to move slightly, remaining squares with free tilt and position) by a penalty/SLP method with the side minimised; export actual configurations with full residuals.
4. Exact admission: rational reconstruction and the master verifier (plus your own exact check) for the best distinct results; retention per rules v2 (FROZEN/ for any float side < U, NEAR_U/ for [U, U + 1e-6]); `--require-improvement` and a Team A hand-off note for any exact L < U.
5. Free-pose comparator: run a free (unrestricted) search on the same total budget (reuse the pinned cons-pt or cons-free runner, copied with its hash) and compare hit rates and the best L.
Report: the screen statistics (how many obstacle sets pass the capacity screen, how many lead to actual packings below 4.70, the best L per obstacle family), the comparison with the free comparator, and the attempted domain. No lower-bound inference; a screen failure excludes nothing unless proved as an exact continuum statement (not required here).
Deliverables: runner(s) with pinned hashes, campaign records (master schema), pool, exact exports, SOURCES.md if external methods are used. Final reply under ~600 words plus the full report text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, re-run the smoke test, continue from next_steps; never overwrite campaign records or retained candidates.
