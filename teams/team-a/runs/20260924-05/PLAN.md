# Team A run 20260924-05: plan (queue revision 9)

Intake: `INTAKE.json`, receipt of queue revision 9 at origin/main `e4cc84d`
(brief `research/master/progress-review-20260924-late/TEAM_A_NEXT.md` at `74fdea4`, then
`research/master/progress-review-20260924/TEAM_A_NEXT.md`).

**Accepted interval:** 461300/99853 < s_17 <= U (EXT461 accepted by master). OPT and G are open.
Any numerical lower-bound target is compared with 461300/99853. Any new actual packing goes
through exact admission. We report exact excluded domains and residuals, never a completion percentage.

## Decisions

| Task | Decision |
| --- | --- |
| A-20260923-006 (admission v1.1) | ADOPT running author + non-author check (wf_da0ecc51-5a9, runs/20260924-04). No duplicates. |
| A-20260923-007 (C14 domains) | SI20 delivered, no repeat. NEW `si20-depmap` (dependency map for master integration). Repaired rank-cut adapter declared canonical. ADOPT c14r2-merge, c13-residual-2, rd-zone-2 (+xaudit), c14-si20-freedisk (redirect at return). |
| A-20260924-011 (H16W) | Delivered. Review only B's versioned F1/N1/N2 correction when it appears. |
| A-20260923-008, A-20260924-009, A-20260924-010 | Closed; evidence linked. EXT461 section-8 wording: ERRATUM.md added beside the frozen report. |

## Rank-cut rule (binding for every worker from now on)

New rank-cut tiles use only `teams/team-a/runs/20260924-01/resolve/adversary-rks1-f1/c14_rankcut_s1red_repaired.py`
(sha256 d02989df...a858), record the executed adapter's sha256, and load kernels only at their
committed pinned paths. The old adapter is superseded (see `20260924-01/c14-rev5-lemmas/SUPERSEDED_ADAPTER.md`).

## Workers launched in this run

- `si20-depmap` (bounded, read-only consolidation; no new geometry, no repeated audit): see its BRIEF.md.

## Remaining C14 complement (unchanged by this plan)

si 12 (constant), si 111/120 (partial), the moving orbits {30,138} and {4,136}; the round-2 merge
will state the exact residual list. C13 and larger-angle mechanisms continue in their workers.
