# RESULT g8-occupancy-tiling (strand G8, from g7 recommendation R2)

Directory: `/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g8-occupancy-tiling`
Attempt 2 (restart 2026-09-26 22:57 after the usage-limit stop; attempt 1 ran 19:16-21:05). CPU used in total: about 2.3 CPU-h (cap 4).
No packing below U was found (no ALERT).

## Gate report

occupancy layer: tiling lemma = BEWIESEN (6x6 closed tiles of [1/2, L-1/2]^2, h*sqrt2 < 1 for all L < 1+3*sqrt2 = 5.2426, so for every L <= U; 5x5 fails for L > 4.5355; boundaries handled by assignments);
caps = BEWIESEN / cited / exact (<= 4 centres in an open sqrt2-square, pigeonhole; <= 8 in an open 2x2, Schaer 1965; at tile level: <= 6 per 3x3 block, <= 10 per 4x4 block, <= 12 per 3x6 half, VERIFIZIERT-EXAKT; the point-spreading caps are implied by the 74 certified minimal infeasible tile sets);
half-pattern kill rates k=8/9/10 = 19.8% / 39.2% / 62.6% (exact, geometry; identical at T_U and T_2); the charge test with best completion adds 0 kills at k = 8, 9, 10;
full survivors mod D4 at U-0.002 / U = 100,853,154 / 92,620,145 with the best g9 bundles (143,173,088 / 143,966,966 geometry only; the frozen bundle kills nothing). No orientation-unknown, type-monotone charge table can go below 2,311,159 at T_U (exact obstruction).
vs LP tree (n=8, 10) = occupancy-first 62,402 / 43,623 LP nodes against S2's 55,315 / 834,598, i.e. 0.89x / 19.1x (FLOAT, like S2).
verdict = NO-GO as the top layer of the n = 17 covering. The go criterion (<= 1e4 pattern groups per class) fails by >= 231x (rigorous bound, class-blind, T_U), by about 1e4 in practice (class-blind), and by about 1e9 for the E1 class with labellings. The layer is useful locally: tile-restricted LP roots beat the plain tree 19x at n = 10.

## What was done

1. **Exact lemmas** (`tex/g8_occupancy.pdf`, sources `tex/occupancy_head.tex`, `occupancy_charge.tex`, `occupancy_meas.tex`, `occupancy_meas2.tex`):
   - centre separation;
   - tiling with closed tiles and assignments (boundary centres);
   - monotonicity in L;
   - caps (a) pigeonhole, (b) Schaer, (c) exact tile-level caps;
   - pair constraints (no pair is infeasible; same-column gap >= sqrt(1-h^2); a straight 5-line of tiles is infeasible iff L < 1 + 24/sqrt41 = 4.748);
   - soundness of the per-tile charge sum test;
   - type reduction for D4-symmetric tables;
   - the obstruction proposition.
2. **Exact tile-set tables** (attempt 1): 74 minimal infeasible shapes (sizes 5-10) at h_U and at h_2 (27 / 36 undecided, treated as feasible). Every certificate is re-verified by an independent Fraction checker in every run. Tampered certificates are rejected.
3. **Charge tables.**
   - Frozen v1.1.0: exact fmpq witnesses show every tile has a pose with 17 F < M (maximum 0.9906 M/17), so the frozen sum test kills nothing (VERIFIZIERT-EXAKT).
   - Re-optimised bundles from g9: four at T_U (U_n6_all, U_n6_dir, U_n6_hinge, U_n16_all) and U2_n6_all at T_2. They are D4-symmetric, orientation unknown, exact integers. I checked the symmetry before use.
   - The maximum over the four T_U bundles equals U_n6_all alone.
4. **Pattern elimination.** A new column DP carries the type-count vector (`cpp/occ_vec.cpp`, `src/vec_driver.py`); histograms are in `out/vec17_TU_hist.json` and `out/vec17_T2_hist.json`. Checks:
   - the totals reproduce the plain DP exactly;
   - the diagonal-symmetric counts reproduce a brute force over 2^21 sets;
   - an independent Monte Carlo with regenerated placements and raw 36-entry tables (400k samples) agrees: 0.086158 +- 0.00044 against the exact 0.086177.
5. **Comparison with S2 at n = 8 and n = 10.** Full runs, not samples, on the same containers, profiles and engine; negative controls at s + 1e-3 pass S2's independent check.
6. **n = 17 with occupancy plus LP** (FLOAT, 3000 samples per class) and a signed-class-table estimate (FLOAT).

## Main numbers

| | T_U (>= U) | T_2 = T_U - 0.002 |
|---|---|---|
| all 17-sets C(36,17) | 8,597,496,600 (1,074,736,410 mod D4) | same |
| geometric survivors | 1,151,659,340 | 1,145,308,420 |
| geometric survivors mod D4 | 143,966,966 | 143,173,088 |
| + best charge bundle: survivors | 740,907,140 (kill 35.67%) | 806,771,292 (kill 29.56%) |
| + best charge bundle: mod D4 | **92,620,145** | **100,853,154** |
| frozen v1.1.0 kills | 0 | 0 |

**Survivor structure** (T_U):
- All 7 reference packings (E1, Burns, L3, M2, Cantrell, S007, cross) have the type vector (4,4,3,2,3,1). 1,944,264 geometric survivors share it. Its charge ratio is 0.931, so it is never killed.
- Charge survivors by number of corners: 0: 0.2%, 1: 6.0%, 2: 34.1%, 3: 45.6%, 4: 14.2%.
- Overlap with the best D4 image of E1's pattern (FLOAT): median 11 of 17; >= 14: 0.40%; >= 16: none.
- The survivors do **not** concentrate near E1-, Burns- or cross-like occupancy.
- The best-bundle ratio of 88% of the geometric survivors lies in [0.95, 1.04): the charge test works on a thin margin.

**n = 8 / n = 10:**

| | n = 8 | n = 10 |
|---|---|---|
| class-blind survivors | 7,104 of 12,870 | 7,364 of 8,008 |
| labelled patterns mod D4 | 62,352 | 41,655 |
| closed at the root | 99.93% | 98.12% |
| occupancy-first | 62,402 nodes, 4.4 CPU-s | 43,623 nodes, 7.3 CPU-s |
| S2 plain tree | 55,315 nodes, 18.7 s | 834,598 nodes, 214.9 s |

**n = 17, labelled patterns mod D4 after charge (T_2):**

| class | labelled patterns | closed at root | open after root |
|---|---|---|---|
| E1 | 1.37e13 | 98.87% | about 1.5e11 |
| Burns | 1.25e12 | 99.47% | |
| cross | 1.71e9 | 100% (sample) | |

Signed class tables kill a further 17% of E1-class labellings (FLOAT).

## Files
- Code:
  - `src/vec_driver.py`, `cpp/occ_vec.cpp`: vector DP;
  - `src/mc_vec.py`, `src/mc_dom.py`, `src/mc_class.py`: checks and estimates;
  - `src/half_charge.py`: Grow with charge;
  - `src/occ_lp.py`: now verifies packings with S2's `verify_packing`; backup in `occ_lp_v1_backup.py`;
  - `src/small_n.py`;
  - from attempt 1: `tileprove.py`, `checkcert.py`, `minsets.py`, `count_patterns.py`, `occ_count.cpp`, `charge_witness.py`, `occ_lp17.py`.
- Data:
  - `out/vec17_{TU,T2}.json` and `_hist.json`;
  - `out/half_charge_{TU,T2}.json`;
  - `out/mcvec_TU.json`, `out/mcdom_TU.json`, `out/mcclass_{TU,T2}.json`;
  - `out/e1_domination_TU.json`;
  - `out/occlp_n{8,10}_full.jsonl`, `out/occlp_n{8,10}_control.jsonl`;
  - `out/surv_n10.json`, `out/minsets_*.json`, `out/witness_*.json`.
- LaTeX: `tex/g8_occupancy.tex` and its PDF.
- `MANIFEST.json`: SHA-256 of every file.

## Open issues
- The frozen-table job from attempt 1 (run_tables.sh PID 31052, /usr/bin/time 31058, python 31059) is still SIGSTOPped and uses no CPU. My kill was refused by the permission layer. It is not needed, because the witness argument settles the frozen test. The user or lead may kill these PIDs.
- g9's path-B verification covers U_n6_all, U_n6_hinge and U_n16_all (spot checks); U_n6_dir and U2_n6_all are path A only.
- The n = 8/10 and n = 17 LP results are FLOAT (float LP), like S2.
- The /8 convention for labelled counts is exact only for D4-invariant classes. For signed classes only C4 preserves the class, so the per-class count is raw/4 when the class and its mirror are counted separately (a factor of 2; the verdict does not change).
- Core exclusion (g7 R2 (ii)) is implied, in the class-blind layer, by the exact centre-distance feasibility test (inscribed discs). In the labelled layer it is part of the LP.

## Claims with status labels
1. BEWIESEN: centre separation >= 1. The 6x6 closed tiling has at most one centre per tile for L < 1 + 3*sqrt2, so for all L <= U. Boundary centres are handled by assignments: every packing has an injective assignment. The 5x5 tiling fails for L > 1 + 5/sqrt2. (tex Lemmas sep, tile, Def. assignments)
2. Caps. BEWIESEN: <= 4 centres in an open sqrt2-square. Cited (Schaer 1965): <= 8 in an open 2x2. VERIFIZIERT-EXAKT: <= 6 per 3x3, <= 10 per 4x4, <= 12 per 3x6 half at the tile level for L <= T_U. (tex Lemma caps)
3. BEWIESEN: pair and line constraints. No pair of tiles is infeasible; the same-column gap is >= sqrt(1-h^2); a straight 5-line is infeasible iff L < 1 + 24/sqrt41. (tex Lemma pair)
4. VERIFIZIERT-EXAKT: 74 certified minimal infeasible tile sets at h_U and at h_2, re-checked by an independent Fraction checker in every run; tampered certificates are rejected.
5. VERIFIZIERT-EXAKT: the frozen v1.1.0 bundle kills no 17-pattern at T_U or T_2 (exact witnesses, max 0.9906 M/17).
6. VERIFIZIERT-EXAKT: geometric survivors 1,151,659,340 / 1,145,308,420 (143,966,966 / 143,173,088 mod D4) at T_U / T_2.
7. VERIFIZIERT-EXAKT given g9's exact tables: with the best g9 bundle, survivors are 740,907,140 / 806,771,292, i.e. 92,620,145 / 100,853,154 mod D4 (kill 35.67% / 29.56%).
8. VERIFIZIERT-EXAKT: half kill rates k = 8/9/10 = 19.8/39.2/62.6%; the charge test with best completion adds 0 for k = 8, 9, 10.
9. BEWIESEN (counts VERIFIZIERT-EXAKT): at T_U, any sound D4-symmetric type-monotone tile table leaves >= 18,486,832 survivors (2,311,159 mod D4).
10. VERIFIZIERT-EXAKT: all 7 reference packings have type vector (4,4,3,2,3,1). Charge-survivor corner distribution 0.2/6.0/34.1/45.6/14.2% for 0..4 corners.
11. FLOAT: charge survivors are spread out; median overlap with E1's pattern is 11 of 17, and only 0.40% have >= 14.
12. FLOAT: occupancy-first plus S2 LP gives 62,402 (n=8) and 43,623 (n=10) nodes, against S2's 55,315 and 834,598. Controls at s + 1e-3 find verified packings.
13. FLOAT: n = 17 labelled patterns mod D4 after charge at T_2 are 1.37e13 (E1 class), 1.25e12 (Burns), 1.71e9 (cross). The root closes 98.9% / 99.5% / 100%. Signed class tables remove a further ~17% (E1 class).
14. VERMUTUNG (assessment): occupancy-first is not viable as the top of the n = 17 covering. Its tile-restricted LP roots are a strong local device.
