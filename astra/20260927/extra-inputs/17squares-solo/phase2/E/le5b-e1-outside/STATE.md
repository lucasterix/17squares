# STATE le5b-e1-outside (E1 outside its certified type)
Start: 2026-09-27 15:44 CEST. Wall budget 480 min -> deliver by 23:44; stop launching computations at 21:44.
CPU cap 8 CPU-h. All heavy runs under nice -n 10, one at a time, threads = 1.

## Done (16:40)
- Read S1.6 RESULT/tex/code, g11 three-tree theorem (pattern-level bound for every phi7 in [0,90]).
- Code (code/): w5.py (FLOAT prototype), wx.py (PRIMARY row builder: reduced angles, V parts everywhere,
  degenerate-contact PAIR cells P87/P71/P710/P715/Q*/X36/X014/Y36/Y014, general merge, relaxed pairs),
  rigx.py (PRIMARY arb node test adapted from S1.6 rig.py, + phase-1 infeasibility mode), fx.py (FLOAT HiGHS),
  bbx.py (PRIMARY B&B, orthant-first, sub-models, relaxed/phase-1 fallback for infeasible branches),
  run_cells.py (driver), design.py (cell lists).
- Queue: run_queue.sh (chain, core_ii, core_i, end_i, far_i, end_ii, far_ii), certs in cert/<name>.jsonl,
  logs runs/<name>.log, pid in queue.pid. Resumable. STOP file stops it.

## Key numbers (FLOAT unless stated)
- S1.6 chain-model certificates are phi7-independent: they cover theta in [3215/64, 80] for ANY phi7 and without
  the pocket cells (read off S1.6 Prop 3.2 proof + Def 5.1 'Phi_c:=[5,75]' convention). So (i),(ii) reduce to
  theta in [10, 3215/64].
- (iii) chain: f(theta) >= f(10) = 4.7404 on [0,10]; >= 5.44 on [80,90]. Pair cells X36/X014 (theta~0) give
  G-U > 0 only for theta <= 8.5 deg (0.139 at 5, 0.017 at 8, <0 at 9) -> CH0 pairs on [0,7], E1 single cells on [5,10].
  CH90 pairs = E1 values on [80,90].
- (i) 8|7 word with P87 pair cell, pattern level: min G-U over phi7 in [theta-6, 89.5]: 0.0050 (theta 50.25,
  phi7 = theta-6), 0.0133 (theta 45), 0.028 (40), 0.053 (35), >= 0.095 (theta <= 30). At phi7 = theta: 0.0133 (50.2).
- (ii) pf pairs P71/P710/P715, pattern level: min over phi7 in [theta-89.5, 6] >= 0.138 (all theta in [10,50.25]).
- Ends (pf degenerate at phi7=90: Q71/Q710/Q715; pb degenerate at phi7=theta-90: Q87): >= 0.19.
- Infeasible branches exist for P710 branch 0 at phi7 << 0 (F7P): handled by relaxing one pair's S row or by
  phase-1 certificates (expensive).

## Running (since 16:37): nohup ./run_queue.sh, pid in queue.pid; order chain, core_ii, core_i, end_i, far_i,
   end_ii, far_ii; certs cert/<name>.jsonl, logs runs/<name>.log. Restart: just re-run ./run_queue.sh (resumes).
   Stop: touch STOP.
## Checker (16:45): checker/check_le5b.cpp (C++17, own word tables/rows/AD/sin-cos; numeric core copied from S1.6
   checker). Build: clang++ -O2 -std=c++17 -o check_le5b check_le5b.cpp. Run: ./check_le5b chain:../cert/chain.jsonl
   core_ii:../cert/core_ii.jsonl ... ; NCs: --nc target|window|basis|branch|delnode|flipnormal|cover.
   First test: 13 chain cells, 10,844 certs, all verified; NCs target/window/basis/branch/delnode all FAIL as required.

## Results so far (17:00)
- chain domain (iii) DONE: 34/34 cells, 3,554 nodes, 19,019 node certs, CPU 229 s; checker ALL VERIFIED, coverage
  CH0[0,7], E1[5,10], CH90[80,90] ok; windows CH0 2 deg (theta<=3) / 1 deg, E1 1/2-1 deg, CH90 3 deg. NCs fail (5 modes).
- Closed forms (code/closed_forms.py, sympy exit 0 + 3 NCs; data/closed_forms.json): phi7=theta: W2=W2'=(c+s)(L-g87),
  g87=(3+3c+2s)/(c+s); W1=((c+s)/(sc))(L-h87), h87=[3c^3+c^2(c+s)^2/2+3c^2/2+2c^2s+3cs^2+3s^3+2s^2+sc]/(c+s).
  phi7=0: W1=((c+s)/s)(L-k0), k0=3+(c+s)/2+3/(2(c+s)) >= 3+5sqrt2/4 (BEWIESEN); W2=(c+s)(L-m0), m0=(2+4c+3s)/(c+s).
- code/closed_bounds.py (mpmath.iv + arb, exit 0, 3 NCs x 2 paths): h87 >= U_HI+0.013 on [10,3215/64];
  m0 >= U_HI+0.14 on [0,90] (true min 0.1473 at 65.7); f >= U_HI+0.06 on [0,10], >= U_HI+0.75 on [80,90].
- tex/le5b.tex + tex/sec_results.tex drafted; code/make_results.py makes numbers.tex/sec_results_tables.tex/summary.json.

- core_ii (region (ii) core, |phi7|<=6, theta in [10,3215/64], pairs P71/P710/P715 merged) DONE 17:08: 126/126 cells,
  10,030 primary nodes, CPU 643 s; checker ALL VERIFIED (6,994 certs, 118 checker box refinements), coverage ok;
  windows 1 deg x76, 3/4 x12, 1/2 x14, 1/10 x24.
- checker: added box refinement (same certificate on halves, depth<=6 for solve failures, <=2 for bound failures).
- core_i running since 17:08 (492 main cells + 41 overlap cells phi7 in [t-6,t-5] last); ladders w ~ 3*margin.

## CPU used
- ~0.2 CPU-h before the queue; queue: chain 229 s, core_ii 643 s (17:08). Total ~0.45 CPU-h.

## Next
- tex/le5b.tex (theorems (iii) chain, (ii) pf pairs, (i) 8|7 pair; lemmas pair-cell containment, reduced angles,
  relaxed rows, phase-1 infeasibility); RESULT_draft.md; run checker + NCs on every finished domain.
