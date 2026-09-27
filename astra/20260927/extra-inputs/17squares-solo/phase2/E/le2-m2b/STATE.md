# STATE le2-m2b (M2 region B, open full-word certificate) -- started Sun Sep 27 15:44:39 CEST 2026
Wall-clock 480 min -> deadline 23:44; stop launching new computations at 21:44. CPU cap 8 CPU-h.

## Done (16:22)
- Read g4a RESULT/tex (plan, regionB), S4.2 tex/code/checker.
- code/m2g.py (PRIMARY geometry): full M2 word, 14 tree params (b, r5, r2, r3, d15, d14, d12, d11, d16, d9, d2, d1, a4, a7),
  rows W/S/B/T/N; frame containment uses om >= cos (kink-free); EXACT bisector lemma for the 6 near-parallel pairs:
  m.Delta >= cos(delta)/cos(delta/2) (no first-order loss); node-dependent rhobar (exact if delta sign-definite, else kappa).
  FLOAT check: reproduces L_M2 - U = 3.396338e-3 at M2 exactly.
- code/flp.py, code/rig.py (arb node test, S4.2 slope + weak duality, sub-word option), code/bb.py (B&B), code/prod.py (roots).
- checker/check_m2b.cpp: independent C++ checker (own interval arithmetic, rows from names, exact int128 sign rule,
  hard-coded dyadic domain). End-to-end test: 1 root (w=1/16) primary 7 nodes -> checker VERIFIED 22 node certs.
- FLOAT findings: pocket window +-18: min over (a4,a7) of full-word LP at hub 39.5 = U+3.32e-3 (da4=+3, da7=+18);
  at b* U+3.17e-2. TRUE window loss (0.1 deg) at the critical corner ~2.2e-3 (r5 5.8e-4, r3 4.8e-4, d2 4.8e-4, d9 4e-4,
  r2 2e-4): centre U+4.06e-3 -> worst vertex U+1.83e-3.
- Certificate cost at critical small box (hub [39.45,39.5], da4 [3,3.3], da7 [17.7,18], branch 1): w=0.02: 37 nodes;
  w=0.05: 541 nodes; w=0.1: >6000 nodes (killed). Cause: degenerate chain basis (dual support 11 rows / 16 vars),
  fixed-basis duals of completion rows go negative (-2.5e-3, TRUE, not interval blow-up) -> penalty 4e-2.

## Running
- runs/probe_corner.sh (corner cell 3x3x0.25 deg, all branches, w=1/50, 1/20; b* cell w=1/10) -> runs/probe_corner.log

## CPU used
~0.15 CPU-h (probes)

## Next step
choose window table W(s) + pocket windows from probe; launch production primary (nohup, nice); NCs for checker.

## LEAD NOTE 2026-09-27 ~16:50: usage limit expected soon
The session usage limit may stop all agents within the next hours. Your background jobs keep running; you do not.
- Keep STATE.md current after EVERY substantive step: done, key numbers with labels, files, CPU used, and the exact next step.
- Run every long computation with nohup, writing its PID to a pid file in your dir, logging to your dir and resuming from partial output. A restarted attempt must be able to pick it up without recomputing.
- Write a RESULT_draft.md now with the current state; update it as you go.
- Record your start time and remaining wall budget in STATE.md. A restart gets the remainder.

## Update 16:38
- Speedups: flp basis-status access (O(m^2) pybind copies) fixed, node test vectorised; ~22-25 ms/node now.
- Probes (full word, all 16 branches, w=0.1, pocket +-12 corner cells da7 in [9,12]): hub 38.25-38.5: 3681 nodes (80 s);
  36.5-36.75: 143 nodes; 34.25-34.5: 11 nodes; b* centre cell: 15 nodes. (+-18 corner at 39.25-39.5: w=1/50 4041 nodes.)
- h-word alone (S4.2 copy s42/, main mode, 4 of 128 orthants): Burns [50.75,51] = M2 [38.75,39], w=0.1: 309 nodes/root, 0 fail.
- PLAN (hybrid): F = full word, hub [33,38.5], pocket phi4 [-54,-30], phi7 [30.625,54.625] (+-12), adaptive dyadic windows
  3/32 -> 1/16 -> 1/32 -> 1/64 per root; H1 = h-word alone (S4.2 program + S4.2 checker, regBm domain), M2 hub [38.5,39.5]
  = Burns [50.5,51.5], w per slab (0.1 where possible). H1 also covers NON-pocket arrangements there.
- checker/check_m2b.cpp: per-root window >= hard-coded W(s) accepted; prints per-slab min window.

## Update 16:50
- F production running (runs/run_F.sh, nohup, nice; cert/F.jsonl; log runs/run_F.log); slab 21 [38.25,38.5] done: 64/64 cells,
  window 1/16 (3/32 failed at cap 1500 in column phi4 [-45,-42]), ~12k nodes incl. failed attempts, ~230 s.
- CHECKER on slab 21: VERIFIED 64/64 roots, 8861 node certs, min margin 8.1e-4 (after adding a SOUND fallback: a node
  certificate that the checker's Krawczyk solve cannot verify on the whole node box (beta>=1 on wide root boxes) is verified
  on a bisection partition of the box, depth<=8; 3 certs needed it).
- queue_after_F.sh waits for F, then runs H1a (Burns [50.5,51], w=1/10) and H1b (Burns [51,51.5], w=1/20) with s42/ copies.
- Bisector lemma Monte-Carlo test (runs/test_bisector.log): 200304 samples, min slack 3.3e-5 >= 0; NC (stronger claim
  m.Delta >= rho) violated 4338 times.
