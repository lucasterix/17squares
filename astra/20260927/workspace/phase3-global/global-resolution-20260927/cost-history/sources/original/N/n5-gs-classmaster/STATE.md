# n5-gs-classmaster STATE
Start: 2026-09-27 16:23:44 CEST. Wall-clock 540 min -> deadline 2026-09-28 01:23. Stop new computations at 23:08 (75%).
CPU cap 10 CPU-h. CPU used: 0.
## Done
- created dir
## Next
- read n2 RESULT/DESIGN/class_cegar.py

## LEAD NOTE 2026-09-27 ~16:50: usage limit expected soon
The session usage limit may stop all agents within the next hours. Your background jobs keep running; you do not.
- Keep STATE.md current after EVERY substantive step: done, key numbers with labels, files, CPU used, and the exact next step.
- Run every long computation with nohup, writing its PID to a pid file in your dir, logging to your dir and resuming from partial output. A restarted attempt must be able to pick it up without recomputing.
- Write a RESULT_draft.md now with the current state; update it as you go.
- Record your start time and remaining wall budget in STATE.md. A restart gets the remainder.
## 16:50 setup + profiling
- copied n2 src -> src_n2/ (G8 path repointed to data/), charge tables (all,c0-c3,hinge,hinge2 @4.645) + g8 minsets -> data/; vendored z3 5.1.0 + pysat (copied from n1 venv) -> vendor/.
- PROFILE n2 class_cegar (60 CPU-s, 44 it): 98% of CPU in the HiGHS MIP master (~1.3 s/solve), oracle ~2%. [FLOAT]
- z3 QF_FD master (AMO/tile, sum=17, 5082 g8 nogoods, caps, 7 charge PbLe scaled q=M//1.7e6): ~1 ms/check (1000x faster). Unscaled 1e8-size coefficients: >300 s (z3 PB slow) -> use scaled (sound: floor(v/q) sum <= floor(M/q) is implied) + exact python re-check.
## 17:15 cm.py (z3 master + n2 oracle, class level) smoke runs at 4.645 [FLOAT]
- smoke1 (120 CPU-s, no refine): 814 it (6.8 it/s vs n2 0.8), 467 clauses (sizes 2-13, mostly 3-5), 347 survivors (43%!): z3 proposes neighbours of a survivor -> clusters (5 tile patterns in last 50). full oracle 0.28 s/call dominates.
- refine_tree on 10 smoke1 survivors (cap 300): ALL CLOSED in 5 cells, union support 4 squares (class resolution too coarse for mid-tilt c1/c2 squares; 2 angle splits suffice).
- smoke2 (--refine 200, 150 CPU-s): 88 it, 34 trees, ALL closed (cells 1-71, median ~27; union 4-14, median ~10), 4.2 s/tree -> tree phase dominates (0.17 s/cell).
- DESIGN DECISION: hierarchical literals (cm2.py): master picks dyadic sub-intervals (depth D) of the classes; clauses generalised by widening each member up the ladder (finest -> ... -> class -> sign -> any) while the refutation persists. Learning then acts on the tile-pattern dimension (n2 claim 9).
