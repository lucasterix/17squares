# STATE n2-cegar-arch
Start: 2026-09-27 10:24:50 CEST. Wall-clock 480 min -> deliver by 18:24; stop launching new computations at 16:24 (75%).
CPU cap 10 CPU-h. CPU used so far: 0.
## Done
- (nothing yet) reading programme docs
## Next
- read GLOBALPROGRAMM, PLAN 0a, G1_BERICHT, g8/g9/g10/g11 ingredients
## 10:55 literature done (WebSearch): empty hexagon 17,300 CPU-h / 312,418 cubes / 180 TB LRAT (cake_lpr on the fly), Lean-verified encoding ITP 2024; Pythagorean triples 800 cores x 2 days, ~200 TB DRAT (68 GB compressed); Keller 7 ~200 GB proofs, 40-machine cluster; Lean LRAT streaming 174 TB (arXiv 2607.00815); PBLean (VeriPB->Lean 4, arXiv 2602.08692); lean-smt (cvc5 proofs -> Lean).
## Design decision (prototype): free-angle relaxation = tiles (6x6-type, <=1 centre) x angle t-intervals (t=tan(theta/2), rational), pair disjuncts = 8 face-normal arcs covered by 2 endpoint + 2 chord half-planes with offset h_min=(1+omega_min)/2; container r_min; phase-1 LP (min sigma) gives Farkas y; nogood = support squares of the inner proof (conflict analysis), D4 images stored.
## 11:40 v1 test: inner disjunctive DFS exploded at coarse cells (32 chords/pair, no propagation) -> killed after ~5 CPU-min. Rewriting v2: merged arcs + K chords (t-width<=1/10), FBBT-guided fail-first, inner node limit -> UNKNOWN -> centre-box split, box-aware nogoods.
CPU used so far: ~0.1 h
## 12:50 v2 measured (n=5, L=2.717, 10 cubes, 200 CPU-s): 4491 cells, 3.5M inner LPs, 728 UNK; nogood reuse 1592 hits vs 655 new (1013 cross-cube). Diagnosis: (1) decoupled h_min gives O(w |omega'|) loss (FEAS for middle square at 25-30 deg with corners +-2 deg); (2) chord covers (4/arc) blow up inner DFS (1e3-1.6e4 nodes per INF cell).
Fix in progress (v3): 'tp' cover per owner arc: (Q + P sin(da) >= H) v (Q + P sin(db) >= H), valid if Bmax=max(P_hi sb, P_lo sa) < H (then Q>0); O(w^2) loss, 1-2 disjuncts; chord fallback. Codes recorded per pair in proof.
## 11:09 v3 (tangent-pair covers + snap concretize):
- n=5 L=2717/1000 (s+0.0099), optimal cube only: FOUND in 19.4 CPU-s, 2901 cells; packing verified EXACTLY (rational centres, margin 0.0029), angles 0,0,-45,0,0 [VERIFIZIERT-EXAKT for the witness].
- n=5 L=2657/1000 (s-0.0501): CLOSED, 314 CPU-s, 23 cubes (all 126 5-subsets of 3x3 mod D4), 25,027 cells, 4,108 nogoods, 8,417 nogood hits (1,232 cross-cube), 2.81M inner LPs, 467 UNK, maxdepth 21, min width 2.96 deg. FLOAT until checker passes. proof log proofs/n5_L2657.jsonl (118 MB).
- exact checker src/check_proof.py written (independent code path), running on it.
CPU used so far: ~0.25 h
## 11:14 EXACT CHECK PASSED: n=5, L=2657/1000: check_proof.py exit 0, 126 subsets / 23 cubes mod D4, 25,027 cells, 4,108 nogoods, 1,129,744 Farkas leaves exact, min margin 1.6e-6, 248 CPU-s. => s(5) > 2.657 VERIFIZIERT-EXAKT (modulo tex lemmas).
- started n=5 L=2687/1000 (eps 0.0201), gz log.
## 11:31
- n=5 L=2687/1000 (eps 0.0201): CLOSED 681 CPU-s, 46,263 cells, 23 cubes, 7,181 nogoods, 15,962 hits (2,258 cross), 5.46M LPs, max cube 27,789 cells (FLOAT until checked).
- Ladder T=4.645, charge layer: frozen Kleddamag bundle at 4.645 (M=16978369232, sha a085b351...), exact 6x6 tables (93 CPU-s): per-type all/(M/17): corner 1.00127, e1 1.0, e2 0.875, diag 1.00007, ring 0.934, centre 0.829 -> kills 0 of 1.15e9 geometric survivors (min sum 0.901 M). VERIFIZIERT-EXAKT? (path A only; table by g9 tables.py copy) -> label FLOAT-free exact path A.
- running: g9 lpopt copy (patched --T rational) at T=929/200, n=6, focus all.
CPU used so far: ~0.65 h
## 11:33 LP-optimised bundle at T=4.645 (g9 lpopt copy, focus all, 118 CPU-s; exact table 41 CPU-s): per-type corner 0.655, e1 0.875, e2 0.978, diag 1.080, ring 1.187, centre 1.355 (x M/17); kills 41.9% of the 1.15e9 geometric survivors (T_U histogram, superset by g8 monotonicity) -> 6.69e8 raw (~8.4e7 mod D4) cubes survive the orientation-unknown charge layer at 4.645 (exact path-A table; count exact given g8 histogram).
- running: exact checker on n5_L2687.
## 11:38 EXACT CHECK PASSED n=5 L=2687/1000: exit 0, 2,082,094 Farkas leaves, 7,181 nogoods, min margin 2.9e-7, 406 CPU-s. => s(5) > 2.687 VERIFIZIERT-EXAKT.
- started n=5 L=2697/1000 (eps 0.0101).
CPU used so far: ~0.95 h
## 11:56 n=5 L=2697/1000 (eps 0.0101): CLOSED 999 CPU-s, 57,209 cells, max cube 36,045, 8,526 nogoods, 20,090 hits (FLOAT until checked).
Scaling n=5 (FLOAT): eps .050/.020/.010 -> cells 25,027/46,263/57,209, CPU 314/681/999 s (cells ~ eps^-0.5).
- charge PB layer added (ChargeTable, sanity: 4x4 grid of 16 squares at T=4.645 sums to 0.9955 M <= M, ok).
- queue started (run_queue.sh, logs/queue.log): check n5_L2697, n17 pilots (E1 knuth, knuth+PB, dfs+PB), n6 L=3.01 control, n6 L=2.9 proof, n5 L=2.5 + tamper controls, n5 nolearn, check n6, Burns pilot.
CPU used so far: ~1.35 h
## 12:03 EXACT CHECK PASSED n=5 L=2697/1000: exit 0, 2,430,983 Farkas leaves, 8,526 nogoods, min margin 9.5e-7, ~490 CPU-s. => s(5) > 2.697 (eps 0.0101) VERIFIZIERT-EXAKT.
- queue: p17_E1_knuth running.
## 12:24 n=17 pilots (FLOAT): E1 cube (tiles of E1's 6x6 pattern) at T=4.645, Knuth dives (no learning):
- geometry only: 376 dives/600 s, leaf depth 29-55 (median 37), Knuth mean 7.6e14 cells, 41 ms per oracle call, 1923 UNK/14572 calls.
- + charge PB (LP-optimised 4.645 bundle): 400 dives, same depths (PB closed 0 cells: E1-basin cubes sum to 0.949 M at the root, 0.963-0.965 M at basin angles), Knuth mean 1.1e15.
- queue2 appended: 3 random charge-surviving cubes (knuth+PB 400 s each), E1 T-scan 4.55/4.60/4.665 (300 s each).
- sampler: random 17-subsets pass g8 min-sets 10.8% (g8 exact 13.4%), then PB 66.7% (exact histogram 58.1%).
CPU used so far: ~2.0 h
## 12:39 E1 cube DFS + learning + PB at 4.645 (900 s): 8,394 cells, 4,202 UNK -> box splits, maxdepth 113, closed volume 9.2e-12 -> naive extrapolation 9.1e14 cells / 9.8e13 CPU-s (FLOAT); nogoods of size 1-17 (many 12-16).
- n=6 L=3.01 control: FOUND in cube 0 at the root (6 axis squares, 2x3), exact check ok, margin 0.0025.
- running n6_L290 (proof, gz log).
## 12:57 n6 L=2.9 run killed after ~17 CPU-min (would exceed its 2400 s limit: ~2-6k cells and ~4-5 min per cube, 16 cubes); partial log kept as proofs/n6_L290_killed_partial.jsonl.gz (cube cells 2113/4767/5821/3175+). Re-queued as queue3 (7200 s limit) after queue2; check after.
## 13:00 n=5 L=5/2: CLOSED 22 CPU-s, 2,537 cells. Tamper controls on it: 9/9 tampers rejected (exit 1: zeroed Farkas, L enlarged to 2.717, dropped cell, moved split, wrong nogood, T11->T10 code, dropped cube, status, widened nogood), untouched exit 0 [VERIFIZIERT-EXAKT controls].
- running n5 nolearn L=2.657.
CPU used so far: ~2.6 h
## 13:12 LEARNING MEASURED (FLOAT, n=5):
- L=2.657 no learning: 25,151 cells / 248.5 CPU-s vs learning 25,027 cells / 313.8 CPU-s -> outer-loop nogood learning saves 0.5% of cells, 17% of oracle calls, costs CPU (Python matching).
- L=2.5 with generalisation (widen boxes/intervals to dyadic ancestors while still INF): 2,525 cells vs 2,537 (433 successful widenings, 1,567 extra oracle calls, CPU 42.7 vs 22 s).
- Structural reason: every split is caused by relaxed feasibility of the parent, so a nogood can never be widened above the split level of the square just split; widened nogoods only replace oracle calls at equal depth. => learning compresses the INNER disjunctive search (n1: cvc5 ~1000x vs S2 at n=11, fixed angles) but NOT the OUTER refinement over continuous angles (lambda_outer ~ 1.0).
## 13:15 Burns cube at 4.645 (knuth+PB, 600 s): 290 dives, leaf depth 24-63 (median 40), Knuth mean 6.5e16 (one depth-63 dive dominates), 52.7 ms/oracle call, PB closed 0.
- NOTE: queue.log 'exit' codes of queue 1/2 are bogus ($? overwritten by $(date)); fixed in queue3; the checker JSON 'fails':0 <=> exit 0 by code; queue3 re-runs the n5_L2697 check with proper rc capture.
- main queue done; queue2 (random cubes, T-scan) running; queue3 (n6 L=2.9, 7200 s; check; rc recheck) after.
CPU used so far: ~3.3 h
## 13:30 random surviving cube #0 at 4.645 (knuth+PB, 400 s): 142 dives, leaf depth 20-39 (median 21), Knuth mean 6.3e10, 112 ms/oracle call (40% UNK), PB closed 0. => even typical cubes need >= 2^20 cells (VERMUTUNG: disc-feasible cubes need >= ~1 angle split per square before the relaxation bites).
- NEW: src/pb_ladder.py = pure PB top layer (tiles x signed classes, g8 tile nogoods (5082 translates), class-count theorems, charge PB per bundle) as HiGHS MIP; test with the single 'all' 4.645 bundle: feasible (max ratio 0.9986; 3 solutions in 2.8 s).
- queue3 rewritten: 4 class-focused LP bundles at 4.645 + tables, pb_ladder with 5 bundles (enumerate 30), E1 knuth node_limit 20000, n6 L=14/5 (eps 0.2, 3600 s) + check, rc recheck n5_L2697.
## 13:40 more n=17 pilots (FLOAT, Knuth dives, charge PB on for rand cubes):
- rand1 cube: 110 dives, depth 22-40 (median 24), Knuth 3.4e10, 137 ms/call, PB closed 25 dives.
- rand4 cube (charge ratio 0.961): 150 dives, depth 23-47 (median 34), Knuth 1.0e13.
- E1 cube at T=4.55 (slack 0.126): 203 dives, depth 29-47 (median 36), Knuth 6.3e12 -> same min depth 29 as at 4.645: a slack-independent FLOOR (~2^29 cells) for near-optimal cubes; tail grows toward U (6.3e12 at 4.55 -> ~1e15 at 4.645).
## 13:50 T-scan E1 cube (Knuth, FLOAT): T 4.55/4.60/4.645/4.665 -> min depth 29/29/29/29, median 36/36/37/38, max 47/49/56/54, Knuth mean 6.3e12/3.0e13/(7.6e14,1.1e15)/7.0e14. Floor constant, tail grows slowly; Knuth means noisy (rare deep dives dominate).
- queue2 done; queue3 running (LP bundles c0..c3 at 4.645, then PB ladder MIP).
## 14:07 PB ladder at 4.645 (FLOAT): 4 class-focused LP bundles (c0..c3) + all: orientation-unknown kills 14-27% each; MIP with 5 bundles (signed 4 classes, tile nogoods, class counts): FEASIBLE; deepest survivor (min over survivors of max ratio) = 0.8596 M (pattern of 16 boundary-ring tiles, classes 4 c0 / 4 c2 / 9 c3). => counting+occupancy+classes with these bundles is 14% short at 4.645.
- NEW src/class_cegar.py: MIP master (tiles x signed classes + charges) + lazy geometric clauses from the free-angle oracle on 3x3 neighbourhoods and on all 17 squares. Smoke test 45 s: 41 iterations, 41 local clauses (sizes 2-5), no survivor yet.
- queue4: class_cegar 2400 s, n6 L=14/5 (3000 s) + check, rc recheck n5_L2697.
## 14:09 E1 cube at 4.645 with inner node budget 20000 (10x): 21 dives/305 s, depth 29-52 (median 39), UNK 12% (vs 13% at 2000), 355 ms/call -> tree depth is driven by the relaxation resolution (FEAS-splits), not by the inner budget: faster inner solvers (CDCL(T)) lower kappa, not C.
## 14:50 class-level CEGAR at 4.645 (2400 CPU-s, FLOAT): 1,933 master iterations; 1,857 refuted by local 3x3-neighbourhood clauses (sizes 2:8, 3:550, 4:833, 5:419, 6:47), 23 by full-oracle clauses (sizes 9-17), 53 survivors (all UNK at class resolution: full 17-square oracle hits node budget; charge ratios 0.97-0.999); MIP still feasible at the end (no convergence; ~1.2 s/iteration, 15,040 clause rows incl. D4 images).
- queue4: n6 L=14/5 running (limit 3000 s), then checks.
CPU used so far: ~4.0 h

## LEAD NOTE 2026-09-27: new proved constraints for the abstraction (from n3, VERIFIZIERT-EXAKT)
- CENTRAL-FAR(20 deg, 1/10; V), CENTRAL-FAR(10 deg, 1/10; V) and CENTRAL-FAR(45 deg, 1/20; V): no (near-axis) centre near the container centre.
- AOF-count(10 deg, 1/2; 7; V): at most 6 near-axis squares have all wall gaps >= 1/2.
- Files: phase2/N/n3-ringcore (RESULT.md, certificates).
- Add them to your constraint set next to FOUR-TILT, the class-count theorems A-G, g8's tile sets and caps, and the word windows. In your cost model, state how much each class of theorem prunes: far-field theorems versus endgame windows.
## 15:26 n=6 L=14/5 (eps 0.2): CLOSED 2,228 CPU-s, 16 cubes (84 subsets), 56,508 cells (21,168 angle + 7,078 box splits), 12,033 nogoods (sizes 2:73 3:324 4:816 5:1396 6:9424), 16,229 hits (10,097 cross-cube), 32.2M inner LPs, 11,153 UNK, maxdepth 24, median cube 3,671 cells (FLOAT until checked). Exact check running (queue4), then rc recheck n5, then queue5 (hinge bundle at 4.645 + 6-bundle minmax).
CPU used so far: ~4.9 h
## 15:48 EXACT CHECK PASSED n=6 L=14/5: exit 0 (proper rc capture), 84 subsets / 16 cubes, 56,508 cells, 12,033 nogoods, 6,698,297 Farkas leaves, min margin 2.1e-7 => s(6) > 2.8 VERIFIZIERT-EXAKT. n6 log: 280 atoms, median cube 3,671 cells.
- GLOBALPROGRAMM updated by lead: wave E uses the n2 interim floor (2^29) (le6-cluster-cuts: near-field lemmas as cuts in n2's oracle); window widening waits for n2's cost model; heavy processes under nice -n 10 -> reniced my queue.
## 15:57 rc recheck n5 L=2697/1000: exit 0 (proper capture), identical counts. queue5 (hinge bundle at 4.645 + 6-bundle minmax) and queue6 (closure-width diagnostic, E1 cube 4.645) running; no further launches after these (deadline 16:24).
CPU used so far: ~5.0 h (4.62 h in time files + ~0.35 h interactive)
## 16:05 Survivor-targeted bundle (hinge over the 400 lowest type vectors, 4.645): per type corner 0.999, e1 1.012, e2 1.024, diag 0.889, ring 0.897, centre 0.949; alone kills 0.02%, but with the 5 others the deepest PB survivor rises 0.8596 -> 0.9543 M (FLOAT MIP). => cutting-plane loop (MIP deepest survivor -> LP bundle -> repeat) is the promising SAT/PB route for the rung. queue7: second iteration (targets = type vectors of the 40 deepest 6-bundle survivors), launched before 16:24.
## 16:19 PB cutting-plane ladder at 4.645 (FLOAT): deepest survivor 0.8596 (5 bundles) -> 0.9543 (+hinge) -> 0.9693 (+hinge2 on the 40 deepest survivors, which share one type vector); with sub=3 finer classes still 0.9693 -> bundles, not classes, are the bottleneck; decelerating (+0.094, +0.015). hinge2 alone kills 47.0%.
- closure diagnostic (E1 cube 4.645, 80 dives, 154 s): at closure all squares at ~22 deg (median 21.6, q10-q90 21.6-23.4), median 2 box splits, refutation support median 4 squares -> floor is an artefact of per-cube one-square-at-a-time DFS; class-level master avoids it (gate G-S OFFEN).
- NO further launches (deadline 16:24). Writing RESULT.md, MANIFEST.
## 16:21 FINAL: all computations finished (last launch 16:17). RESULT.md, DESIGN.md, tex (n=5 and n=6 theorems) written; MANIFEST.json generated.
CPU used total: ~5.4 CPU-h (5.00 h in logs/*.time + ~0.4 h interactive) of cap 10.
Verdict: NO-GO per-cube CEGAR as global architecture (structural); GO certificate infrastructure; OFFEN: class-level master (G-S), PB cutting-plane ladder (G-P, 3.1% short at 4.645).
