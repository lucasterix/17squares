# STATE p2-s13-semi (S1.3 SEMI-E1 at delta*=0.03)

Start: 2026-09-26 19:49:20 CEST. Wall-clock budget 720 min -> deadline 2026-09-27 07:49; 75% mark (stop new computations): 2026-09-27 04:49.
CPU cap: 25 CPU-h.

## Done
- (nothing yet) created dir.

## CPU used
- 0

## Next step
- read PLAN.md, G1 report, HANDOFF, LOCAL_E1_ASSEMBLED, s1-scout RESULT + code, s12a, s12b, s12c.

## PLAN (20:00)
- code/common.py: float model of chart B' (analytic rows/grads at z0), 32 classes + 96 alternative relaxation systems
  (drop TIGHT3 rows, add 4 alt rows of one alternative line), P13 pose, Hessian bounds (arb, B(3/100)) x 21/20.
- code/hess_arb.py: arb Hessian bounds over B(3/100) for 63 chart rows + 12 alt rows.
- code/producer.py: node test (closure LP + Jacobi bootstrap sweeps; HiGHS), certificate recording (lambda on 2^-48 grid),
  B&B over the P13 box [-3/100,3/100]^4 minus central [-9/1000,9/1000]^4 (first level 3^4 cut, then bisection).
- central certificate: bootstrap from beta_P = 0.3, fibre 1 -> fibre bound <= 0.01 (all 32 classes); alt systems close.
- checkA.py (python-flint arb, own enclosures, tiling) and checkB.py (pure Python ints/Fractions, own E1 loader,
  vertex form, own trig/Hessian enclosures). Negative controls: E1 nodes open, growth minimisers at 1.2 g open,
  tampered leaves rejected, domain/hypothesis tamper rejected.
- growth levels afterwards (DL > 0), tex/semi_e1.tex.

## Progress log
- 20:05 bb.py main0 (DL=0) launched; DONE 20:08: 86 nodes, 83 leaves (splits only at level-1 boxes 30, 57, 67), 99 s CPU.
- central.py main0: float worst fibre bound 0.009104 (32 cls classes), 96 alt systems closed; 31 s CPU.
- checkA central main0: exit 0, worst fibre bound 200207738589/21990232555520 = 0.0091044 <= 1/100, 46768 lambdas, 10 s CPU.
- checkA leaves main0: running (logs/checkA_leaves_main0.log).
- 20:15 checkA leaves main0: exit 0; 83/83 leaves, 10624 systems (83 x 128), 234996 lambdas, tiling OK, 60 s CPU.
  => fixed-side node B&B at delta*=0.03 VERIFIZIERT by checker A (checker B pending).
- NEXT: growth levels (bbg.py: leaf = closed at DL=G_k or inner box with fibre bound < delta_k), checker B, neg controls.
## CPU used (cumulative, approx): 0.07 CPU-h (bb 99 s, central 31 s, checkA 70 s, tests ~60 s)
- 20:35 checkB central main0: exit 0, worst fibre bound 0.0091042 <= 1/100 (6.6 s). checkB leaves main0: exit 0, 83/83,
  10624 systems, 234996 lambdas, tiling (volume + pairwise disjoint) OK, 46 s CPU.
  => FIXED-SIDE SEMI-E1 NODE CERTIFICATE at delta*=0.03 VERIFIZIERT-EXAKT (both checkers).
- growth level g030 (G=27/100000, delta_k=3/100) running since 20:18 (logs/bbg_g030.log); inner boxes ~20 s each.
- NEXT: 'nodes' mode in both checkers for negative controls (explicit boxes), negctl harness, tamper tests.
- 20:35 written: code/negctl.py (N1 E1 box, N2 genuine minimisers 1.2g/0.5g, T3-type D02 box 30), code/tamper.py
  (TA-TJ), code/run_negchecks.sh; queue1 (run_queue1.sh, bg) waits for g030, then negctl -> tamper -> negchecks ->
  checkA/checkB level g030. tex/semi_e1.tex drafted (numbers via tex/numbers.tex, to be generated).
- 20:36 g030 DONE: 131 nodes, 106 leaves (10 inner, max inner fibre bound 0.0278 < 0.03), 357 s CPU.
  queue1 started 20:36 (negctl -> tamper -> negchecks -> checkA/B level g030).
## CPU used (cumulative, approx): 0.25 CPU-h
- 20:40 queue2 (bg, run_queue2.sh): growth levels g0275..g0100 (step 0.0025, G_k = 0.5 g_fit(delta_k+0.0025)) + checkA/B.
  queue3 (bg, run_queue3.sh): node side at D=1/20 (profile D05: hess 1/20, central05, bb05, checkers --profile D05).
  NOTE: checkA/checkB got a --profile switch (default D03 identical constants) at 20:38 while negchecks ran; final
  re-verification of all runs with the final checker versions is planned at the end (cheap).
- code/make_numbers.py (tex numbers), code/make_manifest.py written.

## LEAD NOTE 2026-09-26 20:42 CEST (queue2 incident)
- Your run_queue2.sh (waiting loop on queue1, PID 60443) was killed at about 20:39:45 by ANOTHER agent's pattern-based pkill (g9-charge-bundles). This was an accident, not your doing.
- No computation was lost: queue1 (60443) and queue3 (67704) kept running.
- The lead RELAUNCHED your unchanged script at 20:42 (`nohup ./run_queue2.sh >> ../logs/queue2.log`). It waits for queue1 as before.
- Do NOT start a second copy. Check with `pgrep -fl run_queue2.sh` if in doubt.
- 20:51 INCIDENT (self-reported): run_queue3.sh waited on a PID obtained by `pgrep -f run_queue2.sh` that belonged to
  another agent's short-lived process, so queue3 started at 20:39:57 concurrently with queue1 (two heavy processes of
  mine for ~11 min). Killed at 20:51 (bb05 main05 at ~60 nodes; resumable from its journal). Already finished in that
  window: hess_bounds_1_20.json, central05 (float worst fibre bound 0.009208), checkA/checkB central05.
  Fix: later queues wait on sentinel lines in MY log files, never on pgrep PIDs.
