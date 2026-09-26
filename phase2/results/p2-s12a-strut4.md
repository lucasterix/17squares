# Result: p2-s12a-strut4

## label
p2-s12a-strut4

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12a-strut4

## gate_report
strut4: certified radius=0 unconditionally, because the square-4 slot hypothesis SLIDE-4 ((H3) slide bound u4>=u_min plus centre box, (H4) angle window) is OFFEN. Conditional on SLIDE-4: 0.03 (D03u18: u4>=-9/50, window about +-20.3 deg; also D03: u4>=-4/25) and 0.02 (D02u18: u4>=-9/50, all angles; also D02: u4>=-4/25). leaves=3,218,308 (D03u18), 578,403 (D03), 4,956,076 (D02u18), 167,908 (D02). 2nd checker=N/N on all four (3218308/3218308, 578403/578403, 4956076/4956076, 167908/167908; both checkers exit 0; check2 used 0 bisections; tiling exact). neg controls=9/9 tampered or mis-domained certificates rejected by both checkers (exit 1): TA, TB, TC, TD, TE, TF, D02 as D03, D03u18 as D03u20, D02u18 as D02u20. The exact witness (h=1.49513<3/2) is rejected under every code. E1 and 3 family slides are never excluded. slack min: every leaf is certified >=0 by an exact test. FLOAT geometric margin min(h)-3/2 over STRUT-violating configurations is 0.0457 (D03) and 0.0229 (D03u18). cpu about 1.5 CPU-h. scaling to 0.05: NO with the square-4-alone interface. FLOAT: under (H3),(H4) min h=1.4918<3/2 at 0.05. Layer 1 closes at 0.035 (2.02M leaves) but not at 0.04 (1e7 nodes, queue growing). At 0.05, square 13 must be in the branch and bound (chain-model STRUT margin 0.023).

## strut4_certified_radius
```
0
```

## summary
No ALERT: no configuration below U was computed.

Result in one sentence: the strut row S4 (h4 >= 3/2) itself is now certified per configuration at chart radius 0.03 (with a slider angle window) and at 0.02 (all angles). Both certificates are complete and re-verified by two independent interval checkers. They are conditional on a localisation hypothesis for square 4 that nobody has proved yet. The unconditional radius is therefore 0.

Method. A 9-dimensional branch and bound over the poses of the holder 8 (delta-box), the corner square 16 (delta-box) and the slider Q. Squares 5, 0, 12, 3 and 11 enter as uncertain delta-box obstacles. Every leaf closes by one of four exact tests:
- T0: the hypothesis is violated;
- T1: h >= 3/2 holds directly;
- T2: Q certainly overlaps an obstacle;
- T3: SAT-branch validity for (Q,16) and (Q,8), plus the case-A STRUT inequality or the case-B prerequisites on the leaf.

The conclusion is the strut row, not the per-configuration STRUT inequality. The inequality genuinely fails at loose slots (FLOAT), where h >= 3/2 holds directly.

Checkers:
- check1: python-flint arb, first-order support-form enclosures, top-down tiling.
- check2: its own exact Fraction E1 loader, vertex-form natural interval extension with bisection, exact-volume and BFS tiling.
- Domains are hard-coded in both.

Certified domains (delta, u_min, theta window), all VERIFIZIERT-EXAKT, both checkers exit 0:

| domain | delta | u_min | window | leaves | check1 CPU-s | check2 CPU-s |
|---|---|---|---|---|---|---|
| D02 | 1/50 | -4/25 | all angles | 167,908 | | |
| D02u18 | 1/50 | -9/50 | all angles | 4,956,076 | 801 | 981 |
| D03 | 3/100 | -4/25 | [13/25, 123/100] (theta_B +-20.3 deg) | 578,403 | | |
| D03u18 | 3/100 | -9/50 | [13/25, 123/100] (theta_B +-20.3 deg) | 3,218,308 | 481 | 529 |

Negative controls: all 9 rejected by both checkers (listed in the gate report). The exact witness is rejected under every code. E1 and its family slides are never excluded.

Why the radius is 0. For a packing, the hypotheses (H3)/(H4) are the localisation of square 4, which comes from square 13 and the chain wall-2-9-13-4.
- Without them the statement is false: VERIFIZIERT-EXAKT witness at delta 0.03, u=-0.18, phi=27.8 deg, h=1.49513.
- The existing union-over-bins localisation (slot_exact.tex) gives only u4 >= -0.1847 at rho <= 0.01, which is too weak even for D03u18.
- The missing lemma SLIDE-4 is stated precisely in tex/strut4_lemma.tex section 5.

FLOAT margins (chain model):
- At 0.03: u4 >= -0.1361 and theta4 - theta_B in [-7.7, 9.0] deg. Margins to D03u18 are 0.044 and 11 deg.
- With square 13 present and u13 >= c13: min u4 = c13 - 0.0102. So D03u18 needs c13 >= -0.170, while the chain model gives -0.1326.

Scaling. Layer 1 grows about 3.5x per +0.005 and closes at 0.035 (2.02M leaves). It does not close at 0.04 within 1e7 nodes, because the geometric margin shrinks: min h is 1.5457, 1.5182 and 1.4918 at 0.03, 0.04 and 0.05. At 0.05 the square-4-alone interface fails; square 13 must be carried (chain-model margin 0.023).

Recommendation. A per-configuration SLIDE-4 at 0.03 in two joint branch-and-bound stages, (9,13) then (13,4), with the same checker architecture, estimated 1-3 CPU-h. Then S1.3 can use the Corollary with D03u18.

Files are in the directory: certificates in cert/, checkers in code/, logs in logs/, lemma in tex/strut4_lemma.tex and .pdf (tectonic, 0 warnings), plus MANIFEST.json (147 files) and RESULT.md.

## milestones
- {"name": "FLOAT depth/design study", "reached": true, "detail": "Relaxed per-configuration model. A direct-form branch and bound (conclusion h>=3/2) is needed because the STRUT inequality itself fails at loose slots (FLOAT). Found that (H3)/(H4) are needed via an exact witness."}
- {"name": "Exact certificate delta=0.02", "reached": true, "detail": "D02 (u_min -4/25): 167,908 leaves. D02u18 (u_min -9/50): 4,956,076 leaves. All slider angles. check1 and check2 exit 0 on both."}
- {"name": "Exact certificate delta=0.03", "reached": true, "detail": "D03 (u_min -4/25): 578,403 leaves. D03u18 (u_min -9/50): 3,218,308 leaves. Slider angle window theta_B +-20.3 deg. check1 and check2 exit 0 on both."}
- {"name": "Negative controls", "reached": true, "detail": "9/9 tampered or mis-domained certificates rejected by both checkers. Exact witness rejected. E1 and 3 family slides never excluded, code 3 accepted at E1."}
- {"name": "LaTeX lemma with all hypotheses", "reached": true, "detail": "tex/strut4_lemma.tex and .pdf: Theorem (H1)-(H4), enclosure and leaf-test lemmas (BEWIESEN), corollary for packings, sharpness remark, SLIDE-4 target, scaling."}
- {"name": "Unconditional STRUT-4 for packings (slot hypothesis SLIDE-4)", "reached": false, "detail": "(H3) slide bound and (H4) window for square 4 in a packing are OFFEN. They need a per-configuration chain wall-2-9-13-4. The union localisation (-0.1847) is too weak. Hence strut4_certified_radius=0."}
- {"name": "Scaling estimate", "reached": true, "detail": "Layer 1 closes at 0.035 (2.02M leaves), not at 0.04 (1e7 nodes). FLOAT: the square-4 interface fails at 0.05 (h=1.4918); square 13 must be carried."}

## claims
- {"claim": "Theorem 1 (strut row h4>=3/2 under (H1) core squares 0,3,5,8,11,12,16 within delta; (H2) Q interior-disjoint from them; (H3) centre in [5/2,39/10]x[27/20,57/20] and u_B.(a-a8E1)>=u_min) holds for D02 (delta 1/50, u_min -4/25, all angles) and D02u18 (delta 1/50, u_min -9/50, all angles).", "status": "VERIFIZIERT-EXAKT", "evidence": "Leaves: D02 167,908; D02u18 4,956,076. check1 (arb) and check2 (independent Fraction loader, vertex form, natural interval extension) both exit 0 with checked=N/N, tiling complete (exact volume in check2) and 0 bisections. Tampered and mis-domained versions are rejected.", "files": ["cert/cert_D02.npz", "cert/cert_D02u18.npz", "logs/check1_D02.json", "logs/check2_D02.json", "logs/check1_D02u18.json", "logs/check2_D02u18.json", "logs/exit_codes.txt"]}
- {"claim": "Theorem 1 holds for D03 (delta 3/100, u_min -4/25, theta in [13/25,123/100]) and D03u18 (delta 3/100, u_min -9/50, same window).", "status": "VERIFIZIERT-EXAKT", "evidence": "Leaves: D03 578,403; D03u18 3,218,308. Both checkers exit 0, N/N leaves, tiling complete. D03u18 presented as D03u20 is rejected by both checkers (exit 1).", "files": ["cert/cert_D03.npz", "cert/cert_D03u18.npz", "logs/check1_D03u18.json", "logs/check2_D03u18.json", "logs/exit_codes_neg.txt"]}
- {"claim": "Soundness of the enclosures (support form, first-order bounds for h, f, beta) and of the four leaf tests T0-T3 (via the SAT lemma and LOCAL-E1's STRUT lemma).", "status": "BEWIESEN", "evidence": "Written proof in tex/strut4_lemma.tex, Lemmas 2 and 3.", "files": ["tex/strut4_lemma.tex"]}
- {"claim": "Corollary: every packing whose core is within delta of E1 (g=id) and whose square labelled 4 satisfies (H3) (and (H4) at delta=3/100) has S4>=0. No container or side bound is used.", "status": "BEWIESEN", "evidence": "Direct from Theorem 1: (H1) and (H2) hold for any packing.", "files": ["tex/strut4_lemma.tex"]}
- {"claim": "Without the angle window, Theorem 1 is false at delta=0.03 with u_min=-9/50.", "status": "VERIFIZIERT-EXAKT", "evidence": "Witness with exact rational poses, checked in arb by negctl.py: core within delta, strict disjointness, u>=-0.18, phi=27.77 deg, h=1.49513...<3/2. Both checkers reject it under all codes at radii 0 to 1e-4.", "files": ["data/witness_d03u18.json", "code/negctl.py", "logs/negctl.json"]}
- {"claim": "STRUT-4 (the strut row) for all packings with side<=U whose core is within 0.02 or 0.03 of E1, without assuming (H3)/(H4).", "status": "OFFEN", "evidence": "Needs the per-configuration localisation SLIDE-4 of square 4, via the chain wall-2-9-13-4. slot_exact's union localisation gives only u4>=-0.1847 at rho<=0.01, which is weaker than the -0.18 of D03u18/D02u18.", "files": ["tex/strut4_lemma.tex"]}
- {"claim": "Chain-model extent of square 4: min u4 = -0.1350/-0.1361/-0.1374/-0.1387 and theta4-theta_B in [-5.0,7.7]/[-7.7,9.0]/[-10.3,10.2]/[-12.9,11.2] deg at delta 0.02/0.03/0.04/0.05.", "status": "FLOAT", "evidence": "fl_extent.py: all 13 core squares in independent delta-boxes, 4-13-9-2 free, SLSQP with 8 starts. Local optima, so these are inner estimates.", "files": ["code/fl_extent.py", "logs/fl_extent.log", "logs/fl_extent2.log"]}
- {"claim": "With square 13 present and u13>=c13 (c13 in [-0.17,-0.14]) at delta 0.03: min u4 = c13-0.0102 and theta4-theta_B in [-7.7,12.7] deg. So D03u18's hypotheses follow if c13>=-0.1698; the chain model gives u13>=-0.1326.", "status": "FLOAT", "evidence": "fl_slide4.py, 6 starts per extremum.", "files": ["code/fl_slide4.py", "logs/fl_slide4.log"]}
- {"claim": "Under (H3) with u_min -0.16 and the +-20.3 deg window, min h over STRUT-violating configurations is 1.5457/1.5182/1.4918 at delta 0.03/0.04/0.05. At 0.05 the square-4-alone interface fails, also with a 15 deg window (1.4965) and with (-0.15, 13 deg) (1.49993). It holds only for u_min=-0.14 (1.5133).", "status": "FLOAT", "evidence": "fl_umin_ang.py, 20 starts.", "files": ["code/fl_umin_ang.py", "logs/fl_umin_ang2.log"]}
- {"claim": "Layer-1 cost grows about 3.5x per +0.005 in delta: 34,151 / 164,859 / 578,403 / 2,018,342 leaves at 0.02 / 0.025 / 0.03 / 0.035. At 0.04 it did not close within 1e7 nodes (5.99M leaves, queue 4.09M and growing).", "status": "FLOAT", "evidence": "Measured runs. These are search statistics, not certificates (0.035 was not checked).", "files": ["logs/run_scaling.log", "logs/scal_d0.04_full.log", "logs/scal_d0.04_full.err"]}

## key_numbers
- strut4_certified_radius (unconditional) = 0
- conditional radius 0.03: D03u18 3,218,308 leaves; D03 578,403 leaves
- conditional radius 0.02 (all angles): D02u18 4,956,076 leaves; D02 167,908 leaves
- second checker: N/N on all four certificates, 0 bisections; negative controls 9/9 rejected by both
- FLOAT margin min h - 3/2: 0.0457 (D03), 0.0229 (D03u18)
- FLOAT chain-model localisation at 0.03: u4 >= -0.1361, |theta4-theta_B| <= 9.0 deg (margins 0.044 / 11 deg to D03u18)
- FLOAT: min h under (H3),(H4) = 1.4918 < 3/2 at delta 0.05
- CPU about 1.5 CPU-h of 3

## open_issues
- SLIDE-4 (OFFEN): for packings with side <= U+1e-4 and core within 0.03 of E1, square 4 satisfies u_B.(a4-a8E1) >= -9/50, |theta4-theta_B| <= about 20.3 deg and lies in the centre box [5/2,39/10]x[27/20,57/20]. This needs the labelling from s12b's capacity step and a per-configuration chain 2-9-13-4.
- The centre-box part of (H3) (upper bounds 39/10 and 57/20) must also be supplied by single-square exclusion at 0.03.
- The theta window (H4) is needed at 0.03 but not at 0.02.
- The chain-model FLOAT extents are local optima (inner estimates), not bounds.
- At 0.05 the square-4-alone interface is geometrically insufficient (FLOAT).

## next_steps
- Launch a SLIDE-4 task at delta=0.03 targeting the D03u18 hypotheses, in two stages: (i) joint branch and bound over (9,13) with square 2 and the walls, giving u13 >= -0.165; (ii) joint branch and bound over (13,4) with the core boxes of 3, 12, 8, 16, 5, 0, giving (H3) with -9/50 plus (H4). Reuse the search/check1/check2 architecture. Estimated 1-3 CPU-h.
- Coordinate with p2-s12b-types so the capacity/labelling output (4-region, clusters of 2, 9, 13) matches the SLIDE-4 hypotheses.
- After SLIDE-4, S1.3 can use the Corollary with the D03u18 certificate at delta*=0.03.
- For delta=0.05, carry square 13 as a variable in the strut branch and bound (chain-model margin 0.023, FLOAT). Extrapolated cost with the square-4 interface would be about 9e7 leaves anyway.

## corrections_to_prior_work
- G1/scout framing 'the obstacle is the enclosure method, not the geometry' is only half right. Per configuration, the strut row closes at 0.03 given a localisation of square 4. But that localisation (slide bound and window) is itself a chain problem, and the union method cannot deliver it: it gives -0.1847 where at least -0.18 is needed. At 0.05 the square-4-alone interface fails geometrically (FLOAT).
- The per-configuration target should be the strut row h4>=3/2 (what chart B' uses), not the STRUT inequality tan(|phi|/2) <= 1/2-|beta|. The latter fails at loose slots in the relaxed model (FLOAT min -0.0047 at 0.03), where h>=3/2 holds directly.
- The scout's remark that 'square 4 alone can move into 13's slot' is confirmed exactly by a VERIFIZIERT-EXAKT witness (delta 0.03, u=-0.18, phi=27.8 deg, h=1.49513).

## cpu_hours_used
```
1.5
```
