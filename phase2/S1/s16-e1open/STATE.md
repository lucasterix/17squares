# STATE p2-s16-e1open (E1 open-type word theorem; analogue of S4.2 for E1)

Start: 2026-09-26 20:01:11 CEST. Wall-clock budget 600 min -> hard deadline 2026-09-27 06:01.
75% mark (stop launching new computations): 2026-09-27 03:31. CPU cap 15 CPU-h. Heavy runs under nice -n 5, 1 thread.

## Done
- 20:01 created dir; read GLOBALPROGRAMM, PLAN 0a/S1/S4, G1 report, S4.1 RESULT, S4.2 STATE/tex/code (template),
  pocket_theorem_v2 (type def, Thm main/nontight, scope), S1.5 window RESULT, s1-scout (chart), s12b (chart distance def).

## Design (20:25)
- E1 word = 16 squares (all but rattler 9), 19 links from work/probe-local-e1/contacts.json (5 bb, 3 ff, 7 bf, 4 pocket
  links of S7), forcing cells (octagon lemma, disjunctive), word LP in positions for fixed angles (phi7 = parameter).
- Tree coords: hub theta = phi8; block rel. angles across 3|8, 8|0, 3|13, 8|4, 0|5; frame tilts; phi7.

## CPU used
- 0

## Next step
- code/word.py (float word LP, HiGHS), check G(E1 angles) = U, cell margins at E1.

## 20:30 update (FLOAT scouting results)
- code/word.py (16 squares, 19 links, cells, V parts separated, merged pp rows n_m.Delta >= cos r/cos(r/2)),
  code/flp.py (HiGHS), code/rig.py (arb node test: slope form smooth part + direct V enclosure + slack penalty),
  code/bb.py (B&B driver, cert trees as in S4.2).
- FLOAT: word LP at E1 angles = U (all 256 branches, diff 0); E1 feasible; cell margins at E1: min 0.0558 (x36, x315),
  0.0707 (p87) = s12b's 3 alternative lines; others >= 0.13.
- FLOAT common angles: pocket side min_phi7 G-U = 0.105/rad*(th0-th) near th0 (0.001826 at -1 deg, 0.0113 at -5);
  chain side G-U = f-U; phi7 profile at th0: phi7- 0.30/rad, phi7+ 0.016/rad (soft mode, = t7+ modulus).
- FLOAT exact-LP per-direction rates: deviations mostly GAIN (V-kinks), losses <= 0.08/rad; at (th0, phi7+1.72) sum of
  losses 3e-4/rad. Relaxed (V dropped) rates: r313 Lambda 0.06-0.17/rad, r48 0.29 at phi7-, chain side r38/r80 ~0.35.
- boxmin heuristic at (th0, phi7^0+1.72 deg): w=0.1 deg min G-U 5.72e-4 vs centre 6.21e-4 (w=0.3: 6.16e-4).
- rig node test: 5 ms (full, n=33), 1 ms (chain); float LP 18 ms. Degenerate zero-dual rows (1,8,4-links) give
  penalty ~6e-3 on boxes straddling d11/d16/r05 = 0 -> B&B must split those.
- CPU so far ~0.1 h. Load avg 37 on 10 cores (my jobs get ~30% CPU).

## 20:55 update
- Sub-model bases (support squares of the float dual; relaxation) cut penalties from degenerate zero-dual rows.
- pb link (8->7) now with |sin a| V part (a = phi8 - phi7 of either sign).
- Type restriction: phi8 - phi7 >= 5 deg (near-parallel 7|8 is a different contact structure; B&B degenerates there).
- far_chain [52,80]: 28 roots, 34 nodes, 0 fail; checker/check_e1 (C++, own rows from defs, S4.2 interval core)
  VERIFIED (238 node certs, exit 0).  far_pocket (th-cells 35..47, phi7 in [30.5, min(42.75,t-4)]) running.
- checker: checker-side subdivision (weighted th/p7) for wide boxes; beta < 0.9 in the Krawczyk solve.
- Plan: stage 1 handover box (SEMI-E1): N0a = [3123/64, 3235/64] x [1121/32, 1223/32] deg (th0-1.398..th0+0.352,
  phi7^0-1.593..+1.595); stage 2 (LOCAL-E1, radius 1/100): N0b = [1595/32, 3235/64] x [2309/64, 2379/64].
