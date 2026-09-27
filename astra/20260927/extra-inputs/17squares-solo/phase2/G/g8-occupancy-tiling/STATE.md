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
- 20:58 n=17 occ+LP sampling @U-0.002 (T2 sets, S2 engine sym=False, tile boxes, failfirst_viol), uniform class-blind survivors x uniform labelling:
  E1 class (10x0,6x-39.805,1x36.624; multinomial 136136): 2966/3000 closed at root, mean 1.023 nodes => labelled mod D4 ~1.95e13, open after root ~2.2e11.
  Burns class (11x0,6x39.632; 12376): 2984/3000 root-closed => labelled ~1.77e12, open after root ~9.4e9.  cross (16x0,1x45; 17): 3000/3000 root-closed, labelled ~2.4e9.
  Control: E1 labelled pattern finds PACKING at L=U+1e-3 and U+1e-4 (30 nodes); closes at U-0.002 (25 nodes).
- n10 minsets resumed (was paused during the n17 sampling).

## LEAD NOTE 2026-09-26 23:00 CEST (restart after the usage limit at about 21:05 and the internet outage 21:50-22:50)
- Your last attempt was killed at about 21:05 by the account usage limit, not by your work. You are the RESTARTED attempt: continue from this file.
- Remaining wall-clock budget: 185 min from your new start (run date). Stop new computations at 75 % of it. CPU caps are cumulative.
- Your background jobs may STILL BE RUNNING (nohup). Check your pid files and `ps` before launching anything. Never start a duplicate. Kill only explicit PIDs of your own jobs, never by pattern.
- News since your last attempt:
  - S4.2 PROVED the Burns open type (window 0.1 deg; /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s42-burns).
  - g1 verdict: the chain bound is not a standalone global node bound; it is useful inside separation-type nodes (/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/RESULT.md).
  - Reviews accepted the chain lemma and the window/pocket theorem (/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R).
- Token economy: short outputs, no full-file dumps.

## RESTART 2026-09-26 22:57 (attempt 2). Deliver by 02:02; stop new computations at 01:16. CPU at restart ~2.0 CPU-h (estimate, see above).
- Paused frozen-table job (run_tables.sh PID 31052, /usr/bin/time 31058, python 31059; SIGSTOPped since 19:57) is still
  paused (0 CPU). My attempt to kill it was refused by the permission layer -> left paused; the user/lead may kill it.
  Not needed: the witness argument (Prop. frozen) already decides the frozen sum test.
- n10 minsets finished 21:13 (7 minimal shapes k=8:3,k=9:2,k=10:2; 93 undecided) -> out/minsets_4x4_n10.json.
- g9 delivered D4-symmetric orientation-unknown 6x6 tables in my --weights format: api/g8_weights_{U_n6_all,U_n6_dir,
  U_n6_hinge,U_n16_all}.json at T_U and U2_n6_all at T_2 (path A exact; path-B spot checks pass for U_n6_all/hinge/n16).
- 23:06 new cpp/occ_vec.cpp (column DP carrying the type-count vector; symvec = brute force over diag-symmetric sets),
  src/vec_driver.py, src/mc_vec.py (independent MC incl. raw-table charge sums), src/half_charge.py (Grow kill rates with
  best-completion charge bound).  23:07 launched vec_driver @T_U with the 4 T_U bundles (logs/vec17_TU.log).
- All 7 reference packings (E1, Burns, L3, M2, Cantrell, S007, cross) have the SAME type vector (4,4,3,2,3,1) at T_U.
- 23:14 vec17 @T_U DONE (153 CPU-s): F_id=1,151,659,340 and F_diag=38,194 reproduce the plain DP / diag counts exactly;
  4576 type vectors.  g9 bundles (exact integer test sum>M on type vectors):  U_n6_all kills 35.666% of geometric
  survivors -> 740,907,140 survivors, 27,010 diag-fixed, 92,620,145 mod D4.  dir 28.56%, hinge 27.63%, n16-on-6x6 0.002%;
  max over the 4 bundles = U_n6_all alone.  E1 vector (4,4,3,2,3,1): 1,944,264 geometric survivors, ratio 0.931 -> never killed.
  Ratio histogram (best bundle sum/M) of geometric survivors peaks at 0.95-1.03.  Corner counts among charge survivors:
  0:0.2% 1:6.0% 2:34.1% 3:45.6% 4:14.2%; only 7.5% have type vector within L1<=2 of E1's.
- 23:26 vec17 @T_2 DONE (272 CPU-s; T2+TU sets, identical 5082 masks): F_id=1,145,308,420, F_diag=38,142, orbits 143,173,088;
  U2_n6_all kills 29.559% -> 806,771,292 survivors, 26,970 diag, 100,853,154 mod D4.
- 23:27 launched mc_vec @T_U (400k samples, 4 bundles, overlap histograms vs refs).
CPU so far ~2.15 CPU-h (estimate).
- 23:32 mc_vec @T_U (126 CPU-s, 400k, independent placements + raw tables): p_geo 0.13379+-0.00054 (exact 0.133953),
  p_geo&charge 0.086158+-0.00044 (exact 0.086177).  Overlap of charge survivors with best D4 image of E1 pattern:
  median 11/17, >=14: 0.40%, >=15: 0.02%, >=16: 0 (Cantrell/cross same within noise)  [FLOAT].
- 23:41 half_charge (T_U 4 bundles, T_2 U2): charge-with-best-completion adds 0 kills for k=8,9,10 (both T);
  extra kills only k=5 (332/170), k=6 (72/24), k=7 (2/0).  Half kill rates k=8/9/10 = 19.8/39.2/62.6% (geometry only).
- 23:43 n10: class-blind survivors 7364/8008 (963/1051 orbits); 41,655 labelled (8x0+2x45) mod D4.
  23:49 FULL occ+LP n10 @ s10-0.01: 41,655 patterns all complete, no packing, 43,623 nodes, 7.3 CPU-s
  vs S2 plain tree 834,598 nodes / 214.9 s  -> 19.1x fewer nodes.
  FULL occ+LP n8 @ 2+sqrt2-0.01: 62,352 patterns all complete, 62,402 nodes, 4.4 CPU-s vs S2 55,315 nodes / 18.7 s (1.13x MORE nodes).
  Controls @ s+1e-3 (unfiltered patterns, stop on packing): n10 packing after 29,122 patterns, n8 after 10,374; both pass
  S2's verify_packing (overlap <= 5.6e-16, container 0, inside tile boxes); both control patterns are geometric survivors.
- 23:51 mc_class (FLOAT): signed class tables for random E1-class labellings kill 40.4% (T_U) / 41.3% (T_2) of geometric
  survivors vs 35.8% / 29.2% with 'all'.
- 23:53 OBSTRUCTION (exact): 18,486,832 geometric survivors @T_U (2,311,159 mod D4; 183 vectors) have type vectors
  dominated by E1's (cumulative counts from the centre) -> no valid D4-symmetric table with type-monotone values can kill
  them at T_U (E1 must survive). MC check (mc_dom, independent): 1.659+-0.055% vs exact 1.605%.
CPU so far ~2.3 CPU-h (first attempt ~1.7-2.0 from logs + restart ~0.27).
NEXT: tex (comparison, obstruction, verdict), compile, MANIFEST, RESULT.md.

## LEAD NOTE 2026-09-26 23:40 CEST (relay from g9, attempt C)
- NEW BUNDLE for your E1-labelled patterns at T = U - 0.002: U2_n6_m03, weights in phase2/G/g9-charge-bundles/api/g8_weights_U2_n6_m03.json.
  - `w`: 36 entries, k = j*6 + i, the orientation-unknown table.
  - `cls[4][36]`: signed class tables. For phi mod 90 in (45, 90), use the transposed cell and the class of 90 - phi.
- Kill test: the sum over the 17 squares exceeds M, in exact integers. Validity: g9's tex/localized_charge.tex, Proposition "localised charge test".
- g9's FLOAT numbers:
  - class medians c0 1.022 and c3 1.008 (units of M/17), against 0.972 and 0.970 for U2_n6_all;
  - kill rate on your T2 survivors with random E1 labels: 51.7 % (U2_n6_all 42.2 %; the library of both 52.3 %);
  - orientation-unknown kills only 0.14 %.
- g9 checks: all 12 bundles pass path-B samples; 6/6 tampers rejected; E1 is never killed.
- g9 also reports: no near-optimal packing (194 basins, 514 catalogue entries) is killed at ANY tiling, even at very fine nodes. E1 sits at 0.958 M; basins up to L = 4.72 sit at 0.956-0.968 M. So the charge test cannot resolve the dense region within about 0.05 of U. Take this into account in your verdict.
- 23:55 tex/g8_occupancy.tex (+ meas2: g9 counts, half with charge, obstruction, n8/n10 comparison, n17, verdict) compiled
  with tectonic (exit 0) -> tex/g8_occupancy.pdf.  E1 uniqueness of assignment at T_U: centre coords >= 0.0095 from
  interior tile edges (50-digit eval).  RESULT.md written.  MANIFEST.json regenerated.
FINAL: verdict NO-GO as top layer (>= 231x above go criterion rigorously at T_U for orientation-unknown type-monotone
tables; ~1e4 class-blind in practice; ~1e9 labelled E1 class); local use promising (19x at n=10).  CPU total ~2.3 CPU-h.
