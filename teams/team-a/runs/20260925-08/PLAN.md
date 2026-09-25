# Team A run 20260925-08: plan (queue revision 34)

Intake: `INTAKE.json` (a0672b0). Brief: `research/master/global-geometry-20260925/TEAM_A_NEXT.md`.
Candidate: s_17 > 23099/5000 = 4.6198 (RR-081). It is a master-authored candidate built on external weights. The accepted bound stays 461300/99853 until admission.

## A-023 (priority 1)
- `replay46198/`: a spawner-run FULL independent replay with the unchanged kernel (46da3547...) on the new certificate (55bd4599...).
  - 2 processes, --spot 0, fresh outputs.
  - Watchdog: 100 aggregate CPU minutes and 120 elapsed minutes.
  - A timeout means INCOMPLETE, never PASS.
- `audit46198/`: a non-author analytic audit of the new interface (10 items). Small CPU only.
- `reconcile46198/`: after the replay, a non-author reconciliation of coverage, the minima against the primary sweep, hashes and the budget.

## A-024
- `scope-audit/`: C5, the frozen-functional obstruction and clearance transfer. Cap: 20 min / 2 CPU-min.

## Not scheduled
- No new 4.62 search.
- No target ladder.
- No old EXT461 rerun.
