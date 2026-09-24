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

## Deliveries: TLS v2 and cons-frame repairs (2026-09-24)

- `tls` v2 (`../20260924-05/tls/TLS_v2.tex`, `WORDING_FIX_V2.md`, `v2/`): the five finite
  corrections are made. `tls-fix-check` verdict: CONSISTENT. 74 of 76 files are
  byte-identical to `ec6d3f2`; only claim.json (new `*_as_repaired` fields) and
  checkpoint.json changed. The wall-centred dilation control was checked
  independently and exactly.
  - **Spawner erratum:** prompt item 3 was wrong. In H16.tex at `370fcae`, the
    chord lemma `lem:C` prints as Lemma A. v2's combined label/printed citation is
    correct.
  - **Process note:** the producer ran `git fetch origin` itself, against worker
    rule 3. It is harmless (no branch changed) and recorded here.
- `cons-frame` repairs: `capcache_v1` (canonical labelling, exact keys,
  PermutationMismatch), `census_v2` (driver only; the census was not run),
  `exact_levels_v3`, and mandatory raw retention via `retain_v2` / `fe_search_v4` /
  `cons_free_search_ret_v1`.
  - `REPORT_CORRECTIONS_v2.md` was transcribed by the spawner from the worker's
    reply (its write was blocked).
  - `cons-frame-fix-check` verdict: CONSISTENT with notes. The check reproduced the
    old-key defect with its own permutation control. The dry recount matches:
    80 wrong-core rows, 1,411 inherited blocks. The census premise is therefore an
    empirical float classification with 1,411 of 5,057 blocks not computed for
    their own configuration. Whether a rerun would change it is a master decision.
    No census rerun was done.

## Deliveries: B-010 rev 2 follow-ups (workflow `wf_b62ecda4-282`)

### q4-sw-audit (software audit of the root FREE-SQUARE-Q4 prototype)

No load-bearing objection to `solver.py` (`81d4ea3d`) or `rational_poly.py`
(`67f6bb1e`).
- All 7 supplied controls reproduce exactly under a 60 s cap (slowest 12.3 s).
- The 7 expected statuses were re-derived by our own oracles.
- 5 extra degeneracy instances all agree; X4 = C1− is the one extra negative target.
- One runner repair, R1: `controls.py` does not stop after a cap. The fix is to
  break, or skip larger cases. No result is affected.

`q4-sw-audit-check` CONFIRMED the audit, with 129,240 row-value checks and a kernel
spot-check. It REJECTED note N4 ("committed files contain CRLF"): the committed
files have 0 CR bytes.

### orient-path-audit (ORIENTATION_PATH.tex)

All eight items SOUND, with three wording fixes. The k = 5 rank step for N = 17 is
exactly the accepted FC1-RANK; only the general-k form is new.

The named-consumer proposal applies (OW) wall information to the H16W(107/100)
failure cells, for M3(107/100). `orient-path-audit-check` CONFIRMED the audit and
the reduction H16W* ⇒ M3(107/100). The pilot design NEEDS-REPAIR:
- the recorded fails are a 1.8% depth-first prefix;
- all 4000 recorded cells trivially close;
- the controls test only the predicate.

The repaired design (one ≤ 1150 s generator run on the (OW)-reduced root with
complete failure recording, new verifier rule with non-author audit, existing H16W
controls) is left for a master decision. Not launched.

Spawner replays: `oc_check.py` → ORIENT-PATH CHECK PASS; `audit_check.py` →
ORIENT-PATH AUDIT CHECKS PASS.
