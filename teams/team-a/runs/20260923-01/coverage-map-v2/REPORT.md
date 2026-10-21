# REPORT — coverage-map-v2 (Team A run 20260923-01, wave 5)

Status: IN PROGRESS. Synthesis worker; inputs read-only at commit 7bac6d4.

- Claim ID / approach family: coverage synthesis (no new packing theorem).
- Producer and immutable base commit: coverage-map-v2 worker; inputs at 7bac6d4.
- Status: in progress.

## Progress log

- Read: WORKER_RULES, AGENTS, PROBLEM, STATUS, PROTOCOL, claims.json, templates, PLAN, WAVE2-5,
  BRIEF; coverage-map v1 (COVERAGE_A.md, coverage.json); results + adversary verdicts of
  closure-writeup / xaudit-closure-writeup, audit-shared-deps, fifteen-core-sanity /
  xaudit-fifteen-core-sanity (FCUB), fourteen-core / xaudit-fourteen-core + resolvers f0-f2,
  c14-hole-placement / xaudit-c14-hole-placement (BGA family), thirteen-core /
  xaudit-thirteen-core (C13 family), ff1-manuscript-audit, e1-exact-at-U, sc1-audit,
  chain-audit-tkpg-ta1, mp-audit-*, verify-x5-repair. All at 7bac6d4 (worktree identical for
  these paths; untracked c14-struct-decide is live wave-3 work and NOT used).
- Method: every profile-level result is modelled as a down-closed set in the sorted tilt
  profile (orthant rules, FC1 b-sum, monotone envelopes of the area budgets). Down-closure
  reduces "all profiles with k tilted and tau_1 <= T are excluded" to one maximal profile.
- Kernel cm2_kernel.py self-test PASS. Build running.
