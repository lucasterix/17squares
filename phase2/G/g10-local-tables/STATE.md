# STATE g10-local-tables
Start: 2026-09-26 20:01:11 CEST. Wall-clock 480 min -> deliver by 04:01; stop launching new computations at 02:01.
CPU cap 8 CPU-h. CPU used: 0.
## Done
- (nothing yet) reading docs
## Next
- read GLOBALPROGRAMM, PLAN 0a, G1_BERICHT, g7 RESULT, B1/B4 code
## 20:30 progress
- src/ratgeom.py (Pythagorean reference angles, certified chord underestimators of omega/H via concavity+endpoint+kink checks, arb)
- src/assemble.py (node box: forcing by arb octagon test, tables WALL/PAIR-LIN(McCormick)/PAR(parallel pair lemma), branching on unforced pairs, HiGHS LP, exact Neumaier-Shcherbina dual bound in Fractions)
- sanity (FLOAT LP, exact dual bound): E1 w=0 r=1e-3 bound = U (1e-12); E1 r=1e-3 w=1e-3 loss 1.26e-5; r=1e-2 w=1e-3 loss 8.9e-5; Burns r=1e-2 w=1e-3 bound U+2.03e-3
- RUNNING: scan1 (6 configs x 6 r x 6 w) -> logs/scan1.jsonl (nice 5, 1 thread)
- next: corner capacity rho2 B&B (src/corner2_bnb.py) + second checker (mpmath.iv)
## 20:55 progress
- scan1 done (logs/scan1.jsonl): E1 loss vs (r,w): w=0 exact (U to 1e-12) up to r=0.05; loss ~ 5 w^2 + 8.4 w r (FLOAT fit); near-miss types certified > U (exact dual, primary) in windows e.g. Burns (r<=0.05,w<=0.003), (r<=0.01,w<=0.01); L3/M2 (r<=0.03,w<=0.01); Cantrell/S007 (r<=0.05,w<=0.01)
- scan2 done (logs/scan2.jsonl): far profiles Cross (w<=0.05 at r<=0.05), F45, L4701, L4700, L4683b, L4688
- second checker check2/check_node.py (mpmath.iv + Fractions, independent) PASSES Burns r=0.01 w=0.003 (exit 0)
- CORNER2 via 2-D support-function reduction (src/corner2_2d.py): R=0.8729 certified (93415 recs, 55s), R=0.87292 (215043 recs, 120s); NEG control R=0.873 fails near t1=0, t2=0.289 rad (as it must, rho2=0.8729246)
- 6-D B&B (corner2_bnb.py) obsolete (too slow), killed
- RUNNING: export_main (11 node certificates + checker)
- CPU so far ~0.25 h
