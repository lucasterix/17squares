# Team A run 20260924-06: plan (queue revision 10)

The intake is `INTAKE.json`: queue revision 10 at `8425ba2`, brief `research/master/status-review-20260924-r10/TEAM_A_NEXT.md` at `2af6078`.
Bounds: 461300/99853 < s_17 <= U. We report exact domains and residuals only. There is no theorem promotion.

## Workers

| Worker | Task | Scope |
| --- | --- | --- |
| c13-t14 (+ adversary) | A-007 | T14-RC, exactly four tilts > 1/64, max tilt in (12, theta*]. It is relaunched unchanged from 20260924-05, where it was stopped before any write. |
| zb-consolidate (+ non-author check) | A-012, part 1 | Versioned ZB metadata, pins, 60-profile scope, dependency list. No bin scan. |
| area-scope (+ adversary if it claims anything) | A-012, part 2 | Is a further area round justified? It needs a named uncovered mixed-angle profile and new information on the 45-degree obstruction. No threshold chasing. |
| c14-residual-ledger | A-007 | Scheduled after c14r2-merge returns. It builds the per-orbit ledger with the coupled {4,138} and two-kernel 15-orbit criteria kept as separate evidence levels. |

Adopted and still running: c14r2-merge, c14-si20-freedisk, admission-release-v11-check.
Resource rule: at most 2 compute processes per worker.

## Wave 2 (still queue revision 10)

Delivered in this run so far:
- zb-consolidate, with its non-author check;
- the round-2 merge and release team-a-c14r2-20260924;
- c14r2-coverage-audit (SOUND);
- c14-residual-ledger.

The remaining C14 complement (L2 + SI20) is constant si 12 and moving si 4 / si 138. New workers, each followed by a non-author adversary and proof-only resolvers:
- `c14r3-moving`: finish si 4 (time only), then si 138 (cost), with both kernels, working on copies only (never resume shards in place).
- `c14r3-si12`: the cheaper sound route for si 12. Route A is the SI20 strengthened relaxation with a pigeonhole argument; Route B is coupled triples. Any rank cut uses the repaired adapter only.
