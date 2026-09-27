# STATE g6-engine-bounds (strand G6: stronger node bounds for the covering)
Start: 2026-09-26 18:39:49 CEST. Wall budget 480 min -> deliver by 02:39 (27.09.); stop launching new
computations at 360 min = 00:39 (27.09.). CPU cap 10 CPU-h. One heavy process at a time.

## Done
- 18:45 dir created; read GLOBALPROGRAMM, PLAN 0a, G1 report, S2.1 RESULT, S8 RESULT, S2.3 STATE (read-only).
- 18:48 copied S2.1 code (engine.py 762ad329.., estimator.py b9caf37e.., cases.py, variants.py, profiles.json,
  validate.py, test_engine.py), trees/ and results/ into base/ (read-only copies).

- 18:52 code/engine6.py: Engine6 (decided-face tracking, recorder), (f) ChainClosure (disjunctive chain,
  numba), (g) SupportClosure, pruned_size; code/instrument.py (offline: identical DFS + per-node test bitmask ->
  exact pruned sizes for all combos; tree identity vs stored S2.1 tree checked).
- 18:58 instr1 launched (f0,f,fg,g on 33 trees).  19:00 (f+) ChainTighten + Engine6T (tightening loop, own dfs
  with xstate); code/support6.py (g+) SupportForce; code/realrun.py (real runs + negative control s+1e-3).
- 19:03 code/charge6.py (h) (S8 engine copied unchanged, S2.3 n=17 tables copied); tex/g6_node_bounds.tex drafted
  (Lemma vacuity of literal (f), Prop disjunctive chain, Prop support at Phi-minimisers, Cor forcing, Prop charge).
- 19:06 batch2 launched (waits for instr1): realrun fplus, fplus_gplus, gplus, tables, h, fplus_gplus_h, fplusg.
  code/est17.py (n=17 Knuth), code/check_f.py (separate LP-based checker of chain closures) written.

- 19:12 instr1 done (all 33 trees identical to the stored S2.1 trees). batch2 replaced by batch3 (19:12): realrun
  fplus_B, fplus_gplus_B; est17 base/fplus_B/fplus_gplus_B x E1/Burns/S007 (N=1e4,R=3); gplus, fplus; tables; h,
  fplus_gplus_B_h; est17 h; fplusg_B.  ('B' = node box as LP column bounds.)  test_g6.py T1-T3 pass.
- NOTE: timestamps before 19:12 in this file were first written wrongly (clock misread); corrected.

- 19:20-19:55 new variants: (p) pair-face probing (probe6.py, FBBT constructive disjunction), (pc/pcs) chain-aware
  probing (chain test (f) used to ELIMINATE faces inside probing; pcs = semi-incremental arcs, same trees as pc),
  pci (fully incremental, weaker), pcsK = chain only for pairs with <= K feasible faces. levels17.py (exact top
  levels at n=17: identical 1,3,9,27,78,216 for base and f+p up to depth 5).
- 19:58 batch4 stopped after fplus_B (33 trees done). batch5 launched 20:00: realrun p_B, fplus_p_B, fplus_pcs3_B,
  fplus_pcs_B, gplus_B; tables; h, fplus_gplus_pcs3_B, fplus_pcs3_B_h; est17 (base N5000 R5, fplus_B N5000 R5,
  fplus_p_B N4000 R5, fplus_pcs2_B N2000 R5) x E1/Burns/S007.
- 20:05 check_f.py: 137/137 f+ closures confirmed by independent linprog path; neg. controls: 127/137 widened boxes
  feasible, 99/99 open samples feasible (exit 0).  check_pcs.py: 120/120 chain-probing face eliminations confirmed
  (exit 0).

- 19:40-20:02 hull6.py (hc) disjunctive hull cuts (LP form of (f)); gated chain probing pcsgXX (chain part only
  when the f+ chain slack <= XX/100); tex updated (props B, probing, hull).  ctrl_extra.py: g+ and
  fplus_gplus_pcsg30_B at s+1e-4 and s+1e-2 on 8 cases: 32/32 verified packings found (exit 0).
- 20:03 batch6 queued after batch5: realrun fplus_pcsg30_B, fplus_p_hc_B; est17 fplus_pcsg30_B N4000 R5 x3.
- CLOCK NOTE: real time 20:05 (I had misread the clock twice); stop-launch 00:39, deliver 02:39.

## Key numbers
- pure closures (offline, exact pruned sizes, FLOAT engine): (f) 1.00-1.64x on small trees, 1.01-1.11x on trees
  >= 5e4 nodes; (g) 1.00-1.01x everywhere. Test cost 0.012-0.02 ms per evaluated node (base 0.2-0.38 ms/node).
- smoke (2 trees): (f+) 3.60x / 2.83x with controls OK; (g+) 1.09x / 1.00x.
- fplus_B on 33 trees (FLOAT): geomean 3.14x (trees>=1e3), range 1.52-5.85, n10 1.94x; CPU speedup 3.42x; 31/31
  controls ok (2 tiny trees without s_prof control).
- smoke n7/n8(3 trees): p_B 3.5/7.5/11x; fplus_p_B 6.4/9.8/11.7x; fplus_pcs_B 8.2/24.2/25.1x (1.0-1.3 ms/node);
  fplus_pcs3_B 11.6/17.0/4.35x; controls all ok.
- 33-tree real runs (FLOAT; geomean over the 19 trees >= 1e3 nodes; CPU speedup geomean; n10_e2_v factor):
  fplus_B 2.98x / 3.23 / 1.94x; p_B 6.92x / 4.46 / 5.07x; fplus_p_B 9.59x / 7.08 / 6.38x;
  fplus_pcs3_B 11.74x / 6.37 / 10.1x; fplus_pcs_B 20.96x / 6.25 / 18.35x; gplus_B 1.02x / 0.87.
  All controls ok.  log-log slope (viol rule, 12 trees, 5 profiles): beta 0.93 (pcs) .. 1.08 (f+): constant
  factors, no growth with tree size (extrapolation VERMUTUNG).  hc alone 1.3-1.6x; fplus_p_hc 6.5/12/14x (3 trees).
- n=17 E1 cost (ms/dive, ms/node): base 9.9/0.51; fplus_B 9.9/0.59; p_B 32.7/1.61; fplus_p_B 26.2/1.61;
  fplus_pcs_B 678/37; fplus_pcs3_B 91/5.3; fplus_pcs2_B 44/2.55; fplus_pcsg30_B 35/2.1 (322/329 nodes gated);
  fplus_pcsg100_B 463/25.8.

## CPU used (heavy runs)
0

## Next
- implement (f) disjunctive chain test, (g) support test, (h) charge test in code/engine6.py; tests; validation runs.

## LEAD NOTE 2026-09-26 23:00 CEST (restart after the usage limit at about 21:05 and the internet outage 21:50-22:50)
- Your last attempt was killed at about 21:05 by the account usage limit, not by your work. You are the RESTARTED attempt: continue from this file.
- Remaining wall-clock budget: 335 min from your new start (run date). Stop new computations at 75 % of it. CPU caps are cumulative.
- Your background jobs may STILL BE RUNNING (nohup). Check your pid files and `ps` before launching anything. Never start a duplicate. Kill only explicit PIDs of your own jobs, never by pattern.
- News since your last attempt:
  - S4.2 PROVED the Burns open type (window 0.1 deg; /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s42-burns).
  - g1 verdict: the chain bound is not a standalone global node bound; it is useful inside separation-type nodes (/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/RESULT.md).
  - Reviews accepted the chain lemma and the window/pocket theorem (/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R).
- Token economy: short outputs, no full-file dumps.

## RESTART (attempt 3) start 22:57 CEST 26.09.; remaining 335 min -> deliver by 04:32, stop launching at 03:08 (guard 02:55)
- 22:57 found batch5 est17 fplus_p_B E1 (PID 82833) running; batch6/7/8 chain waiting.  Real runs complete for
  fplus_B, p_B, fplus_p_B, fplus_pcs3_B, fplus_pcs_B, gplus_B, h, fplus_gplus_pcs3_B, fplus_pcs3_B_h (33 trees each,
  33/33 controls).  (h) closed 0 nodes on all 33 trees (real_h, real_fplus_pcs3_B_h: factor 1.00).
- CPU account at 22:58 (code/cpu_account.py): 1.81 CPU-h (incl. 0.25 estimate for smoke/tests).
- 23:00 killed my own waiting scripts batch8/7/6/5 (PIDs 77579, 47803, 46293, 31475; zsh waiters only), kept 82833.
- 23:01 code/est17h.py ((h) fire rate + node charge-ratio distribution at n=17); smoke E1 20 dives: 334 calls, 0 fires,
  ratio max 0.585, median 0.437 (FLOAT).
- 23:02 batch9 launched (PID 87441, logs/batch9.log, guard 02:55): realrun fplus_pcsg30_B; est17h fplus_B_h x3;
  est17 Burns/S007 base, fplus_B, fplus_p_B (N5000 R2), fplus_pcsg30_B (N3000 R2); E1 fplus_pcsg30_B.
- NEXT: code/subtree6.py = exact n=17 subtree reduction factors (base node state -> base DFS vs variant DFS, same
  sub-instance, exact counts); Markov/DKW lower confidence bounds on n=17 tree sizes from raw Knuth samples.
- 23:05 code/subtree6.py (exact n=17 sub-instance reduction: base dive to depth d, then base DFS vs variant DFS from
  the same node state); --selftest exit 0: dfs_from(root)==dfs() for base/fplus_B/fplus_p_B on n6/n7 (1816/620/286,
  12549/4144/1279) and split identity (sum of root-children subtrees + 1 == 12549).  Depth calibration (300 base dives,
  sub-Knuth medians): E1 d14 1.25e4, Burns d13 ~1e4, S007 d16 4.1e3.
- 23:07 batch10 queued (PID 88411, waits for batch9): subtree6 E1 d15, Burns d13, S007 d16 (30 samples, cap 1e5
  nodes/60 s; fplus_B, fplus_p_B, fplus_pcsg30_B), E1 d15 gplus_B,p_B (15 samples).
- 23:09 code/lowerbound17.py (DKW/Massart distribution-free lower confidence bound T >= int (S_N - eps)_+;
  selftest exit 0: 0/400 violations on exp and truncated Pareto(0.6), point mass ok).  E1 at U-1e-4 (FLOAT, conf 99.9%):
  base T >= 4.10e13 nodes (>= 678 CPU-years at 0.522 ms/node); fplus_B >= 1.87e12 (>= 34 CPU-y); fplus_p_B >= 6.19e11
  (>= 34 CPU-y at 1.72 ms/node).  est17 fplus_p_B E1 N4000 R5 done (not validated, relvar/N 0.5-0.8).
- CLOCK NOTE (attempt 3): timestamps above re-checked with date at 23:10; always use date.
- 23:12 base/profiles23_copy.json = copy of S2.3 results/profiles23.json (sha256 4b91dd8e8464...; anchors in profile order).
- 23:14 code/control17.py: n=17 PATH-FOLLOWING negative control. z0 = S2.3 anchor rotated into S2, Phi-polished by LP
  (faces re-selected until stable), relabelled for S1; checked by verify_packing (overlap 0) and support residual 0
  (every square supported -> legal witness also for (g)/(g+)).  For 9 variants (base, fplus_B, p_B, fplus_p_B,
  fplus_pcsg30_B, fplus_pcs_B, gplus_B, fplus_gplus_pcs3_B, fplus_p_hc_B) x {E1, Burns, S007} x dL {1e-3, 1e-6}:
  54/54 OK (path of z0 never closed, z0 in every box (viol 0), decided faces hold (<=3e-15), packing leaf at depth
  36-51).  logs/control17.log, results/control17.json, 16.5 s CPU.  control17_neg.py: deliberately unsound tightener
  and closer are detected (4/4, exit 0).
- 23:17 lowerbound17.py extended: Markov bound on the R independent repeat means (P(min_r mean_r >= aT) <= a^-R):
  E1 U-1e-4 (FLOAT, statistical): base T >= 8.2e14 (99.9%) / 1.6e15 (96.9%) -> >= 1.35e4 CPU-years;
  fplus_B >= 2.7e13 (99.9%) -> >= 480 CPU-y; fplus_p_B >= 1.7e13 (99.9%) -> >= 937 CPU-y.  (DKW gives weaker 4.1e13 /
  1.9e12 / 6.2e11.)  tex: Prop pcs (chain-aware probing) and Prop dkw added; tectonic ok.
- 23:19 killed my own batch10 (88411, waiting) and batch9 zsh (87441); its child realrun fplus_pcsg30_B (88933)
  finishes into logs/batch9.log.  batch11 launched (PID 92008, logs/batch11.log, guard 02:55): est17h x3; subtree E1
  d15; est17 Burns/S007 base,fplus_B,fplus_p_B N2000 R5; subtree Burns d13, S007 d16; est17 fplus_pcsg30_B N1500 R5 x3;
  subtree E1 gplus_B,p_B.
- 23:20 realrun fplus_pcsg30_B done (33/33 complete, 33/33 controls): geomean 13.66x (trees >= 1e3; 3.43-75.91),
  n10 5.16x/9.88x, CPU speedup 6.83x, 0.478 ms/node.  results/table_validation.md regenerated (10 variants).
- 23:19 est17h fplus_B_h E1 500 dives (FLOAT): 8493 (h) calls, 0 closures, node ratio sum/M median 0.437, q99 0.576,
  max 0.733; (h) costs 0.043 ms/call.
- 23:21 est17h Burns/S007 (500 dives each): 7746 / 8765 calls, 0 closures; ratio median 0.367 / 0.477, max 0.658 /
  0.823.  (h) inertness near the basins: anchors scaled to U-1e-4 and projected into the root box (overlap 4e-5 /
  9e-4 / 3e-3) have table-charge sum 0.577 / 0.591 / 0.574 M even for POINT boxes -> (h) can never close nodes
  containing them (tex Remark added).  tex: remark on why (g) is weak; Prop mm (Markov repeat means); tectonic ok.
- 23:24 batch11 too slow under load (subtree sample 1 still running after 75 s CPU at ~40 % CPU share): killed my
  batch11 zsh (92008) and its subtree6 child (92857; no record written).  batch12 launched (PID 94485,
  logs/batch12.log, guard 02:55): subtree E1 d15 (20 samples, cap 6e4 nodes / 40 s CPU per run, seed 3); est17
  Burns/S007 base, fplus_B, fplus_p_B N1500 R5; subtree Burns d14; est17 fplus_pcsg30_B N1000 R5 x3; subtree S007
  d17; subtree E1 gplus_B,p_B (12 samples).
- CPU account 23:22: 2.11 CPU-h (code/cpu_account.py, now incl. est17h/subtree/control17).
- 23:36 batch12 E1 d15: sample 1 tiny (31 nodes), sample 2 censored everywhere (base 59097+, variants censored in
  40 s), sample 3 running long -> killed batch12 (94485) + child (94493).  subtree6.py: optional Knuth pre-screen
  (K dives inside the sub-instance; skip if mean > max; screened-out estimates recorded).  Smoke (s99, renamed
  smoke_*): at E1 d15, 20 of 22 candidates screened out (median est 8.4e5); one kept sample had fplus_B 584 vs base 496
  (variant trees can be LARGER: tightening changes the branching).  batch13 launched (PID 99885, logs/batch13.log):
  subtree E1 d17 (25 samples, screen K10 <= 3e4, cap 6e4/40 s, seed 5); est17 Burns/S007 base, fplus_B, fplus_p_B
  N1500 R5; subtree Burns d15 (15); est17 fplus_pcsg30_B N1000 R5 x3; subtree S007 d18 (12); E1 d17 gplus_B,p_B (10).
  The 2 records of subtree_E1_d15_s3.jsonl (batch12) are kept.
- 23:45 code/rootclose17.py: variants evaluated at the root of BASE-tree nodes along base dives (per depth; Knuth-
  weighted fraction too).  E1 200 dives (3611 nodes): NO closure at depths 0-13 for any variant; f+ closes 2% (d14),
  6-13% (d15-18), 17% (d19-20), 32-52% (d21-25), 67% (d26); Knuth-weighted 0.35-0.69 at d19-24; f+p / pcsg30 up to
  0.81 / 0.86 (d26); g+ 3 nodes (0.1%); f+h identical to f+ ((h) adds nothing).  Mean #children of surviving nodes
  3.7 (base) vs 2.4 -> 0.9 (f+) at d21-26.  Burns 200 dives (3319 nodes): same pattern (0 at d0-13; f+ 30% at d20,
  59% at d24; pcsg30 86% at d24; g+ 0.2%).  CPU 29 s + ~30 s (light runs, foreground).
- 23:49 subtree E1 d17 (batch13) 17 samples so far: many sub-instances with base 7.7e3-5.6e4+ nodes are closed by f+
  at the root or within <= 70 nodes (ratios 1e2-3e4); one sub-instance has f+ LARGER than base (14635 vs 6005; f+p
  1721, pcsg30 1521); one all-censored (base >= 6e4, variants >= 1.5e4-7.4e4 in 40 s).  Heavy-tailed ratios.
- 23:50 rootclose S007 200 dives (3801 nodes): first closures at d11-13 (1-6%); f+ 22% (d16), 46% (d20), 77% (d26);
  pcsg30 29% / 53% / 86%; g+ 0.3%.  results/rootclose17_{E1,Burns,S007}_M200.json.
- 23:50 batch14 queued (PID 6329, waits for batch13): rootclose17 M600 x3 (seed 12); subtree E1 d17 / Burns d15 / S007 d18 seed 7.
- 23:59 subtree E1 d17 done (25 samples; pre-screen K10 <= 3e4 dropped 17 candidates, median est 2.9e5; 594 s CPU).
  base complete 19/25 (median 6005 nodes, 0.73 ms/node).  Complete pairs (FLOAT, exact counts):
  f+ ratio geomean 35.5, median 12, range 0.41-32629, pooled 8.1, Knuth-weighted 12.2, beta 0.17, CPU x12.6;
  f+p geomean 57.7, median 43, range 3-32629, pooled 67.6, Knuth-w 114, beta 0.10, CPU x29.4 (1.70 ms/node);
  pcsg30 geomean 62.9, median 43, pooled 75.6, Knuth-w 127, beta 0.25, CPU x28.3 (1.94 ms/node).
  12-13/25 sub-instances closed at the root by each variant (3/14 among base >= 1e3); 2/25 censored for base AND all
  variants (hard core); censored-base lower bounds f+ 805/1629/11/1905, f+p 1483/2443/90/3281.
  -> at n=17 the reductions on deep sub-instances are MUCH larger than on the n<=10 trees (beta 0.1-0.25 vs ~1).
- 00:00 batch14 relaunched (PID 11125): hardcore17 E1 d17 s5 samples 3,20,23 (base Knuth K3000; f+p, pcsg30 DFS cap 240 s) first; code/hardcore17.py replays the sampling (replay == stored records, smoke ok).
- 00:24 est17 Burns/S007 base, fplus_B, fplus_p_B N1500 R5 done.  NONE validated (relvar/N per repeat 0.12-1.00 over
  all 9 runs, max share 0.26-1.00).  ms/node (live dives): base 0.52-0.56, f+ 0.56-0.68, f+p 1.69-1.84.
  lowerbound17 (FLOAT, statistical, 99.9 %, Markov on repeat means): E1 base >= 8.2e14, f+ >= 2.7e13, f+p >= 1.7e13;
  Burns base >= 6.6e12, f+ >= 1.2e12, f+p >= 3.3e12; S007 base >= 1.3e16, f+ >= 4.5e13, f+p >= 9.1e13 nodes.
  -> CPU-years (measured ms/node): E1 f+p >= 937, Burns f+ >= 21 / f+p >= 174, S007 f+p >= 5.3e3.
- 00:26 check_f17.py (n=17 chain closures re-checked by the separate linprog path of check_f; smoke 12/12 confirmed, widened feasible 11/12, open 5/5 feasible, exit 0).  batch14 relaunched (PID 21024) with check_f17 400 20 after hardcore17.
- 00:43 Burns d15 subtrees slow/hard (5 samples in 18 min: 2 all-censored, f+ >= base on 1).  Re-prioritised: killed batch14 (21024, waiting) and batch13 zsh (99885); Burns subtree child 20268 continues.  batch15 (PID 26064): check_f17 -> hardcore17 -> est17 pcsg30 x3 -> subtree S007 d18 -> E1 gplus/p_B -> rootclose M600 x3 -> subtree E1 s7.
- 00:55 subtree Burns d15 done (15 samples; 39 screened out, median est 2.5e5; 948 s CPU).  base complete 8/15
  (median 44486 nodes).  Complete pairs (8): f+ geomean 8.75, median 3.9, range 0.90-7747, pooled 1.53, Knuth-w 1.38,
  beta 0.81, CPU x2.0; f+p geomean 30.2, median 26.5, pooled 7.25, Knuth-w 6.65, beta 0.83, CPU x3.2; pcsg30 geomean
  36.9, pooled 7.5, beta 0.76, CPU x2.85.  7/15 censored base (lower bounds f+ 1.9/13.9/44486, f+p 5.4/132/44486).
  -> shallower/harder sub-instances: pooled reductions 1.5x (f+) / 7x (f+p), beta ~0.8 (close to the n<=10 picture).
- 01:01 check_f17 400 20 (batch15): 60/60 n=17 chain closures confirmed by the separate linprog path; widened boxes feasible 53/60; open snapshots 26/26 feasible; exit 0.
- 01:17 hardcore17 E1 d17 s5 (replay == stored records): sample 3 (all runs censored at 40 s before): f+p completes in
  54,672 nodes (93 s), pcsg30 in 36,703 (100 s); base Knuth K=3000 mean 2.2e6 (median 868, max share 0.39, relvar/K
  0.16: not validated, lower-biased) -> ratio roughly >= 40x / 60x (FLOAT, VERMUTUNG-level).  Sample 20: base est
  8.8e4 (relvar/K 0.05, max share 0.15), f+p 663, pcsg30 485 -> about 130x / 180x.  Sample 23 running.
- 01:22 hardcore sample 23: base Knuth K=3000 mean 2.6e7 (median 40, max share 0.32, relvar/K 0.21; not validated);
  f+p >= 116,973 and pcsg30 >= 56,691 nodes after 240 s each (censored): a genuinely hard sub-instance at depth 17.
  results/hardcore17_E1_d17_s5.json (hardcore CPU ~17 min).  Next in batch15: est17 pcsg30 x3.
- 01:41 est17 fplus_pcsg30_B N1000 R5 x3 done.  E1: relvar/N 0.096 (1 repeat), 0.12-0.43 (4 repeats), repeat means
  5.6e12-5.5e13 (10x spread) -> NOT validated; Burns 0.11-0.99; S007 0.41-0.88.  ms/node 2.13 / 1.85 / 3.76.
  99.9 % lower bounds (Markov, N=1000 groups): E1 >= 1.4e12, Burns >= 2.2e11, S007 >= 8.0e12 nodes (>= 95 / 13 / 953
  CPU-years).
- 01:50 subtree S007 d18 done (12 samples; 18 screened out, median est 2.6e6; 336 s CPU): base complete only 4/12
  (median 55104; 8 censored at 6e4 / 40 s), yet every variant completes on all 12: complete pairs ratio geomean 411,
  median 913, range 1-40655; censored-base lower bounds f+ 5-58886 (median ~3100), f+p 40-58886; no hard core in
  this sample.  -> deep S007 sub-instances: reductions 1e2-6e4.
- 02:04 subtree E1 d17 seed 6 with gplus_B, p_B (10 samples; 450 s CPU): base complete 7/10 (median 3576); complete
  pairs: g+ geomean 1.25, pooled 1.98, beta 0.90; p (probing without chain) geomean 1.79, pooled 4.96, beta 0.66;
  3/10 censored for all.  (Different sample than seed 5, but: (g+) about 2x and plain probing about 5x deep at n=17,
  versus 8x (f+) and 68-76x (f+p, pcsg30) for the chain-based variants.)  Next: rootclose M600 x3, subtree E1 s7.
- 02:11 rootclose M600 x3 (seed 12; E1 11034, Burns 9763, S007 11881 base nodes): first closure depths E1 12 (pcsg30) /
  13 (f+), Burns 13 / 14, S007 11 / 11; g+ 15-19.  Profiles reproduce M200 (e.g. E1 f+ 26 % at d20, 68 % at d26).
  Now running: subtree E1 d17 seed 7 (last queued step).

## LEAD NOTE 2026-09-27 03:55 CEST (restart after the usage limit at about 02:30)
- Killed at about 02:30 by the account usage limit, not by your work. You are the RESTARTED attempt: continue from this file.
- Remaining wall-clock budget: 125 min from your new start; stop new computations at 75 % of it. CPU caps are cumulative.
- Your nohup jobs may still be running: check your pid files and `ps` first. No duplicates; kill only your own explicit PIDs.
- News:
  - S2.3 gives G2 = NO-GO: the stage-0 fixed-angle cell tree has at least 1e14 nodes for every pattern.
  - g8 (occupancy-first) is NO-GO as the top layer.
  - g5: the KKT enumeration is not viable standalone.
  - g11: the support-potential tree lemma is BEWIESEN, and the E1 word theorem now covers every S7 orientation.
  - S1.2b and S1.2c are done, so STRUT-4 and SLIDE-4 hold at 0.03 (use D03 + SLIDE-4 with L <= U + 1/1000).
- Token economy: short outputs.

## RESTART (attempt 4) start 03:53 CEST 27.09.; remaining 125 min -> deliver by 05:58, stop launching at 05:27
- 03:55 no job of mine running (batch15 DONE 02:31: last step subtree E1 d17 seed 7 finished, rc 0).  RESULT.md
  (02:11 draft) has placeholders SUBTREE_TABLE_PLACEHOLDER / SUBTREE_S007_STATUS / HARDCORE_STATUS; MANIFEST stale (19:28).
- 03:55 batch16 launched (PID 55364, logs/batch16.log): subtree Burns d17 (20 samples, seed 8; same depth as E1 d17).
- 03:57 batch17 queued (PID 56666, waits for 55364; guard 05:15): realrun fplus_hc_B, hc_B, fplus_p_hc_B on the 33 trees
  (hull cuts = LP form of the node-level support-potential lemma).
- 03:58 summ_subtree regenerated with E1 d17 s7 (25 samples, 16 base-complete): pooled s5+s7 (50 samples, 35 pairs):
  f+ pooled 13.9x (Knuth-w 39), f+p 82x (234), pcsg30 96x (268), beta ~0; hard core (all censored) 5/50; pre-screen
  dropped 31 (s7) + 17 (s5) candidates with Knuth estimates median 1.65e6 / 2.9e5 (FLOAT).
- 03:58 tex: new Prop 'node form of the support-potential lemma, and its LP form' (g11 news): T-iteration with disjunctive
  link values is sound at nodes; the full hull LP implies it (BEWIESEN, 5-line proof); tectonic rc 0.
- 04:01 code/subtree_cens.py -> results/subtree_censaware.json: censoring-aware pooled LOWER bounds (base counts at
  the cap are lower bounds; samples where the variant completes): E1 d17 s5+s7 f+ 8.2x, f+p 42.7x, pcsg30 49.8x
  (45/50 variant-complete); S007 d18 41x / 314x / 839x (12/12); Burns d15 2.7x / 10.7x / 11.0x (11/15).  No sample
  has a censored variant with a complete base.  subtree_md.py now prints this column too.
- 04:10 batch16 done (Burns d17 seed 8: 20 samples, 16 screened out (median est 4.7e5), 750 s CPU).  Complete pairs (14):
  f+ pooled 9.5x (geomean 14.3, beta 0.21), f+p 53.9x (24.2), pcsg30 57.9x (26.8); censoring-aware LB 16.9x / 8.8x /
  13.0x (own completed samples 15 / 17 / 17 of 20).  -> at equal depth Burns ~ E1 (E1 d17: 13.9x / 82x / 96x); the weak
  Burns d15 figures were a depth effect.  batch17 started 04:09:50 (fplus_hc_B first).
- 04:12 RESULT.md: section 4.5 filled (table results/subtree_table.md + commentary incl. hard core), section 5 points 4-6
  rewritten (Burns d17, S2.3 consistency, g11 node form), section 6 placeholders filled.  Pending: HC_NUMBERS (batch17)
  and the gate report rewrite; then MANIFEST regeneration and the structured answer.
- 04:33 batch17: fplus_hc_B done (33/33 complete, controls 33/33): 3.20x (1.62-6.03; f+ alone 2.98x), CPU 2.89x (f+ 3.23x),
  0.246 ms/node, n10_e2_v 2.57x.  hc_B done (33/33, controls 33/33): 1.37x (1.14-1.82), CPU 0.98x, 0.332 ms/node.
  fplus_p_hc_B running.  code/hc_rows.py (rows for RESULT section 3; reproduces fplus_B's row exactly).
- 04:40 batch18 launched (PID 68979): control17hc (base,hc_B,fplus_hc_B) + rootclose17hc M200 seed 11 x3 (fplus_B,fplus_p_B,hc_B,fplus_hc_B,fplus_p_hc_B).  batch17 DONE 04:37: fplus_p_hc_B 11.04x (3.60-63.8), CPU 6.84x, 0.396 ms/node, n10_e2_v 8.96x, controls 33/33.  CPU account 4.39 CPU-h.
- (timestamp fix: batch18 was launched at 04:37:55, not 04:40.)  04:39 batch18 DONE: control17hc 18/18 ok (base, hc_B,
  fplus_hc_B x 3 profiles x 2 dL; 1.3 s CPU); rootclose17hc M200 seed 11 x3: f+ and f+p profiles IDENTICAL to the stored
  M200 files (determinism); closed-at-root E1 f+ 5.7 % (first d14), f+hc 6.1 % (d13), f+p+hc 7.4 % (d13), hc 0.4 % (d17);
  Burns 5.9 / 5.9 / 8.0 / 0.7 % (d14/14/14/16); S007 11.2 / 11.4 / 12.9 / 1.2 % (d11/11/11/13).  Hull cuts do not move the
  first closure depth.  RESULT: section 4.4 extended, gate/5/6 hc placeholders filled; scaling beta hc 0.96, f+hc 1.05,
  f+p+hc 1.02.
- 04:41 code/gap17.py (closing-threshold profile: every node of a base dive at LUM re-evaluated by variant engines at
  L' = LUM - delta on a 30-point grid, box B_v(LUM) cap root box(L'), valid since Pack_v(L') is contained in Pack_v(LUM);
  gap = LUM - largest closing L').  Smoke E1 M2 (renamed smoke_gap17_E1_M2.json): median gap 0.7 at depth 7-12, 0.6 at
  13-14, 0.5 at 15; 0.74 ms/eval; monotone.  batch19 launched 04:41 (PID 70571, logs/batch19.log): gap17 M100 seed 11
  x E1/Burns/S007, variants base, fplus_B, fplus_p_B.
- 04:48 batch19 DONE (gap17 M100 x3, 377 s CPU): median closing gap 0.7 (node bound ~3.975-4.025) at depths 6-12 for
  base, f+, f+p on E1/Burns/S007; min gap at depth <= 12: E1 f+ 0.3, Burns f+ 0.65 / f+p 0.4, S007 0; median gap <= 0.01
  first at depth 26 (E1 f+) / 25 (E1 f+p) / 23 / 21 (Burns) / 20 / 19 (S007); base never.  results/gap17_table.md.
  RESULT: new section 4.7, gate and section 5 updated.  CPU account 4.53 CPU-h (cpu_account.py extended).
- 04:50 batch20 launched (PID 72314): gap17 E1 M101 (fplus_pcsg30_B, fplus_hc_B).
- 04:56 batch20 DONE (gap17 E1 M101: pcsg30 median gap 0.7 at d6-11, 0.65 at d12, min 0.2, median <= 0.01 from d23;
  f+hc like f+).  No further computations (stop-launch 05:27).  RESULT.md finalised (sections 4.7, 5, 6, 7 = structured
  answer, also results/structured_answer.json).  CPU account 4.62 CPU-h.  Next: MANIFEST regeneration, return answer.
