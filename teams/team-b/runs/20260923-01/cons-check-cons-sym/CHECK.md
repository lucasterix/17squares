# CHECK — cons-check-cons-sym (non-author replay check of `cons-sym`)

Provenance: transcribed by the Team B spawner from the checker's final reply (workflow run `wf_b1f97159-14f` (resumption after the third usage-limit stop, 2026-09-23)).

**Verdict: CONSISTENT-WITH-NOTES.** I checked the exported exact candidates in `exact/` (S000, S001, S004–S007) and none has L < U. `FROZEN/` is empty. My own exact checker and the master verifier agree on every candidate, and every check below passed. The notes are about wording, records and runner bookkeeping; none affects a candidate or a claim.

## Final reply (cons-check-cons-sym)

**Exact candidates.** For each export, both checkers give "feasible and greater than U". The two checkers agree exactly on L, the minimum wall margin and all 136 per-pair gaps.
- The master verifier exits 0 on geometry and 1 on `--require-improvement` for every export and for the control.
- The master verifier outputs are identical to the producer's stored `_verify*.json` files.
- My checker failed or rejected all five broken inputs I gave it.
- It also accepts the known exact packing `e1_rational_at_V.json` from an earlier Team B run (20260922-01).

**Records.** All 7 campaign records have the required fields. Seeds, budgets, start counts, stopping reasons and the 293 CPU-minute total match the reply. Every result is labelled as discovery and every record says lower-bound implication "none".
- No record contains a runner hash, and the producer commit is null because the directory is still uncommitted.
- The dates of the files are consistent with the independence statement. The E1 and cons-free comparison tool was created at 16:43:39, after B3 finished at 16:42:14, and no runner in `src/` reads E1 or other pools.
- The compressed logs decompress to exactly the hashes, byte counts and line counts in the manifest.
- None of the 586,106 log records or the top lists has a float L below U, so the FREEZE rule was correctly never triggered.

**Replays.**
- `exact_export` for S000 and S007 reproduces the stored files byte for byte.
- `compress_mc` with seed 402 for 2 minutes reproduces the first 2,146 records of B4 p2 exactly, apart from timing. That includes 491 deep-polish calls, and the run reaches 4.6755300936046345.
- `compress_mc` with seed 301 for 1 minute reproduces the first 1,818 records of B3.
- The self-test passes.

**Notes (none load-bearing):**
- **N1.** All three runners freeze only when L < U − 1e-9, which leaves a 1e-9 gap against the FREEZE rule. It had no effect here, since no logged value is below U.
- **N2.** `sym_search.js` and `release.js` hand time to cells or sources by wall clock. So "deterministic per seed" holds only for the first records: the replays diverged after 10 records (B1) and 101 records (B2). `compress_mc` replays exactly.
- **N3.** `src/deep_polish.js` was changed at 17:40:49, after every batch had finished; I could not replay that session's earlier versions of `release.js` and `compress_mc.js`. The prefix replays found no change in behaviour. Runner hashes should go into the campaign records.
- **N4.** The best side in the B4, B5 and B6 records is the lowest value in the top list. The lowest value in the log is smaller by at most 4.6e-13; this is the quirk the producer documented. The reply's table mixes the two kinds of value for B4.
- **N5.** The cons-free wording is off.
  - All 10 of cons-free's L values are found again, but only the five lowest cons-sym values match F0–F5 (F1 and F2 share one L). The sixth, 4.681689518562 (S007), is new.
  - The new values number 63 in total: 62 lie in (4.6817, 4.70), plus S007. The reply puts all 63 in that interval.
  - The checkpoint line "6 lowest = F0-F6" is wrong: F6 is 4.683831.
- **N6.** 600 of the 731 candidates were clustered. The 131 left out all have L ≥ 4.7071, so the counts below 4.70 are unaffected. The checkpoint replay command still says `--max 400`.
- **N7.** S000's 13 matching squares agree with E1 to within 4.0e-13, not "about 1e-13". The 4 loose squares differ by at most 0.0813, as claimed.
- **N8.** S019 (L = 4.685293) is mirror-symmetric about a midline to within 1.04e-6. "No exact symmetry" holds only at the 1e-6 threshold.
- **N9.** I re-derived the symmetry-cell remark (16 cells for L < 5) and found it correct. The B1 campaign text says "15 cells". The B5 wording "fully enumerated ... new seeds only" should say that the list of cells is complete but the search inside each cell is random.
- **N10.** Housekeeping: `tools/__pycache__` should not be committed, and the exact-check status in the records mentions only S000, S001 and S007.

## CHECK TEXT

**Object:** `teams/team-b/runs/20260923-01/cons-sym/`, uncommitted, working tree on top of `5757686`. No producer code was imported.
**Inputs:** the master verifier, `control_packing_at_V.json` and `reference_U.json` from `ba22bc4` (sha256 `f81c4eab…`, `80517f41…`, `5442c892…`), identical to the producer's copies. My checker reads the degree-18 polynomial from `archive/legacy_workspace/root_exact3.py` and checks it against `reference_U.json`.

**1. Exact checks.** My checker uses exact fractions. It tests containment with the half-width (|c|+|s|)/2, cross-checked against all 4 vertices. It tests each pair with gap = |n·Δa| − w_i − w_j over the 4 edge normals, and compares with U by its own Sturm sequence plus a sign-change test. Every candidate below is feasible and has exact wall and pair margins above 0.

| File | L (exact) | L − U | min wall | min pair gap | sha256 (LF) |
|---|---|---|---|---|---|
| control | 11689/2500 | +6.99e-5 | 7.48e-6 | 1.49e-5 | 80517f41… |
| S000 | 9351060187209633/2·10^15 | +2.655e-13 | 1.0025e-14 | 2.22e-14 | 31eb0fe5… |
| S001 | 11694120737413113/2.5·10^15 | +2.1182e-3 | 1.0036e-14 | 1.96e-14 | 867dc09c… |
| S004 | 292410926695063/6.25·10^13 | +3.0447e-3 | 1.0033e-14 | 1.13e-14 | 84758f9f… |
| S005 | 46789264320785793/10^16 | +3.3963e-3 | 1.0003e-14 | 1.01e-14 | 8029c3ee… |
| S006 | 468012531132019/10^14 | +4.5952e-3 | 1.0041e-14 | 1.84e-14 | 379bfc72… |
| S007 | 2340844759281007/5·10^14 | +6.1594e-3 | 1.0047e-14 | 1.63e-14 | 7eb7d6ca… |

U is enclosed as 4.6755300936045509516341112…

**Broken-input tests (all behave as required):**
- L shrunk by 2e-14: infeasible.
- Closest pair pushed together by 1e-12: infeasible.
- cos² + sin² ≠ 1: rejected.
- A decimal string: rejected.
- Only 16 squares: rejected.
- U comparison at both ends of the enclosure and at both ends of the isolating interval: correct.

**Exports compared with the pool's float originals:** L rises by at most 9.1e-14, centres move by at most 1.3e-13 and angles by at most 2.7e-14. The export method was reviewed: scaling the centres cannot decrease any gap for fixed orientations, and the side is rounded up.

**2. Candidates with L < U:** none.

**3. Records:** as summarised above, with notes N1 and N3–N10. Pool counts: 731 deep-polished candidates, 136 clusters, 82 below 4.70, 73 distinct L values below 4.70. In the pool, the float wall residual is at least 1.78e-15 and the pair residual at least 0. The best L per cell matches the summaries for all 16 cells. D1m_k3 had 1 hit within 1e-6 of its best in both B1 and B1b, so it is still under-sampled, as the reply says.

**4. Replay:** as above, with note N2.

**Remaining gap:** unchanged. This is a failed search; it proves no lower bound and excludes nothing.

Files are in `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\cons-check-cons-sym\`:
- `check_exact.py`
- `crosscheck.py`
- `scan_logs.py`
- `e1_match.py`
- `compare_replay.py`
- `compare_consfree.py`
- `sym_and_cells.py`
- `checkpoint.json`
- `out/`
- `replay/` (gzipped, 1.1 MB)
- `inputs/`
