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

## Research wave (planning wave inside run 03, 2026-09-23 ~15:40)

Intake check: `origin/main` is still `ba22bc4` (queue revision 3), so
`INTAKE.json` of this run covers this wave. There are no new master tasks.
CPU load is falling (wave 6's shards are done; its merge is running).

| Worker | Family | Why now |
|---|---|---|
| `c14-orbit20` | A-14 | shard const-0 found EXACT coupled R14 ∧ X14 witnesses in constant orbit {(1,1),(2,2)}. Decisive question: are they realizable as actual packings at L <= V? Then name the lost information and give a proved strengthening |
| `rd-zone-2` | area/zone (RD) | RD-EXT's named next step. Team B's CM9X shows line mass cannot pass 9 deg; area zones can. 11.18 deg would absorb the lower parts of R-B'/R-C' |
| `c13-residual-2` | A-13 | c13-residual's named next step: couple both directions for moving three-hole patterns |

Construction track: unchanged (B leads; A's candidate tool is ready in
`CANDIDATE_CHECK_TOOL.md`; no candidate has been exported). `c14-orbit20`'s
actual-packing search is class-restricted control evidence, not an
improvement search. After the wave-6 merge: a second C14 shard round for the
time-limited open orbits.

## C14 round 2 (after the wave-6 merge `cbdaffe`: 19/21 constant, 175/190 moving excluded)

Six shards (si 12; moving {30,138}, {166,168}, {182,185}, {4,136}; coupled
mode for {8,111,112,120,123,155,186}); a non-author coupled-row kernel
extension (`c14r2-kernelA-coupled`); and a two-kernel merge. si 20 is left to
`c14-orbit20`, which runs in parallel.
