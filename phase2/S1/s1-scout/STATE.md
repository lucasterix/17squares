# STATE p2-s1-scout (S1.1 SEMI-E1 scouting)

Start: 2026-09-26 13:00:51 CEST. Wall budget 180 min -> deliver by 16:00; no new computations after 15:15.
CPU cap 3 CPU-h.

## Done
- 13:05 read PLAN.md, HANDOFF, LOCAL_E1_ASSEMBLED, CHART_Bprime.md, a2 results, pocket_theorem.tex, a5 NLP code.
- Source of the quoted moduli located: work/probe-local-e1/PROGRESS-a7356c5cb46397564.md l.481-486 (sharp.py):
  "gamma* = first-order modulus dL >= gamma*|d_j|" = per-coordinate modulus WITHOUT the |v|_inf<=1 box.
  a1b's moduli_Bprime.json holds the boxed (face) values (t1+ 0.03467 boxed vs 0.01443 unboxed).

## CPU used
- (none heavy yet)

## Next
- spectrum.py: boxed + unboxed moduli, all 32 classes, 78 faces; block-angle modulus.
- 13:06 spectrum.py done (14 s CPU): data/spectrum.json, logs/spectrum.log. Boxed faces reproduce a1b C-faces; unboxed reproduce probe gamma*.
- 13:07 launched growth.py dir (8 deltas x 78 faces x 3 reps) -> data/growth_dir.jsonl, logs/growth_dir.log (heavy job #1)
- 13:12 fibre.py (95 s CPU): data/fibre_moduli.json, logs/fibre.log. FLOAT: c=0.013482 (t7+); pin t7: c'=0.02169;
  P0a=(mean(phi0,phi3,phi8),phi7): c'=0.1080 kappa'=0.0222; P0b (mean of 0,3,5,8): c'=0.0921; adding pose of square 1
  changes NOTHING at first order (P1a=P0a, P1b=P0b); P3=(t0,t3,t5,t8,t7): c'=0.1818, kappa'=0.0376, K'=5.57.
- 13:19 fbootstrap/bisect_boot (class 0 only, eps=0, Hessian bounds extrapolated from a2 1/100 & 17/1000):
  none 0.0148-0.0153 (a2: ok 0.01, fail 0.017: calibrated); t7 0.0225-0.0238; P0a 0.0488-0.050; P1a same;
  P0b 0.0369-0.0388; P5 0.0375-0.040; P3 0.125-0.131.  data/bisect_boot.jsonl
- growth (dir) partial: g(0.01)=1.50e-4, g(0.015)=2.37e-4, g(0.02)=3.31e-4 (all t7+ faces; ratio increasing).
CPU so far: spectrum 14 s, fibre 95 s, bootstrap probes ~2.5 min, growth ~8 min (running).
- 13:30 growth dir DONE (774 s CPU; logs/growth_dir.log; data/growth_dir.jsonl, _summary.json). FLOAT g(delta):
  0.01 1.50e-4 | 0.015 2.37e-4 | 0.02 3.31e-4 | 0.03 5.41e-4 | 0.04 7.82e-4 | 0.05 1.05e-3 | 0.07 1.68e-3 | 0.1 2.85e-3
  all minima on face t7+; fit g ~ 0.0135 d + 0.15 d^2. 2nd face: block rotation t0-/t5-/t8- (ratio 0.023-0.040).
- 13:25 P0a fibre bootstrap delta=0.045 ALL 32 classes OK (68 s). P8=(mean038,t7,t5): c'=0.1818 (=P3), boot class0 0.05-0.055.
- 13:29 hybrid.py (node test, P0a fixed at p0, fibre D): p0=(0,+-0.02),(+-0.02,0), D=0.03, class 0: all CLOSED (h=0).
  box half-width at p0=(0,0.02): closes h=3e-4, open h=1e-3 (class 0).
- 13:31 launched typemargins.py (28 targets x 6 deltas x 10 starts, L<=U+0.01) -> data/typemargins.jsonl (heavy #2)
- 13:32 hybrid_scan.py rings 0.01,0.02 x 8 angles, D=0.05, class 0 -> data/hybrid_scan_c0.jsonl (medium)
- 13:44 typemargins DONE (429 s CPU): logs/typemargins.log, data/typemargins.jsonl.  FLOAT (L<=U+0.01):
  fails: nt:7:3:8 (A4-6.1 'only tight lines' for pair 7|8) between 0.03 and 0.05 (benign: vf:8:1:7:3 stays 0.217 at 0.1);
         th2 (A4 Cor5.2 |phi2|<=0.1) between 0.05 and 0.07 (sufficient condition only; shelf margin 0.327 at 0.1).
  tightest real margins: nt:6:0:3 (S3 in column) 0.0165@0.05, 0.0023@0.1; vf:3:2:6:0 0.029@0.05, 0.008@0.1;
         vf:3:1:15:3 0.030@0.05; nt:15:0:3 0.020@0.05; p15 0.022@0.05. others >= 0.03 at 0.1.
- 13:40 P12..P15 fibre moduli; P13=(t0,t3,t8,t7): c'=0.1538 kappa'=0.0315 K'=6.18; class-0 boot radius 0.1275-0.135.
- 13:42 hybrid2 (P13) nodes class 0: (0,0,0,0.01) D=0.05 and D=0.1 CLOSED; (0,0,0,0.005) D=0.05 CLOSED.
  central.py P13: D=0.1,h=0.005 -> fibre bound 0.0006 (inside LOCAL-E1); D=0.05,h=0.01 -> 0.0071; D=0.1,h=0.01 stuck.
- P0a hybrid scan (D=0.05, class 0) killed: soft directions (phi7+, tb-) do not close at r=0.01,0.02 (D above P0a boot radius).
- 13:45 launched hybrid2 scan P13 D=0.05 class 0 rings 0.01,0.02,0.05 x12 dirs (heavy #3)

## LEAD NOTE 2026-09-26 15:12 CEST (restart after interruption)
Written by the lead (orchestrating session) because the task prompt must stay unchanged for the workflow resume.
- Your first attempt was killed at 13:51 by the session limit of the orchestrating session, not by your work. You are the RESTARTED attempt (rule 4): continue from this file, do not redo finished work.
- Wall clock: you worked 13:00-13:51 (51 min). Remaining wall-clock budget = 129 min from your new start (run date). Stop launching new computations 84 min after your new start (75% of the 180-min total). CPU cap 3 CPU-h is cumulative (count what is recorded above).
- Outputs written AFTER the kill by your background batch (not seen by you yet): data/central.jsonl (14:01), logs/batch_allclass.log (14:03). No process of yours is running now.
- Your last actions before the kill (13:50-13:51): fibre bootstrap p=0, all classes, P13(t0,t3,t8,t7), delta=0.1, eps=0, HINF=1 -> ALL_OK (55 s; a HINF 1.3 run had started); writing a manifest generator; looking up the a4b SLOT certificate costs (slot_exact.tex Table 1); checking non-core stability in the growth runs (1569 genuine runs: square 2 max centre displacement 0.1852, square 9 0.1853, square 4 max |angle dev| 0.1000 rad).

## RESTART 2 (this attempt) started 2026-09-26 15:10:42 CEST
Budget: deliver by 17:19 CEST; no new computations after 16:34 CEST. CPU cap cumulative 3 CPU-h.
- 15:12 hessbox_scout.py (copy of a2 hessbox, r_cap up to 1/5): arb row-Hessian bounds at 18 radii 0.01..0.15
  (data/hess_bounds_*.json; K_max 7.845@0.01, 8.044@0.03, 8.244@0.05, 8.752@0.1). Recomputed 1/100 rows == a2 file.
  Linear extrapolation used before was accurate to <=0.6% up to 0.07 (FLOAT check).
- 15:14 batch_bisect_all.sh (all 32 classes, actual Hessian x1.05 = 5% reserve, eps 0) -> data/bisect_all.jsonl:
  none: rho' in [0.0100, 0.01175] (calibration vs a2's certified 1/100: OK; class-0-only overestimated 0.015);
  P13(t0,t3,t8,t7): rho' in [0.10625, 0.1125].
- 15:16 growth_types.py (2 s): type margins at growth minimisers -> data/growth_types.json, logs/growth_types.log.
  No violation of any type condition for delta<=0.03; at 0.04-0.1 violations only in runs with L-U>=0.013,
  near-minimisers only nt:7:3:8 (benign) at 0.1 (-0.0043).
- 15:20 capacity.py (a4b Stage-2 analogue, FLOAT): union (shrink 2.121 delta) 4-region diameter
  0.763@0.005, 0.912@0.01, 0.977@0.02, 1.025@0.03 (FAIL), 1.090@0.05 -> a4b union method cannot pass 0.03 (matches a4b).
  Per-configuration (growth minimisers) running -> logs/capacity_config.log.
- 15:27 capacity config (149 s CPU): per-configuration 4-region diameter (growth minimisers, L-U<=0.01):
  0.741@0.01, 0.735@0.02, 0.738@0.03, 0.755@0.05, 0.758@0.07, 0.729@0.1 (FLOAT) -> capacity is physically fine;
  only the union/cell method fails (~0.025). data/capacity_config.json, capacity_union.json.
- 15:28 pairmargins.py (21 s): PURE-PAIR radii (only the two squares within delta, no packing constraint):
  nt:7:3:8 0.0178 (A4 certified 0.017: consistent), vf:3:2:6:0 0.0181, nt:15:0:3 0.0207, nt:6:0:3 0.0211,
  vf:3:1:15:3 0.0217; all others >= 0.077. -> pairwise type forcing caps at ~0.018; beyond needs packing
  constraints or extra branches (alternative separating lines 6:0|3, 15:0|3, 7:3|8).
- 15:29 hess_scales.py: fibre K' (P13) 6.18@0.01, 6.43@0.05, 6.76@0.1 (full chart 7.85/8.24/8.75).
- bisect_all: P12(mean038,t7,t0) rho' in [0.0875, 0.09375] (all classes, HINF 1.05).
- 15:36 batch_bisect_all DONE (CPU see logs/batch_bisect_all.log, ~800 s user): all-class rho' (actual Hessian x1.05, eps 0):
  none [0.0100,0.01175]; P13 [0.10625,0.1125]; P12(mean038,t7,t0) [0.0875,0.09375]; P14(t0,t8,t7) [0.055,0.060];
  P0a(mean038,t7) [0.045,0.04875].
- 15:33 alttest.py (branch completion for SAT, ~2 min CPU): alternative-line branches 6:0|3, 15:0|3, 7:3|8 CLOSE in
  all 32 classes at the central box (D 0.05, h 0.009) and at 9 ring nodes r=0.05 (h 0.02) -> data/alttest.jsonl.
- 15:35 capacity2.py (two-square union test in the a4b 4-region): no 2 squares fit up to 0.03; fit at 0.035 (FLOAT).
  With square 12 at its exact pose (all other core squares shrunk): no 2 squares fit up to 0.07 -> only 12's pose
  needs splitting in a union-type certificate.  data/capacity2_union4*.json.
- 15:36 batch2 started (central h=0.009 D=0.05 all classes; hscan_all P13 D=0.05 rings 0.012/0.025/0.05).
- 15:43 central (actual Hessian x1.05, all 32 classes): P13, D=0.05, h=0.009 -> worst final fibre bound 0.00914 <= 0.01
  -> central box lands in LOCAL-E1 (FLOAT), 287 s CPU. (h=0.01 with extrapolated Hessian: 0.01056, not closed.)
- 15:43 hscan_all P13 D=0.05 started (30 points) -> data/hscan_all_P13_D05.jsonl
- 15:50 analysis (no new compute): a4b union slacks extrapolate to zero at rho ~0.011 (STRUT-4: 0.0347/0.0107/0.0048
  at 0.005/0.008/0.01) and ~0.034 (STRUT-13: 0.264/0.233/0.219); genuine-packing strut4 margin 0.081 at 0.05.
  => union-over-cells slot certificates cannot reach 0.02; S1.2/S1.3 must carry squares 4 (and 13) as chart
  variables with their own contact rows (strut row = sum of the 4|8 and 16|4 rows) or split core poses.
- RESULT.md draft written (placeholders for gate/prediction until scans finish).
- 15:50-15:54 node4.py (square 4 as chart variables x4,y4,phi4 replacing strut:8:3:16:1; rows 8:3|4 (v0,v1), 4:3|16 (v1),
  5:2|4 (v0,v3); a-priori slot range B4 (pos) / B4T (angle)); data/node4.jsonl. FLOAT, class 0 unless stated:
  B4=0.25 or 0.2: all tested nodes OPEN (Taylor remainder of the bilinear theta8 x slide4 term ~0.01 at D=0.05).
  B4=B4T=0.05: r=0.05 nodes close with h=0.01 (alpha 0.2; (0,0,0,0.05) all 32 classes CLOSED, 63 s), not with h=0.02;
  (0,0,0,0.025) h=0.005 closes.  Central box (D 0.05, h 0.009): core fibre bound only 0.030 (> 0.01) -> NOT closed:
  square 4's slider direction stays at its a-priori bound and couples back at 2nd order.
  => replacing the strut row by 4's own rows costs alpha 0.45 -> 0.2 and breaks the central box; S1.2 must instead
  certify STRUT-4 per configuration (or split 4's slide coordinate).
- hscan_all P13 D=0.05: r=0.012 all 10 dirs alpha>=0.45; r=0.025: coordinate dirs 0.45 except t7+ 0.25 (classes 6, 17).
- 15:59 batch2 DONE (920 s user): hscan_all P13 D=0.05 (all classes, actual Hessian x1.05) -> data/hscan_all_P13_D05.jsonl
  alpha (closable P-box half-width / |p|_inf): r=0.012: all 10 dirs >=0.45; r=0.025: 0.45 except t7+ 0.25;
  r=0.05: +t0,+t3,+t8,-t7, 2 random 0.45; -t0 0.25; -t3, -t8 0.30; t7+ 0.10 (class 17 binding).
  Node-count models (boxcount2/3/4, logs/boxcount*.log): isotropic alpha>=0.35: 1.5k nodes; measured alpha(r,dir)
  interpolation: 13.5k (COS 0.6) .. 52k (COS 0.8, conservative default) nodes for delta*=0.05, hc=0.009.
- 15:59 batch3 started (P14 D=0.05 scan; P13 D=0.03 scan), then batch4 (negative controls) queued.
- 16:08 batch3 DONE (356 s user): P14(t0,t8,t7) D=0.05 scan stopped after 1 point (alpha 0.25 at r=0.012, 89 s/point;
  3-dim set is worse per node); P13 D=0.03 (all classes, x1.05): alpha >= 0.45 at r=0.012 (8 dirs) and r=0.03 (7 dirs),
  t7+ at r=0.03: 0.40 -> node model 991 nodes (hc 0.009) for delta*=0.03; cpu/point median 9 s, mean 16 s, max 73 s.
  data/hscan_all_P13_D03.jsonl, data/hscan_all_P14_D05.jsonl (1 point).
- 16:08 batch4 (negctl_growth) running: first control (delta 0.05, t7+, DL=1.2 g) OPEN = PASS.
- 16:09 batch4 DONE (35 s user): negctl_growth -> data/negctl_growth.json: 6/6 soundness controls PASS (node at a genuine
  growth minimiser's pose with DL = 1.2 g_X stays OPEN); 6/6 growth probes CLOSED at DL = 0.5 g_X (delta 0.03, 0.05;
  faces t7+, t0-, y1-).
- 16:09 batch5 (central D=0.03 h=0.01) running.
- 16:16 central D=0.03 h=0.009 (all classes, x1.05): worst 0.00907 -> inside LOCAL-E1 (279 s). (h=0.01: 0.01127, no.)
- 16:16 RESULT.md written (gate: delta*=0.03 planning / 0.05 stretch; conditional on STRUT-4 per-configuration method).
CPU: attempt 1 ~0.65 CPU-h, attempt 2 ~0.80 CPU-h -> total ~1.45 CPU-h (cap 3).
NEXT: MANIFEST.json, final structured answer. No further computations.
