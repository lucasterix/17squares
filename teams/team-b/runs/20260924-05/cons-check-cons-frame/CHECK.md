# CHECK — cons-check-cons-frame (non-author, rules v2 / P6)

Provenance: transcribed by the Team B spawner from the final reply of `cons-check-cons-frame` (relaunch workflow `wf_825ee237-9f2` (queue revisions 13-16, 2026-09-24)); report `.md` writes are blocked for subagents.

**cons-check-cons-frame final reply (non-author check of cons-frame, run 20260924-05; rev14 P6)**

**Verdict: CONSISTENT-WITH-NOTES.** No candidate has L < U. My own checker and the master verifier agree on every one of the 666 exact files. One stated finding of the producer is misdiagnosed (N1). It does not change any exact decision.

- **Step 1, exact check:**
  - My checker is `cf_exact.py`. It uses Fractions and tests the pairs with support functions on the 4 edge normals. It locates U with a Descartes/Vincent root test and does not use a Sturm sequence.
  - I ran it on all 666 exact files (exact/CAL1 181, exact/CENSUS1 478, controls 7).
  - Result: 577 feasible, 89 raw exports infeasible, and every L is exactly greater than U. Minimum wall margins, minimum pair gaps, L and the comparison with U are identical to the master's values.
  - FROZEN/ is empty. The 278 NEAR_U numeric records (74 + 204) all have decisions, and all 342 decisions match my results.
  - The smallest exact feasible side is 3617501915925091/773709471119287 (`exact/CAL1/CAL1_21121111_feu_5101_104_slp_raw_exact.json`), 4.45e-15 above U.
  - Class claim: in every export, the exact axis-square count equals the stratum's frame count f. The controls are exactly axis-parallel and flush, with the claimed vectors.
- **Step 2, rules v2:**
  - There is no freeze gate in fe_search_v1, v2 or v3.
  - The retention controls pass.
  - Seeds, budgets and pins are present, and the pinned hashes match the files.
  - The pre-registrations were written before the first outputs: CAL1 at 16:51:32Z, first output 16:51:46Z; CENSUS1 at 17:03:45Z, first output 17:04:22Z.
  - Labels are present, and there is no lower-bound inference.
  - Gaps: N2 and N3.
- **Step 3, replays and records:**
  - Four runner starts (CAL1 S_E1 104 and 0, K4 75, K6 99 on v3) replay bit-identical except timing, and their retained files are byte-identical.
  - `controls_v1.py` replays identically.
  - The gate recomputed from the raw logs matches exactly: ratio 4.598, 90% CI [2.23, 10.50]; pooled 2.297, which fails.
  - The ledger matches the logs for all 9 strata, and every stratum best has an exact decision.

**Attack first:**
1. **N1, the V2a-S971 exact failure:**
   - `census_v1.py` keys CAPCACHE on the *sorted* squares, but the cached capacity stores *order-dependent* indices. V2a-S971 therefore inherited S971P's core indices [9,10,11,13,14,15,16], which drop a different physical square.
   - With the physically matching core [9,11,12,13,14,15,16], my exact greedy gives T-wall capacity 2 and a total frame of 10.
   - The producer's own library, replayed on V2a, gives relocatable square [10] (`diag_census_v2a.py`).
   - So this is not a float-vs-exact capacity discrepancy. Five census rows are detectably affected (4 at U, 1 at L3). The count-vector premise is unaffected, and L3 is realised exactly from S971P.
2. **N4, the gate:** the pass rests on a point estimate against 7 comparator hits. The lower CI limit, 2.23, is below 3. The start family and core band were tuned on the pilots. The pooled reading fails (2.30; 2.46 with C_SLP = 0). The efficiency claim is not established.
3. **N2, numeric originals:** when the float dilation factor k is above 1, only the dilated repair is stored and classified. This affects 151 retained records, and 918 starts had a residual-NEAR_U numeric state. No start had a numeric side below U_float, so no apparent improvement was lost.
4. **N3, pilots:** the smoke pilots ran without `--retainBase`. I admitted all 20 unretained near-U states, including the CMP1 replay record, exactly myself. All are feasible and above U.

My check directory is `C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-05\cons-check-cons-frame\`. The full check text follows.

---

# CHECK — cons-check-cons-frame

## Header
- **Object:** `teams/team-b/runs/20260924-05/cons-frame/`, an uncommitted working tree on codex/team-b; HEAD at check time is e854d76e.
- **Checker:** non-author. I did not import the producer's code in any of my checkers. `diag_census_v2a.py` is a labelled diagnostic replay of the producer's library, and I also re-ran the producer's runners and `controls_v1.py` as replays.
- **Git:** no git mutation.
- **Inputs:** the master verifier copied from ba22bc4, sha256 f81c4eab…904a; reference_U.json 5442c892…fa47; control 80517f41…dc70. The control gives exit 0, and exit 1 with `--require-improvement`.

## 1. Exact check

### Checker
`cf_exact.py` (sha f22f19b9…) works as follows:
- It rejects any non-rational entry and requires cos² + sin² = 1 exactly.
- It computes all 68 vertices explicitly and checks that each lies in [0, L]².
- For each of the 136 pairs it takes the maximum over the 4 edge normals of |n·Δc| − h_i(n) − h_j(n), where h(n) = (|n·u| + |n·v|)/2 is the support half-width. A value of 0 or more counts as separated.
- For U, it requires a strict sign change on (9351/2000, 11689/2500) and exactly one Descartes variation of (1+x)^18 · p((a+bx)/(1+x)), then compares L with U by the sign of p(L).
- Negative controls fail as expected: a scaled L, a shifted square, and a duplicated square.

### Driver
`cf_run_all.py` runs the master verifier on every file, in geometry mode, and adds `--require-improvement` if either checker says "less".

### Results
Stored in `results/results_0.jsonl`.

| Set | Files | Feasible (own = master) | L < U |
|---|---|---|---|
| exact/CAL1 | 181 | 181 agree | 0 |
| exact/CENSUS1 | 478 | 478 agree | 0 |
| controls (C2, C3, L3, L4 ×2, L5 ×2) | 7 | 7 feasible | 0 |
| **Total** | **666** | 577 feasible, 89 infeasible (all raw) | **0** |

- **Agreement:** my values of L, minimum wall margin and minimum pair gap equal the master's exactly, and the comparison with U agrees in every case.
- **Coverage:**
  - All 342 decisions match their stored claims: sha, L, own_feasible, own_cmp_U, verifier geometry and exit (`logs/decisions.json`).
  - Every decision has at least one feasible export.
  - No exact file is outside a decision.
  - All 278 NEAR_U records have a decision.
- **Smallest exact feasible side:** 3617501915925091/773709471119287 ≈ 4.675530093604555, with L − U ≈ 4.45e-15 > 0.
- **Structure N:** `CAL1_21121111_feu_5101_102_raw_exact.json` is exact, raw-feasible, has 10 axis squares, and L = 587070608384337/125000000000000 > U.
- **Class checks:**
  - The exact axis count equals f in every export: 10 for 2,1,1,2/1111 and 3,2,1,1/1011; 11 for 2,2,2,1/1111; 9 for 4,1,1,1/0011; 8 for 1,1,1,1/1111.
  - Exact wall-flushness is lost in the exports through rational rounding and dilation, and SLP moves all 17 squares. The "restricted" label therefore describes the search stage only (N6).
  - The controls are exactly axis-parallel and flush, with vectors C2 B4R3T3L4, C3 B3R4T4L4, L3 B3R4T4L3, L4 B4R4T3L3 and L5 B3R4T3L3. These are D4 images of the claimed vectors.
- **Typed controls:**
  - C1 is decided in K through kfield, not with the rational verifier. The `controls_v1.py` replay is identical except for paths and timing.
  - My independent 90-digit Decimal cross-check from archive `candidate_data.json` (`cf_c1_numeric.py`) finds:
    - core [0,3,4,5,7,8,13];
    - non-corner counts B2 R1 T1 L2 plus 4 corners;
    - the greedy positions equal E1's frame to within 1e-59;
    - the wall slack is below 1e-59 in absolute value on every wall.
    This is numerical agreement, consistent with the statement in K.
  - C4 is labelled NUMERICAL and weak.
  - C5 is labelled NUMERICAL. It is a masked L-BFGS in the frame-restricted space, not the full configuration space.

## 2. Rules v2 compliance

- **Freeze gate:** none in fe_search_v1, v2 or v3; retention goes through `lib/retain_v1.js`.
- **Negative controls:** `retention_v2` and `retention_v3` are all_ok, with U−1e-12 → FROZEN, U+5e-7 → NEAR_U, and a negative residual → NEAR_U. They inject at the module level, so they cannot test the runner's call site.
- **N2:** the runner classifies and stores only the float-dilated repair, not the polished numeric original, whenever k > 1.
  - 151 retained records were dilated.
  - 918 starts had a numeric state that is NEAR_U by residual.
  - Only L_numeric and its residuals survive.
  - My scan (`cf_retention.py`) found no start in any batch with L_mbh, L_numeric, L_repaired or L_slp below U_float.
- **N3:** the smoke pilots (fe_search_v1 pilot0, v2 pilot1) and the CMP1 replay ran without retention, leaving 20 near-U states unretained.
  - I admitted all 20 myself (`cf_pilot_admit.py`), using my own reconstruction: t limited to denominator 10^12, and dilation k = 1/(1−2ε) with k − 1 ≤ 1.4e-15.
  - All are feasible and above U; own and master agree.
- **Provenance:**
  - pins.json matches all 23 files it lists.
  - N5: it omits `tools/exact_levels_v2.py` (3c819005…) and `tools/ledger_v1.py` (09a5976f…).
  - N5: `exact_levels_v2.json` names exact_levels_v1.py as its tool.
  - The CMP1 comparator records are git-excluded, not "committed" as the docstring and pre-registration say. Their hashes are pinned in cons-obst `EXCLUDED_FILES_MANIFEST.json` @e51c611d, and my hashes match.
  - In the bench, 21 of 24 SLP re-runs from exported configurations differ from the recorded values by about 1e-15. This is immaterial.
- **Other:** budgets are deterministic (start counts, maxMin); termination reasons are recorded; there is no lower-bound inference; `uses_E1_geometry` is labelled per stratum; the exact-file exclusion proposal comes with sha records and regeneration commands.

## 3. Records, pool, exports and replays

- **Runner replays** (`logs/replay_compare.json`): CAL1 S_E1 104 and 0, CEN1 K4 75, and K6 99 (v3) are bit-identical except `ms`. Evaluation counts are 1112628, 1158080, 1036632 and 444146. The retained NEAR_U files are byte-identical.
- **Gate recompute** (`cf_gate.py`), with CMP1 pins verified:

| Comparison | Ratio | 90% CI |
|---|---|---|
| G1: S_E1 32 hits / 122.99M vs matched prefix 137 records, 7 hits / 123.71M | 4.598 | [2.23, 10.50] (95%: [1.99, 12.34]) |
| Pooled | 2.297 | [1.31, 4.17] |
| S_E1 vs full CMP1 | 3.444 | [2.32, 5.06] |
| K1 vs full CMP1 | 3.403 | [2.42, 4.78] |

  - G2 has 19 L2 hits.
  - Sensitivity to C_SLP (0, ×0.5, ×2) is at most 0.03 on G1. The pooled ratio rises to 2.46 at C_SLP = 0.
  - Evaluation counting is equivalent: one per energy-plus-gradient call in both runners.
- **N4:** the matched-prefix comparator rate (5.66 per 1e8) is below the full-run rate (7.55 per 1e8), which inflates G1. The gate "pass" is a point estimate with a lower CI limit below 3.
- **Ledger** (`cf_ledger.py`): n, ok, evals, fe_overhead, slp_calls, cpu_ms, below-4.70, below-U and best value all match the logs for all 9 strata. Every best has an exact decision. The census counts match: 11,590 files, 50,463 configurations, 6,382 kept; U 3168, L2 605, L3 22, L4 186, L5 56.
- **N8:** K5 "4.68198 × 32" is really 28 at 4.6819799, 4 at 4.6819902, and 1 at 4.6819939.
- **N1, census cache bug:**
  - The V2a-S971 row has reloc_single/reloc_greedy = square 10 but capacity.relocatable = [12]. The capacity blocks of V2a and S971P are identical: CAPCACHE key (`census_v1.py` line ~161) is order-independent, while the cached indices are order-dependent.
  - My exact greedy (`cf_capacity_exact.py`) gives T capacity 1 with the cached core, reproducing the producer, and T capacity 2 with the physically correct core.
  - The proxy scan flags 5 affected rows (`logs/census_cache_scan.json`); 2,206 rows share cached blocks.
  - The census index fields (relocatable_tilted, core_after_relocation) are unreliable on cache hits. The count vectors are set-based and unaffected.
- **N7:** the census premise rule was fixed after a pass-0 look at the data (disclosed), and the hitting-set union over up to 3,168 float structures per level is permissive.
- **N9, Lemma FE:** I read the proof. It is sound as a search device. The owner-map step holds because, by the distinct-walls lemma, at most one wall's squares can meet an empty corner cell. The cases it leaves out are trivial and follow from L > 2: corner squares on the same wall, and corner squares against squares on non-adjacent walls.
- **Not independently checked:** the trimmed D4 novelty metric, and the SOURCES.md attribution (Burns).

## Replay commands
Run from the check directory unless stated.
- `python cf_run_all.py 0 1`
- `python cf_decisions.py > logs/decisions.json`
- `python cf_retention.py > logs/retention.json`
- `python cf_pilot_admit.py > logs/pilot_admit.json`
- `python cf_gate.py > logs/gate_recompute.json`
- `python cf_ledger.py > logs/ledger_compare.json`
- `python cf_c1_numeric.py > logs/c1_numeric.json`
- `python cf_capacity_exact.py <export> <core> …`
- Runner replays: run from `../cons-frame`, with `--out` and `--retainBase` pointing into `replay/`, then `python cf_replay_cmp.py`.
