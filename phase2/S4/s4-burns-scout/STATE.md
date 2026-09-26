# STATE p2-s4-burns-scout (S4.1 Burns-Wort offen, Scouting)

Start: 2026-09-26 13:00:52 CEST. Wall budget 150 min -> deliver by 15:30; stop new computations at 14:52.
CPU cap 3 CPU-h.

## Done
- 13:00-13:25 read PLAN v2, HANDOFF, b3/rev-b3/b4/b1 results, pocket_theorem.tex (thm burns), forcing.tex, chain_lemma.tex.
- Burns word = 11-square core {1,3,4,6,8,9,10,11,13,14,16} (= b2 burns_hp_pins core).

## Key numbers (labels)
(none yet)

## CPU used
~0

## Next
- code/word_lp.py: word LP with independent angles, branches, forcing-cell constraints.

## 13:15 update
- code/word.py: word LP (11 squares, 11 links L1..L11, containment, branch disjunction for 7 parallel links,
  closed forcing cells). Common-angle check: LP == max(f,h) at 5 angles (to 1e-12) FLOAT.
- f'(bB)=+0.7046/rad, h'(bB)=-0.0741/rad (NOT -2.149: that was the chain-tight g). Weights at the crossing
  lam_f=0.095, lam_h=0.905: the pocket dominates the loss.  FLOAT
- runs/margins.json (code/margins.py): Burns cell margins; binding L2 (14|1 transverse) 0.1271, L11 (|v10.D|<rho)
  0.1473, L1 0.2664, L4/L9 0.3329.  FLOAT (F2 data). centre radius 0.0635 at a=0.
- runs/scan_dirs_cells.json: per-direction windows (cells on), FLOAT:
  14 +-: 0.449/0.453 deg (rate 0.27/rad)  <- smallest
  10 +: 1.384 deg (0.080/rad); 10 -: 4.04 deg (rate 0, 2nd order)
  11: 5.47; 16: 4.80; 9-: 5.05; 13-: 7.50 (all 2nd order)
  1: >=11.46 (rate +-0.029); 4, 3, 6, 8, 9+, 13+: bound increases (V), >=11.46 deg.
  CPU 170 s.
- running: scan_dirs.py nocells (to measure load of the cell conditions).

## 13:21 update
- runs/scan_dirs_nocells.json: without cell conditions windows shrink: min 0.127 deg (11-), 14-: 0.128,
  16+: 0.137, 10+: 0.172, 9-/13-: 0.183.  Cells are load-bearing for the windows (factor 3..40). FLOAT
- code/devbound.py + runs/devbound_dirs.json: explicit human bounds (deviation lemma, lever arm = cell rho):
  reproduce f,h exactly at common angles; per-direction windows: 14: 0.133/0.138, 4: 0.158/0.163,
  11: 0.258, 10: 0.258/0.308, 16: 0.310/0.260, others >= 3.6 deg. Sum of rates ~3.2/rad
  -> common box ~0.04 deg (first-order).  FLOAT
- runs/relax_tests (running): dropping a CHAIN link L2..L5 gives min_b = min h = 4.675656840 at 53.4254 deg
  > U (margin 1.27e-4): the chain is NOT needed for L>U at exact common angles, only for the margin.
  Dropping L1 -> 4.130; dropping any pocket link L6..L11 -> 4.5616 (= min f).  FLOAT (LP)

## 13:30 update
- runs/relax_tests.json (CPU 277 s), FLOAT (LP):
  drop L1 -> 4.1304 (<U); drop L2..L5 -> 4.6756568 (>=U, = min h); drop L6..L11 -> 4.5616 (<U, = min f).
  angle freed in [-45,45] deg: 14 -> 4.4171 (+34 deg) <U; 4 -> 4.6041 (-35) <U; 11,10,9,16 -> 4.5857 (~-45) <U;
  13 -> 4.5947 (+45) <U; 1,6,8 -> min h (>=U); 3 -> L_B (>=U).
- code/hmin_exact.py (runs/hmin_exact.log): h(b) > 4.6755301 > U for all b in [0,pi/2], two paths
  (sympy real_roots; flint arb root isolation + adaptive arb evaluation, 5504 boxes), NC with 4.6756569 fails.
  EXIT 0.  VERIFIZIERT-EXAKT.  => pocket sub-word {3,14,11,10,4,9,13,16} alone gives L > U (margin 1.27e-4).
- tex/burns_open.tex started (definitions, Lemma forcing, Prop LP, Prop dev (explicit bounds), Prop hmin).
- running: common_box.py uniform (LP, greedy branches, worst-vertex search + coordinate descent).

## 13:47 update
- runs/common_box_uniform.json: bisection (heuristic worst-vertex search) says common uniform box ~0.242 deg;
  inconsistent monotonicity (0.219 -> 4.675575, 0.234 -> 4.675627, 0.25 -> 4.675276) => re-check queued
  (common_box_check.py at 0.20/0.215/0.23 deg).  First-order additive estimate 0.321 deg; super-additive.
- NLP A (frozen absolute angle of one square, all else free) running: so far all endpoints >= L_B
  (min +4.4e-4 at sq 1 -1 deg); at -1 deg for 14/10/11 the whole block follows (L = h(b_B-1deg)).
- queue.sh: after NLP B -> NLP C (relative rotations) -> common_box_check -> s42_proto (incl. split
  chain/pocket sub-LP comparison).
- tex/burns_open.tex: sections 1-4 + S4.2 plan written; tables via code/tables.py, code/tables_nlp.py.

## LEAD NOTE 2026-09-26 15:12 CEST (restart after interruption)
Written by the lead (orchestrating session) because the task prompt must stay unchanged for the workflow resume.
- Your first attempt was killed at 13:52 by the session limit of the orchestrating session, not by your work. You are the RESTARTED attempt (rule 4): continue from this file, do not redo finished work.
- Wall clock: you worked 13:00-13:52 (52 min). Remaining wall-clock budget = 98 min from your new start (run date). Stop launching new computations 60 min after your new start (75% of the 150-min total). CPU cap 3 CPU-h is cumulative.
- Your background queue kept running after the kill and FINISHED at 14:56 (runs/queue.log): NLP C (runs/nlp_C.jsonl/.log), common_box_check at 0.20/0.215/0.23 deg (runs/common_box_check.json/.log, 14:08), s42_proto (runs/s42_proto.log, runs/s42_proto_w0.200.json, 14:56); NLP A and B also completed (runs/nlp_A.*, runs/nlp_B.*). You have not seen these results. No process of yours is running now.
- Your last actions before the kill: load-bearing section inserted into tex/burns_open.tex; common-box table generation added (LP bisection rows: w=0.5 -> 4.6728565 < U; 0.25 -> 4.6752756 < U; 0.125 -> 4.6764788 >= U; 0.1875 -> 4.6760138 >= U); NLP A/B frozen-square runs so far all above U (e.g. sq 4 -1 deg: L-U = +3.6e-3; sq 6 +2 deg: +4.9e-3).

## RESTART 2026-09-26 15:10:42 CEST (attempt 2)
- New start 15:10:42. Stop new computations at 16:10; deliver RESULT.md + structured answer by 16:45 at the latest.
- CPU used attempt 1: to be tallied from logs (see below).
- 15:17 restart read: NLP A (all frozen-angle runs >= L_B; min L-U = +2.56e-3 at sq1 -1deg; CPU 522 s),
  NLP B (no structural violation goes below U; 16 at block angle -> E1 = U exactly (16 joins block, 14 -> 36.6 deg);
  14 axis -> cross family 4.7071; strut9 off/rot25 and 11 axis relax back to Burns; CPU 140 s),
  NLP C (relative rotations +-0.5/1.5 deg of 14/10/11 vs 4: all >= L_B + 1.6e-3; CPU 129 s),
  common_box_check (LP, full enumeration at worst vertex): 0.200 ok (U+2.2e-4), 0.215 ok (U+8.1e-5), 0.230 FAIL
  (U-6.3e-5) -> common uniform box ~0.22 deg (heuristic search = upper estimate); CPU 174 s.
  s42_proto w=0.2: 250 samples x 128 branches, min G = U+2.22e-3 (random points), 40 distinct optimal bases,
  split chain/pocket min = U+2.17e-3, max gap full-split 2.2e-3, 2.68 ms/LP; CPU 86 s.  All FLOAT.
- 15:16 common_box_dev.py (explicit bounds Prop dev): common uniform box ~0.046 deg (first-order est 0.038); CPU 61 s. FLOAT
- 15:21 code/bb_sim.py: B&B simulation of the S4.2 node test (fixed basis, mean-value model, SAFE 1.25) at w=0.1,
  b in [48,54]; running (log runs/bb_sim_w0.100.log). 16 ms per branch test.
- split_check (worst vertex, w=0.1/0.15/0.2 deg): min_b G = U+1.18e-3 / U+7.0e-4 / U+2.24e-4; chain/pocket split loses only
  2e-6..4e-6 -> the split (8+16 branch LPs) is viable. CPU 8 s. FLOAT
- bb_sim (absolute deviation coordinates, fixed-basis node test) FAILS structurally: at common angles cell rows are basic
  with zero dual and nonzero gradient (LP value has V-kinks at relative angle 0 of each link: the |eps| first-order
  losses). Kinks of block-block links are oblique in absolute coordinates. Fix: separate chain and pocket B&Bs in
  their own TREE coordinates (relative angles r_j across links + frame tilts) where all kinks are coordinate
  hyperplanes; orthant pre-split; slack-penalty for tiny negative duals.  Implementing bb_tree.py.
- 15:26 bb_tree.py (tree coords, orthant pre-split, slack penalty): sanity OK (sub-LPs = f, h at common angles).
  Full DFS pocket w=0.1 b in [48,51]: killed after 108 s CPU (2300 nodes, 1180 leaves, ~5.4 tests/node, 8.7 ms/test,
  still in the top b-slab: DFS gives no global estimate) -> replaced by bb_tree_sample.py (random subtrees per
  slab, extrapolation).  running: pocket w=0.1, [48,51], 3 subtrees/slab.
- tex: plan section rewritten (split, kinks, tree coordinates, node test with slack penalty, second checker, NCs);
  \end{document} added; compiles (tectonic).
- CPU so far: attempt 1 ~2030 s; attempt 2 ~61+120+8+108+5 = ~300 s.  Total ~0.65 CPU-h.
- 15:30-15:39 bb_tree_sample.py (complete subtrees of sampled b-slab x orthant nodes), FLOAT:
  w=0.1: pocket cheap for b<=50.5 (mean <=9 nodes/orthant, max 21; 16 samples incl. all-+/-), expensive above
  (50.5-50.75: 28, 50.75-51: 49 mean; DFS all-plus orthant of the top slab > 2300 nodes); chain cheap for b>=50.5
  (7.4 mean, max 19; 1 node/orthant from 51 on), hopeless below (50.25-50.5: no subtree finished in 115 s).
  -> handover at b=50.5 deg; I_b=[48,54]: ~4.0e3 pocket + ~7e2 chain nodes, ~4.3e4 branch tests, ~6 float CPU-min.
  w=0.2: pocket [50.25,50.5] mean 280 (max 501) nodes/orthant; chain [50.5,50.75] mean >=1038 (cap 2000 hit) ->
  >=1e5 nodes, too expensive/at the edge.  running w=0.15 (queue5).
- CPU attempt 2 so far ~700 s.
- 15:40 w=0.15: pocket 49.75-50.5 mean 9.5/47/41 (max 99); chain 50.5-50.75 mean 555 (cap hit once) -> tune handover.
  NC: w_rel=0.8 on [50.25,50.5]: all 16 subtrees hit a centre < U -> refused (simulation not vacuous).
- 15:42 tex: Prop dev identity with f,h written out by hand (now fully BEWIESEN); plan section with simulation
  findings (a)-(f); compiles.  RESULT.md written (gate, deliverables, corrections, open issues, next steps).
- 15:43 running queue6: pocket [45,50] 8/slab, chain [54,58] 4/slab (full I_b coverage check).
- CPU total ~2660 s = 0.74 CPU-h.
- 15:44 full I_b=[45,58] sampled at w=0.1: pocket [45,49] and chain [51,58] close at the root of every orthant;
  total ~6.2e3 nodes, ~6.8e4 branch tests, ~9 float CPU-min, no centre below U.  FLOAT
- 15:45 node_validate.py: 315 accepted (leaf,branch) pairs, 3150 points: 0 violations, pointwise bound >= U+4.9e-4,
  LP >= bound (3e-15), model conservative (gap <= 1e-2).  FLOAT
- 15:46 FINAL: RESULT.md complete, tex compiled, MANIFEST regenerated. CPU total ~2700 s = 0.75 CPU-h.
  No computations running.  Next: S4.2 (arb node test, second checker) per tex Section 6.
