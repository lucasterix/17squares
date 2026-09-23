# Team B worker rules — addendum for run 20260923-02 (queue revision 4)

Read `../20260923-01/WORKER_RULES.md` first; everything there still applies
(sources, one writable directory, no Git mutations, Python stdlib + Node,
exact arithmetic for certificates, never `python -O`, newline='\n',
checkpoint.json, blocked report writes -> report text in the final reply).
Workers of this run write under `teams/team-b/runs/20260923-02/<worker>/`;
resumed workers keep their `20260923-01` directory.

Changes at queue revision 4 (master `be99299`, review input `4c58761`,
`research/master/state-review-20260923/TEAM_B_NEXT.md` and `REPORT.md`):
- ACCEPTED by master: WP147 (s_17 >= 147/32 = 4.59375, unrestricted), CM9 (every
  packing with all tilts <= 9 deg is excluded at L <= V, no count restriction),
  F15 via route I-X (every packing with >= 15 tilts <= 1/64 rad is excluded),
  RC1's analytic lemma. The current interval is 147/32 <= s_17 <= U. Do not start
  count-only refinements inside the CM9/F15 excluded sets.
- H16-R3 (Corollary M: >= 2 squares of width > 5479/5000) is audited by both
  teams and awaits master review: cite it as a dependency, not as accepted.
- Construction: `CONSTRUCTION_RULES_v2.md` in this run (no tolerance gate;
  retain every apparent below-U or near-U candidate; pinned hashes, RNG state,
  deterministic budgets; negative controls).
- Weighted points: neither the old 4.64 nor the reported 4.65625 ceiling is
  accepted; do not call the family closed.
- Sorted-tilt language: accepted necessary conditions at L <= V are tau1 > 9 deg
  and tau3 > 1/64 rad (tau1 >= ... >= tau17 the ordered unsigned tilts);
  H16-R3 would add tau2 > 5.79 deg. These combine through sorted tilts only.
- Machine: 16 cores shared by all workers; respect the process limit in your
  prompt.
