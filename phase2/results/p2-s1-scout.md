# Result: p2-s1-scout

## label
p2-s1-scout

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout

## gate_report
delta_star_pred=0.03 (0.05 = stretch goal; conditional on a new per-configuration STRUT-4 certificate), g_pred=5.4e-4 at 0.03 (1.05e-3 at 0.05; a certified value will likely be about 0.5 of the float value), P=(phi0,phi3,phi8,phi7) [4-dim], route=hybrid: central fibre bootstrap (|p|_inf<=0.009, lands in LOCAL-E1) + 4-dim P-box B&B (node = closure LP + fibre bootstrap sweeps, fibre D=delta*, 32 classes + 3 alternative-line branches), cost_S12=4-10 CPU-h + STRUT-4 pilot <=3 CPU-h (method open), cost_S13=10-25 CPU-h at 0.03 (~1.0e3 nodes) / >100 CPU-h at 0.05 (1.4e4-5.2e4 nodes). Verdict: the G1 numbers pass (0.03>=0.02, 5.4e-4>=3e-4) only if the S1.2 STRUT-4 pilot certifies. With a4b's union method alone, delta* is about 0.011 and G1 fails. So run the S1.2 STRUT-4 pilot first and start S1.3 only if it certifies. All numbers are FLOAT.

## milestones
- {"name": "(1) Full modulus spectrum and reconciliation", "reached": true, "detail": "All 78 faces, boxed (worst of 32 classes) and unboxed: data/spectrum.json, data/spectrum_sorted.txt. Order: t7+ 0.0135 < t0-/t5-/t8- 0.0210 (joint mode) < t6- 0.0224 < t6+ 0.0336 < t1+ = x1+ 0.0347 < ... The quoted values 0.0135/0.0144/0.0194/0.0198/0.029 are the unboxed sharp.py values (probe-local-e1 PROGRESS l.481-486) and are reproduced exactly. They borrow phi7 with |v_t7| up to 1.47."}
- {"name": "(2) Fibre moduli and definition of P", "reached": true, "detail": "Block angle theta_B := (phi0+phi3+phi8)/3, signed chart angles in one D4 normal form. Fibre moduli c': none 0.0135; phi7 0.0217; P0a (theta_B, phi7) 0.108; adding the pose of square 1 changes nothing; P12 0.144; P13 (phi0,phi3,phi8,phi7) 0.1538 (kappa' 0.0315, K' 6.18); P3 0.182. Recommended: P13."}
- {"name": "(3) Hessian scales and fibre bootstrap radii", "reached": true, "detail": "arb row-Hessian bounds at 18 radii (hessbox_scout.py). Fibre K' for P13 is 6.18/6.43/6.76 at 0.01/0.05/0.1. All-class bootstrap radius with 5% reserve: none [0.0100,0.01175], which calibrates against a2's certified 0.01; P0a [0.045,0.049]; P14 [0.055,0.060]; P12 [0.0875,0.094]; P13 [0.106,0.1125]."}
- {"name": "(4) Growth curve g(delta)", "reached": true, "detail": "234 runs per delta (191-201 genuine). g = 1.50e-4, 2.37e-4, 3.31e-4, 5.41e-4, 7.82e-4, 1.05e-3, 1.68e-3, 2.85e-3 at delta = 0.01 ... 0.1. The minimum is always on face phi7+; fit 0.0135 delta + 0.15 delta^2. No path leaves E1's type up to 0.03."}
- {"name": "(5) Type-condition margins", "reached": true, "detail": "Over genuine packings (L<=U+0.01) only nt:7:3:8 (~0.048) and th2 (~0.063, a sufficient condition only) fail below 0.1. Pure-pair radii are 0.018-0.022 for 5 conditions. Branch completion closes at every tested node. a4b union capacity fails at 0.025-0.035; per configuration it is fine. The STRUT-4 union slack reaches 0 at about 0.011 and is the bottleneck."}
- {"name": "(6) Prediction and costs for G1", "reached": true, "detail": "Central box h_c = 0.009 closes at D = 0.03 and 0.05. Closure ratio alpha >= 0.40 at D = 0.03 (about 1e3 nodes); at D = 0.05 alpha falls to 0.10 on phi7+ (1.4e4-5.2e4 nodes). Negative controls 6/6 pass; growth probes close at DL = 0.5 g. delta*_pred = 0.03, g_pred = 5.4e-4, route hybrid, S1.3 10-25 CPU-h, S1.2 4-10 CPU-h + STRUT-4 pilot."}
- {"name": "Restart continuity (rule 4)", "reached": true, "detail": "Continued from STATE.md of attempt 1 (13:00-13:51). This attempt ran 15:10-16:17 compute and 16:17 delivery, within the lead's 129-minute restart budget. Total CPU about 1.45 CPU-h of 3."}

## claims
- {"claim": "The boxed first-order modulus spectrum at E1 in chart B' (39 coordinates x 2 signs, worst of 32 classes) is: t7+ 0.0135; t0-/t5-/t8- 0.0210 (one joint mode); t6- 0.0224; t6+ 0.0336; t1+ = x1+ 0.0347; x6+ 0.0504; t3- 0.0540; ... Seven faces are wall-blocked (x1-, x6-, y6-, y11-, y12-, x15-, y16-) and four are box-infeasible (x3-, y3-, y5-, y8-).", "status": "FLOAT", "evidence": "spectrum.py solves LPs over the 32 first-order classes. The boxed faces reproduce a1b's C-faces (moduli_Bprime.json).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/spectrum.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/spectrum_sorted.txt", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/logs/spectrum.log"]}
- {"claim": "The quoted LOCAL-E1 moduli (theta7+ 0.0135, theta1+/x1+ 0.0144, theta1- 0.0194, y1- 0.0198, block angle 0.029) are unboxed per-coordinate values (sharp.py gamma*). Their optimal directions use phi7 with |v_t7| = 1.07-1.47 > 1. Under the task's boxed definition they are 0.0347, 0.0347, 0.1456 and 0.2565. Square 1's pose is soft only through phi7.", "status": "FLOAT", "evidence": "Unboxed values are reproduced to the digit: 0.013482, 0.014434, 0.019418, 0.019803, and 0.028868 for mean(phi0,3,5,8) decreasing. Source located at work/probe-local-e1/PROGRESS-a7356c5cb46397564.md l.481-486.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/logs/spectrum.log"]}
- {"claim": "Fibre moduli c'(P): none 0.01348; phi7 0.0217; P0a=(theta_B,phi7) 0.1080; P0b (mean over 0,3,5,8) 0.0921; P0a/P0b plus the pose of square 1: unchanged; P14 (phi0,phi8,phi7) 0.0727; P12 (theta_B,phi7,phi0) 0.1441; P13 (phi0,phi3,phi8,phi7) 0.1538 (kappa' 0.0315); P3 (+phi5) 0.1818. theta_B := (phi0+phi3+phi8)/3.", "status": "FLOAT", "evidence": "fibre.py, same LP code as the spectrum with the pose coordinates pinned.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/fibre_moduli.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/fibre_moduli_extra.json"]}
- {"claim": "Fibre bootstrap radii rho'(P) at p=0 (a2's Thm boot, eps=0, all 32 classes, actual arb Hessian bounds x1.05): none [0.0100,0.01175]; P0a [0.045,0.04875]; P14 [0.055,0.060]; P12 [0.0875,0.09375]; P13 [0.10625,0.1125]. Class-0-only estimates are up to about 40% too optimistic.", "status": "FLOAT", "evidence": "bisect_all.py; calibration 'none' vs a2's certified 1/100. Hessian bounds from hessbox_scout.py; the recomputed 1/100 file equals a2's rows.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/bisect_all.jsonl", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/logs/batch_bisect_all.log", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/code/hessbox_scout.py"]}
- {"claim": "Growth over genuine packings at chart distance delta: g = 1.50e-4, 2.37e-4, 3.31e-4, 5.41e-4, 7.82e-4, 1.05e-3, 1.68e-3, 2.85e-3 at delta = 0.01, 0.015, 0.02, 0.03, 0.04, 0.05, 0.07, 0.1. The minimum is always on face phi7 = +delta. These are upper bounds from local minima.", "status": "FLOAT", "evidence": "growth.py: SLSQP with separating-line variables and a final all-lines check; 234 runs per delta.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/growth_dir.jsonl", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/growth_dir_summary.json"]}
- {"claim": "No growth run leaves E1's type for delta <= 0.03. At 0.04-0.1, violations appear only with L-U >= 0.013. Among near-minimisers only nt:7:3:8 fails, at delta = 0.1 (-0.0043).", "status": "FLOAT", "evidence": "growth_types.py evaluates 28 type margins at every genuine minimiser.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/growth_types.json"]}
- {"claim": "Type margins over genuine packings with L<=U+0.01: only nt:7:3:8 (~0.048) and th2 (~0.063, a sufficient condition only) fail below 0.1. Tightest at 0.05: nt:6:0:3 0.0165, nt:15:0:3 0.0202, p15 0.0224, vf:3:2:6:0 0.0294, strut4 0.0814.", "status": "FLOAT", "evidence": "typemargins.py, 10 starts per (target, delta).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/typemargins.jsonl", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/typemargins_summary.json"]}
- {"claim": "Pairwise (pure-pair) SAT type forcing stops at about 0.018. nt:7:3:8 fails at 0.0178 (A4 certified 0.017), vf:3:2:6:0 at 0.0181, nt:15:0:3 at 0.0207, nt:6:0:3 at 0.0211, vf:3:1:15:3 at 0.0217. All other lines last to >= 0.077.", "status": "FLOAT", "evidence": "pairmargins.py: 6-dim box minimisation with 104 starts, only the two squares constrained.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/pairmargins.json"]}
- {"claim": "Branch completion replaces pairwise SAT forcing. The alternative-line branches 6:0|3, 15:0|3 and 7:3|8 close in all 32 classes at the central box (D 0.05, h 0.009) and at 9 nodes with |p|=0.05, h=0.02.", "status": "FLOAT", "evidence": "alttest.py; mostly first-LP closure, 7:3|8 on t7+ needs 11-12 sweeps.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/alttest.jsonl"]}
- {"claim": "The a4b union-type capacity test fails between 0.025 and 0.035. The 4-region diameter is 0.977 at 0.02 and 1.025 at 0.03; the two-square test passes at 0.03 and fails at 0.035. With square 12 held exact, it passes to 0.07. Per configuration the 4-region diameter stays <= 0.758 up to 0.1.", "status": "FLOAT", "evidence": "capacity.py and capacity2.py: grid 0.01, 2-3 degree angles, shrink model 2.1213 delta.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/capacity_union.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/capacity_config.json", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/logs/capacity_config.log"]}
- {"claim": "A union-over-cells certificate for STRUT-4 cannot go beyond rho of about 0.011. a4b's certified slack is 0.0347, 0.0107, 0.0048 at rho = 0.005, 0.008, 0.01. The genuine-packing margin is still 0.081 at 0.05.", "status": "VERMUTUNG", "evidence": "Linear extrapolation of a4b's certified Table-1 values; genuine margins from typemargins.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/A/a4b-slot-exact/slot_exact.tex"]}
- {"claim": "Carrying square 4 as chart variables instead of the strut row does not solve STRUT-4 cheaply. With slot range 0.05, the closure ratio at |p|=0.05 drops from 0.45 to 0.2, and the central box no longer closes (core-fibre bound 0.030).", "status": "FLOAT", "evidence": "node4.py, class 0 and one all-class node.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/node4.jsonl"]}
- {"claim": "Central box of the hybrid route: P13 pose |p|_inf <= 0.009 with fibre D = 0.05 or 0.03 lands in the LOCAL-E1 ball. Worst core-fibre bound 0.00914 at D=0.05 and 0.00907 at D=0.03 (all 32 classes, 5% reserve). With h = 0.01 it does not close.", "status": "FLOAT", "evidence": "central.py with HACT=1 and HINF=1.05.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/central.jsonl", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/logs/central_D03_h009.log"]}
- {"claim": "All-class node closure ratio alpha = h*/|p|_inf for P13. At D=0.05: >=0.45 at r=0.012; at r=0.025 phi7+ 0.25; at r=0.05 phi7+ 0.10, -phi0 0.25, -phi3/-phi8 0.30, others 0.45. At D=0.03: >=0.40 everywhere scanned. Float cost per node: median 7-9 s, mean 12-16 s.", "status": "FLOAT", "evidence": "hscan_all.py, 30 points at D=0.05 and 16 at D=0.03.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/hscan_all_P13_D05.jsonl", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/hscan_all_P13_D03.jsonl"]}
- {"claim": "The node test is sound on genuine configurations: a node at a genuine growth minimiser with DL = 1.2 g_X stays OPEN in 6/6 cases. It certifies DL = 0.5 g_X in 6/6 cases (delta 0.03 and 0.05; faces t7+, t0-, y1-).", "status": "FLOAT", "evidence": "negctl_growth.py, controls failed: 0.", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/data/negctl_growth.json"]}
- {"claim": "S1.3 node counts (longest-side bisection with measured alpha, h_c = 0.009): about 991 nodes at delta* = 0.03, and 1.35e4-5.2e4 at 0.05. S1.3 cost is 10-25 CPU-h at 0.03 and >100 CPU-h at 0.05.", "status": "VERMUTUNG", "evidence": "boxcount2/4.py models plus measured per-node costs; the exact replay cost is extrapolated from a2 (about 3.5 s per class).", "files": ["/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/logs/boxcount4.log", "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout/logs/boxcount2.log"]}
- {"claim": "A per-configuration STRUT-4 certificate for 0.011 < rho <= 0.03 is required. It is not designed and not tested.", "status": "OFFEN", "evidence": "See the union-slack extrapolation and the node4 test.", "files": []}

## open_issues
- STRUT-4 (A4 Lemma 4.1 case A) beyond rho of about 0.011 has no certificate method. This is the decisive S1.2 risk: with a4b's union method, delta* is about 0.011, below G1's 0.02.
- The closure ratios alpha rest on only 10 (D=0.05) and 8 (D=0.03) directions per ring. The node counts are models, and the soft phi7+ cone at D=0.05 is the costly part.
- g(delta) comes from local NLP minima, so the values are upper bounds of the true growth. A certified growth bound is likely about 0.5 of the float value (about 2.7e-4 at 0.03, just below 3e-4).
- Slot capacity at 0.03 passes the float two-square union test only narrowly (it fails at 0.035). The certificate may need to split square 12's pose.
- STRUT-13's union slack extrapolates to zero at about 0.034, enough for 0.03 but not for 0.05.
- delta* = 0.05 would also need the D4-labelling uniqueness lemma extended beyond 1/30.
- The P12 (mean-type, 3-dim) node test was not implemented, and the P14 scan was stopped after 1 point (alpha 0.25).
- Nothing is certified. Every number is FLOAT, apart from the arb Hessian enclosures (single code, not independently rechecked).

## cpu_hours_used
```
1.45
```

## summary
S1.1 scouting for SEMI-E1 is complete, in two attempts (13:00-13:51 and 15:10-16:17 CEST). About 1.45 CPU-h were used of the 3 CPU-h cap. Every number is FLOAT. No packing below U was found.

(1) Spectrum. The softest chart-B' direction at E1 is t7+ (0.0135). Next come the joint rotation of squares 0, 5 and 8 (0.0210) and t6- (0.0224). The quoted square-1 moduli (0.0144, 0.0194, 0.0198) are unboxed values that borrow phi7 beyond the box; the boxed values are 0.0347, 0.1456 and 0.2565. So the pose of square 1 is not an independent soft mode.

(2) Pose set. Pinning P13 = (phi0, phi3, phi8, phi7) gives fibre modulus 0.1538. The block angle is theta_B = (phi0 + phi3 + phi8)/3 in signed chart angles; P13 contains it together with the two differential modes. Adding the pose of square 1 changes nothing at first order.

(3) Bootstrap radii. With all 32 classes, the actual arb Hessian bounds and the 5% reserve, the fibre bootstrap radius of P13 is 0.106-0.1125. The full chart gives 0.0100-0.0118, which matches a2's certified 0.01.

(4) Growth. g(delta) = 1.5e-4, 3.3e-4, 5.4e-4, 1.05e-3 and 2.85e-3 at delta = 0.01, 0.02, 0.03, 0.05 and 0.1. The minimum always lies on face phi7+, and the fit is 0.0135 delta + 0.15 delta^2. Near-minimal paths keep E1's type.

(5) Type forcing. Over genuine packings every real type margin stays positive to 0.1; nt:7:3:8 fails at about 0.048. Pairwise (Taylor-type) methods stop at 0.018. Adding the three alternative-line branches instead ("branch completion") closes at every tested node. a4b's union-over-cells slot method stops at about 0.025-0.03 for capacity. For STRUT-4 it stops at about 0.011 (extrapolated from a4b's certified slacks), although the per-configuration margins are large. Carrying square 4 as chart variables instead does not fix this cheaply.

(6) Route test. The hybrid route (central box, P13 box B&B, fibre bootstrap per node) works in float:
- the central box closes with h_c = 0.009 at D = 0.03 and at D = 0.05;
- the closable box ratio is >= 0.40 everywhere scanned at D = 0.03, which gives about 1e3 nodes;
- at D = 0.05 the ratio falls to 0.10 in the phi7+ direction, which gives 1.4e4-5.2e4 nodes;
- negative controls pass 6/6, and growth probes certify half of the float growth.

Gate G1: delta_star_pred = 0.03 (0.05 is the stretch goal) and g_pred = 5.4e-4, with P = P13 and the hybrid route. Estimated costs are 10-25 CPU-h for S1.3 at 0.03 and 4-10 CPU-h for S1.2 plus the STRUT-4 pilot. The numbers pass only if S1.2 finds a per-configuration STRUT-4 certificate. Recommendation: run the STRUT-4 pilot first (<= 3 CPU-h) and start S1.3 only if it certifies.

Everything is in /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s1-scout: RESULT.md, STATE.md, MANIFEST.json (SHA-256 of 152 files and 16 external inputs), code/, data/ and logs/.

## key_numbers
- m(t7+)=0.013482 (weakest face); m(t0-/t5-/t8-)=0.020989; m(t6-)=0.022385; boxed m(t1+)=m(x1+)=0.03467 vs unboxed 0.014434
- c'(P13)=0.1538, kappa'=0.0315, K'(P13)=6.18/6.43/6.76 at r=0.01/0.05/0.1
- rho'(all classes, 5% reserve): none [0.0100,0.01175], P0a [0.045,0.04875], P14 [0.055,0.060], P12 [0.0875,0.09375], P13 [0.10625,0.1125]
- g(delta): 0.01 1.50e-4 | 0.02 3.31e-4 | 0.03 5.41e-4 | 0.05 1.05e-3 | 0.1 2.85e-3 (face phi7+)
- pure-pair SAT radius 0.0178 (nt:7:3:8) ... 0.0217; genuine-packing type margins positive to 0.1 except nt:7:3:8 (~0.048), th2 (~0.063)
- union 4-region diameter 0.977@0.02, 1.025@0.03; per-config <=0.758 up to 0.1; two-square union test passes to 0.03
- STRUT-4 a4b union slack 0.0347/0.0107/0.0048 at 0.005/0.008/0.01 -> about 0 at 0.011; genuine strut4 margin 0.081 at 0.05
- central box h_c=0.009: fibre bound 0.00914 (D=0.05), 0.00907 (D=0.03)
- alpha (all classes): D=0.03 >=0.40 everywhere scanned; D=0.05 phi7+ 0.25 at r=0.025, 0.10 at r=0.05
- node model: 991 nodes (delta*=0.03), 1.35e4-5.2e4 (0.05); float cost per node median 7-9 s
- negative controls 6/6 pass; growth probe closes at DL=0.5 g (6/6)

## next_steps
- S1.2 pilot (<=3 CPU-h): a per-configuration STRUT-4 certificate at delta = 0.03, e.g. a joint B&B over the poses of 4, 8, 16, 5 (and 13) with tightness, or a split of 4's slide coordinate. This is the go/no-go for S1.3.
- S1.3 at delta* = 0.03 with P13: central bootstrap box h_c = 0.009 plus about 1e3 P-box nodes. Use 32 classes plus the three alternative-line branches, an exact rational replay plus a second checker, and DL of about 0.5 g for the growth certificate.
- S1.2 capacity at 0.03: the a4b pipeline with a two-square test instead of the diameter test, with square 12's pose split if needed. Pairwise SAT checks for all lines with pure-pair radius >= 0.077.
- Only for 0.05: first improve the node test in the phi7+ cone (exact bilinear second-order terms, or a B3-type pocket argument with free frame), then re-scan alpha.

## corrections_to_prior_work
- The PLAN.md premise that the pose of square 1 is a soft B&B direction (theta1+/x1+ 0.0144 etc.) comes from unboxed moduli that borrow phi7. With |v|_inf <= 1 they are 0.0347/0.1456/0.2565, and pinning (x1, y1, phi1) adds nothing to c'. P should be (phi0, phi3, phi8, phi7), not (theta, phi7, pose of 1).
- Attempt 1's class-0-only fibre bootstrap radii (none 0.0148-0.0153, P13 0.1275-0.135) were too optimistic. The all-class values with the 5% Hessian reserve are none 0.0100-0.01175 (consistent with a2) and P13 0.106-0.1125.
- a4b's statement that the slot method fails at 0.03 reflects the union-over-cells enclosure, not a physical capacity limit: the per-configuration 4-region diameter is <= 0.76. The binding union quantity is the STRUT-4 slack, which runs out at about 0.011.
