# STATE g5-kkt-enum (KKT-enumeration architecture scout)

Start: 2026-09-26 18:39:49 CEST. Wall budget 480 min -> deliver by 02:39; stop launching computations at 00:39.
CPU cap 6 CPU-h. One heavy process at a time, threads = 1.

## Plan
1. n=17: stress solve of all 194 basins (basins_all.json) -> framework statistics, check necessary conditions.
2. Theory note (tex/kkt_frameworks.tex): KKT existence (MFCQ via dilation), balance, component/wall pairing,
   cut-vertex lemma, local 2-/3-force rules, independent-support (Maxwell) normal form, L constant on KKT components.
3. Small n (2..11): multistart KKT sampling, canonical framework hashes, accumulation + Chao1, min L vs s(n).
4. Combinatorial candidate counts for small k with pruning statistics.
5. Verdict.

## Done
- (nothing yet)

## CPU used
- 0.00 CPU-h

## Next step
- write src/frame.py (contacts, stress LP, framework invariants) and run on basins_all.json

## Update 18:57 (timestamp corrected)
- DONE n=17 basin census (src/run_basins.py, 92.9 s CPU) -> out/basins_frames.jsonl, out/basins_summary.json,
  out/basins_table_below_4p70.txt. FLOAT: all 194 KKT; 193/194 KKT for every vertex-vertex piece selection (B041 fails 4/16);
  n_stressed 7..17 (below 4.70: 11..17); rattlers 0..10; NO basin isostatic (dim_flex1=0 & dim_stress=0: 0/194);
  m-(3s+1) in [-6,16]; vertex stresses independent, m_v-(3s_v+1) in [-15,0]; min(Fx,Fy) >= 0.287;
  virtual work identity err <= 7e-12; 1 component each, 0 square cut vertices; 166/194 basins have a 2-contact square
  (552 such squares) -> '>=3 non-concurrent lines' is NOT necessary. distinct G1 frameworks 194/194 (G0 180).
- RUNNING sampling n=3..11 (src/run_sampling.sh, CPU caps per n, total <= 2.42 CPU-h), started 19:33.

## Update 19:15
- tex/kkt_frameworks.tex (+pdf) written: Lemma dil, Prop kkt (every selection), mech, global (balance, virtual work,
  components, connected vertex stresses), cut (attachment lemma), flow (wall-to-wall paths), local (2-/3-force, sliders),
  vertex (independent support m<=3s+1, square system), const (L constant on KKT components), rattler reduction, budget.
- comb_count.py: exact labelled untyped candidate counts k<=6 (conditions A conn, B deg>=2, C no cut vertex, D wall pairing,
  E Euler); comb_check.py independent brute force agrees for k<=4 (all 32 condition combos), negative control ok, exit 0.
  k=5: 60.5M -> 21.8M (ABCDE); k=6: 1.74e10 -> 8.69e9. Strongest single condition: D (wall pairing).
- hpsolve.py: vertex-stress square system + pins, Gauss-Newton in mpmath, PSLQ. Controls: s(5) -> 2L^2-8L+7 (deg 2);
  Burns B001 -> L^5-11L^4+41L^3-37L^2-81L+19 (deg 5). E1 test (expect deg 18) running (logs/hp_e1_test.log).
- CPU so far ~0.25 CPU-h (census 0.03, sampling running, tests).

## Update 19:25
- Load average ~40 on 10 cores (each process ~60% of a core). Sampling driver replaced: run_sampling2.sh with caps
  n6 400, n7 400, n8 450, n9 500, n10 700, n11 800 CPU-s (n3 60, n4 150, n5 900 done/finishing). Old driver killed.
- queue2 (degree survey: neg controls, small cap 15/n, n17 lowest 16 basins) waits for ALLDONE.
- E1 degree control: PSLQ at 420 digits -> degree 18, coefficients identical to e1_exact.json P_L (60 s CPU).
- Note compiled clean (tex/kkt_frameworks.pdf), + Lemma uniform descent (KKT exclusion) and remark on its limits.
- n=5 partial: s(5) hit 110x, nothing below s(5); 95 distinct G1 frameworks in 3072 KKT samples.

## Update 19:32
- n=5 sampling done (6506 runs, 900 CPU-s): s(5) hit 206x, nothing below, 17 L-levels, 118 G1 frameworks (Chao1 255).
- exact_s5.py (sympy, own row formulas): s(5) packing is KKT with stress mu=sqrt2/4 (4 pair rows), nu=1/8 (16 wall rows);
  central square's 4 lines concurrent; negative control L=27/10 rejected; exit 0 (logs/exact_s5.log).
- comb pruning (labelled untyped candidates, all 5 proven conditions): pass fraction 0.22 (k=4), 0.36 (k=5), 0.50 (k=6);
  strongest single condition D (wall pairing; marginal factor 2.4/1.7/1.4); others ~1.0-1.05. Unlabelled est.
  ~470 / 2.3e4 / 1.5e6.
- n=6..11 sampling running (driver2), queue2 waiting.

## Update 20:05 -- BUG FOUND AND FIXED (contact grouping)
- frame.py v1 grouped rows into contacts by round(normal angle mod pi, 5): for near-axis squares the angle flips between
  ~0 and ~pi under 1e-13 noise, so edge-edge contacts were split into two VE contacts. Stress-level numbers (kkt, supports,
  ranks, flex/stress dims, F, virtual work, components, cut vertices, partner degrees, parallel-force and concurrency
  counts) were NOT affected; contact types, contacts per square (sq_two_contacts, ncontact_hist) and the G0/G1/G2
  hashes WERE affected (hash recompute under 1e-13 noise: 85/150 G1 mismatches at n=7).
- Fix: group rows of a pair by parallel normals (|cross| < 1e-6); vv pieces by oriented direction; norm_angle boundary
  tolerance 1e-8. After fix: 0/120 mismatches for G0/G1/G2 under 1e-13 noise (n=7). Old file kept as src/frame_v1_buggy_grouping.py.
- queue4 (waits for ALLDONE): rehash n=3..8 samples (old files -> *_v1buggy.jsonl), re-run n=17 basin census and
  C-catalogue census, then degree survey, then n=12,13 sampling. n>=9 sampling already uses the fixed frame.py.
- C catalogue (459 entries now) census v1: all KKT; 425 raw graphs vs 207 G1 frameworks (to be re-run with fix).

## LEAD NOTE 2026-09-26 20:44 CEST (queue2 incident)
- Your src/run_queue2.sh (the degree survey, waiting for ALLDONE) was killed at about 20:39:45 by ANOTHER agent's pattern-based pkill (g9-charge-bundles). This was an accident.
- The lead did NOT relaunch it: your queue4 (PID 57240, alive) runs the degree survey according to your own STATE, and a relaunch would duplicate it.
- If queue2 contained items that queue4 lacks (negative controls, small cap 15/n, the lowest 16 n17 basins), add them to queue4's successor yourself.
