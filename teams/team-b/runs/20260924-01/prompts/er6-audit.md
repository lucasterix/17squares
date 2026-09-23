# Worker prompt: er6-audit (non-author audit of the master's ER6 centre-capacity exclusions)

Queue task B-20260924-006 revision 1 (master `14a1856`, input `1184c11`).
Launched by the Team B spawner on 2026-09-24. To resume, relaunch with this text
plus the RESUME NOTE.

---

You are Team B auditor `er6-audit`. You did NOT author ER6 or its code (the master did). Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-01\er6-audit\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md and teams/team-b/runs/20260923-02/WORKER_RULES_ADDENDUM.md (plus: H16-R3 is now master-accepted). No git mutations (read master files with `git show origin/main:research/master/new-routes-20260924/<file>`; copy inputs into your directory if you need them locally); stdlib Python with Fractions; explicit raises (never assert-only certificates, never -O); newline='\n'; checkpoint.json; <= 2 processes. Write AUDIT.md if allowed, otherwise put the full audit text in your final reply.

Objects: research/master/new-routes-20260924/NEW_ROUTES.tex (section "Available centres and persistent square placements": Theorem "Strip capacity of the available-centre set", Corollary "A further finite coupling"; section "Five robust six-obstacle exclusions": Lemma "Guaranteed inner obstacle", Theorem "Computed restricted exclusions"), REPORT.md, TEAM_B_NEXT.md, robust_erosion.py / robust_erosion_result.json, centre_capacity.py / centre_capacity_result.json, capacity_replay.json, replay_capacity.py, line_capacity.py / line_comparison.json, and the pinned E1V construction referenced there. Do NOT import the master's code; write your own.

ER6 claim (read the exact statement in the .tex): with the seven tilted reference squares S = {0,3,4,5,7,8,13} of the pinned E1V construction, for each r in {0,4,5,8,13} keep the six frames S\{r}; each of the six actual unit squares may deviate by at most rho = 1/128 in each centre coordinate and each cos/sin frame component (actual frames still unit frames); then eleven unit squares of unsigned tilt <= 1/64 cannot be added at L <= V = 11689/2500 (centre-capacity bound 10 in each of the five cases).

Audit, in this order:
1. Lemma "Guaranteed inner obstacle": every perturbed square contains its reference-oriented concentric square of side 15/16 — re-derive the support-function bound exactly (all sign cases, the unit-frame constraint).
2. Every near-axis square (tilt <= 1/64) contains an axis-parallel concentric core of side 64/65 — re-derive.
3. Centre region: forbidden sets are OPEN Minkowski sums (obstacle core + placed core), so contact is allowed; containment in [0,V]^2; check the open/closed conventions, including point and segment components of closed projections.
4. Strip capacity theorem: half-open strip assignment of centres (width b), b-separation of centres within a strip (why two cores' centres in one strip are >= b apart in height), the exact greedy one-dimensional packing number of a union of closed intervals, and the sum bound. Check the phase alpha per case.
5. Recompute ALL five upper bounds of 10 with your own exact projection code (exhaustive over strips; exact rational arithmetic), and the successive capacities per strip as tabulated (4,1,2,3 / 4,1,1,1,3).
6. Controls: the original seven-obstacle / ten-square admitted construction must remain allowed (bound >= 10, all ten centres admissible) for b = 1 and b = 64/65; the slanted-corridor example (integrated vertical capacity one, no admissible centre); meaningful boundary mutations (closing an open set, shifting a strip boundary into the other half-open convention, omitting a point/segment component, omitting one obstacle piece, enlarging rho beyond 1/128) — each must change a result in the expected direction or be shown harmless.
7. Line comparison: for the SAME six shrunken obstacles and b-cores, recompute exactly both whole-container single-direction TI counts (vertical and horizontal) and confirm both are >= 11 while the centre bound is 10. This comparison is only against these two line tests, not every RTI refinement.
8. Scope: ER6 does not assert that all packings contain one of these neighbourhoods; confirm no text claims otherwise; E1 (seven tilted, ten near-axis) is not excluded.
Verdicts per item: SOUND / SOUND-WITH-REPAIR (exact repaired statement) / FALSE (exact counterexample) / INCOMPLETE. Final reply under ~700 words plus the full audit text; state which of your checkers an independent replay should run (commands and expected outputs).

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
