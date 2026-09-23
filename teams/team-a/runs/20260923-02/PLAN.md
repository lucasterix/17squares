# Team A run 20260923-02: plan (queue revision 2)

- Spawner: the Team A takeover spawner (Claude Code, Mac worktree `17squares-team-a`,
  branch `codex/team-a`).
- Intake: `INTAKE.json`, written by `scripts/next_run.py` from `origin/main`
  `a9e5d06` (queue revision 2) and re-read together with the revised
  `prompts/SPAWNER_TEAM_A.md` ("Current priorities — 23 September 2026"),
  `control/MASTER_HANDOFF.md`, `control/MASTER_PLAN.md` and `control/STATUS.md`
  at that commit.
- `origin/main` is NOT merged: waves 5 and 6 of run `20260923-01` are still
  writing in this worktree. Inputs are read with `git show 04b96a7:<path>`.
  The merge waits for a clean boundary.
- Environment: as in run `20260923-01`. The CPUs are shared with the running
  C14 shards, so every worker here uses at most two processes.

## Decisions per queue item

| Item | Rev | Decision |
|---|---|---|
| A-20260923-004 CM9 audit | 1 | NEW: `cm9-audit-analytic` and `cm9-audit-replay`, both non-authors; one resolver per finding |
| A-20260923-005 WP147 cross-audit | 1 | NEW: `wp147-analytic`, and a replay pipeline `wp147-kernel` → six `wp147-shard-*` → `wp147-merge`. Deliverable 3 (WP-1 against a pinned repaired producer commit) is BLOCKED on Team B's handoff |
| A-20260922-001 RP3/RP4 | 2 | delivered; not rerun (evidence in INTAKE.json) |
| A-20260922-002 MP6/MP7 | 2 | delivered; not rerun |
| A-20260922-003 | 2 | closed; the policy stays binding |

## Rules specific to this run

- Audit policy unchanged: objections are resolved by proof, explicit repair
  or certified counterexample, never by votes.
- CM9 (prompt): "Use that coverage only conditionally while audit is
  pending." Nothing here treats CM9 as accepted.
- WP147 (master): WP-1 concerns malformed CLI options and does NOT refute the
  default positive run. The replay must be independent: no producer
  membership or interval routines are imported, and the continuum is covered,
  not a finite angle grid. Rerunning the producer is not independent
  verification.
- Do not divert WP147 into an optimisation contest for a larger L.

## Continuing work (run 20260923-01, not interrupted)

- Wave 5: pinned certificate replays, resolvers, coverage-map-v2, rd-area
  (inside the CM9 cube; continues only as an unconditional hedge), c13-residual,
  ledger-draft.
- Wave 6: seven C14 shards plus a non-author merge (actual-core/foundation
  work that the prompt says to keep alive).
- Fifteen-core closure candidates (`c6f8e6f`, `7bac6d4`) await master
  attention. Team B is cross-auditing them (`xaudit-a-fifteen` at Team A `3952f75`).

## Deliberately not assigned

Repeat RP/MP audits; new count-only work inside the conditional <= 9 deg cube;
a larger-L WP search; Team B's offered VOID2/DTLOFF/DTLWALL/M5 cross-audits
(lower priority than the queue; next boundary).
