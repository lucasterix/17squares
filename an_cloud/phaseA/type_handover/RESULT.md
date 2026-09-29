# RESULT a3b-type-interface (29 Sep 2026, 19:04-20:10 CEST)

Dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/A/a3b-type-interface
(STATE.md, RESULT.md, MANIFEST.json, run_all.sh, code/, runs/, tex/type_handover.tex + .pdf). No packing below U was found or computed (no ALERT).

## Gate report
A3b: hypotheses extracted for S1.6/Burns/L3/Cantrell/M2 = 5/5 (plus the h-word = S4.2 pocket sub-word = g4a M2 word; tex Table 1 and
all link tables; data in code/types_def.py; S1.6's W* rebuilt from its 1,756 certified cells, matching S1.6's own counts 28/91/741/595/110/191).
Box tests specified = yes (tex Thm 3.8): (0) multiplicities; (a) T1-T3 in the theorem's own coordinates, exactly via half-angle tangents
(S1.6: W* coverage lemma); (b) forcing cells as a Lemma-C-type interval test (every non-candidate separating option strictly infeasible);
(c) scaling: every cell is convex and contains 0, so the test at side T covers every L <= T; no L_min and no anchoring are needed.
Prototype checker type = S4.2 Burns with the full protocol; the engine is generic and was run for all five types.
Primary: exact rationals. Independent: arb balls.
Tests/NCs:
- Burns: 30 positive + 14 negative, 44/44 agree in both programs.
- All types, chain-aligned bnb2 nodes: 15 positive + 33 negative, 48/48 in both.
- Window-gap boxes: 822 certified + 552 NCs (1.5x radius), both programs agree.
- 2,240 random residual nodes: both programs agree on every verdict.
- End-to-end auto-certificate: 28/28 typed nodes certified, with controls.
- FLOAT: 164,400 poses, 0 violations.
Window gap per basin: accepted cube half-widths r_a / r_p at side T, compared with res_pos 0.02/0.05 and res_deg 1/2 deg.

| basin | theorem | r_a | r_p |
|---|---|---|---|
| E1 | S1.6 | 0.010 deg | 0.025 |
| E1 | SEMI-E1 (a3a) | 1.72 deg | 0.0239 |
| Burns | h-word 0.15 | 0.075 deg | median 0.057 (min 0.0009; 53/57 variants >= 0.02) |
| Burns | S4.2 | 0.05 deg | median 0.042 |
| L3 | g4b B | 0.05 deg | 0.025 |
| M2 | h-word | 0.075 deg | 0.053 |
| Cantrell | arch A | 0.05 deg | 0.113 |
| 4.681690 | h-word | 0.075 deg | 0.047 |
| 4.681980, 4.681990, 4.682716 | arch A-ext / A-far | 0.05 deg | 0.092 |
| X000/C425 | S1.6 | 0.05 deg | 0.024 |
| 4.683028, 4.683484, 4.683831 | h-word | 0.075 deg | 0.044 |
| B012, 4.683014, 4.683018, 4.683507, 4.685293, X000/local_w0_284 | none | - | - |

- No residual size combination is accepted for any basin.
- The angle gap is x7-40 (x50-200 for S1.6 at E1). Positions are adequate at res_pos 0.02.
- Realistic off-centre nodes are accepted 40/40 at (0.02, at most 2 chain intervals = 0.034 deg) for all 7 typed basins, and 0/40 at 8 intervals (0.135 deg) and at 1 deg.

Recommendation:
- Close the angle gap mainly by finer, adaptive B&B localisation. Near typed basins the word squares' angles must reach w/2: about 2 chain intervals at w = 0.1, 4 for the h-word at 0.15. Positions need res_pos 0.02.
- Phase B2:
  - new types for the 5 untyped levels and for X000/local_w0_284;
  - boundary-branch cells for the 4 nearly degenerate Burns variants;
  - modest widening (arch to about 0.3 deg).
- E1 and L3 go to SEMI-E1 (a3a).

## Summary
**What the type theorems assume.** The five certified open types have one common form (tex Section 2, Table 1):
- S1.6 T_E1(W*);
- S4.2 T_B, Thm 5.1 and Cor 5.2;
- the h-word, i.e. S4.2's pocket sub-word, which is g4a's M2 word under sigma(x,y) = (L-y, L-x);
- g4b's arch type (Thm A, A-ext, A-far/-bis);
- g4b's L3 type (Thm B, B-bis, B-far/-bis).

Each consists of:
- a labelled word in the type's fixed frame, with D4 applied to the whole packing;
- (T1) a domain condition on the hub/common angles;
- (T2) relative-angle windows along a tree;
- (T3) frame-tilt windows;
- (T4) open octagon forcing cells F_j, given by candidate normals N_j and transverse axes T_j.

They impose no condition on L, on absolute positions, or on the other squares, and they are not anchored. The conclusion is L >= U + 1e-5; for S1.6 it is L >= U + 5e-6 or handover to SEMI-E1, and Cor 5.6 then excludes L < U.

**The handover test.** A handover certificate is (type, domain, D4 element g, labelling, representative rule). For a bnb2 residual node the test is exact:
- (a) Angles are compared through tau = tan(phi/2) of the representatives, with rigorous rational bounds for the degree constants.
- (b) For each forcing cell, sup|m.Delta| < rho_lo for the transverse axes and inf n.Delta > -rho_lo for the candidates, by interval arithmetic over the two boxes and angle pieces. Both programs refine a failing link once by splitting the angle pieces 8x8.
- (c) The cells are convex and contain 0, and scaling multiplies Delta by L/T <= 1. So the node test at side T is valid for every L <= T.

Theorem 3.8: if the test passes, no 17-square packing with L < U lies in the node.

**Prototype.**
- code/handover.py (primary): Fractions, sweep-based W* coverage.
- code/handover_arb.py (independent): arb radian balls, its own representative rule and coverage algorithm.
- code/auto_cert.py: builds certificates end to end from the atlas (D4 image matching plus le4 embeddings) and decides them with both programs.
- The Burns protocol, all-type controls, window-gap boxes, random residual nodes and FLOAT validation are all consistent (counts above).

**Window gap.**
- For exact-pattern basins, T2 forces r_a <= w/2. The measured values equal w/2 (S1.6 at E1: 1/100 deg).
- Positions: r_p = 0.023-0.025 for the S1.6 and L3 embeddings, 0.044-0.057 (medians) for the h-word basins, 0.09-0.11 for the arch basins.
- The residual sizes planned for 2c (1-2 deg) are 7-40 times too coarse in angle.
- Widening windows that far is ruled out for the relaxed-LP method (FLOAT evidence from S4.2 NC1/NC8, g4b and the S1.6 margin rule).
- Hence adaptive angular localisation near typed basins, plus B2 for untyped levels and degenerate cells.

## Claims
- [BEWIESEN] Handover theorem (tex Thm 3.8) and Lemmas 3.2 (representatives), 3.3 (half-angle tangents), 3.4 (cell implication, Lemma-C type), 3.5 (scaling/no anchoring: cells convex with 0 in F_j) and 3.7 (S1.6 W* coverage). These hold modulo the EXTERN type theorems; for S1.6 also modulo SEMI-E1 Thm C. File: tex/type_handover.tex.
- [VERIFIZIERT-EXAKT] Burns S4.2 prototype protocol.
  - Primary: 30/30 positives accepted, 14/14 negatives rejected, exit 0.
  - arb replay: 44/44 agree, exit 0.
  - Negative controls: angle > w/2, rp 0.2, wrong D4, swapped labels, s up to 3/2, narrowed hub domain, tampered link, multiplicity, frame tilt > w, displaced square, wrong type domain, widened hub class, plus 2 informative.
  - Files: runs/proto_tests.json, runs/proto_cases_arb.json.
- [VERIFIZIERT-EXAKT] All five types on chain-aligned bnb2 nodes: 48/48 (15 positive, 33 negative) in both programs. E1 in S1.6 passes only with single chain intervals. Files: runs/proto_tests_all.json, runs/proto_cases_all_arb.json.
- [VERIFIZIERT-EXAKT] Window-gap table (276 rows: variant x type x domain; tex Table 2; runs/gap_table.md). 822 certified cube boxes are accepted by both programs; 552 NCs (1.5x radius + 0.001) are rejected by both; exit 0.
- [VERIFIZIERT-EXAKT] Random off-centre, grid-aligned residual nodes around 8 basins, 2,240 nodes: both programs agree on every verdict.
  - (0.02, 1 or 2 chain intervals): accepted 40/40 for all 7 typed basins.
  - 5 intervals: 0-40/40.
  - 8 intervals and 1 deg: 0/40.
  - (0.05, 2): 39, 40, 40, 40, 40, 23 and 7 of 40.
  - E1: only 1 interval.
  - File: runs/residual_sim.json.
- [VERIFIZIERT-EXAKT] End-to-end auto_cert.
  - 28/28 nodes around typed basins, in random D4 normalisation at (0.02, 1-2 intervals), were certified by both programs.
  - 0/14 at 1 deg.
  - E1: 2/2 with 1 interval, 0/4 otherwise.
  - Untyped B012 and X000/local_w0_284: no candidate, 0/12.
- [FLOAT] All 18 atlas levels with L-U <= 0.01 (117 variants) have E1's frame pattern at D = 4/5, side T. The smallest distance of a scaled coordinate to the threshold is 0.029 (Burns). File: runs/frame_patterns_tier1.json.
- [FLOAT] 164,400 random poses in accepted boxes (with random s in [L_min/T, 1]): 0 violations of T2-T4. 492/552 rejected boxes show a float violation within 200 samples.
- [VERMUTUNG] Windows of 1-2 deg (needed for res_deg = 1 deg residuals) cannot be certified with the relaxed word LPs for any tier-1 basin. The FLOAT evidence is EXTERN:
  - S4.2 NC1 gives G < U at 0.6 deg;
  - S4.2 NC8 has a 0.25 deg chain box;
  - g4b estimates about 0.3 deg for the arch;
  - S1.6 certifies only where the margin is >~ w/30.

## Corrections to prior work
- le4-atlas-exact claims that the Burns h-word cell margin is at least 0.0295 (RESULT key numbers and level_table). This is inconsistent with its own per-variant records in runs/member_arb.json:
  - idx 43 has POCKET8 T4 slack 0.00226 (L6);
  - idx 32 has 0.00333;
  - idx 40 has 0.0152.
  - At the scaled basin, the exact margins here are 0.0027 and 0.0038.
  - Four of the 57 Burns variants therefore have nearly degenerate h-word cells.
- SCHNITTSTELLE_2c_E1.md §5 says the type windows are 0.1 deg. That holds for S4.2, arch and L3. The h-word is certified at 0.15 deg. S1.6's window W* ranges from 1/50 deg at E1 to 3 deg in the far field.
- The requirement is on relative angles: the per-square residual width must be <= w/2 for arbitrary placement.

## Open (OFFEN)
- Whether the charge-LP B&B can localise angles to about 2 chain intervals near the basins, and at what cost.
- No bnb2 residual leaves exist yet to run the checker on.
- The five untyped levels and X000/local_w0_284.
- The 4 nearly degenerate Burns variants.
- The type theorems are EXTERN.

## CPU
About 0.36 CPU-h of 1 CPU-h, all at nice 15 and single-threaded. The largest item is the rerun of the window-gap bisection with 8x8 refinement (540 CPU-s). run_all.sh reproduces everything in about 13 minutes wall-clock.
