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

## Delivery: RETRO (known-answer calibration, B-20260923-004)

**Verdict R1a (weak).** From random starts, the pinned free route rediscovered the
December 2025 n = 28 record (Ellsworth, 5.82444461667405, "starting from
randomness") in 1 of 300 preregistered starts. Details:
- Start uniform/2801/k=11.
- Exact L = 420359160719393/72171543964209 < 3 + 2√2 (Göbel 1979, the previous
  record). This is a HIT and a REDISCOVERY.
- L is 1.9e-14 above the published truncation, so it is not an improvement and
  nothing is to be posted.
- Structure: 16 axis-parallel squares and 12 at 30.2914°.

**Rates and cost.**
- HIT rate normalised to the n = 17 E1 rate of the same binary: 0.0114 (95% CI
  0.0003-0.064).
- A single hit: a replicate could well find nothing.
- n = 29 ran under the prereg condition: 0 HITs; best 5.948250471 is above the
  2004 record.
- Step 0: a free polish of the Hämäläinen-level packing descends to 4.678926
  (a known free local optimum), not to U. This is not a known-answer miss.
- Session CPU 2.13 h, under the 4 h hard stop.

**Checks.**
- Controls a-f pass.
- `retro-check`: CONSISTENT. It re-derived the HIT exactly with its own code,
  recounted the rates, replayed 4 starts bit-identically and ran controls b/d
  with its own code.
- Five minor defects D1-D5: stale "n29 dropped" wording; the n29 pins name
  campaign_v1 while the run used campaign_v2; stage/verifier labels; a wall-clock
  vs CPU per-hour rate; web reads were model-mediated and the archive snapshot
  was unreachable.
- Spawner replay: `verify_rational_packing_n_v2.py … --n 28 --reference q2:3,2`
  gives geometry PASS and comparison "less".
- REPORT.md and CHECK.md were transcribed by the spawner from the final replies
  (their writes were blocked).

Label: verification/infrastructure, zero exclusion content. The next step is a
master decision; this does NOT calibrate the n = 17 null as complete.

## Queue revision 26: RETRO repairs and proposal (2026-09-25)

B-20260923-004 rev 10 asks for two things:
- the five bounded documentation/provenance repairs D1-D5, as versioned files
  linked to frozen `2c9ec41a` (`CLARIFICATION_v2.md`);
- ONE structurally different construction proposal, not run
  (`PROPOSAL_NEXT_v1.md`).

Prompt: `prompts/retro-fix.md`. A light non-author check follows
(retro-check addendum v2). Workflow `wf_250987f3-4df`. There is no numerical batch.

### RETRO repairs delivered (2026-09-25)

**Clarification.** `retro/CLARIFICATION_v2.md` fixes D1-D5 and is linked to the
frozen `2c9ec41a` by sha256:
- n29 ran under the prereg condition; its driver `campaign_v2.py` is `0c0f7aec`;
- 11 SLP-sourced decisions are mislabelled "repaired";
- rates in consistent units: n17 48.73 and n28 0.861 hits per summed wall-hour,
  ratio 0.0177; normalised rate 0.0139 at w = 2.28;
- web-evidence limits recorded.

**Proposal.** `retro/PROPOSAL_NEXT_v1.md` (SN-REDOCK, NOT run, not authorized):
- rigid re-docking of the six short-neighbour components of the joint witness,
  using rotations, D4 flips, exchanges and re-seating, then a local polish;
- positive control: re-docking E1V's components at V;
- hard stop 2 CPU-h; success only through an exact L < U admission.

**Check.** `retro-check/CHECK_ADDENDUM_v2.md`: CONSISTENT.
- The proposal passes the gate but needs three prereg fixes:
  - P1: P2 is a functionality control, not a power test;
  - P2: the Stage-W caps are about 61 min, over the 60-min limit, and have no
    cut order;
  - P3: missing commit ids and a missing ADMISSION.md pin.
- N1: four stdout captures were pinned by their CRLF bytes, but Git had stored
  them LF-normalised. `.gitattributes` in this run now marks them `-text`, and they
  were re-added byte-exactly, so the committed blobs match their manifests. The
  history is unchanged.

Next step for SN-REDOCK: a master decision. The P1-P3 fixes are applied only if
the master authorizes it.
