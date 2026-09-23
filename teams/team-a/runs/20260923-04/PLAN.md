# Team A run 20260923-04: queue revision 4 receipt and resource-stop plan

- Receipt: `INTAKE.json` (`scripts/next_run.py`, `origin/main` `be99299`, queue
  revision 4). Read with it: `prompts/SPAWNER_TEAM_A.md` and
  `research/master/state-review-20260923/TEAM_A_NEXT.md` (input `4c58761`).
- Master ACCEPTED WP147 (147/32), CM9 (some tilt > 9 deg), F15 via Route I-X
  (the Team A fifteen-core closure, on TKPG/TA1 plus the discharged W1-W5), and
  the analytic RC1. Interval: **147/32 <= s_17 <= U**. OPT and G are open.
- **Resource stop:** the subagent weekly usage limit was reached around
  22:30 CEST on 23 September (reset 25 September, 14:00 Europe/Berlin). No new
  workers can run until then. Exact state and next steps: `RESUME.md`.

## Decisions (see INTAKE.json)

| Task | Decision |
|---|---|
| A-20260923-007 C14 residual (priority 8) | adopt c14r2-*, c14-orbit20, c13-residual-2, rd-zone-2; finish the coupled kernel, the dependency audit, the merge and the certificate package after the reset |
| A-20260923-006 admission release (priority 10) | consolidate A7-A10 + R2 into a versioned release, then a non-author check; candidate checks stay active |
| A-20260923-008 WP-2 (priority 12) | wait for B's pinned repair, then a bounded non-author review |
| 001/002/004/005 | closed by master; evidence preserved |

## Current C14 residual (conditional on C14-TOK/C14X; not a fraction of the unrestricted problem)

- The wave-6 two-kernel common decoupled closure (`cbdaffe`): 19/21 constant and
  175/190 moving orbits.
- Round 2, finished shards (producer kernel only; NOT yet re-checked by the
  non-author kernel):
  - si 166 and si 168 closed, decoupled (mov-b);
  - si 182 closed, decoupled (mov-c);
  - si 185 closed ONLY with coupled mcpairs (mov-c), so it stays open until
    the non-author coupled kernel exists.
- si 20: all 10 relaxation witnesses are killed by the new Lemma S1
  (c14-orbit20; adversary SOUND except a GAP on LOST). A complete tiling of
  the strengthened relaxation is partial (pp 0.41, pm 0.21 of the domain).
- Open/interrupted: si 12 (const12), moving {30,138} (mov-a), {4,136} (mov-d),
  {8,111,112,120,123,155,186} (mov-coupled).

## Construction track

B leads. No candidate below U has been exported (B-CONS: four formulations,
none below U; its best new local optimum is 4.6816895). Our checker is
ready (`20260923-03/CANDIDATE_CHECK_TOOL.md`). Blocker: none on the
mathematics; the resource stop applies to any new A worker.

## Wave 1 of run 04 (2026-09-23 ~23:45, after the usage-limit reset)

Queue revision 4 is unchanged (`be99299`); the receipt covers this wave. Team B
has not yet delivered a WP-2 repair.
- `launch_run04_c14.js`:
  - resume the round-2 shards const12, mov-a, mov-d and mov-coupled, and
    c14r2-kernelA-coupled (each continues in its run-03 directory);
  - c14-orbit20-2 (a certified tiling of si 20 with S1), plus its adversary;
  - a resolver for the xaudit-c14-orbit20 LOST gap;
  - then the two-kernel round-2 merge (including mov-b and mov-c).
- `launch_run04_research.js`:
  - resume c13-residual-2 and rd-zone-2 (the latter must add domains
    outside the accepted CM9 cube), each with its adversary;
  - c14-dep-audit, coverage-map-v3;
  - admission-release, plus a non-author release check.
- Certificate package (per the user's decision): compressed GitHub release
  assets, built by the spawner (see CERT_RELEASE.md once published).
