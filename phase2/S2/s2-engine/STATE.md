# STATE p2-s2-engine (S2.1 engine + estimator validation)
Start: 2026-09-26 13:00:51 CEST. Wall budget 180 min (stop new computations ~15:15, deliver by ~15:55). CPU cap 6 CPU-h.

## Done
- 13:10 read PLAN.md v2, HANDOFF; located profile data.
- 13:15 engine.py written (Profile, Engine: FBBT box + HiGHS LP, fail-first, propagation, symmetry S1-S3,
  dfs(store), dive, verify_packing, polish_L, profile_optimum). Per-node ~0.2-0.5 ms (FLOAT, see timing).
- 13:20 profiles.py -> profiles.json: E1, Burns, cross, S007, T4 (4 large tilts, optional), Trump11;
  anchors (LP polish from catalogue configs) reproduce catalogue L to <1e-14 (FLOAT).
- 13:22 validation batch launched (validate.py all -> results/<case>.json, trees/<case>.npz, logs/validate_all.log).
  First 11 cases done (trees 12..11170 nodes); live-vs-stored replay 0 mismatches; controls all find verified packings.

## Key numbers (FLOAT)
- anchors: E1 4.675530093604549, Burns 4.677648294965133, cross 4.707106781186546, S007 4.68168951856181,
  T4 4.7285812997054375, Trump11 3.877083590022815.

## Next
- wait for n7/n8 trees; timing n=11/n=17 (timing.py); design (b)-(e); CPU estimate.

## CPU used (heavy runs)
- scratch probes (t3 profile optima): ~5 min CPU.

## LEAD NOTE 2026-09-26 15:12 CEST (restart after interruption)
Written by the lead (orchestrating session) because the task prompt must stay unchanged for the workflow resume.
- Your first attempt was killed at 13:51 by the session limit of the orchestrating session, not by your work. You are the RESTARTED attempt (rule 4): continue from this file, do not redo finished work.
- Wall clock: you worked 13:00-13:51 (51 min). Remaining wall-clock budget = 129 min from your new start (run date). Stop launching new computations 84 min after your new start (75% of the 180-min total). CPU cap 6 CPU-h is cumulative.
- ORPHANED JOB STILL RUNNING (it is your one heavy process): ./run_batch2.sh (PID 83332, started 13:49:46) -> validate.py on the cases.VIOL list (PID 83338), then bigval.py n8fix; log logs/batch2.log. Do not start a second heavy process while it runs (or stop it deliberately and record why).
- New outputs since the kill: results/n8_rand_e2_v.json (node cap 1.5e6 reached, complete=False), results/n8_4x0_4x45_e3_v.json. batch2.log reports "!! packing found below/at L" for n8_4x0_4x45_e3_v (n=8 test profile: its side is probably above that profile's true optimum; check before using that tree).
- Your last actions before the kill: test suite T1, T2 PASS; T3 (Knuth unbiasedness on synthetic trees) first FAILED, after the fix T3a PASS (exact path-enumeration mean == tree size); the sampling test with exact standard errors showed one case at dev/se = -3.50 (mean ratio 0.99471); you were cross-checking the sampler RNG (numba vs numpy, dev/se within +-1.6 for the seeds tried). Resolve this before adopting the estimator.

## RESTART 2 (this attempt) started 15:10:42 CEST
- Budget from restart: deliver by 17:19; stop launching computations at 16:34.
- 15:13 killed orphaned batch2 (run_batch2.sh PID 83332, validate.py PID 83338) while it ran the negative control
  of n8_rand_e3_v at s+1e-3: that control is a deterministic duplicate (same L, same engine, cold-start LP) of the
  n8_rand_e2_v control that already failed to find a packing within 1.5e6 nodes. The n8_rand_e3_v tree itself was
  incomplete (1.5e6 cap) and is useless for validation. n10 cases and bigval n8fix had not started.
- CPU so far: batch1 validate_all 708 s user; timing.py ~40 s; batch2 1372 s (22:52); scratch ~6 min. Total ~0.7 CPU-h.
- 15:15 batch3.py launched (logs/batch3.log; one process): timing (viol rule), n10 e2, n8 optimum fixes + trees, n10 e3, ff trees.
- 15:17 T3b resolved (scratch/zscore.py, zscore2.py): 1200 fresh-seed z-scores mean 0.06 sd 1.045; 40 fresh 10-batch
  combined z mean -0.10 sd 0.92; the failing T3b config (seeds 12+7919r) had 10/10 negative batches (p~1e-3).
  Estimator unbiased (FLOAT); seeding switched to SeedSequence (estimator.batch_seeds). exact_moments() added
  (bottom-up E[X], E[X^2]); E[X]==T checked on every tree.
- 15:19 revalidate.py (final estimator code, R=40, equal-budget SS) on 26 trees: Knuth N=1e4 median ratio 0.929..1.008.
- 15:20 timing viol rule: n11 Trump 0.465 ms/node (4.3 LP/node), n17 E1 0.51-0.52 ms/node (4.2 LP/node); ff rule
  n11 0.40, n17 E1 0.37 ms/node (3.65 LP/node); lp-box 4.2-7.2 ms/node (50-79 LP/node).  (FLOAT, CPU time)
- 15:22 n10_8x0_2x45_e2_v: 834598 nodes complete, no packing (s10 exact), replay 0 mismatches, relvar 2415;
  control at s10+1e-3 found verified packing (137375 nodes).
- 15:21 test T7 (variant interfaces b,c,d,e) added: PASS.
- 15:24 n8_4x0_4x45 optimum corrected: s = 3.414213562373095 (= 2+sqrt2 to 1e-15; final DFS at s-1e-6 complete, 55249 nodes).
  Trees e2_v 55315, e3_v 55313 nodes complete; control ok.  n8_5x0_3x20 optimum s = 3.2288031784966913 (final
  DFS complete 40399 nodes); trees e2_v/e3_v complete; control ok.  (all FLOAT)
- 15:34 n10_8x0_2x45_e3_v 816798 nodes complete, control ok.  15:37 n8_5x0_3x20fix_e2 (default ff) 298991 complete.
- 15:47 n8_4x0_4x45fix_e2 (default ff) incomplete at 1559778 nodes (420 s cap); batch3 killed 15:50 in its control
  (non-essential); result JSON written by hand.  batch3 CPU 1323 s.
- 15:50 batch4 launched (livecheck R=3, revalidate, tests, tables) -> logs/batch4.log
- CPU total so far ~1.08 CPU-h (validate_all 708 s, timing 40 s, batch2 1361 s, batch3 1323 s, scratch ~460 s).
- 16:02 batch4 done: livecheck (373 s CPU; live N=1e4 ratios n10 0.938/1.069/0.791, n8 0.989/1.081/0.976,
  n7 0.966/0.943/1.012, n6 0.919/0.898/0.951), revalidate (97 s; 33 trees; Knuth N=1e4 median [0.892,1.036],
  q10>=0.713, q90<=1.365, min 0.577, max 2.227; SS median [0.900,1.030]), tests ALL PASS (exit 0).
- 16:10 RESULT.md assembled (RESULT_template.md + result_text.json + generated tables; assemble_result.py).

## FINAL (16:10)
- Adopted: Knuth, N=1e4, rule failfirst_viol; R=5 at binding L; Markov lower bound for No-Go (Lemma 2b, BEWIESEN);
  Go only inside the calibrated regime (max dive share <=0.10, sample relvar/N <=0.03, max/min<=3, estimate<=0.7e10).
- Timing (CPU ms/node): n11 Trump 0.40 ff / 0.47 viol; n17 E1 0.37 ff / 0.51 viol (U-0.002).
- Wave-1 CPU: 5.8 CPU-h (2 L, R=5), 1.2 (R=1), 7.0 (plan 4 L).
- CPU used total ~1.25 CPU-h of 6.
- Open: variant data builders (b),(d); (c) anchoring; live SS; validation only up to 8.3e5 nodes / relvar 2.4e3.
- 16:06 overhead.py: measured per-dive closure overheads at n=17 (E1, U-0.002, viol): b 1.30 (worst-case dummy),
  c 1.08 (r=0.05), d 7.25 -> FIXED ChargeTable.box_min (sparse-table query, T7d2 vs brute force 0/2000 mismatches)
  -> d 1.39; e 1.18/node, 0.84/dive.  Wave-1 CPU (viol): 1.13 (2L,R=1) / 5.67 (2L,R=5) / 6.81 (plan 4L) CPU-h.
- 16:07 tests_final.log ALL PASS exit 0.  RESULT.md reassembled.  CPU total ~1.26 CPU-h.
