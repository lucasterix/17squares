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
