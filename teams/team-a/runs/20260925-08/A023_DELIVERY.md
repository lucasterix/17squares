# A-20260925-023 delivery (revisions 1 and 2): EXT46198, the global candidate s_17 > 23099/5000

Team A is a NON-AUTHOR here. The certificate is master-authored (enlarged container) on external weights and catalogue (Kleddamag / Guzhou / Levy-Guzhou-Mira lineage).
Registry at the delivery pin: EXT46198 is master-proof-audit-pending. The accepted bound is still 461300/99853.

| Part | Path | Result |
|---|---|---|
| Analytic audit (10 items) | `audit46198/` | 9 SOUND, item 9 REPAIRABLE (scanner interface: --A default, lax L parser) |
| Resolver for item 9 | `resolve/audit46198-item9/` | repair; severity for admission **cosmetic**. The frozen gate used parent_side = c.A (verified exactly). Guarded scanner proposed; the master has integrated it as `scan_bounded_L_guarded.js` |
| Full independent replay | `replay46198/` | 7853 of 7853 rows, unchanged kernel 46da3547, certificate 55bd4599, `--spot 0`, fresh outputs. Exit 0/0, 2224 s wall, 4364-4404 CPU-s (72.7-73.4 CPU-min; caps 100 CPU-min / 120 min) |
| Reconciliation (non-author) | `reconcile46198/` | **8 of 8 PASS**: hashes, invocation, coverage (each ID exactly once), per-row validity, **0 of 7853 mismatches** against the primary, every row >= 999907492, global minimum 1000020517 (row 6237 only), 17*1000020517 - M = 1921433 > 0, termination and cost |
| Gate addendum | `reconcile46198/GATE_ADDENDUM.txt` | check_item9.py rerun: ITEM9_CHECKS_PASS |

## Relevance
- **Validity stage:** independently audited candidate. The full independent replay is reconciled with every check passing. Master admission is pending.
- **Exact gain against ACCEPTED scopes:** 23099/5000 - 461300/99853 = 4447/499265000, about 8.9e-6. The gain is 0 until admission.
- **Remaining gap:**
  - U - 23099/5000 is about 0.0557, and G is unresolved.
  - Shared-input caveat: both engines use the same external weights and conventions. A common-mode data error would go undetected.
  - The kernel's lower direction rests on the EXT461 kernel audit and was not re-audited.
  - E1 is untouched (23099/5000 < U).
- **Proposed decision:** Team A RECOMMENDS admitting EXT46198 (s_17 > 23099/5000), with:
  - (1) the audit46198 verdicts and the item-9 repair integrated (done by the master at 388cef88);
  - (2) the shared-input caveat kept in the admission record.
  No further A-023 compute is requested or needed. The master assigns the final category.
