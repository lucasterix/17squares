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
## 20:55 progress
- 11 node certificates (PAR v1) exported + independent checker exit 0 for all (certs/export_main.json): Burns(0.05,0.003) U+7.8e-4, Burns(0.01,0.01) U+8.5e-4, L3(0.03,0.01) U+8e-6, M2(0.03,0.01) U+4.0e-4, M2(0.01,0.02) U+4.8e-5, Cantrell(0.05,0.01) U+1.8e-4, S007(0.05,0.01) U+5.1e-4, Cross(0.05,0.05) U+1.76e-3, F45(0.05,0.02) U+4.1e-4, L4701(0.05,0.03) U+4.2e-5, L4683b(0.03,0.02) U+2.6e-4
- CORNER2: tree R=0.8729 (93415 recs) re-proved by check2/check_corner2.py (mpmath.iv) exit 0; R=0.87292 tree built (215043 recs), check running
- rho2 float = 0.8729246069128608 (axis square on bottom wall gap 0.8729 + square at 17.05 deg on left wall); CORNER2 not tight at E1/Burns (slack >= 0.127)
- stressed squares (data/stressed.json): fixed-angle stress uses 8-12 squares; dropping unstressed squares keeps L3/M2/Cantrell/S007 windows, but not Burns
- PAR2 (improved parallel lemma) implemented in primary + checker; queue1 runs scan1_par2 + positional radius scan
- tex/local_tables.tex drafted (library T1-T8 with proofs); results tables to be generated (gen_tables.py)
- CPU so far ~0.5 h

## LEAD NOTE 2026-09-26 23:00 CEST (restart after the usage limit at about 21:05 and the internet outage 21:50-22:50)
- Your last attempt was killed at about 21:05 by the account usage limit, not by your work. You are the RESTARTED attempt: continue from this file.
- Remaining wall-clock budget: 425 min from your new start (run date). Stop new computations at 75 % of it. CPU caps are cumulative.
- Your background jobs may STILL BE RUNNING (nohup). Check your pid files and `ps` before launching anything. Never start a duplicate. Kill only explicit PIDs of your own jobs, never by pattern.
- News since your last attempt:
  - S4.2 PROVED the Burns open type (window 0.1 deg; /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s42-burns).
  - g1 verdict: the chain bound is not a standalone global node bound; it is useful inside separation-type nodes (/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/RESULT.md).
  - Reviews accepted the chain lemma and the window/pocket theorem (/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R).
- Token economy: short outputs, no full-file dumps.

## RESTART 2026-09-26 22:57 CEST (attempt 2)
- new budget: 425 min from 22:57 -> deliver by 06:02; stop new computations at 04:16.
- found: no jobs running; queue1 (scan1_par2, scan_rpos) and queue2 (window_bnb Burns W=1/50 complete, L3 W=1/50 complete, Burns W=1/30 incomplete) done.
- chk_corner2_R087292 exit 0 (215043 recs) -> CORNER2 at 0.87292 now two-code-path.
## 23:15 progress (attempt 2)
- scan3 (large r, PAR2, w<=3e-3) done: logs/scan3_large_r.jsonl. Plain node LP certifies Burns up to r=0.25 (w=5e-4), L3 r=0.25 (w<=1e-3), M2 r=0.15 (w<=2e-3), Cantrell r=0.1 (w<=3e-3), S007 r=0.25 (w<=3e-3); branching explodes (cap 400) at r>=0.15-0.2 for M2/Cantrell. E1 loss ~ 8.4 w r confirmed at large r (FLOAT).
- NEW: Lemma TIGHT (OBBT under target cut L<=T): src/tighten.py (primary), check2/check_chain.py (checker; check_node.py generalised to rx,ry + objective). assemble.Node now has per-coordinate rx, ry.
- first chain certificate: Burns r=0.05 w=0.01 (plain bound U-2.4e-3, NOT certified) -> 2 tightening rounds -> closed (Farkas), 9 s; independent checker exit 0 (certs/chain_Burns_r1_20_w1_100.json).
## 23:22 progress
- asymmetric angle ranges e_i in [elo_i, ehi_i] implemented in primary (assemble.py: FORCE, WALL, PAIR-LIN, PAR2) and checker
  (check_node.py); exact regression: symmetric boxes give bit-identical bounds (4 cases), all 12 old node certs still exit 0,
  node negctl 10/10. tighten.py now keeps references and tightens [elo,ehi] asymmetrically.
- chain certs (VERIFIZIERT-EXAKT, checker exit 0, chain negctl 10/10 on both): Burns r=0.05 w=0.01 (symm, 2 steps),
  Burns r=0.05 w=0.02 (asym, 4 steps; plain bound U-7.4e-3).
- symmetric-code grid (logs/grid_chain_near_symm.*; 26 certs in certs/chain_symm, NOT re-checked yet).
- RUNNING queue5 (pid in logs/queue5.pid): grid2 near + far (asym), then e1_tests a (localisation), b (annulus). certs -> certs/chain2, certs/annulus_*.
- CPU so far ~1.0 h (estimate).
## 23:40 progress
- pair choices + pair splits: node_bound_tree/tighten_round/chain_certify take choices; window_chain.py = branch-and-reduce tree
  (chain at every node; split on the final tree's root pair (pair split) else on the most sensitive angle (rational midpoint)).
  check_chain.py verifies split trees recursively (pair split coverage via interval FORCE on the split box; angle split = exact partition).
- Burns r=0.1 w=0.01: chain alone fails (bound U-4.1e-3, tree complete 143 LPs, not capped) -> window tree with 1 pair split (4,5): closed, 3 chains, 27 s; checker exit 0; tree negctl 4/4.
## 23:50 KEY RESULT (E1-type data)
- e1_tests a (FLOAT): tightening under L<=U_hi on E1 boxes converges: loss 4.5e-3 -> 1.9e-6 (r=0.05,w=0.01, 8 rounds), 1.1e-3 -> 1.4e-10 (r=w=0.01);
  tightened box = E1 degeneracy structure (sq 2 slides x, sliders 4,13, rattler 9 free; all others < 1e-4). w=1/30: no tightening (stalls, loss 0.0117).
- e1_tests b: all 60 annulus boxes (sq7 or tilted block rotated by d in {0.01..0.1}, others +-0.005/0.01, pos +-0.01/0.03) CLOSED by chains (0-4 rounds, 112 s total).
- LOCALISATION CERT (VERIFIZIERT-EXAKT: primary e1_localise.py, checker check_chain.py 'localised' with own mpmath.iv E1 evaluation, exit 0, negctl 6/6):
  box E1 +-0.05 (all 17 centres), +-0.01 rad (all 17 angles) --6 tightening steps--> core deviation <= 0.00541 < 1/100.
  With LOCAL-E1 Thm A (S3): no packing in that box has L < U. cert: certs/chain2/localise_E1_r1_20_w1_100_w91_100_r91_20.json
- next: E1 window trees (angle/pair splits + localisation leaves) toward SEMI-E1 radius 0.03 (src/e1_window.py).
## 23:55 E1 WINDOW (restricted SEMI-E1) certified
- src/e1_window.py: tree of tightening chains with localisation leaves (core dev < 1/100 -> LOCAL-E1 Thm A), pair/angle splits.
- E1 window r=0.03 (all 17 centres), w=0.03 rad (all 17 angles): 7 chains, 3 pair splits ((6,9),(12,16)x2), 4 localised leaves (core dev <= 0.0049), 92 s.
  checker exit 0 (certs/chain2/e1window_r3_100_w3_100_w93_100.json, 8 MB); negctl tree 4/4 + leaf 2/2.
  => with LOCAL-E1 Thm A: no packing with L<U has all 17 squares within 0.03 (pos, sup) and 0.03 rad of E1's poses (E1 labelling).
  (restriction vs SEMI-E1: non-core squares 2,4,9,13 are also confined to +-0.03.)
- E1 window r=0.03 w=0.02: localised at the root (10 rounds, 17 s).
- RUNNING (bg, pid logs/e1win.pid): E1 window r=0.05 w=0.05 budget 150. queue6 child PAUSED (SIGSTOP, pid in logs/queue6.paused_child).
- 00:12 E1 window r=w=0.05: OPEN after budget 151 chains (55 closed, 17 localised, depth 18, 1050 s). running: r=w=0.03 core, non-core r_nc=0.1 w_nc=0.1, rattler w9=0.3 (budget 100)
- 00:26 relaxed E1 window (core 0.03/0.03, non-core r 0.1 w 0.1, rattler w9 0.3): OK 58 chains (22 closed, 8 localised), 364 s; checker ok (30 leaves). running: rattler full period in two halves [-0.7854,0],[0,0.7854]
## 00:35 rattler free
- E1 window core r=w=0.03, non-core 2,4,13: r=0.1 w=0.1; rattler 9: r=0.1 and FULL angle period in two halves:
  [-0.7854,0]: ok 45 chains (18 closed, 5 localised) 310 s; [0,0.7854]: ok 47 chains (18 closed, 6 localised) 328 s.
  certs certs/chain2/e1window_r3_100_w3_100_w93_100_e9_*_nc1_10_1_10.json (to be checked by verify_all).
- queue6b running (pid logs/queue6b.pid): E1 window r=w=0.04 (budget 150) -> accuracy (5 near-miss boxes) -> near-miss window trees -> verify_all.
- CPU so far ~2.3 h (estimate; queues single-thread).
## 00:50 SLOT test (single free square vs core box 0.03): FAILS at r_s=0.1
- src/slot.py (primary, not finished): exclusion of the free square's pose cells by FORCE ('empty' pair) or node LP with nearby core squares.
- axis angle piece: cells at x in [0.60,0.67], y in [0.50,0.53], angle 0..0.034 are NOT excluded: square 2 can slide > 0.1 in +x
  (the bottom-left pocket is shared with the rattler 9). => SLOT needs a joint pocket treatment of {2,9}; not done (time). killed.
- queue6b resumed.
- 01:06 E1 window r=w=0.04: OPEN after 151 chains (53 closed, 20 localised, depth 11), 1872 s. Cost curve: w=0.02 1 chain, 0.03 7, 0.04 >151, 0.05 >151.
- 01:10 accuracy (chain LB by bisection; loss = Lref - LB): E1 (0.01,0.01) <8.8e-6, (0.05,0.01) <3.5e-5, (0.05,0.02) <7.5e-5 (bisection-limited);
  Burns (0.05,0.01) <5.8e-4, (0.05,0.02) in [6.3e-4,1.27e-3]; L3 (0.05,0.01) in [7.2e-5,1.45e-4]; M2 (0.05,0.01) in [5.8e-4,1.15e-3]; Cantrell (0.05,0.02) in [1.27e-3,1.41e-3].
- 01:17 near-miss window trees (budget 20): L3 r=0.05 W=0.05 OK (21 chains, 117 s); Burns r=0.05 W=0.05 open (25 chains); M2 r=0.1 W=0.02 open (22 chains).
- queue6b now in verify_all; queue7 (pid logs/queue7.pid) waits: E1 windows with non-core r_nc=0.3 w_nc=0.1, rattler halves, then verify_all.
- 01:38 verify_all: 177 certificates, all exit 0 (node 12, chain_symm 26, chain2 chains 71, windows 2, E1 windows 5, localise 1, annulus 60); 1232 s.
- CPU logged 2.59 h + ~1.0 h unlogged (corner2, negctl, diagnostics, slot test) = ~3.6 CPU-h at 01:38.
- 01:55 pocket-size E1 windows (non-core r_nc=0.3, w_nc=0.1, rattler halves): both OPEN at budget (150/151 chains, 69 closed, 0 localised, depth 22/36). queue7 done.
- checkers: root-choices guard added to check_chain.py/check_node.py (negctl: injected root choice -> exit 1); all 177 root certs have empty choices.
- next: final tables/tex/MANIFEST/RESULT.
- 02:00 pocket scan (diag/pocket_scan.py, single free square vs core box 0.03, |angle|<=0.1, cells 0.02; exclusions rigorous but primary-only):
  survivors (over-approx of feasible centres): bottom strip y<=0.55, x in [0.48,2.22] plus region x in [1.44,2.24], y in [0.55,1.03].
  => the free region of the non-core squares 2, 9 (and 13 above-right) is CONNECTED relative to the core: slot lemma must treat 2, 9, 13 jointly.
## 02:07 FINAL
- deliverables: tex/local_tables.pdf (18 pp.), RESULT.md, MANIFEST.json (next), 177 verified certificates.
- CPU total ~4.1 h (2.91 logged + ~1.2 unlogged estimate) of 8. No jobs running.
- 02:02 launched E1 window r=0.05 (positions), w=0.03, non-core 0.1/0.1, rattler 0.3, budget 100
- 02:10 E1 window r=0.05 w=0.03 (non-core 0.1/0.1, rattler 0.3): OK 72 chains (26 closed, 11 localised) 449 s. launched queue8: rattler halves at r=0.05 + verify_all

## LEAD NOTE 2026-09-27 03:55 CEST (restart after the usage limit at about 02:30)
- Killed at about 02:30 by the account usage limit, not by your work. You are the RESTARTED attempt: continue from this file.
- Remaining wall-clock budget: 215 min from your new start; stop new computations at 75 % of it. CPU caps are cumulative.
- Your nohup jobs may still be running: check your pid files and `ps` first. No duplicates; kill only your own explicit PIDs.
- News:
  - S2.3 gives G2 = NO-GO: the stage-0 fixed-angle cell tree has at least 1e14 nodes for every pattern.
  - g8 (occupancy-first) is NO-GO as the top layer.
  - g5: the KKT enumeration is not viable standalone.
  - g11: the support-potential tree lemma is BEWIESEN, and the E1 word theorem now covers every S7 orientation.
  - S1.2b and S1.2c are done, so STRUT-4 and SLIDE-4 hold at 0.03 (use D03 + SLIDE-4 with L <= U + 1/1000).
- Token economy: short outputs.

## RESTART 2026-09-27 03:53 CEST (attempt 3)
- new budget: 215 min from 03:53 -> deliver by 07:28; stop new computations at 06:34.
- found: no own jobs running; queue8 done: E1 window r=0.05 w=0.03 rattler halves (non-core 0.1/0.1) both OK (47 chains each), verify_all: 3 new certs exit 0 (total 180).
- 04:05 launched run_reach.sh (pid logs/reach.pid): REACH scan = largest angle half-width w* on grid {1/100,1/50,1/30,1/20,1/12,1/8,1/5,1/3}
  with r=1/20 such that a tightening chain excludes L<=U_hi, over KKT basins B<k> (gap 0.002..0.08); stage1 25 basins, stage2 44.
  src/reach_scan.py (certs -> certs/reach), src/reach_scan2.py (also r-direction at fixed w). logs/reach_r1_20.jsonl.
  first results: gaps 0.002-0.013 -> w* = 1/50..1/30 (not growing with gap in this range).
- 04:05 ARTEFACT found: boxes at the ABSOLUTE basin positions close trivially when gap > r (translation anchoring: right-wall
  squares force L >= L_k - r). Killed the unscaled scan (own PIDs 57619/59028/59029); its 83 certs moved to certs/reach_unscaled/
  (valid but trivial for gap > r), log -> logs/reach_unscaled_*.
- configs.get('B<k>s') = basin with centres scaled by U/L_k (reference in [0,U]^2, overlaps O(L_k-U)); reach_scan2.py modes ws/rs.
- 04:18 REACH (scaled, r=1/20, 69 basins, 770 s CPU): w* median 1/30 for gap<0.02, 1/20 for 0.02-0.04, 1/12 for 0.04-0.05,
  1/8 for 0.05-0.09 (max 1/5, few tilted squares); fit (FLOAT) w* ~ 0.48 gap^0.57; fewer tilted squares -> larger reach.
  logs/reachs_r1_20.jsonl, certs/reach/chain_B<k>s_*.json.  Stage c (r-direction at w=1/100, 16 basins) running.
- 04:20 r-direction (w=1/100, 16 basins): r* = 1/20 (Burns, M2), 1/10-1/5 (gaps .006-.04), 1/5-3/10 (far). logs/reachs_w1_100.jsonl
- 04:25 window trees at 2w* (budget 30): B87s W=1/10 OK (26 chains, 10 pair splits + 2 angle splits: cost is mostly PAIR-option
  ambiguity); B150s W=1/6 open (30); B1s (Burns) W=1/15 open (31). src/tree_stats.py = split statistics.
- 04:29 verify3: 185 new certs, 183 exit 0, 2 exit 1 = CHECKER CRASH (KeyError: missing wall_lines) on chains whose final node
  tree is an EMPTY leaf (pair with no possible option; primary emits no lines then). FIX in check2/check_node.py.check(): empty
  top-level tree verified directly (all options impossible by the checker's own interval test), no LP rows needed.
  backup diag/check_node_v5_backup_before_emptyfix.py. Negative controls check2/negctl_empty.py: 10/10 (2 certs x 5; far pair,
  enlarged box, bad index, moved square all rejected by the intended checks). Recheck: both exit 0 (verify_all --recheck-failed).
  Regression: 15 old certs re-checked with the patched checker, 0 bad (logs/regress_emptyfix.log).
- RUNNING run_windows2.sh (pid logs/windows4.pid): B150s W=1/6, B87s W=3/20, B1s W=1/15 with budget 200, then verify.
- CPU: before attempt 3 ~4.56 h (4.1 + queue8 0.46); attempt 3 so far ~0.45 h.
- 04:58 budget-200 trees: B150s W=1/6 open (202 chains, 105 closed; 49 pair + 47 angle splits, angle splits on squares 2,4,13,15,16);
  B87s W=3/20 open (200, 97 closed); Burns B1s W=1/15 open (201, 104 closed). Cost curve B87s: 1 (w*), 26 (2w*), >200 (3w*).
- 05:02 WORD-FIXED reach (src/reach_word.py; FLOAT, conditional, not exported): all root-unforced pairs (108-114 of 136) fixed to
  the basin's best option -> w*_word = 1/20 (gaps<0.011), 1/12 (0.013-0.031), 1/8 (0.03-0.056), 1/5 (far): factor 1.5-2.5 over w*.
- negctl on new certs: chain 10/10 (reach B87s w=1/20), tree 6/6 (window B87s W=1/10), empty 10/10.
- 05:05 RUNNING run_cost.sh (pid logs/cost.pid): B87s W=3/20 budget 800, alarm 40 min, then verify.
- CPU: attempt 3 so far ~1.1 h -> total ~5.7 h of 8.
- 05:37 cost run: B87s W=3/20 OPEN after 800 chains (374 closed leaves, 1943 s) -> cost 1 / 26 / >800 at 1/2/3 w* (growth >= (W/w*)^6).
- 05:39 unscaled artefact certs checked: 83/83 exit 0. TOTAL 448 certificates, all accepted (latest records in logs/checks.jsonl).
- 05:45 FINAL docs: tex (reach.tex, verdict.tex, T6 EMPTY note, T10 SEMI-E1 remark) recompiled (tectonic exit 0); RESULT.md final.
- CPU total ~6.2 h of 8 (attempt 3: 1.64 h). No jobs running. Next: MANIFEST, StructuredOutput.
- run_reach2.sh was prepared but never launched (superseded by the scaled run_reach.sh).
- 05:40 DELIVERED: RESULT.md final (summary, milestones, corrections added), MANIFEST regenerated last. CPU ~6.2 h of 8. No jobs running.
