# Team B run 20260923-02 — plan (queue revision 4)

Intake: `INTAKE.json` (receipt by `scripts/next_run.py`, source `be99299`,
revision 4; decisions filled). Earlier receipts preserved:
`../20260923-intake-v3/INTAKE.json` (rev 3), `../20260923-01/INTAKE.json` (rev 2),
`../20260922-01/INTAKE.json` (rev 1). `origin/main` merged into `codex/team-b` at
`1e5cb84` at a clean boundary (no worker was running). Read: new
`prompts/SPAWNER_TEAM_B.md`, `control/dispatch/team-b.json` (rev 4),
`research/master/state-review-20260923/TEAM_B_NEXT.md` and `REPORT.md`,
`research/master/wp-master-audit-20260923/REPORT.md`.

State at intake: master accepted WP147 = 147/32, CM9, F15 (route I-X) and RC1's
analytic lemma; interval 147/32 <= s_17 <= U. H16-R3 audited by both teams,
master review pending. The wave-4 workflow (`wf_dd0101e0-3fb`) delivered h16 v2
(`40dd5db`); its other four producers (h16w, rti, cons-class, cons-lpx) stopped
at ~19:00 UTC with an agent-service access error, checkpoints intact.
`verification/run_checks.py` after the merge: every check passes except the
final candidate-replay comparison, a Windows path/order bug in the master's
`replay_candidates.py` (all 49 records identical after normalisation; proposed
fix P9 in `../20260922-01/PROPOSED_SHARED_EDITS.md`).

## Wave 5 (one resumable workflow; pipeline producer -> non-author check)

| Task (queue) | Worker (directory) | Check |
|---|---|---|
| B-20260923-005 WP-2 | `wp147-adv` continued as producer of `wp_adv_check_v2.py` (`20260923-01/wp147-adv/`, prompt `prompts/wp2-repair.md`) | `wp2-audit` (`20260923-02/wp2-audit/`, acceptance-path audit) |
| B-20260922-001 rev 3 | `h16w` resumed (`20260923-01/h16w/`, original prompt + `prompts/rev4-resume-notes.md`) | `h16w-adv` (`../20260923-01/prompts/proof-adv.md`) |
| B-20260922-002 rev 3 | `rti` resumed (`20260923-01/rti/`, original prompt + rev-4 notes) | `rti-adv` |
| B-20260922-002 rev 3 (contact list) | `e1-contacts` (`20260923-02/e1-contacts/`, neutral) | `e1-contacts-check` |
| B-20260923-004 rev 2 | `cons-class`, `cons-lpx` resumed (labelled restricted; rules v2) | `cons-check-cons-class`, `cons-check-cons-lpx` (`prompts/cons-check-v2.md`) |
| B-20260923-004 rev 2 (free route) | `cons-pt` (`20260923-02/cons-pt/`, parallel tempering over L, basin-penalised seeding) | `cons-check-cons-pt` |

Construction-track record (required at every planning boundary): actual work so
far = four completed formulations (cons-e1local, cons-free, cons-assembly,
cons-sym; 49 exact exports, all > U) plus WIP of cons-class and cons-lpx. Next
falsifiable experiments: cons-class calibration gate then N(12,W)/N(11,W)
classes; cons-lpx E1-stratum contact systems; cons-pt free ladder (calibration:
must reach the U level unpenalised). Rules corrected: `CONSTRUCTION_RULES_v2.md`
(no tolerance gate; near-U retention; pinned provenance; negative controls);
audit corrections recorded as `ERRATA.md` in cons-assembly and cons-sym.
No operational blocker (the access error was transient; a test agent ran).

CPU budget (16 cores): cons-class 3, cons-lpx 3, cons-pt 3, h16w 2, rti 2,
wp147-adv up to 4 during its positive control, e1-contacts 1.

Wave 5 launched as workflow run `wf_eb7965eb-8f4` (resume with `resumeFromRunId` after an interruption; prompts listed above).

## Incident (2026-09-24, ~22:21Z): two execution copies of h16w

A spawner message to the running h16w agent (queue revision 5 note) started a
second execution copy of the same agent (same id, shared transcript) while the
workflow's copy kept running. Both worked in `20260923-01/h16w/`; they detected
this themselves and divided the work (`h16w/cert/sub/COORDINATION.txt`). Copy B
finished at ~22:58Z reporting H16W proved at narrow width w1 = 521/500 (M3:
tau3 > 2.4600 deg; 69,211-leaf exact certificate) with the 21/20 attempt still
open; copy A continues (21/20 merge; claim/tex updated only if it verifies
exactly). The spawner will commit the final state after copy A returns and the
non-author adversary h16w-adv will audit the committed state. Lesson recorded:
do not message agents that run inside a workflow.
