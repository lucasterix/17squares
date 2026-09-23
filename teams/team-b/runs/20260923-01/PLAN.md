# Team B round 20260923-01 — plan

- Spawner: Team B (Windows clone `17squares-team-b`, branch `codex/team-b`).
- Start: 2026-09-23, after the second usage-limit interruption of round
  20260922-01 (all workers stopped; files intact; WIP backup current).
- Base: `origin/main` `a9e5d06` merged at the clean boundary (`6c33521`);
  `verification/run_checks.py` PASS (705 hashes, 17 claims, 30 certificates;
  frozen WP-1 counterexamples reproduced).
- Intake: `INTAKE.json` written by `scripts/next_run.py` (queue revision 2).
- Team A state read: `origin/codex/team-a` `3952f75` (run 20260923-01: fifteen-core
  closure candidates via three routes; cross-audits of Team B claims delivered;
  CM9 audit and external WP147 audit assigned to Team A).
- Worker rules: `WORKER_RULES.md` (this run). Prompts (verbatim) in `prompts/`.

## Decisions on queue items (revision 2)

| Task | Decision | Worker(s) / directory |
|---|---|---|
| B-20260923-003 (P5) WP147 repair + audit | ADOPT, highest priority. Producer `wpoint` (continued) repairs WP-1 (option guards, integer validation, complete-task accounting, regression controls), completes the standalone proof without an assumed ceiling, re-runs the frozen 147/32 certificate. Independent non-author `wp147-adv` writes its own exact checker from the frozen inputs in `research/master/wp-review-20260923/inputs/` (continuum; four separate verdicts). After the repair, non-author `wp147-guard-review` reviews the guards and the completed proof. Then immutable handoff to Team A. No larger-L chasing in this assignment (the 1178/256 certificate and the nu* ceiling witness already in `wpoint/` are preserved, reported as separate unreviewed items). | `runs/20260922-01/wpoint/` (continued); `runs/20260923-01/wp147-adv/`; `runs/20260923-01/wp147-guard-review/` |
| B-20260922-001 rev 2 (P15) reconcile m5 with CM9 | FINISH (no redirect, no new count-only work inside the 9-degree cube). m5-flow is complete (M5..M12, conditional on D1-D3); analytic adversary SOUND-WITH-REPAIR (coverage example repaired). The interrupted computational adversary `m5-flow-adv-comp` is resumed only to FINISH its bounded audit. A separate CONDITIONAL coverage ledger records that CM9, if accepted, contains every M5..M12 domain (all have max tilt <= 8.28 deg < 9 deg). Reusable items for the > 9 deg domain: the exact m = 10 obstruction (positional system feasible without dense probes) and the dense/wall-aware gap-probe constraint. | `runs/20260922-01/m5-flow/` (done), `runs/20260922-01/m5-flow-adv-comp/` (resumed) |
| B-20260922-002 rev 2 (P20) global routes | Deliverables: (i) immutable handoff linking completed candidates and Team A cross-audit repairs (spawner, from Team A `xaudit-b-*` / `resolve/xaudit-b-*` at `3952f75`); (ii) R_off anchored failure: already answered by a certified STRONGER relaxation witness (R_off + R4' at 46731/10000 = 4.6731, `dtl-offset/witness_roffA_L46731.json`, internally audited SOUND), and by DTLWALL (container-aware rules defeat all R_off witnesses; positive-domain exclusion open); the interrupted adversary `dtl-wall-adv` is resumed to finish; (iii) family registry with precise blocked scopes (spawner). | `runs/20260922-01/dtl-wall-adv/` (resumed) |

## Protocol duty (not a queue item)

Team A invites a Team B cross-audit of one route of its fifteen-core closure
(TEAM-A-R02-FIFTEEN): worker `xaudit-a-fifteen`, read-only detached review
worktree `../17squares-review-a-fifteen` at `3952f75`.

## Not assigned this round (and why)

- New count-only or decimal refinements inside the <= 9 deg cube (queue rev 2).
- Larger-L weighted-point certificates (WP147 has priority; bounded audit first).
- Relaunching finished LP/DTL/structural studies (resolve Team A's repairs instead).
- New mixed-angle research worker: deferred until the WP147 audit and the
  cross-audit have delivered (two usage-limit interruptions so far; keep the
  wave bounded). Candidate next mechanisms recorded in run 01 `FAMILIES.md`:
  container-aware R_wall domain certificate near E1; void coupling/rigidity.

## Orchestration

WP147 runs as one Workflow (pipeline: `wpoint` repair -> `wp147-guard-review`,
in parallel with `wp147-adv`), so a further interruption can be resumed with
cached completed stages. The three other workers run as individual agents.
`teams/team-b/tools/wip_snapshot.sh` now snapshots all of `teams/team-b/runs/`
to `codex/team-b-wip` every 10 minutes.

## Alignment check after re-reading the spawner prompt and revisions (2026-09-23)

Re-read `prompts/SPAWNER_TEAM_B.md`, `control/dispatch/team-b.json` (revision 2),
`control/MASTER_HANDOFF.md` and `control/STATUS.md` at `origin/main` `a9e5d06`
(no newer revision). Corrections made:

1. Added the separate CONDITIONAL coverage ledger required by
   B-20260922-001 rev 2: `CONDITIONAL_COVERAGE.md`.
2. Added this run's family registry with precise blocked scopes and reopening
   mechanisms (B-20260922-002 rev 2 deliverable iii): `FAMILIES.md`.
3. Replaced the deferral of new mixed-angle work: the prompt requires keeping
   mixed-angle / actual-position / void-interface routes alive and useful work
   moving while audits wait, and the CM9 report asks Team B to identify what a
   configuration with a tilt > 9 deg evades. New worker `cm9-evade`
   (`prompts/cm9-evade.md`); `void-couple` (coupling/rigidity for the void
   route) queued for the next free slot.
4. Recorded the master's warning (CM9's pinned lower profile must never be
   applied to unpinned squares) in `FAMILIES.md` and in the new worker prompt.
Confirmed as already aligned: WP147 priority and structure; m5 finished;
Team A repairs resolved rather than studies relaunched; Team A fifteen-core
cross-audit as a protocol duty (Team A owns the fifteen-core, CM9 and external
WP147 audits; Team B does not duplicate them).

## Planning wave (2026-09-23, after cons-e1local)

Queue check: `origin/main` `ba22bc4`, queue revision 3, unchanged since the
intake-v3 receipt (decisions recorded in
`../20260923-intake-v3/INTAKE.json`, `planning_waves`).

- New worker `h16` (`prompts/h16.md`), task B-20260922-001 rev 2, deliverable 3:
  falsification-first attack on the open conjecture H16 of CM9X (sixteen narrow
  squares leave no free open disk of radius 1/2 for L <= V). Mechanism: actual
  pairwise non-overlap, which CM9X and its adversary identified as the missing
  information. First assignment of H16. Internal adversary on delivery.
- Construction track: `cons-e1local` closed (`bbbf6ce`); `cons-free`,
  `cons-assembly` running; next experiment unchanged (their bounded batches).
- WP147: wording follow-up running in `../20260922-01/wpoint/`.

## Planning wave (2026-09-23, after cons-free and the WP147 wording follow-up)

Queue check: `origin/main` `ba22bc4`, queue revision 3, unchanged.

- Construction track: `cons-free` delivered (`1908b1a`): no L < U in 1,259 starts
  (~1.82M local minimisations); 11 structure families below 4.70, the best being
  E1's structure found without E1 data; F0-F8 exact exports all > U. Next
  experiment: new formulation `cons-sym` (`prompts/cons-sym.md`): symmetry-subspace
  search with exact orbit parametrisation, symmetry release, and compression
  dynamics as a second optimizer; independent of E1 and of the other pools until
  two batches are recorded. `cons-assembly` continues.
- WP147: document version 2 delivered (`5849d32`), Team A informed.

## Resumption after the third usage-limit stop (2026-09-23T14:13:36Z)

Stopped by the limit: `h16`, `cons-assembly`, `cons-sym` (checkpoints intact;
nothing frozen; no worker process left running). Queue check: `origin/main`
`ba22bc4` (revision 3, unchanged). Team A (`02f79d0`): checked WP147 document v2
at `5849d32` — v2 REPAIRABLE, cosmetic only (F1 title status, F2 optional P2
wording, M1 `REPORT_WORDING_V2.md` in no manifest); `wp_verify_v2_1.py` SOUND;
manifests SOUND. Team A's candidate checker is now `admit_indep_R2.py`.

Relaunched as ONE resumable workflow (pipeline, no barrier):
- `h16` (prompt `prompts/h16.md` + RESUME NOTE) -> internal adversary `h16-adv`
  (`prompts/h16-adv.md`);
- `cons-assembly`, `cons-sym` (their prompts + RESUME NOTE) -> non-author replay
  checks `cons-check-cons-assembly`, `cons-check-cons-sym` (`prompts/cons-check.md`);
- `wpoint` cosmetic fixes F1/F2/M1 (`prompts/wpoint-wp147-v2-fix.md`) -> spawner
  diff check and Team A notice.
If the limit stops the workflow again, resume it with `resumeFromRunId`
(completed agents are cached) or relaunch the agents from the prompt files.
Workflow run `wf_b1f97159-14f` (script saved by the harness under the session's
`workflows/scripts/team-b-resume-wave-3-*.js`). Watcher for `origin/main` and
Team A's HANDOFF restarted (5-minute polling).


## Wave results and next-wave design (2026-09-23, late)

Resumption workflow `wf_b1f97159-14f` delivered everything: TEAM-B-R02-H16-R3
(`370fcae`, internal adversary SOUND `15ace68`, offered to Team A), cons-assembly
and cons-sym (`34de7f8`, no L < U, non-author checks CONSISTENT-WITH-NOTES), WP147
v2 fixes (`b0ac2b0`, fix check SOUND). No worker is running.
Queue check: `origin/main` `ba22bc4`, revision 3, unchanged (watcher running).
Next wave: a read-only design workflow (`wf_53b86e7f-0d5`: four independent
proposal lenses — structure beyond R3, domain certificates, construction,
leverage/proof architecture — scored by two judges for novelty, leverage,
feasibility and non-duplication with Team A). The launched tasks and their queue
IDs will be recorded here before any worker starts.

## Planning wave 4 (2026-09-23, evening)

Queue check: `origin/main` `ba22bc4`, revision 3, unchanged. Team A (`ef27daf`):
cross-audit of TEAM-B-R02-H16-R3 SOUND (recorded `2469e27`).
Design record: `design-wave4/` (workflow `wf_53b86e7f-0d5`). Launched as one
resumable workflow (pipeline producer -> non-author check):
- `h16w` (B-20260922-001 rev 2; prompt `prompts/h16w.md`) -> `h16w-adv`
  (`prompts/proof-adv.md`);
- `rti` (B-20260922-002 rev 2; `prompts/rti.md`) -> `rti-adv` (`prompts/proof-adv.md`);
- `cons-class`, `cons-lpx` (B-20260923-004; `prompts/cons-class.md`,
  `prompts/cons-lpx.md`) -> `cons-check-cons-class`, `cons-check-cons-lpx`
  (`prompts/cons-check.md`);
- `h16` v2 follow-up (`prompts/h16-v2.md`) -> spawner replay (versioned files only).
Construction-track record: next experiment = these two formulations (class
search by wide count with a calibration gate; exact LP contact-system walk);
no blocker.
Workflow run `wf_dd0101e0-3fb` (script `workflows/scripts/team-b-wave-4-*.js` in the session directory); resume with `resumeFromRunId` after an interruption.
