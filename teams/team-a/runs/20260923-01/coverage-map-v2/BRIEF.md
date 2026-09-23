# Brief — coverage-map-v2 (update the exact coverage map with this run's results)

Start from `coverage-map/` (COVERAGE_A.md, coverage.json, build/check scripts)
at `7bac6d4`. Add, each at its correct status level (inherited-audited /
Team-A-audited, not master-accepted / candidate with adversary verdict /
conditional with the dependency named):
- TEAM-A-R02-FIFTEEN (fifteen-core closure; three routes; closure-writeup and
  its adversary; audit-shared-deps). Regime R-A disappears at the
  Team-A-audited level: n(1/64 rad) >= 3. State which route and dependency
  gives which status (JX-R needs no STRUCT; JX needs STRUCT and not SC1; and
  so on).
- M1+ (`fourteen-core`): at most 15 squares with tilt <= 1.28 deg.
- BGA, BGA-CURVE, BGA-COUNT, BGA-C14 (`c14-hole-placement`, adversary
  SOUND): at most seven tilts > 1/64 forces a tilt > 8.25 deg; C14 needs
  t_max > 11.05 deg.
- C13-AREA, C13-AREA-RC, C13-T15NU, C13-NUFF1, C13-NURP (conditional),
  C13-FOOT (`thirteen-core`, adversary SOUND), including its by-products:
  all tilts <= 8.28 (8.17, 7.82) force k >= 7 (7, 8).
- C14-MAP / T16 / T15 tables (`fourteen-core`, adversary SOUND).
- TEAM-A-R02-FCUB (a class packing at 4+1/sqrt2) as an upper witness for the
  fifteen-core class, not a lower bound.
- Include items that are still GAP or pending (HP-CLASS, PAT) only as pending.
Recompute the unions and the complement, and re-rank the frontier. Describe
exactly the new residual regimes (for example R-B': C14 with t_max > 11.05
and ...; R-C': t1 > 11.18 and ...; R-D': k >= ?, theta_max in ...). Check
that E1 lies in the complement. Deliverables: `COVERAGE_A2.md` (or `.txt`),
`coverage2.json`, and a checker, all in this directory.
