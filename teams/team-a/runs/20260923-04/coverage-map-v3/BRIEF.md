# Brief — coverage-map-v3 (updated sorted-tilt coverage ledger)

Start from `teams/team-a/runs/20260923-01/coverage-map-v2/` (commit `061367e`) and
update it to master's canonical state at `be99299` (`control/STATUS.md`,
`control/claims.json`, `research/master/state-review-20260923/REPORT.md` at
`4c58761`):
- ACCEPTED: WP147 (147/32), CM9 (the whole all-tilts <= 9 deg cube at
  L <= V), F15 via I-X (at least three tilts > 1/64), RC1.
- CONDITIONAL / candidate: H16-R3 (Team B; Team A cross-audit SOUND,
  `teams/team-a/runs/20260923-03/xaudit-b-h16/`): tau_2 > 5.79 deg. Also the
  C14 results (19/21 constant, 175/190 moving, plus round 2 where finished),
  the C13 family, BGA/C13-AREA, RD-EXT, and the si-20 kill by S1.
Coordinates are the sorted unsigned tilts tau_1 >= ... >= tau_17 with
k = n(1/64 rad). Deliver `COVERAGE_A3.md` (or `.txt`), `coverage3.json` and a
checker: unions per status level (accepted / Team-A-audited / candidate /
conditional), the exact complement, where E1 lies, the frontier ranking, and
explicitly which regions are NEW relative to CM9 plus F15. Also say what a
complete C14 closure would and would not change (four or more large tilts,
including E1's seven, remain).
