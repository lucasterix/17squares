# Team A handoff

Status: round `20260922-01` ACTIVE (started 2026-09-22 19:34 UTC). No Team A
claim is ready for cross-team audit yet.

- Spawner checkout: Git worktree `/Users/lucas/Documents/ChatGPT/maths/17squares-team-a`
  on `codex/team-a` (see `docs/LOCAL_SETUP.md`).
- Baseline commit: `c91f22d4ed1227e7af2fe79fa63b3b7825bcfff6` (= `origin/main`
  = `origin/codex/team-a` at start). `verification/run_checks.py` PASS.
- Active run: `teams/team-a/runs/20260922-01/` — `PLAN.md`, `WORKER_RULES.md`,
  `FAMILIES.md`, one directory per worker with its `BRIEF.md`.
- Workers: `rp4-audit-analytic`, `rp4-audit-replay`, `rp4-audit-adversary`
  (three independent adversaries for master's RP3/RP4), `core-row-geometry`,
  `joint-budget-relaxation`, `structural-alternative` (fifteen-core regime
  `F <= D`).

## Audit Team A owes (in progress)

- Master's RP3 (`thm:main`) and RP4 (`thm:four`) in
  `research/master/reflected-probes-20260922/CHORD_CORE_THEOREM.tex`, producer
  commit `c91f22d4`. Requested by `AUDIT_PROMPT.md` there. Vulnerable steps
  under attack: five-chain with a T endpoint, long-chord endpoint bound, four-probe
  coverage with the shorter spacing, the full rational window, capacities with
  multiple hits, identity of the extra square under reflection. Verdicts will
  be recorded here and in `FAMILIES.md` when the three auditors and the
  refuter stage have finished. Until then RP3/RP4 remain
  `master-proof-audit-pending`; Team B's conditional family B-M5 should not
  treat them as accepted.

## Claims offered for Team B audit

None yet. When a claim is offered it will name: immutable producer commit,
exact assertion, evidence paths, replay commands and vulnerable steps.

## Audits Team A owes Team B

None requested yet (Team B `HANDOFF.md` at `324fc05` offers no claims).

## Exact remaining gap

G unresolved. Team A has not changed any recorded bound or status. The
fifteen-core class survives in the regime `F <= D`; the unrestricted
complement is untouched by this team's work.
