# STATE p2-s23-estimates (plan item S2.3)
Start: 2026-09-26 16:33:08 CEST. Wall budget 600 min -> deliver by 02:33 (27.09.); stop launching new
computations at 450 min = 00:03 (27.09.). CPU cap 29 CPU-h.

## Done
- 16:33 dir created; read PLAN v2.1, G1 report, S2.1 RESULT/STATE, HANDOFF, LOCAL_E1_ASSEMBLED, S4 RESULT, S8 state.
- 16:40 S2.1 code copied: s21_copy/ (hashes = S2.1 MANIFEST), code/engine.py, estimator.py, variants.py, profiles.json
  byte-identical (engine.py 762ad329..., estimator.py b9caf37e..., profiles.json 37e38764...).
- code/profiles23.py -> results/profiles23.json: anchors (positions, profile order) for E1 (e1_exact floats), Burns,
  S007, T4 (S2.1 anchor procedure), NEW cross_pert = {+2 x6, -2 x6 (frame ring alternating), +1 x2, -1 x2 (s(5)
  corners), 44 x1 (s(5) centre)}; its LP-polished local optimum 4.775507272632 (FLOAT, upper bound on profile opt).
- code/words.py -> results/word_specs.json: E1 contact word (16 roles, 20 links; word-LP min 4.6755300936046 = U,
  FLOAT), Burns word S4 L1..L11 mapped by D4 element rot90*refl (11 roles/links; word-LP min 4.6776482949651 = L_B).
- code/engine23.py (Engine23 subclass: chainfirst_viol, dive_path, goto, dfs_from, lp_slack), closures23.py
  ((b) WordCellClosure open-cell forcing, (c) BallClosure, (e) chain specs), est23.py (live Knuth + raw npz),
  runq.py (single heavy process, queue in queue/tasks.jsonl), tests23.py: ALL PASS (exit 0) incl. regression
  Engine23 == S2.1 Engine (trees 10/1800/12548 nodes identical, 30 E1 dives identical), closure negative controls.
- 16:50 runq started (PID 2758): (a) at U-1e-4, R=5, N=1e4 for E1, Burns, S007, cross_pert.

## Key numbers (all FLOAT unless labelled)
- E1 (a) U-1e-4 N=1e4: repeats 4.4e16, 4.2e16, 3.8e15, 2.3e15 (max share 0.36-0.91, relvar/N 0.18-0.83: NOT typical).
- (d) tests (code/test_charge23.py, exit 0): C1 control: root sum > M at T=4.640020 for E1/Burns/S007/cross_pert/T4
  (excess 2.0e7-2.2e7); C2 negative control: E1 at T_U tiny boxes sum = 0.554 M <= M (S8 exact E1 total 0.669 M),
  identical for all 4 rotations; C3 sparse query == brute force 500/500.  Table build k=64: ~16 s CPU per angle.
- S8 probe (their out/probe_U.jsonl): at T=U k=16 boxes median box-min 1.0066 M/17, 58% > M/17; Gamma_U = 0 (corner).

## CPU used (heavy runs)
- setup/tests: ~0.05 CPU-h (tests23 x2, SS/sub tests, charge tests ~60 s, per-square check)
- runq task CPU: see queue/done.jsonl (E1 (a) U-1e-4: 489 s)

## Queue (queue/tasks.jsonl; v1 saved as tasks_v1.jsonl)
- prio 10 (a) U-1e-4 R=5 N=1e4 x4 profiles (running); 11 tables Um1e-4 k=64; Trump11 (a) R=3; (d) U-1e-4 R=5 x4;
  (e) x4, (b) x2 R=3; (c) x3 R=3; tables other T; (a),(d) at 4.640020/4.66/U-2e-3 with N=5000 R=2 (documented).
- 17:05 runner restarted (PID 5556) with engine23 row tracking + combined variants ('comb').
- 17:13 FIX (e) Burns chain direction: spread heuristic picked 129.63 deg (wrong, loose 6th tilted square); now
  39.632 deg from the S4 chain 3|14|1|4|6 mapped to our frame.  STOP set -> restart after Burns (a) (no (e) run yet).
- E1 (a) Hill tail index of single-dive X: alpha ~0.5-0.7 (<1): the Knuth mean is not converged (lower-biased).
- Burns (a) U-1e-4: r0 1.6e14, r1 7.3e13.
- tex/s23_closure_lemmas.tex (+pdf, tectonic ok): soundness of (b), (d), same-tree lemma, SS unbiasedness.

## Next
- ss23.py (live SS, strata depth x LP-slack bucket), subtree23.py (protocol ii), charge23.py after S8 (18:40).
- queue (b),(c),(e) at U-1e-4; other L values.

## LEAD NOTE 2026-09-26 17:58 CEST (restart after interruption)
Written by the lead because task prompts stay unchanged for restarts.
- Your first attempt (16:33 to about 17:20) was killed by the account's usage limit, not by your work. You are the RESTARTED attempt (rule 4): continue from this file, do not redo finished work.
- Wall clock: about 47 min used. Remaining wall-clock budget = 553 min from your new start (run date); stop launching new computations when 75 % of the TOTAL budget is used. CPU caps are cumulative.
- TOKEN ECONOMY (new, important): the usage window was exhausted twice today. Keep tool outputs short (tail/grep/head, summaries, no full-file dumps), do not re-read large files, batch small steps into one command, avoid long polling loops that print much.
- ORPHANED JOB STILL RUNNING (your one heavy process): code/runq.py (PID 10846, started about 17:19). Do not start a second heavy process while it runs.
- S8 is FINISHED: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S8/s8-kleddamag/RESULT.md; charge engine src/charge_engine.py (load_bundle, min_charge(bundle, T, intervals | angle_range_deg, box)), tests pass. Key numbers (frozen v1.1.0 weights, exact): 17 Gamma_T/M = 1.00000033 at 4.640020, 0.0624 at 4.65, 0 from 4.66 on (collapse at intervals near 0 deg, core in a container corner); median interval 17 min/M = 0.891 at U; cell probe at U: pooled median box-min/(M/17) = 0.902 / 0.946 / 1.0066 for k = 4 / 8 / 16 (fraction of boxes above M/17: 0 / 0.148 / 0.580); E1's actual charge sum = 0.669 M. Use it for variant (d).

## RESTART 2 (attempt 2) start 17:55 CEST; deliver by ~03:05; stop launching new computations at ~00:35
- 18:00 runq PID 10846 alive (cross_pert (a) Um1e-4 r=4 running). cross_pert (a) repeats: 2.6e28, 7.8e27, 7.1e26, 1.4e26
  (relvar/N 0.36-0.94, NOT typical). S007 (a) Um1e-4 mean 1.5e17. Burns (a) mean 2.0e14.
- 18:03 test_ss23.py exit 0 (full-enumeration probe == exact 1800 / 12548; SS mean z=1.17 / 0.48);
  test_sub23.py exit 0 (4 subtrees, pred vs exact z within 1.6). logs/test_ss23.log, logs/test_sub23.log.
- 18:06 queue re-prioritised (code/reprio.py; backup queue/tasks_v3_pre_reprio.jsonl): 11 tables Um1e-4; 13 (d) x4;
  14 (b)x2,(c)x3,(e)x4 with R=2; 15 SUB protocol (ii) on E1/Burns (a) Um1e-4 (target subtree mean 2e4) as calibration
  in the heavy-tail regime even though est > 1e10; 15.5 SS for those; 16 comb x4; 17 tables 4.66/other; 18 (d) other L;
  30 (a) other L; 40 shallow; 60 Trump11.
- 18:41 (d) at Um1e-4 R=3 N=1e4 (FLOAT, none typical): E1 6.4e15 [2.0e15,1.4e16]; Burns 9.9e14 [1.9e14,2.5e15];
  S007 2.7e17; cross_pert 6.2e26. cross_pert (a) mean 7.2e27. CPU so far this attempt ~0.8 CPU-h (tables 176 s,
  E1 d 419, Burns d 339, S007 d 342, cross d 783). Queued (d) at 4.645 / 4.65 too (prio 18.4/18.5) for L*(1e10).
- 19:25 (e) Um1e-4 R=2: E1 4.5e19, Burns 1.3e20, S007 3.1e21, cross_pert 1.5e27 (chain-first is WORSE than (a) by
  1e3-1e5). (b) Um1e-4 R=2: E1 1.2e16, Burns 1.5e14 (no gain). closed_variant dive ends = 0 in all runs.
  code/diag_fires.py (100 dives, E1, Um1e-4): ChargeClosure 1900 calls / 0 fires; WordCellClosure 1900 / 0 fires
  -> (b),(d) are inert on the Knuth-dive part of the tree at Um1e-4 (results/diag_fires_Um1e-4.jsonl).
- 19:43 (c) E1 Um1e-4 R=2: r=0.01 1.8e16, r=0.03 7.5e15, r=0.05 2.8e15 (all not typical).
- 20:22 SUB_E1_LUm1e-4_a (d=25 auto, 30 subtrees, cap 1e6, 300 s): 28 complete, 2 censored (lb 5.4e5/4.4e5, preds 7.1e6/
  2.5e8: consistent). code/calib23.py -> results/calib23.json: complete-only pooled pred/exact = 0.82 (N_pred=1000),
  0.28 (first 100 dives); median 0.99; 96% within x3. Only 4 complete subtrees >= 1e4 nodes (ratios 0.27,0.98,0.72,0.75).
  Queued d=15 subs for E1/Burns (prio 19, cap 1e5, 100 s) to reach the 1e4-1e6 size range. DFS ~0.65 ms/node.
- 20:34 SUB_Burns_LUm1e-4_a (d=23 auto): 30/30 complete, pooled 0.868, median 0.999, PASS x3.
- 20:50 MACHINE OVERLOAD: load average 36-44 on 10 cores; runq got ~18% of a core (SS E1 barely moved). Killed runq
  PID 10846 (SS E1 Um1e-4 R=3 unfinished, no output). New lean queue v4 (queue/tasks.jsonl; old = tasks_v3.jsonl):
  (d) 4.640020 k=8 (tables copied from tables_test_keep), tables 4.66 k=16, (d) 4.66 k=16, (a) 4.640020/4.66 N=2000 R=2,
  SS E1 R=1, SUB E1 d=15 (cap 3e4, 40 s), (a) Um2e-3, tables+(d) 4.65 k=16, SUB Burns d=15. DROPPED: comb (all
  closers inert at Um1e-4 and (e) is worse, so comb ~ (e)), Trump11, shallow conditional counting, (d) 4.645.
  runq restarted PID 75040 (nice 5).
