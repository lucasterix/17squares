# STATE g1-chain-coverage
Start: 2026-09-26 18:39:47 CEST. Wall budget 360 min -> deliver by 00:39; no new computations after 23:09. CPU cap 4 CPU-h.

## Done
- 18:40-19:15 read GLOBALPROGRAMM, G1_BERICHT, PLAN 0a, b1/b4/rev-b1-b4 results, chainlib.py, turnbudget.py, my_level0.py, C data layout.

## Plan
1. code/chaincov.py: level-0 DP (R0 wall, R1 prop with exact overlap correction, R2 corner turn via per-square
   polygon closure (convex hull of polar points around the square's own centre), optional B1 axis-exact bend),
   direction set = uniform grid + face normals + critical directions (separating-arc endpoints of nearby pairs).
   Potentials affine in L, selected at L_P (Dinkelbach one step).
2. validation: E1 exact = U, Burns, Cantrell/L3 vs rev-b1-b4 (0.000677 / 0.001975), vs B1 chainlib, vs my_level0.py.
3. evaluate all C path records (113592), catalogue (409), basins (194).
4. chain-deficient set; 5. box radii (interval DP; type-fixed angle boxes); 6. verdict.

## CPU used
0.0 CPU-h

## 19:15 progress
- code/chaincov.py DP implemented (numba). Bug found+fixed: dedup dropped the exact axis pi/2 in favour of a critical
  direction 5.8e-10 rad away -> B1 bend inexact -> potentials exceeded true values by 1e-9..1e-8 (c > L by 3e-8).
  Fix: priority dedup keeps exact axes; now max potential violation 1.8e-15, c <= L on all tests.
- VALIDATION (FLOAT): E1 c = U (|err| <= 4e-15) in grammars full/rob/b1; b4 D+ level-0 slacks reproduced exactly
  (L3 0.010075, Cantrell 0.026349); rev-b1-b4 grid numbers reproduced (L3 0.004755/0.002314/0.001975 at 10/5/2.5 deg;
  Cantrell 0.005576/0.002426(ref .002428)); B1 chainlib on 194 basins: our b1 grammar (all-pair critical dirs)
  >= chainlib - 1.4e-9 everywhere, better by up to 0.00875 in 26 basins (chainlib refines only near its best grid psi).
- basins (194): c_full tight 194/194 (slack < 1e-6); c_rob (links only along face normals of the linked pair) tight
  153/194, L3 slack 0.010075 (> margin 0.003045 -> robust-chain-deficient); Cantrell robust-tight (with B1 bend).
- running: eval_all.py paths (113592 records, lowest L first), log logs/paths_all.log, ~32 ms CPU/config.

## 19:19
- path job paused after 13500 records (runs/paths_part1.npz = lowest-L 13500, all E1/Burns approach points,
  L-U <= 3e-5); resume later with start=13500 -> runs/paths_part2.npz.  CPU so far ~7.2 min for it.
- box_driver running (runs/box.npz, logs/box.log): 194 basins + 140 stratified path records;
  (a) r_cont vs r_triv (absolute boxes, interval DP), (b) r_type_scan (type-fixed angle boxes, sampled, FLOAT).
- Findings so far (FLOAT): absolute boxes: r_cont ~ (L-U)/8 < r_triv ~ (L-U): chain is dominated by the trivial
  containment bound in absolute boxes (it never uses disjointness). Type-fixed boxes: V-shape in individual
  rotations; at KKT basins with L>U locally F >= F0 (Burns r_type >= 0.197 rad), Cantrell 0.0166 rad; E1 r_type=0
  (F dips below U along the block rotation at slope ~0.7/rad: the chain does not see the pocket, as B1 predicted).

## 19:32
- catalogue (439 entries) evaluated: runs/catalogue.npz.  dist to E1 (LOCAL-E1 delta, core-13, D4, nearest-centre
  labelling): data/dist_e1.npz; 62224 path records have delta_E1 <= 0.01, 69712 <= 0.03.
- negative controls (runs/negctl.json): nocorr(tol .05) 120/120 c>L, bend2 120/120, fake L-0.01 120/120; valid 0/120.
- forcing margins of robust certificates (runs/forcing_basins.json): E1 m_cert = 0.0558 (= B1/B4 binding margin
  0.0557998, independent reproduction); but 91% of basin certificates (c_rob>U, L<=U+.05) contain a link with
  octagon margin <= 0 and gap ~0 (corner-to-corner type contacts) -> type must be branched there.
- box_driver still running (40/334 at 19:31).

## 19:40
- reviewer's independent level-0 DP (rev-b1-b4/code/my_level0.py, brute-force R2, bisection) on axes+normals+ONLY our
  certificate's directions reproduces our general-direction level-0 value at basins 0-19 (|diff| <= 9.1e-9; log
  logs/check_level0_rev.log; killed before the path records: their DP needs > 1 CPU-min per path record).
- robust-chain-deficient KKT basins/catalogue with U < L <= U+0.1: L3 4.678575 (slack .0101 > margin .0030),
  4.682461 (catalogue), 4.747547 (basin, 13 axis + 4x45deg). L3 and 4.682461 share the profile 9 axis + 7-block
  (40.41 / 43.13 deg) + 1 pocket square at 36.14 deg = the L3 word family.
- SIDE FINDING (FLOAT): delta_E1(L3) = 0.0105 (core-13 sup-norm, D4 g=6, block rotated 0.601 deg, square 7 by 0.485 deg,
  centres within 0.008): L3 sits just outside LOCAL-E1 (0.01) and INSIDE the SEMI-E1 target box delta* = 0.03.
  4.682461 has delta_E1 = 0.058.  Burns/M2/Cantrell: 0.69/0.17/0.65.
- B1 grammar brittleness: with admission tol 1e-7, near-E1 path records (block angles unequal by ~1e-5) have B1 slack
  ~0.05; with tol >= 1e-4 (valid thanks to the exact min(0,gap) correction) slack <= 1e-5.  -> v2 settings for b1.

## 19:45
- new grammars: robx (SAT links + general exact turns R3 = level infinity; ~fixed-angle LP with SAT links) -> tight at
  L3 (2.2e-7, from xeps), 4.682461, 4.747547; validity 344 configs, max potential violation 2.4e-15.
  robg(gamma) (SAT links + general links with gap >= gamma, incl. gamma-critical directions): L3 slack = 0.096*gamma
  (0.00192/.00096/.00048/.00019 at gamma .02/.01/.005/.002) -> closes L3 for gamma < 0.032; 4.682461 0.101*gamma;
  4.682975 0.047*gamma; 4.747547 0.6*gamma.  Lemma (tex): gap-gamma link persists on boxes with 2 rho |d|_1 + sqrt2 r <= gamma.
- box (partial, 200/334): absolute boxes r_cont/r_triv = 0.11-0.15 (median 0.128); r_cont ~ 0.13 (L-U).
  type-fixed angle boxes: 90% of basins at the 0.197-rad cap; E1 0; near-E1 path records: collective block-rotation
  slope of the chain bound 0.69-0.70 per rad (= B1's d/dtheta of the (2,3,3) chain, 0.698): chain alone cannot see the pocket.
- next: rerun basins/catalogue with robx+robg, b1v2 sample (5000), path part 2 (random order, robx+robg, skip b1).

## 19:50 KEY STRUCTURAL FINDING (FLOAT)
- The task's c(P) (b4 level 0 with general directions incl. exact critical directions + B1 bend) is tight not only at
  jammed packings but also on UNIFORMLY DILATED ones: 14 basins dilated by kappa = 0.002/0.01/0.05 (all gaps >= kappa,
  L up to U+0.19): full slack max 4.5e-6 / 1.5e-5 / 4.8e-4, while SAT-robust slack median 0.0074 / 0.037 / 0.151
  (~3.7 kappa).  Critical-direction links (common tangents) have gap 0 for EVERY disjoint pair, so the full grammar
  re-derives the extent of any 'arranged' packing; on random loose grid packings (L 5.6-7.5) it is not tight
  (slack median 0.24).  => frac(c>U)=1 on genuine packings carries no information beyond L>U; only the SAT-robust /
  gap-robust grammars measure forceable chain structure.  runs/dilate_test.json, runs/loose_test.json.
- follow-up queue launched (code/run_after_box.sh): basins/catalogue v2 rerun, b1v2 sample 4000, supp part1 2000,
  then path part 2 (random order, L-U>=0.005 first, robx+robg, full sweeps 10, b1 skipped).
- 19:50 independent check 2: reviewer's DP with SAT mask on D+ reproduces our SAT-robust level-0 (no bend) on 30 basins,
  max |diff| 8.4e-12 (runs/check_rob_rev.json).  L3 gap-robust certificate: 8 squares {1,4,5,7,8,10,11,15}, ONE general
  link 4 -> floor square 11 along 157.19 deg (gap = gamma) = b4's off-corner turn at floor square 11.
- 19:52 SAT certificates at basins (146 with c_rob>U, U<L<=U+.05): median 8 links, of which median 2 degenerate
  (margin <= 0.01; q90 4, max 8) -> 2^2 (median) .. 2^8 separation branches per certificate (runs/forcing_degenerate_counts.json).
- 19:55 box_driver finished (334 samples, 1149.5 s CPU).  Adversarial coordinate descent on the type-fixed bound
  (runs/adv_type_1-6.json): Burns min F-U = 0.00108/0.00111/0.00115 at r = 0.01/0.05/0.19 rad (closable to the cap, but F
  does decrease by ~0.001: not strictly V-shaped); Cantrell 0.00064 at 0.01 but -0.0156 at 0.05 (sampled r_type 0.0166
  consistent).  => sampled r_type is an optimistic estimate; report with this caveat.
- 19:58 basins/catalogue rerun with all grammars (catalogue now 459 entries: file grew at 19:51; dist_e1 recomputed).
  basins 194: tight full 194, rob 153, robg(.01) 156, robx 194, b1v2 52; U<L<=U+.05 (147): c>U full 147, rob 146 (L3 fails),
  robg 147, robx 147, b1 107.  catalogue 459: tight full 459, rob 437, robx 459; U<L<=U+.05 (424): full 424, rob 418, robg 424,
  robx 424, b1 350.
- 20:00 b1v2_sample.py re-read the compressed paths.npz per record (~100 ms overhead); fixed in code for reuse, running
  instance is stopped automatically after its 1000-record checkpoint (code/kill_b1v2_after_1000.sh).  Lesson: monitors whose
  command line contains 'box_driver.py' made the queue's pgrep wait forever (fixed by killing the monitor shells at 19:55).

## 20:05
- supp_part1 done (2000 part-1 records with robx/robg, 97.7 s CPU); b1v2 sample 3000 records (15 s CPU, fixed script).
  B1 grammar v2 on paths: coverage ~0.83 near E1, 0.12 at L-U in [1e-3,2e-3), 0.78 in [2e-3,5e-3), 0.18-0.47 above.
- path part 2 RUNNING since 20:04:30 (logs/paths_part2.log, runs/paths_part2.npz): stratified random order, all records
  with L-U >= 0.005 first (7788), then random from the rest; rob/robx/robg on every record, full on every 4th.
  Plan: stop at ~21:30, then adv_type2 (12 basins) + gamma_sweep, final analysis, tex, RESULT, MANIFEST.
- CPU so far ~0.9 CPU-h (part1 0.12, box 0.32, validations/tests ~0.25, reruns/samples ~0.05, misc).
- 20:12 part-2 first 750 records (stratum L-U >= 0.005): c>U fraction rob 0.899, robg 0.964, robx 1.000, full 1.000 (188 eval).
  76 rob-deficient TRANSIT records outside SEMI-E1 (delta_E1 > 0.03), L-U 0.0055-0.0093, disordered tilt profiles
  (2-5 squares per group at 38-44 deg, 7-9 axis), 45/48 on chains ending at E1: rob slack median 0.0095 > margin; robg fails
  on 27/76; robx (general exact turns = rigid squares, ~ fixed-angle LP with SAT links) > U on all 76 (robx-U = 0.0055-0.0093).
  => level-0 forceable chains are NOT enough in the transit region; the level-infinity (LP-like) closure is.
- (20:10, clock) near-E1 part-1 supplement (2000 records, L-U 1.3e-6..4.8e-5): slack median / max: rob 1.6e-5 / 2.7e-4
  (c>U 0.637), robg 9.0e-6 / 2.7e-4 (0.748), robx 1.4e-6 / 3.2e-5 (c>U 1.000).  Dilation: robx slack grows like rob
  (0.0074 / 0.036 / 0.150 at kappa .002/.01/.05) -> robx is informative (tight at jammed, loses the gaps otherwise).
  So: SAT links + rigid squares (robx, ~ fixed-angle LP with SAT links) is the forceable bound that is tight on every sampled
  genuine packing; the level-0 chain (rob) misses the L3 family, ~9% of transit configurations and much of the E1 approach.
- transit (1250 records of stratum L-U>=0.005): 114 rob-deficient outside SEMI (9.1%), robg fails 37, robx 0; 111/114 end at E1.
- plan at the end: adv_type2 rob on 12 basins; adv_type2 robx on E1 (basin 0), L3 (4) and 4 transit records.
- 20:10 E1 with E1's full separation type fixed: rotating the 6-block rigidly by -1e-3 rad gives F-U = -6.97e-4 for BOTH the
  level-0 (rob) and the exact-turn (robx) type-fixed bound (slope 0.70/rad): polygon propagation with rigid squares is still a
  tree-shaped (non-LP) relaxation and cannot see the pocket; E1's neighbourhood needs LOCAL/SEMI-E1 + pocket, not chains.
- 20:20 transit rob-deficient records (306 of 3750 in stratum L-U >= 0.005, 8.2%): delta_E1 median 0.67 (far from E1 although their
  MBH chains end at E1), delta_Burns ~0.7, 6-9 axis squares, contacts median 11 (stratum median 19): loose, non-jammed, word-free
  configurations with L-U ~0.006-0.01; rob misses U by a median 0.0019; robx closes all.
- tex updated: R3 in the grammar, precise definition of c_D, grammar list (full/rob/robg/robx/b1), verdict rewritten.
- code/final_text.py builds runs/final_answer.json + RESULT.md from the run outputs (gate string included).

## 20:15 status
- DONE: DP + validation; basins/catalogue (all grammars); path part 1 (13500, L-U<4.8e-5 complete); box radii (334 samples);
  dilation/loose tests; forcing margins; L3/transit analyses; tex (compiles, pdf); final builders (code/final_text.py).
- RUNNING: path part 2 (4750 at 20:14, ~120 ms/record).  Plan: stop ~20:40; then adv_type2 (rob, 12 basins), adv_type2 robx
  (E1, L3, Burns, Cantrell + 4 transit records), gamma_sweep; analyze2 -> write_result -> make_tables -> tex -> final_text ->
  MANIFEST -> StructuredOutput.
- CPU so far ~1.1 CPU-h.
- 20:18 code/run_final.sh launched: stops part 2 at 12000 records, then adv_type2 (rob, 12 basins, with collective group moves),
  adv_type2 robx (E1, Burns, L3, Cantrell) and robx on 4 transit records, gamma sweep.  Builders ready (analyze2 -> write_result ->
  make_tables -> tex -> final_text -> MANIFEST).
- 20:20 waiting for part 2 (6500 at 20:19, ~230 ms/record in the high-L stratum); run_final.sh stops it at 12000.
- 20:22 robx with D+ only (axes + face normals, K median 24; no grid) is tight at 194/194 basins, c>U at 147/147 (U<L<=U+.05):
  the grid is unnecessary for the rigid-square grammar (runs/robx_dplus_vs_grid.json) -> small K for a node bound.
- 20:23 catalogue (now 465 entries; my catalogue.npz snapshot = 459) robx with D+ only: tight 465/465 (max slack 2.2e-7),
  c>U 430/430 for U<L<=U+.05.
- 20:25 trace of rigid-square (robx) certificates (trace_tree now follows exact turns; back-pointer bookkeeping fixed, values
  unchanged): E1, Burns, Cantrell need 0 general exact turns; L3 needs exactly ONE, at floor square 11 (= b4's level-1 L3 word).
  Transit records (40): 1-10 distinct rigid squares (median 3-4), median 14 squares per certificate -> LP-like, not chains
  (runs/transit_exact_turns.json).

## SUMMARY (for a restarted attempt)
- Everything needed for the final answer exists; final numbers come from: code/analyze2.py -> runs/final_summary.json;
  code/write_result.py -> runs/result_numbers.json; code/make_tables.py -> tex/chain_coverage_filled.tex (+ tectonic);
  code/cpu_total.py -> runs/cpu_total.txt; echo end time > runs/end_time.txt; code/final_text.py -> runs/final_answer.json and
  RESULT.md; code/make_manifest.py -> MANIFEST.json.  StructuredOutput = runs/final_answer.json.
- Key conclusions: task's c uninformative (tight even on dilated packings); SAT chains informative (L3 family + ~8% transit +
  E1 approach deficient); SAT + rigid squares (robx) closes everything sampled pointwise; absolute boxes useless (proved);
  type-fixed angle boxes large near basins, E1 fails (pocket); cost driver = separation types.
- 20:29 pointwise coverage by delta_E1 (paths, raw; rob / robg / robx): LOCAL 0.64/0.77/1.00; SEMI shell 0.63/0.98/1.00 (n=136);
  0.03<delta<=0.1 0.49/0.98/1.00 (n=100); delta>0.1 0.92/0.97/1.00 (n=8366).  SAT level-0 chains are weakest near E1.
- 20:32 part 2 at 10500 (CPU share dropped to ~30%: machine busy); weighted coverage with all strata now: rob 0.766/0.767,
  robg 0.880/0.881, robx 1.000 (L<=U+0.02/0.05).  Expected: part 2 stop ~20:38, adversarial + gamma ~21:10, final build ~21:20.
- 20:35 code/build_final.sh tested end-to-end (analysis, tables, tex, cpu, RESULT.md, final_answer.json, MANIFEST); tex has
  Algorithm and Limitations sections.  Waiting for part 2 (11500) -> run_final (adversarial, gamma sweep).
- 20:36 part 2 stopped at 12000 records (797.5 s CPU); run_final now: adv_type2 rob (12 basins), then robx (4 basins + transit
  7402,24633,25121,74859), then gamma sweep.
- 20:37 IMPORTANT correction (adversarial with rigid group moves): Burns type-fixed SAT chain bound: min F-U = +0.00205 at
  r = 0.003 rad but -0.00049 at r = 0.01 rad -> closable angle radius 0.003-0.01 rad, NOT >= 0.19 (sampling missed the collective
  group rotations; single-coordinate descent too).  Type-fixed angle radii ~ margin / collective slope.  Text must be revised.
- 20:39 adversarial (rob, single + rigid-group moves): Burns v1 r in [0.003,0.01) (min F-U -0.00049 at 0.01); Burns v2, v3: no
  decrease found up to 0.19 rad.  Pure collective block rotations increase F for Burns v1 and v2 (V-shape even collectively); the
  decrease at v1 comes from mixed moves.  Adversarial radii are upper estimates (2 restarts x 2 sweeps).
- 20:41 adversarial (rob) so far: Burns v1 0.003, v2 >=0.19, v3 >=0.19, M2 >=0.19, Cantrell 0.01, 4.681690 0.03.  Texts made
  data-neutral ("from X rad to beyond 0.19; k of N basins with a decrease below 0.19").

## Kurzfassung (deutsch, fuer die Synthese)
- Das c(P) der Aufgabe (b4-Level-0 mit allgemeinen Richtungen inkl. exakter kritischer Richtungen + B1-Knick) ist auf JEDER
  Stichproben-Packung straff -> frac(c>U)=1.000; es ist aber auch auf 5%-gedehnten Becken straff und sagt damit nur L>U aus.
- Erzwingbare Ketten (nur SAT-Glieder): Pfad-Population 0.772/0.774 (L<=U+0.02/0.05), Katalog 0.972/0.986, Becken 0.985/0.993;
  Luecken: E1-Anlauf (nur 47-67% bei delta_E1<=0.1), L3-Familie (L3 bei delta_E1=0.0105, also IM SEMI-E1-Kasten), ~8.5% der
  Transit-Konfigurationen mit 0.005<=L-U<0.012 (lose, weit weg von E1).  Mit starren Quadraten (robx) alles punktweise geschlossen.
- Absolute Winkel+Positions-Kaesten: beweisbar nutzlos (Containment-Schranke); Radius ~0.12(L-U).  Typ-fixierte Winkelkaesten:
  adversarial 0.003 rad bis >0.19 rad; E1 faellt sofort (Tasche unsichtbar).
- Urteil: keine eigenstaendige globale Knotenschranke; als Winkelkasten-Komponente des LP-Zellbaums (S2) brauchbar; Kostentreiber
  bleibt die Trennungstyp-Zerlegung.
- 20:46 adversarial caveat: at basin 13 the min found is non-monotone in r (0.00589/0.00374/0.00422/0.00748/0.00748 at
  r=.003/.01/.03/.1/.19) although the boxes are nested -> at large r the coarse moves (+-r, +-r/2) miss interior decreases;
  radii >= 0.03 from this search are optimistic.
- 20:47 adversarial rob radii (12 basins, runs/adv_type2.json): <0.003 (4.682975), 0.003 (Burns v1), 0.01 (Cantrell, 4.68198,
  4.682716), 0.03 (4.681690a, basin16), >=0.19 (Burns v2, v3, M2, 4.681690b, basin13); median 0.03 rad; decrease found at 7/12.
  robx adversarial + gamma sweep running.
- 20:47 robx adversarial: E1 r<0.003 (min F-U -0.00208 at 0.003), Burns v1 >=0.19 (no decrease below U found), L3 r<0.003
  (min F-U -0.00787 at 0.003!): L3's type-fixed bound (even with rigid squares) collapses within 0.003 rad like E1's -> the L3
  neighbourhood belongs to the E1/pocket problem (consistent with delta_E1(L3) = 0.0105).
- 20:48 robx adversarial on 4 transit records (7402, 24633, 25121, 74859; L-U 0.006-0.008): ALL r < 0.003 rad (min F-U at
  0.003 rad: -0.0033/-0.0022/-0.0037/-0.0065, slopes ~3-5 per rad).  Cantrell robx 0.01 (= rob).  => in the transit region even
  the rigid-square type-fixed bound needs angle boxes < 0.003 rad: the angle resolution IS a cost driver there.
- 20:50 texts updated: E1, L3 and transit radii < 0.003 rad (robx); verdict: cost drivers = separation types + fine angle boxes
  in the transit region.  gamma sweep: 0 deficient at gamma 0.002 and 0.005 (running for .01/.02/.03/.05).
- 20:52 gamma sweep so far: 0 deficient for gamma = 0.002/0.005/0.01/0.02 (basins+catalogue, U<L<=U+0.05).
