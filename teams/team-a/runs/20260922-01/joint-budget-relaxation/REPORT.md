# Claim or experiment — joint-budget-relaxation (family A-JOINT)

- Claim ID / approach family: TEAM-A-R01-JOINT / A-JOINT joint chord budgets on the pinned relaxation
- Producer and immutable base commit: worker `joint-budget-relaxation`, baseline `c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6`
- Status: IN PROGRESS (report created at start; updated after every concrete result)
- Exact domain and quantifiers: family C's relaxation `R(r, kappa)` at the official scale
  (`V = 11689/2500`, `s = 3937/4000`, `d = 3693/5000`, `gamma = 1689/2500`), regime `F <= D`.
  This is a RELAXATION of the fifteen-core class, not a packing.
- Exact statement: (to be filled)
- Dependencies: (to be filled)

## Log

- [start] Read WORKER_RULES, AGENTS, PROBLEM, STATUS, PROTOCOL, claims.json, templates, BRIEF, PLAN, FAMILIES.
  Next: read family-C REPORT section 1, xaudit-C REPORT, pairgeom.py (read only, not imported), PAIR-WITNESS files.
- [task 1 DONE] `myR.py` (own exact evaluator, Fraction, one-sided limits on knot-free sub-intervals split at
  vertex knots and kappa breakpoints; SAT disjointness; no import from pairgeom.py). `regressions.py` replays
  exactly: PAIR-WITNESS -> exactly one violated atom, `row C2 full sum on (27071/10000,11811/4000)`, excess
  5157563/8400000; s' witness -> 25 atoms, none violated, max non-kappa signed margin -189/90200000; the same
  pair at the official scale fails 3 atoms (max 1839259/34332375000, as xaudit-C recorded); N1 -> exactly the
  four recorded atoms with the recorded values, total 310885575257/2353338951000000. Output: `regressions.json`.
  Replay: `/opt/homebrew/bin/python3 regressions.py` (expected last line `ALL PASS`).
