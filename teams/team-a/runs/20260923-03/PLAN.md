# Team A run 20260923-03: planning wave for queue revision 3

- Trigger: the Team A push watcher (policy: process pinged changes automatically).
  `origin/main` `ba22bc4` holds queue revision 3 and the revised spawner prompt
  ("Mandatory at EVERY run start and new planning wave"; outcome-open
  objective in `control/RESEARCH_PROGRAM.md`). Team B `b81f08e` hands off the
  repaired WP147 producer commit `65d74da`.
- Receipt: `INTAKE.json` (written by `scripts/next_run.py`). Old receipts are
  preserved; continued workers are linked by path.
- `origin/main` is NOT merged: wave 6 of run 01 and the kernel audit of run 02
  are still writing. Inputs are read with `git show <commit>:<path>`.
- Objective (RESEARCH_PROGRAM): OPT is to determine s_17. G (s_17 = U) is a
  testable conjecture and may be refuted; nothing assumes that E1 is optimal.

## Decisions

| Item | Decision |
|---|---|
| A-20260923-006 (RC1 and admission; B candidates) | NEW: `rc1-audit` (analytic), `admission-audit` (code audit plus own independent exact checker and Sturm comparator). Item 6 is standing: B candidates are checked on watcher pings |
| A-20260923-005 (WP147) | analytic and independent replay delivered (run 02); kernel audit RUNNING; deliverable 3 now UNBLOCKED → `wp1-repaired-check` |
| A-20260923-004 (CM9) | delivered (run 02), not rerun |
| A-20260922-001/002 | delivered, not rerun |

## Construction track (required record)

- B leads discovery (B-20260923-004). A audits.
- A's work this wave: an independent exact admission checker, reusable on every
  B candidate export.
- Next falsifiable experiment: the first immutable B candidate, checked for
  exact feasibility and strict L < U against the algebraic U, never a decimal.
- Resources: one audit worker, plus the push watcher to trigger candidate checks.
- Blocker: none; no candidate has been exported yet.
- Prior A evidence: the actual-packing search in `fifteen-core-sanity/` was
  class-restricted and serves only as control evidence (its best class packing
  is at 4+1/sqrt2 > U).

## Continuing (not interrupted)

- Run 01 wave 6: C14 shards and merge.
- Run 02: `wp147-kernel-audit`.

The audit policy is unchanged (proof, repair or counterexample; never votes).
