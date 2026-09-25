# reconcile46198: materialized result (spawner)

The harness refused the worker's REPORT.md write. The worker's REPORT.txt is primary. This file is the spawner's verbatim materialization of the structured output (workflow wf_561f3a05-9e9).

## Summary

reconcile46198 (Team A run 20260925-08, queue A-20260925-023 rev 1). I did not author the certificate or run the replay. I reconciled the spawner's full fresh independent replay (replay46198, committed at HEAD 9a0428b0, no working-tree diff) against the master primary global gate at a0672b0, using exact integers only. Compute was one process, 0.19 s, with no re-sweep and no imported producer or kernel code.

Registry (claims.json at a0672b0; unchanged at 0e57358):
- EXT46198: master-proof-audit-pending
- EXT461: accepted-master-audited
- E1: inherited-exact
- G: unresolved
- global_lower_bound: 461300/99853

Result: 8 of 8 checks PASS, with 0 mismatches over 7853 rows.
- Global minimum is 1000020517, at row 6237 only.
- 17*1000020517 - M = 1921433.
- 17*Gamma - M = 8, with Gamma = 999907492.
- Wall time 2224 s; CPU 4364-4404 s, within the 6000 CPU-s / 7200 s caps.
- Exact gain over the accepted bound if admitted: 4447/499265000.

Recommendation: admit EXT46198, conditional on the master integrating the audit46198 verdict and the item-9 repair.

Replay command: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-08/reconcile46198/reconcile.py (from the worktree root). Expected output: seven PASS lines and OVERALL ALL_PASS. Check 8 (scope) is argued in REPORT.txt, not scripted.

The full report text is in overall, and in reconcile46198/REPORT.txt (the .md write was refused).

## Verdicts

### 1 Hashes: **SOUND**

PASS on all hash comparisons.
- Certificate: the local file's sha256 is 55bd4599a2b343456f375b977f82bac71fa1800d5803b4139f33e7036b610056. It matches the a0672b0 blob byte for byte.
- Kernel: the local file's sha256 is 46da35473a7ca416e60ea60ac40dc6fb5af11f9192dfcb1a3bbdebd476a049df. It matches the admitted EXT461 kernel blob research/master/progress-review-20260924/inputs/a/ext461-indep/indep_sweep.py byte for byte.
- run_meta.txt records both hashes.
- The certificate sha is the same in the primary range files, RUN.json and GLOBAL_CANDIDATE_CHECKS.json.
- All 7853 of 7853 row records carry the sha prefix 55bd4599a2b34345; 0 mismatch.

### 2 Invocation and range semantics: **SOUND**

PASS.
- run_replay.sh runs rm -f on both outputs before launch.
- Both commands use --spot 0.
- -O appears only in a comment; no command uses it. Python is 3.14.6.
- Range semantics are half-open. Kernel lines 499 and 510 build the row list with list(range(*args.range)), so A covers 0..3926 (3927 rows) and B covers 3927..7852 (3926 rows). This is an exact partition.
- The primary scanner is also half-open (scan_bounded_L.js line 35). Its split is 0..3925 and 3926..7852, which is a different but exact partition.
- The kernel has a resume path (lines 511-517) that the rm -f neutralises. There is no other cache.
- The logs have exactly 7853 computed-row lines. Line 527 prints only for rows actually computed, so every row was computed fresh.

### 3 Coverage: **SOUND**

PASS.
- 7853 records against 7853 certificate entries.
- 7853 distinct row ids, exactly {0..7852}.
- Duplicates 0, gaps 0, extra 0, malformed 0.
- A holds rows 0..3926 in order; B holds rows 3927..7852 in order.

### 4 Per-row validity: **SOUND**

PASS: 0 of 7853 rows have a problem.
- Every row has argmin_verified True (line 393), witness_agree True (line 391), witness_fail_locate 0, witnesses 1 (spot 0) and containment_min_quadratic_positive True.
- The containment field is set at line 400. It is reached only after need(cmin>0) at line 213; both exits were 0.
- The logs contain no FAIL or Traceback, and all 7853 log lines match the records.
- Caveat: argmin_verified only proves that the minimum is attained. The lower direction rests on the kernel analysis admitted under EXT461.

### 5 Exact agreement with primary: **SOUND**

PASS: 0 mismatches over 7853 rows, by integer equality.
- The primary files are self-consistent: histograms and minima recompute from their row lists, status is PASS, complete is true, escape_rows is empty, and exit codes are 0/0 with no timeout.
- parent_side is 99853/100000 = cert.A.
- All 7 selected rows agree with both engines: 0, 1948, 1962, 2474, 6237, 6512 and 7852.
- The kernel reads A from the certificate (line 68). Its full agreement with the primary is therefore an exact recorded cross-guard for audit46198 item 9a.

### 6 Threshold: **SOUND**

PASS.
- Gamma = 999907492 and M = 16998427356. M matches the primary and is re-derived by the kernel at line 98.
- 0 rows fall below Gamma.
- 17*Gamma - M = 8.
- The global minimum is 1000020517, at row 6237 only; the next distinct value is 1000026556.
- 17*1000020517 - M = 1921433, which equals counting_surplus_units.
- L/A = 2306504447/500000000 / (99853/100000) = 23099/5000 exactly.

### 7 Termination and cost: **SOUND**

PASS.
- exitA=0, exitB=0. No CAP REACHED line.
- Rows: 3927 + 3926.
- Wall time 2224 s, against a cap of 7200 s.
- Aggregate CPU 4364 s (72.7 CPU-min), a lower bound from sampling; the upper estimate is 4404 s (73.4 CPU-min). The kernel's per-row seconds sum to 4369.0 s.
- The CPU cap is 6000 s.
- The 111 progress samples are monotone.
- The run is complete, not a prefix.

### 8 Scope: **SOUND**

Shown: two separately written exact implementations produce identical per-row minima on the same finite 7853-row catalogue for certificate 55bd4599. They are the master's JS scanner (the b145b1eb body) and Team A's Python kernel 46da3547.

Not shown:
(a) The analytic reduction: scaling, D4, row cover, strict containment, charge lemma, boundary cells and the new container. This is audited in ../audit46198 and ../resolve/audit46198-item9; I did not redo it.
(b) Independence of the input data. Both engines use the same external weights and conventions, so a common-mode error would go undetected.
(c) A fresh audit of the kernel's lower-direction correctness.
(d) Anything near U.

E1 at U is not excluded, since 23099/5000 < 4.6755 < U.

Repair or gap: The shared-input caveat (b) should stay in the admission record. The 9a hardening (assert parent_side == c.A) is recommended; for the frozen run, the check 5 cross-guard covers it.

## Overall

reconcile46198: non-author reconciliation of the full independent replay (A-20260925-023 rev 1). The .md write was refused, so the report is in REPORT.txt.

Worker: reconcile46198, Team A run 20260925-08. I did not author the certificate (the master did) and did not run the replay (the spawner did).
- Object: replay46198/, committed at HEAD 9a0428b0, with no working-tree diff.
- Primary: a0672b0:research/master/global-geometry-20260925/global_gate/{range-0-3926,range-3926-7853,RUN,*.run}.json and GLOBAL_CANDIDATE_CHECKS.json.
- Compute: one process, 0.19 s, with no re-sweep and no imported producer or kernel code.

REGISTRY (claims.json at a0672b0; unchanged at 0e57358)
- EXT46198: master-proof-audit-pending (the object)
- EXT461: accepted-master-audited (supplies kernel 46da3547)
- E1: inherited-exact
- G: unresolved
- global_lower_bound: 461300/99853

REPLAY: from the worktree root, run /opt/homebrew/bin/python3 teams/team-a/runs/20260925-08/reconcile46198/reconcile.py. Expected output: seven PASS lines and "OVERALL ALL_PASS", exit code 0. Details are in reconcile.out.json. Check 8 is argued below, not scripted.

1. HASHES: PASS
- Certificate: local sha is 55bd4599...0056, equal to the a0672b0 blob, byte-identical.
- Kernel: local sha is 46da3547...49df, equal to the admitted EXT461 kernel blob progress-review-20260924/inputs/a/ext461-indep/indep_sweep.py, byte-identical.
- run_meta.txt lists both hashes.
- The certificate sha is the same in the primary range files, RUN.json and CHECKS. CHECKS lists the independent kernel sha as 46da3547.
- Row records: 7853 of 7853 carry the prefix 55bd4599a2b34345; 0 mismatch.

2. INVOCATION: PASS
- rm -f runs before launch.
- The commands are --range 0 3927 --spot 0 and --range 3927 7853 --spot 0.
- -O appears only in a comment. Python is 3.14.6.
- Ranges are half-open. Kernel lines 499 and 510 use rows=list(range(*args.range)), so A covers 0..3926 and B covers 3927..7852, an exact partition.
- The primary is also half-open (scan_bounded_L.js line 35), split at 3926. The split differs from the replay's, and both are exact partitions.
- The kernel's resume path (lines 511-517) is neutralised by the rm, and there is no other cache.
- The 7853 log lines (line 527 prints only computed rows) show that every row was computed fresh.

3. COVERAGE: PASS
- 7853 records, 7853 distinct ids, exactly {0..7852}, matching the 7853 certificate entries.
- Duplicates, gaps, extra ids and malformed lines: 0 each. Both parts are in order.

4. PER-ROW VALIDITY: PASS, with 0 problem rows.
- argmin_verified (line 393) is True in every row.
- witness_agree (line 391) is True in every row.
- witness_fail_locate is 0 and witnesses is 1 in every row.
- containment_min_quadratic_positive is True. It is set at line 400, reached only after need(cmin>0) at line 213, and both processes exited 0.
- The logs have no FAIL or Traceback and match the records.
- Caveat: argmin_verified proves only that the minimum is attained. The lower direction is the kernel analysis admitted under EXT461.

5. EXACT AGREEMENT: PASS, with 0 mismatches over 7853 rows (integer equality).
- The primary is self-consistent: histogram and minimum recompute from its rows, status is PASS, complete is true, escape_rows is empty, exit codes are 0/0 and there was no timeout.
- parent_side = 99853/100000 = cert.A.
- All 7 selected rows agree with both engines.
- The kernel reads A from the certificate (line 68). Its full agreement with the primary is therefore an exact recorded cross-guard for audit46198 item 9a.

6. THRESHOLD: PASS
- Gamma = 999907492 and M = 16998427356.
- 0 rows fall below Gamma. 17*Gamma - M = 8.
- The global minimum is 1000020517, at row 6237 only.
- 17*1000020517 - M = 1921433, which equals CHECKS.
- L/A = 23099/5000 exactly.

7. TERMINATION: PASS
- Exit codes 0 and 0. No CAP REACHED line.
- Wall time 2224 s, against a cap of 7200.
- CPU 4364 s (lower bound, from sampling) to about 4404 s (upper estimate); the per-row sum is 4369 s. The cap is 6000.
- The run is complete, not a prefix.

8. SCOPE
Shown: two separately written exact engines (the JS scanner with the b145b1eb body, and the Python kernel 46da3547) produce identical per-row minima on the same 7853-row catalogue for certificate 55bd4599.
Not shown:
(a) The analytic reduction: scaling, D4, row cover, containment, charge lemma, boundary cells and the new container. See ../audit46198 (no blocking defect; conditional) and ../resolve/audit46198-item9 (repair, cosmetic). I did not redo these.
(b) Independence of the input data. Both engines use the same external weights and conventions, so a common-mode error would go undetected.
(c) A fresh audit of the kernel's lower direction.
(d) Anything near U.
E1 is untouched: 23099/5000 < 4.6755 < U.

RELEVANCE
- Validity stage: independently audited candidate; the full replay is reconciled with every check PASS. Category: verification. If admitted, the result becomes global_bound; it is not a breakthrough.
- Exact gain against ACCEPTED (461300/99853): 23099/5000 - 461300/99853 = 4447/499265000, about 8.907e-6. It is 0 until admission.
- Remaining gap: U - 23099/5000 lies in (0.0557, 0.0558). The near-U complement is open and G is unresolved.
- Proposed decision: RECOMMEND admission of EXT46198, under three conditions:
  1. The master integrates the audit46198 verdict and the item-9 repair (assert parent_side == c.A, or record this cross-guard).
  2. The shared-input caveat 8(b) is kept in the admission record.
  3. The scope-audit R2a/R2b notes for EXT-462 are handled separately; they do not block this.
- No further A-023 compute is needed.

## Adversary should attack

1. The kernel's lower-direction correctness for the new certificate: does its cell selection include every open cell meeting int(D)? Check the lohi floor/ceil and the kink handling at the new L.
2. Common-mode interpretation shared by both engines: the D4 orbit indexing of sorted(set(d4)) and the two-of-three logical charge.
3. Whether the changed-container scaling interface in audit46198 matches what both engines compute.

## Files written

- reconcile46198/reconcile.py
- reconcile46198/reconcile.out.json
- reconcile46198/REPORT.txt
