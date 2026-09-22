# Team B handoff

Status: round `20260922-01` ACTIVE (started 2026-09-22). No Team B claim is
ready for cross-team audit yet.

- Spawner checkout: separate clone on `codex/team-b` (Windows machine; the Mac
  worktree path in `docs/LOCAL_SETUP.md` is not used here).
- Baseline commit: `c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6` (= origin/main,
  origin/codex/team-a, origin/codex/team-b at start). `run_checks.py` PASS.
- Active run: `teams/team-b/runs/20260922-01/` — `PLAN.md`, `FAMILIES.md`,
  `COVERAGE.md`, `WORKER_RULES.md`, one directory per worker.
- Workers: `lp-branch`, `dtl-audit` (adversary for DTL-DRAFT), `dtl-coupled`,
  `struct-extremal`, `large-band`, `m5-flow` (conditional on RP4).

## Claims offered for Team A audit

None yet. When a claim is offered it will name: immutable producer commit,
exact assertion, evidence paths, replay commands and vulnerable steps.

## Audits Team B owes

- Team A global-facing claims: none handed off yet (Team A branch = baseline).
- DTL-DRAFT (inherited r4 E2): internal adversarial audit in progress (`dtl-audit`).

## Exact remaining gap

G unresolved. Team B has not changed any recorded bound or status.
