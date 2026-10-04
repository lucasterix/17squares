# CHECK: cons-frame-fix-check (non-author, B-20260923-004 rev 8)

**Verdict: CONSISTENT, with notes.** No defect found. No packing below U; nothing excluded. Every FROZEN file (5 in `repair_v1/`, 7 in `ret/`) is a synthetic control.

1. **Identity** (`check1_identity.py`): the 1,447 files committed at c02f73e3/702954e5 are sha256-identical, except:
   - `checkpoint.json` (expected);
   - two `control_run/*.txt`, CRLF copies from before the commit, identical after LF normalisation.

   census_v1.json and all pins.json hashes match.
2. **Permutation** (`check2_perm.py`): V2a-S971 and S971P, each with identity plus 5 seeded shuffles.
   - Old key: V2a silently gets S971P's core [9,10,11,13,14,15,16] instead of [9,11,12,13,14,15,16] (relocatable square 10). 11 of 12 relabellings name wrong squares.
   - capcache_v1: all 12 physically identical; one miss, then hits; the pair 1e-8 apart gets distinct keys.
   - Four adversarial mismatches raise PermutationMismatch: swapped tilted pair, nearest-square map onto S971P's entry, repeated index, side off by one ulp.
3. **Retention**
   - Via retain_v2, with the stage before dilation recorded:
     - fe_search_v4: main (search, pilots and census via `--compat`), `--fixedTest`, `--retentionControl`;
     - comparator ret_v1: main, `--retentionControl`.

     Without a retention base, all exit 2.
   - Not covered: legacy runners, bench_v1 replays, intermediate MBH states (stated scope).
   - My own injections, both runners:
     - U − 1e-12 → FROZEN; U + 5e-7 → NEAR_U; residual −5e-10 → NEAR_U; clear case → nothing;
     - production and relabelled variants → FROZEN;
     - raw stages bit-exact; repaired stage = exact dilation;
     - `--fixedTest` at U − 1e-12 → FROZEN.
   - My own replays (pilot1 s4 v2, pilot0-L2 s0 v1, K6 s17 v3, CMP1 insert s0): identical apart from version/timing; all retain the raw original. v3 never retained K6 s17.
4. **Corrections**
   - Index-mapping diagnosis confirmed. V2a-S971 at L3 is exact-checked: containment, disjointness, L > 11689/2500 > U, core = export squares [9,11,…,16].
   - My dry recount matches exactly: 3,646 keys, 1,649 shared rows, 1,411 inherited, 90 relabelled, 80 wrong cores (79 U, 1 L3), 5 wrong relocatable.
   - Calibration: 4.598, 90% CI [2.23, 10.50], 95% CI [1.99, 12.34] (equals the gate files), "not established". 2.42 is the K1 comparison.
   - Scope label kept; EXT461 admitted.

**Notes**
- n1: REPORT_CORRECTIONS_v2.md is not on disk; the spawner must save it. The committed REPORT.md and the exact_levels_v2.py docstring keep the old wording.
- n2: `repair_v1/` has 5 FROZEN records, not 6.
- n3: records carry runner and version but no sha256 or commit (as in retain_v1); pins_v2.json covers this.
- n4: `previous_task` in checkpoint.json keeps the old wording as history.
