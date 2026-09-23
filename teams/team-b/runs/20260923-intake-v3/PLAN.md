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

### Update 2026-09-23 (construction track)

- `cons-e1local` (labelled E1-local) delivered, commit `bbbf6ce`: 3,621 recorded
  runs near E1, every final L >= U within float noise; nothing frozen. Numerical
  first-order local optimality of E1 in all 512 linearised contact cases (not a
  certificate; second order open). Next-best local minima U+0.002118, +0.003045,
  +0.003396, +0.004595. Five best groups exported exactly: all pass the master
  verifier's geometry and all compare greater than U. Spawner replay:
  `exact/cand_final_rank1.json` geometry exit 0, L = 46755300936046691/10^16.
- Blocker for the local track: none; it is closed as uninformative near E1 (no
  lower-bound implication).
- Next experiment: the far-from-E1 formulations `cons-free` and `cons-assembly`
  continue (independence rule: no E1 geometry before their first two batches);
  any L < U triggers the FREEZE rule, `--require-improvement`, and an immutable
  handoff to Team A's candidate checker (now
  `runs/20260923-03/resolve/adversary-admit-f0/repaired/admit_indep_R2.py`, sha256
  `6549fc62…87ae`, per Team A `CANDIDATE_CHECK_TOOL.md` at `02f79d0`).
- `cons-free` delivered (`1908b1a`): no L < U; E1's structure rediscovered from
  random starts; 11 structure families below 4.70. Next experiment: `cons-sym`
  (symmetry subspaces + release + compression dynamics), launched 2026-09-23.

