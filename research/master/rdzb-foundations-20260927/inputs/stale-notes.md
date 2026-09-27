# Stale statements in the frozen ZB files, with corrected readings

The frozen files are unchanged; nothing here edits them. Each entry is a file at `1822393e` (unless noted),
the stale statement, and the corrected reading. Corrections change metadata only; no mathematical statement
or domain changes. Current metadata: `claim_zb_v2.json`.

Producer directory P = `teams/team-a/runs/20260923-03/rd-zone-2/`; audit directory A = `teams/team-a/runs/20260923-04/xaudit-rd-zone-2/`.

## claim_zb.json (P; sha256 f5393fb6…, identical to the master's zb-claim.json)

| # | Stale | Corrected reading |
|---|---|---|
| S1 | `"producer_commit": null` | `1822393e` (full hash in claim_zb_v2.json). Unchanged at `d52f4619` and `de617024`. |
| S2 | `"independent_audit": {"status": "pending", ...}` | Complete: A/RESULT.md at `1822393e`. All nine verdicts SOUND, no objection open. Master status `candidate-master-integration-pending` (id RDZB). |
| S3 | label: "... except WA [8,9], primary kernel only" | WA [8,9] was independently certified by the auditor's own code: 306,744 leaves, minimum leaf 0.90200000045 > 451/500. All 41 used bins are independently certified. The kernel-3 caveat now concerns only the producer's own replay record. |
| S4 | dependency "Lemma IR and the D4/rotation reduction of rdz_cert.py (... run 03, unaudited)" | Re-proved in AUDIT_ZB.md A5 and bypassed computationally by the auditor's own certifier. Not master-accepted. |
| S5 | dependency "... RD_AREA.txt (061367e; ... adversary SOUND, not master-accepted)" | Still correct. Note that RD-ZONE/RD-EXT have no entry in the master registry at `8425ba2`, and their own claim files at `061367e1` still say "pending" (the adversary report says SOUND). |
| S6 | 7 evidence paths `r04/*.log` (profile_ZB, controls_ZB, kernel3_P1–P4, final_checks_r04) | `*.log` is gitignored repository-wide, so these files are in no commit. The committed evidence is the certificate JSONs, spec, checkers and the auditor's 41 jsonl.gz certificates. The logs exist only in the local working tree. |
| S7 | statement (d): "with exactly k tilts > 1/64 rad ..." | Each such orthant has a `1/64rad` tail, so it excludes **at most** k tilts > 1/64 rad. The statement as written is a special case (weaker, still true). |
| S8 | statement: "x in {...}, k, e" phrasing (also in RESULT_RUN04 ZB-KTABLE) | Means exactly the 60 listed orthants of spec_ZB.json, not every combination (audit wording note). |
| S9 | coverage_gain: "38 of the 60 are not contained in the run-03 candidate cubes" | Correct as a count (re-checked exactly), but the cubes are themselves candidates. The 38 are not additions to an accepted cover. |

## RESULT_RUN04.md / RESULT_RUN04.json (P)

| # | Stale | Corrected reading |
|---|---|---|
| S10 | "the interval stays 147/32 <= s_17 <= U" | **461300/99853 < s_17 <= U** (EXT461, master-accepted). ZB changes no bound. |
| S11 | "rdz_cert.py (Lemma IR, D4 reduction; unaudited)" | As S4. |
| S12 | "every used run-04 bin AGREES except WA [8,9], which has only the primary kernel" | As S3. |
| S13 | Status "partial"; "Adversary should attack" list | Items 1–4 are closed in A/RESULT.md and AUDIT_ZB.md: WA [8,9] was certified independently; the ZB steps, Lam and drop_bins were checked in A4; the 1/64-rad tail was checked; IR, D4 and the tangent enclosures were checked in A5 and xa_check_prod_tangents. Item 5 (correctness of rdz4_kernel3.py's kink set) was **not** audited. It is not load-bearing, because the auditor's own kernel certifies every used bin. |
| S14 | evidence paths `*.log` (kernel2d, kernel3_P*, profile_ZB, controls_ZB) | As S6. |

## RD_ZONE2.md (P; sha256 dfcf9f43…)

| # | Stale | Corrected reading |
|---|---|---|
| S15 | s.9: "The recorded lower bound 73/16 and E1 are unchanged" (run-03 text) | Current accepted lower bound 461300/99853 (strict). E1 unchanged. |
| S16 | s.12.6: WA [8,9] "has the primary kernel only: it is the first thing an auditor should replay" | Done: independently certified by the auditor (S3). |
| S17 | s.10–12 log references (final_checks.log, kernel2.log, r04/*.log, disc/*.log) | As S6. |

## REPORT.md / REPORT.txt (P)

| # | Stale | Corrected reading |
|---|---|---|
| S18 | REPORT.md "Status: IN PROGRESS (run-04 continuation ...)" | Superseded by RESULT_RUN04.md (run 04) and this consolidation. |
| S19 | REPORT.txt "the recorded lower bound 73/16" | As S15. |

## Audit files (A)

| # | Stale | Corrected reading |
|---|---|---|
| S20 | RESULT.md/RESULT.json: "The producer's run-04 files are not committed (HEAD 170bfec; r04/ and claim_zb.json are untracked ...)" | Committed at `1822393e`. All nine audit sha256 prefix pins MATCH the committed blobs (zb_consolidate.py). |
| S21 | RESULT.md: "G, the lower bound 147/32 and E1 are unchanged" | Lower bound now 461300/99853 < s_17. G and E1 unchanged. |
| S22 | RESULT.md: "Replay ... (log: xa_final_checks.log)"; RESULT.json evidence `xa_profile.log`, `xa_final_checks.log` | Gitignored and not committed (as S6). The committed replay is `./xa_final_checks.sh` on the committed certificates. |
| S23 | REPORT.md: "Status: IN PROGRESS" skeleton; REPORT.txt points to the structured output | RESULT.md (materialized; sha256 6dea8fd7…, identical to the master's zb-audit.md) is the report of record. |

## Outside the frozen release (for the spawner/registry; not edited here)

- `teams/team-a/registry.json` at `d52f4619`, family "area / zone route". It says: "rd-zone-2 interrupted
  (partial e07cb9d6), resumed in run 20260923-04; working-tree progress uncommitted, not evidence".
  Corrected reading: ZB is committed at `1822393e`, the non-author audit is SOUND, and the master status is
  `candidate-master-integration-pending` (RDZB).

---

**Spawner erratum after the non-author check (zb-consolidate-check, REPAIRABLE item).** Entry S8 names the wrong
file. The quoted "x in {...}, k, e" phrasing does not appear in `claim_zb.json`. It appears in `RESULT_RUN04.md`
(statement ZB-KTABLE), and the wording note belongs with `RESULT_RUN04.json`. The corrected reading of S8 stands:
it means exactly the 60 listed orthants of spec_ZB.json, not every combination.

**Spawner action on the consolidator's observation 1 (logs not committed).** `*.log` is gitignored. The kernel-2/3
AGREE logs and the final-check logs of `rd-zone-2` and `xaudit-rd-zone-2` (about 117 KB) are now force-added to Git
in the same commit as this erratum, so the cross-kernel agreement evidence cited by the audit is committed.
