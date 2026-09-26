# STATE g8-occupancy-tiling
Start: 2026-09-26 19:16:04 CEST. Wall-clock 300 min -> deliver by 2026-09-27 00:16; stop launching new computations at 23:01 (75%).
CPU cap 4 CPU-h. CPU used so far: 0.

## Done
- 19:16 read g7 R2, GLOBALPROGRAMM, PLAN 0a, S8 RESULT, S2 RESULT (tables), g2 STATE (no class-tuned bundles at U; class leverage tiny 0.2-0.6% at 4.645-4.65, FLOAT).
- 19:25 copied S8 src + certificate.json into s8copy/ (read-only originals untouched).

## Next
- time one tile box in the frozen engine; write exact tiling/cap/pair checker.
- 19:24 launched run_tables.sh (bg): exact frozen tile tables 6x6, all 2048 intervals, T_U=4675530093604551/1e15 then T_U-0.002. ~0.88 CPU-s/interval.
- 19:30 first 6 intervals at T_U: max over tiles of (min over intervals 0-5) = 989095023 < M/17 = 998727601.9
  => frozen sum test can kill NO pattern at T_U (upper bound argument; to be re-checked by 2nd path).
- 19:45 float explorer (src/feas_float.py, explore_windows.py) 3x3 windows: minimal infeasible = cross(5), 2x3(6), 2 staircases(6), three 7-sets.
- 19:55 exact B&B tile-set prover src/tileprove.py (dyadic boxes, integer arithmetic, witness or pre-order certificate).
  src/minsets.py = exact BFS for minimal infeasible sets in WxH windows mod translation+D4. Running 4x4 at T_U.
- E1 occupancy at U (6x6, row 5 top): '1 . 10 . . 14 / . 7 . . 0 . / 15 . . 8 . 5 / . 3 . . 4 . / 6 . . 13 . 16 / 2 9 . . 12 11'.
- 19:48 minsets 4x4 @T_U done: 73 minimal infeasible shapes (sizes 5..10; mod translation+D4), 27 undecided (treated feasible), max feasible in 4x4 block = 10;
  lines 1x6: 5-line minimal.  Independent checker src/checkcert.py: 74/74 certificates verified (exit 0).
- 19:55 count @T_U (geometric tests only; 5082 minimal masks): full survivors 1,151,659,340 of C(36,17)=8,597,496,600 (13.4%);
  diag-fixed survivors 38,194 (of 197,340); Burnside mod D4 = 143,966,966.  Half (3x6) kill rates k=8/9/10: 19.8%/39.2%/62.6%
  (survivors 35097/43758, 29540/48620, 16348/43758); max 12 centres in a 3x6 half.  E1,Burns,L3,M2,Cantrell,S007,cross refs all survive.
- 19:57 tables job PAUSED (SIGSTOP) at 563/2048 intervals of T_U; launched minsets @T_U-0.002 (h2).
CPU so far ~0.45 CPU-h.
- 20:05 MC check (independent code, 400k uniform 17-subsets): p=0.13432+-0.00054 vs DP exact 0.133953 (0.7 se) -> consistent.
  DP vs DFS-enum (independent path in C++) agree exactly for N=6,7,8,9 (1945558, 8303004, 29755170, 90317512).
  Survivor structure (uniform samples, FLOAT): max overlap with best D4 image of E1 pattern: median ~10-11 of 17; >=14: 0.25%; >=15: 0.02%.
  E1, Burns, M2, L3, S007 have the SAME 6x6 occupancy pattern up to D4 (at their own tilings); Cantrell, cross4.7071 differ slightly.
  Partial frozen tile minima @T_U (565 intervals, upper bounds): corners 0, edges 0.34-0.51, interior 0.94 (x M/17); sum of 17 largest <= 0.803 M.
- 20:12 count @T2=T_U-0.002 (T2 sets: 74 shapes, 36 undecided): survivors 1,145,308,420; diag-fixed 38,142; mod D4 143,173,088; half k=8/9/10 same as T_U.
- 20:16 exact charge witnesses (fmpq evaluator, independent of engine path A) @T_U and @T2: every tile has a pose with F < M/17;
  max witness 0.9906 M/17 (tile (2,2)); 17*max - M = -159,756,002 < 0 => frozen sum test kills NO pattern (both T). out/witness_T4675530.json, _T4673530.json
- 20:22 global distance feasibility of uniform window-survivors @T_U: 57/240 (23.75%) exactly distance-feasible (rational witnesses),
  => >= ~2.7e8 patterns (~3.4e7 mod D4) survive ANY centre-distance-only test (FLOAT extrapolation).
- 20:23 launched minsets 4x4 for n=8 (h=0.601054, L=2+sqrt2-0.01) and n=10 (h=0.674277, L=s10-0.01).
CPU so far ~0.75 CPU-h.
- 20:25 control C (tampered certificates: leaf pair, truncation, axis flip, h=0.66) all rejected, untampered accepted (exit 0).
- 20:28 n=8 (L=2+sqrt2-0.01, 4x4 tiles, h=0.601054): 75 minimal shapes (k<=8), 3 undecided; class-blind survivors 7104/12870 (918/1674 D4-orbits).
- n=10 minsets running (h=0.674277, k<=10). Then occ_lp n8 (4x0+4x45) and n10 (8x0+2x45).
- 20:50 occ+LP n=8 (4x0+4x45, L=2+sqrt2-0.01): 62,352 labelled pattern reps mod D4 (from 7104 class-blind survivors x C(8,4));
  uniform sample of 3000: 3004 nodes (all complete, no packing) => est. total 62,435 nodes vs plain S2 tree 55,315 nodes (FLOAT).
