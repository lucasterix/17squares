# Team B run 20260925-02 — B-20260925-012 (queue revision 30)

Receipt: `INTAKE.json` (source `0f87e23`, queue revision 30). The master admitted
the new global lower bound, so the interval is now 23099/5000 < s_17 <= U. It
closed B-004 under S2 (SN-REDOCK stopped; no Stage W).

B-012 is a single bounded diagnostic
(`research/master/collective-charge-20260925/TEAM_B_NEXT.md`):
- Question: can the admitted complete one-square extension (Q4 v2) give an exact
  repair move on ONE frozen failed state, BEST_P2 / P2-019 of the pilot at
  `76525b12`?
- Procedure: exact unit-frame rational extraction, then the exactly contained
  squares, then the lexicographically first maximum independent obstacle subset,
  then a Q4 v2 contract check, then at most one 60-CPU-s exact extension call.
- Budget: 30 elapsed min, 2 CPU-min, <= 2 processes in total.

Steps, split into two launches so that the author's instance and outcome are
committed before the checker starts:
1. `q4repair` (`prompts/q4repair.md`).
2. The spawner commits.
3. `q4repair-check` (`prompts/q4repair-check.md`, non-author).
