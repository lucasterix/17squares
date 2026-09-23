# Team B planning wave — intake-only receipt for queue revision 3

- Checked `origin/main` `ba22bc4` (queue revision 3; RESEARCH_PROGRAM.md; open-search
  campaign). No merge (workers are writing; the protocol says queue refresh does not
  require a merge). Earlier receipts preserved: `../20260923-01/INTAKE.json` (rev 2),
  `../20260922-01/INTAKE.json` (rev 1).
- This is an intake-only directory. All workers live in their original paths
  (`../20260922-01/<worker>/` or `../20260923-01/<worker>/`).

## Decisions (details in INTAKE.json)

| Task | Decision | Paths |
|---|---|---|
| B-20260923-003 WP147 | continued; repair + guard review + independent audit delivered; spawner replay, commit and Team A handoff next | `20260922-01/wpoint`, `20260923-01/wp147-adv`, `20260923-01/wp147-guard-review` |
| B-20260923-004 construction (NEW) | adopt: new persistent family B-CONS with three formulations (two independent of E1 geometry, one labelled E1-local) | `20260923-01/cons-free`, `20260923-01/cons-assembly`, `20260923-01/cons-e1local` |
| B-20260922-001 rev 2 | unchanged; continued | `20260922-01/m5-flow-adv-comp`, `20260923-01/cm9-evade` |
| B-20260922-002 rev 2 | unchanged; continued | `20260923-01/void-couple` |

## Construction track record (required at every planning wave)

- Actual construction work before this wave: none (no actual-packing search family
  existed; relaxation witnesses and fractional packings are not actual packings).
- Launched now: `cons-free`, `cons-assembly`, `cons-e1local` (rules
  `../20260923-01/CONSTRUCTION_RULES.md`, prompts `../20260923-01/prompts/cons-*.md`),
  at most 3 CPU processes each.
- Next experiment: each formulation's first bounded batches (<= 30 min each), with
  campaign records and actual-square exports; exact rational export of the best
  feasible candidates through the master verifier.
- Master verifier pre-test on this machine: `control_packing_at_V.json` passes
  geometry (exit 0), fails `--require-improvement` (exit 1); `test_verifier.py` PASS.
- Operational risk: session usage limits (two interruptions so far). Resumption:
  prompts and CONSTRUCTION_RULES are committed; each worker keeps checkpoint.json;
  the WIP snapshot loop backs up all run directories every 10 minutes.
