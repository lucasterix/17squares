# STATE p2-s8-kleddamag (S8: independent re-check of Kleddamag v1.1.0, s17 > 232001/50000)

Start: 2026-09-26 15:36:02 CEST. Wall budget 180 min -> hard end 18:36; stop launching new computations at 17:51.
CPU cap 3 CPU-h. Machine load avg ~26-33 on 10 cores at start.

Data: Kleddamag v1.1.0 (MIT, Copyright (c) 2026 Kleddamag and contributors; commit 13821dd), copied read-only
into data/ (certificate.json SHA-256 5f4f0988...8dda verified). Their code is NOT executed/imported/copied;
their .py was READ for data-format conventions only (site indexing = sorted D4 images per point orbit in order;
winning_masks = bitmasks over image positions, threshold ignored for mask rules; receipts 'cells' = sum over
slabs of cover length).

## Done
- (setup) dirs, copies, hashes.

## Key numbers (labelled)
- M = 16978369232 = budget_units (path A and path B independently; D4 closure + win-intersections both paths). [VERIFIZIERT-EXAKT: two own code paths + neg controls pending]
- Path A all 2048 intervals: Gamma = 998727933 at interval 1207, 17*Gamma - M = 5629; minima AND cell counts match
  authors' Python receipt 2048/2048, Node receipts 2048/2048, publication replay 2048/2048. CPU 425 s, wall 623 s.
- Geometry (both paths): chain 0 -> 207107/500000, b^2+2b-1 = 309449/250000000000 > 0; all t midpoints; all B =
  (A-1e-11)/gmax; min margin = 1/10^11; half-widths 0.0099-0.0116 deg; all |delta|<=pi/4 at ends.
- E1 control (T_U = 4675530093604551/10^15 >= U): 17 cores pairwise disjoint (exact SAT), all in envelope, all D4
  images equal charge, total 11358495095 <= M (ratio 0.669). Corner squares charge 0 at U (frozen weights).
- charge_engine tests pass (out/test_charge_engine.json).

## CPU used
- path A buggy run ~200 s, path A full 425 s, tests ~60 s  => ~0.2 CPU-h so far

## Next
- chain (run_chain.sh, logs/chain.log): controls -> e1 -> pathB 64 -> tscan U, U-0.002, 4.65 -> probe U -> tscan 4.66, 4.67, 4.645

## Log
- 15:47 path A full run #1 launched; 16:00 found (via path B + receipts) a bug in MY sweep: nres (=1 polygon)
  was used as the query count, so only the first slab was queried; 42/674 minima too high, cells all matched.
  Buggy output archived: debug/pathA_full_T464002_BUGGY_nq.jsonl. Fixed in src/engine_a.py (nq = q_slab.shape[0]).
- 15:54 path A full run #2 launched (out/pathA_full_T464002.jsonl).
- Path B (src/pathb.py) works: intervals 0,1000,4,330 = 1000000031, 1000000032, 999983653, 999462713 (= receipts).
- Budget (path A, VERIFIZIERT pending path-B cross-check): M = 16978369232 = budget_units; 546 orbits, 4328 images,
  all 546 orbits exact single D4 orbits (536 of size 8, 10 of size 4); 240 winning-mask images pairwise intersecting.
- 16:05 negative controls (out/controls/controls_report.json): 10 tampered certs + 1 positive control; both
  verifiers (A: verify_a.py, B: pathb.py --static) exit 3 on all tampers, exit 0 on the original.
  Note: 'weight_plus1_consistent_budget' (budget_units updated) is ALSO rejected (declared minimum_units 998727602
  no longer satisfies 17*min > M+8); sensitivity: binding interval 1207 min +1 -> 998727934, surplus 5638 there.
  'declared_min_too_high' (min := Gamma+1) rejected by path-A sweep of interval 1207 (B static passes as designed).
- 16:05 E1 control in chain reproduced (out/e1_control.json).
- 16:06 path B on 64 intervals running (16 smallest: 1207 + 547..561; 48 random seed 20260926).
- 16:16 path B 64 intervals DONE (out/pathB_64.jsonl): 64/64 agree with path A (incl. 16 smallest: 1207 -> 998727933,
  547..561 -> 998797422); no zero-charge region; CPU 480 s. => Gamma = 998727933, surplus 5629: VERIFIZIERT-EXAKT
  in the sense of the task (own path A on all 2048 + own path B on 64 incl. 16 smallest, neg controls, exit codes).
- 16:17 T-scan started (U, U-0.002, 4.65, then probe at U, then 4.66, 4.67, 4.645); chain2 (path B +96) queued.
- CPU so far ~0.45 CPU-h.
- 16:35 T-scan (frozen weights, FLOAT-free exact integers): T=U (4675530093604551/10^15 >= U): Gamma_U = 0 (14 intervals
  near 0 deg have a zero-charge corner position), 0/2048 intervals reach M/17, median interval ratio 0.891.
  T=U-0.002: Gamma = 0, median 0.892. T=4.65 running (first 37 intervals: Gamma ratio 0.062).
  CPU: tscan U 456 s, U-0.002 456 s.
- 16:43 T=4.65 frozen: Gamma = 62306664 (ratio 0.0624, intervals 0-1, corner), 0/2048 intervals >= M/17, median 0.967.
- 16:44 probe at U (out/probe_U.jsonl; 8 intervals 0,10,21.6,30,36.62,39.63,39.8085,45 deg): pooled box-min/(M/17)
  medians k=4 0.902, k=8 0.946, k=16 1.0066 (58% of k=16 boxes > 1, max 1.391, min 0 at 0-deg corner);
  min over boxes == envelope min in 24/24 (exactness consistency). CPU 45 s.
- binding configuration (out/argmin_locations.json): interval 1207, theta 27.448 deg, centre ~(0.670, 1.427) at the
  left wall; 2nd: intervals 547-561 (~12.6 deg) interior centre ~(1.543, 1.548). At U: 0-deg corner charge 0.
- 16:55 T=4.66 frozen: Gamma 0 (5 zero intervals), median 0.935, max 0.9615; CPU 427 s.
- 17:10 T=4.67 frozen: Gamma 0 (11 zero intervals), median 0.909, max 0.936; CPU 439 s. T=4.645 running, then chain2.
- CPU so far ~1.0 CPU-h (pathA 425+~200 buggy, pathB 479, tscans 456+454+423+427+439, probe 45, misc ~250 s).
