# Team B run 20260924-06 — wave 13 (queue revision 17)

Receipt: `../20260924-intake-v17/INTAKE.json` (source `5b7ff74`, queue revision
17). Checked at a clean boundary: no Team B worker was writing. Master admits
SHARED-ANGLE and commissions an independent audit of its ROTATION_ARCS /
FREE-SQUARE-Q4 proofs (B-20260924-010). The uncalibrated TLS and FD2 numerical
retry families are paused. Delivered B work gets finite repairs before any reuse.
Bounds unchanged: 461300/99853 < s_17 <= U (EXT461 accepted; every older
"EXT461 pending" label is stale).

## Design record and its adaptation to revision 17

The wave-13 design workflow (`wf_8b711a7a-df4`, `design-wave13/DESIGN_RESULT.json`)
ran against queue revision 16. Both judges ranked K7-TYPE, the RETRO known-answer
test and a named r = 2 pilot. Revision 17 changes this:
- **r = 2 named-box pilot: deferred.** The master paused FD2 and the r = 2
  continuum work; reopen only with new uniform-anchor geometry.
- **K7-TYPE: deferred.** It is an independent-information proposal under
  B-20260924-009. Revision 5 of that task now asks only for finite TLS
  corrections and names B-010 as the different information source. K7-TYPE is
  reconsidered after the rotarc-audit verdict, as the second candidate for B-010's
  relevance decision. It is not dropped.
- **K7-DUAL and DC17: deferred** (no change).
- **RETRO: launched**, bounded, as the "preserve independent free construction"
  experiment under B-20260923-004 rev 8. It reuses the cons-obst kernel, which
  has no CAPCACHE path, and calibrates what our n = 17 nulls mean. It is not an
  automatic seed increase.

## Launched now (one workflow; pipeline producer -> non-author check)

| Worker | Task | Prompt | Check |
|---|---|---|---|
| `rotarc-audit` | B-20260924-010 rev 1 | `prompts/rotarc-audit.md` | The audit itself is the non-author check of the master proofs. The spawner cross-reads it before the one relevance/design proposal is accepted. Nothing is run beyond the proposal. |
| `tls` (continued) | B-20260924-009 rev 5 | `prompts/tls-fix.md` | Light diff check (`tls-fix-check`): versioned files only; originals byte-identical to `ec6d3f2`. |
| `cons-frame` (continued) | B-20260923-004 rev 8 | `prompts/cons-frame-fix.md` | Non-author check (`cons-frame-fix-check`) of the permutation and retention controls. |
| `retro` | B-20260923-004 rev 8 | `prompts/retro.md` | Non-author check (`retro-check`): prereg before CPU, controls, counts, source pins. |

Done by the spawner without a worker: FD2 errata (B-20260924-008 rev 5),
`../20260924-05/fd2/ERRATA_v2.md`. It records the per-start cap overshoot (1576 of
1640 starts, maximum 255,041, 2.0% over; aggregate cap respected) and the three
wording corrections. The weak-null label is kept. The GDEF endpoint correction was
already versioned in `../20260924-05/gdef-audit/AUDIT_CORRECTION_v2.md`. Master
admission of the addenda is pending.

Launched as workflow run `wf_5dc58da1-f5f` (pipeline producer -> check). The
rotarc-audit also gets a non-author check (`rotarc-audit-check`) of its own
non-SOUND findings and of its prototype proposal.

## Construction track record

Ten formulations, no L < U. cons-frame found no packing below U; it is a restricted
census that excludes nothing. The next experiment is RETRO (calibration only, zero
exclusion content, hard stop at 4 CPU-h). No blocker.

## Queue revision 18 (2026-09-24, `10e8a54`) — B-010 follow-ups

Receipt `../20260924-intake-v18/INTAKE.json` (intake-only; wave 13 continues).
The root implemented the bounded complete-extension prototype
(`research/master/free-square-q4-20260924/`), so rotarc-audit's FSX-P1 proposal is
superseded and is never built. rotarc-audit is complete: items 1-6 and 8 SOUND,
item 7 SOUND-WITH-REPAIR (one sentence). Its check continues. Launched now as a
separate workflow, each with a check of load-bearing objections:
- `q4-sw-audit` (`prompts/q4-sw-audit.md`): non-author software audit of the root
  prototype. One process, hard 60 s per control, independent oracles for the seven
  controls, at most five targeted degeneracy instances.
- `orient-path-audit` (`prompts/orient-path-audit.md`): non-author audit of
  ORIENTATION_PATH.tex, then one named-consumer proposal (not run).
K7-TYPE remains deferred (B-009 rev 6): reopen only with a named stronger model
and an exact gate. RETRO and the TLS/cons-frame repairs continue unchanged.
Launched as workflow run `wf_b62ecda4-282`.

## Queue revision 19 (2026-09-24, `7acccd2`)

Receipt `../20260924-intake-v19/INTAKE.json` (intake-only). rotarc-audit and its
non-author check released at `b4c1bb59`. Addendum launched as a single agent in the
existing check role, per B-010 rev 3: `rotarc-audit-check/ADDENDUM_ITEM7_v2.md`
compares our item-7 objection with the root ERRATUM / BIT_COMPLEXITY and keeps any
different remaining issue. The original audit is not restarted. No other change.
