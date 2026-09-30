# RESULT sb1-chart (SEMI-Burns part 1: chart and FLOAT feasibility)

- **Dir:** /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb1-chart
- **Main deliverable:** SEMI_BURNS_SPEC.md (chart definition, core, free squares and slots, radii and margins, evidence).
- **Alert:** none. No packing with side < U was found; the smallest values are E1 itself (L = U to 1e-15, FLOAT) in balls
  that are too large.
- **Time:** 14:56-17:06 CEST (30 Sep 2026), well inside the 360-min budget. **CPU:** about 1.5 CPU-h of 2 (all at nice 19, one process at a time; includes about 0.3 CPU-h of killed over-sized runs).

## Gate report

SB1: core/free squares = core C = {3,14,11,10,16,13,9,4} (Burns pocket = h-word, links L1, L6-L11; S4 labels, F2 frame);
free = chain sliders {1,6,8} + loose {0,2,5,7,12,15} (2 = rattler), each in one of 9 fixed slots in 207/207 family
members with L-T < 0.01 (FLOAT); chart = LOCAL-E1 Def. 4.1 (anchored at (0,0), min over D4 x injective labellings,
sup norm over the 8 core squares) plus three slides (S14 along the block axis u, slot [-0.15,0.05]; S4 along v,
[-0.26,0.05]; S16 along the top wall, [-0.08,0.05]) and the family parameter beta (collective block rotation):
|rigid rows| <= r_p, |block dtheta - beta| <= r_a, |frame dtheta| <= r_f, beta in I_beta; recommended
SB-rec = (r_p 0.15, r_a = r_f 2 deg, I_beta [-6,+3] deg), SB-rec3 = (0.15, 3 deg, [-5,+2] deg) for 2-deg residual boxes,
minimal SB-core = (0.06, 2 deg, [-5,+2] deg);
FLOAT largest radius (r_p, r_a) with margin 1e-4 / 5e-4 = r_p 0.57 / 0.57 (at r_a 2 deg, I_beta [-6,3]); lowest
absolute block angle beta_lo - r_a = -10.5 / -10.27 deg (r_p 0.1); at block -10.5 deg r_p 0.1 / 0.075; upward
>= +11 deg and r_f >= 10 deg (no limit found); min L over SB-rec = L_B = U + 2.118e-3 (Burns itself);
limiting configuration = E1 only: near copy = pocket block rotated by -10.56 deg (S11 +0.083, S16 -0.099 in its slot),
far copy = positions 0.581 at beta -0.17 deg; exact (2-path) upper bounds U+1.085e-4 in SB(0.1,1deg,[-9.5,3]),
U+5.47e-4 in SB(0.1,1deg,[-9.25,3]), U+5.31e-4 in SB(0.075,1deg,[-9.5,3]), E1 inside SB(0.2,6deg,[-6,3]) and
SB(0.6,2deg,[-6,3]); delta-band and shadows inside? = yes: all 149 stored exact family members with L-T < 0.01
(both shadows, band, census, mirror copy) VERIFIZIERT-EXAKT inside SB-rec and SB-core (2 paths, 149/149), all 57 atlas
Burns variants inside (FLOAT), shadow gauges 0.010 (f10_c4) / 0.017 (f11_c3); handover needs met? = 2c residual boxes
(0.05 / 1-2 deg): yes -- prototype exact handover test (2 paths): boxes 0.05/1 deg around all 149 exact members
149/149 (SB-rec), 0.05/2 deg and 0.10/2 deg 149/149 (SB-rec3; SB-rec 137/149), 0.20/2 deg 0/149, NCs rejected; e3 rim siblings: positions yes (need <= 0.105 + 0.006),
angles NO as they stand (0/95 and 0/38 members sit in siblings with all pocket angle classes <= 3.1 deg; classes
[0,45] or [38.6,45]) -> split pocket angles to <= 2 deg and resolve tied classes (corner n = 4, mid n = 2) first.

## Summary

See SEMI_BURNS_SPEC.md for tables. Key points:

1. **Rigid core = pocket.** The full 11-square Burns word is not rigid across the family (9/57 atlas Burns variants
   rearrange the chain; f11_c3 slides the 2-stack 6/8 by 0.30). The pocket {3,14,11,10,16,13,9,4} is common to all
   304 family configurations and rigid up to three slides (S14 along u, S4 along v, S16 along the top wall) and the
   collective rotation beta of the block. Burns, M2, L3 and E1 lie on one beta-axis (0, -0.87, -9.96, -10.56 deg).
2. **Chart.** delta^B(P) = min over g, pi, beta in I_beta of the normalised sup over rigid rows, slide-slot distances and
   angle rows (Section 3 of the spec). Exact rational reference F2 (VERIFIZIERT-EXAKT packing), exact rational axes.
3. **FLOAT feasibility.** Multistart SLSQP (separating-line formulation) with family/atlas/E1-copy seeds, basin hops and
   random stress tests; independent fixed-L penalty formulation agrees. min L over SB-rec = L_B = U + 2.118e-3.
   The ball minimum stays L_B until E1 enters: through beta (block <= -10.27 deg for margin 5e-4) or through positions
   (r_p >= 0.58, far copy). Band cost: 7.5e-4 per deg downwards, about 1e-2 per deg upwards (chain).
4. **Exact statements.** (a) F2 packing; (b) 149/149 exact family members inside SB-rec and SB-core; (c) upper bounds
   showing where the margins fail (E1 branch). All two-path, with negative controls.
5. **Handover.** 2c boxes fit; rim siblings need angle splitting and tie resolution first; SB-rec also contains
   stored variants of 29 other h-word-type levels (M2, 4.681690, 4.683028, ...; all L > L_B).
6. **For sb2 (VERMUTUNG).** The word LP alone covers only ~0.2 deg relative windows (S4.1), far below r_a = 2 deg;
   the certificate needs the free squares (slot confinement) or 17-square leaves. For beta > 0 the pocket bound h alone
   drops to U + 4.7e-4 at block +1.8 deg: a pocket-only certificate with margin 5e-4 must keep the block <= +1.7 deg.

## Open / unfinished

- No lower bound is proved here (sb2's job); every 'min L >= ...' statement is FLOAT.
- Handover checker for tied tbnb nodes (ties n = 4 / n = 2, angle splits of the rim siblings) not written.
- The 57 atlas Burns variants are float data (membership FLOAT only); f11_c3 r.2 treated by mirror symmetry (FLOAT premise from fa-nearpack).

## Claims

| Status | Claim | Evidence |
|---|---|---|
| VERIFIZIERT-EXAKT | F2 (burns_F2_exact.json, sha256 c84301ab...) is a packing in [0, L_F2]^2, L_F2 = L_B + 9.4e-12 | code/exact_ref.py exit 0; NCs rejected; le4 verified before |
| VERIFIZIERT-EXAKT | All 149 stored exact family members with L-T < 0.01 lie in SB-rec and in SB-core | member_cert.py, 2 paths 149/149 each, exit 0; NC tiny radii 0/149 |
| VERIFIZIERT-EXAKT | Upper bounds: SB(0.1,1,[-9.5,3]) contains a packing with L' = U+1.0848e-4; (0.075,1,[-9.5,3]) U+5.3057e-4; (0.1,1,[-9.25,3]) U+5.4704e-4; (0.1,1,[-9,3]) U+1.00011e-3; (0.065,1,[-9.5,3]) U+1.16512e-3; (0.2,6,[-6,3]) and (0.6,2,[-6,3]) U+7.4e-9 | verify_ub.py + verify_ub_arb.py exit 0 each; NCs rejected |
| VERIFIZIERT-EXAKT | min L over SB-rec <= L_B: F2 itself lies in SB-rec (gauge 0; exact reference) | exact_ref.py; chart rows vanish at F2 |
| FLOAT | min L over SB-rec = L_B (no configuration below L_B); also for r_p <= 0.57, r_a up to 6 deg with beta in [-2,2], r_f <= 10-20 deg, block up to +11 deg | runs L2-L6, S1, S2, F1 (thousands of endpoints) |
| FLOAT | Margins: 5e-4 needs block >= -10.27 deg (r_p >= 0.083) and r_p < 0.58; 1e-4 needs block >= -10.5 deg | L3, L4, L6 ladders; F2 bracket (5e-4, 6e-4] |
| VERIFIZIERT-EXAKT | Prototype handover (sb_handover.py Fraction+arb, sb_handover_iv.py mpmath-iv): residual boxes 0.05/1 deg around all 149 exact members are inside SB-rec for every L in [L_min, U] (translation lemma, mu = 5e-4; conditional on L_min = 4.66001, Kleddamag, EXTERN); 0.05/2 and 0.10/2 deg inside SB-rec3 (149/149) | handover_test*.py; both paths agree on every box; NCs (E1 box, shifted S11, width 0.4, angle 6 deg) rejected |
| FLOAT | Pocket slides, slots of the 9 free squares (207/207), beta band [-3.7, +1.0] deg for L-T < 0.01 | pocketdev.py, slots.py, famgauge2.py |
| FLOAT | e3 rim siblings: 0/95, 0/38 angle-localised; position-localised 67/95, 23/38 need r_p <= 0.105 | rimcmp.py, rimcmp2.py |
| WIDERLEGT | "The Burns word is the rigid core of the family" (natural assumption) | 9/57 atlas variants and f11_c3 break the chain |
| VERMUTUNG | E1 is the only configuration that limits SEMI-Burns balls around the recommended shape | all searches; atlas has no other level below L_B |

## Milestones

| Milestone | Reached | Detail |
|---|---|---|
| Burns data collected, core/free squares identified | yes | 304 family configs + 235 atlas; pocket core, 3 slides, beta axis, 9 free-square slots |
| Chart defined (LOCAL-E1 Def. 4.1 + slides + beta, anisotropic) | yes | SPEC Section 3; exact rational reference and axes |
| FLOAT feasibility ladder with margins 1e-4 / 5e-4 | yes | profiles, ladders, stress tests, independent fixed-L check; limit = E1 only |
| Family, delta-band and both shadows inside | yes | 149/149 exact members (2 paths) in SB-rec, SB-rec3, SB-core; 57/57 atlas variants FLOAT |
| Comparison with handover needs | yes | prototype exact handover test (2 paths); rim siblings need angle splits + tie resolution |
| SEMI_BURNS_SPEC.md delivered | yes | main deliverable |

## Key numbers

- L_B - U = 2.118e-3 (Burns); f10_c4 shadow L_B + 1.9e-9, f11_c3 L_B + 2.23e-4 (beta -0.168 deg).
- Beta axis: M2 -0.87 deg, L3 -9.96 deg, E1 -10.56 deg (S11 +0.083, S16 -0.099); far E1 copy at positions 0.581.
- Band cost: 7.5e-4 per deg (beta < 0), about 1e-2 per deg (beta > 0, chain).
- E1 branch at the lowest block angle (r_p 0.1): -8: U+5.1e-3, -9: U+2.95e-3, -9.5: U+1.95e-3, -10: U+1.0e-3, -10.25: U+5.47e-4, -10.5: U+1.085e-4.
- Stiffness: every rigid direction >= 3.2e-3 above L_B at 0.05 / 2 deg.
- Pocket bound h alone: U+4.7e-4 at block +1.8 deg (margin 5e-4 needs block <= +1.7 deg).
- Rim siblings: position needs r_p 0.072-0.075 (max 0.105); 0/95 and 0/38 angle-localised.

## Next steps

1. sb2: prove L >= U + 5e-4 on a SEMI-Burns ball. The word LP alone cannot (0.2-deg windows). Plain tiling of SB-rec3
   with g10-size boxes would need ~1e10 boxes (13 rigid rows, 8 angles): either a relaxation using the stiffness
   (>= 3.2e-3 per 0.05 / 2 deg, margin 1.6e-3) or a smaller chart (r_p 0.06-0.09, r_a 1-1.5 deg; handover hit rates
   in SPEC Section 6) plus slot confinement for S1, S6, S8 and the loose squares.
2. Exact handover checker for tied tbnb nodes (D4 images, n = 4 corner and n = 2 mid ties, core assignment), adapting
   a3a-semi-handover; the prototype sb_handover.py covers n = 1 boxes in the Burns orientation.
3. Split the pocket-square angle classes of the 447 open e3 rim siblings into <= 2-deg pieces; hand the family pieces
   to SEMI-Burns, close the rest with LP/g10.
4. Keep I_beta's lower end at -5/-6 deg (E1 branch >= U + 5.1e-3); do not push towards E1 (-10.56 deg).

## Corrections to prior work

- None of the inputs is contradicted. Clarifications: e3's band parameter phi is the rotation of ONE pinned square
  (e3_band.py); the collective block rotation beta of the family spans [-3.7, +1.0] deg for L - T < 0.01 and the
  beta-profile slope (7.5e-4 per deg) matches e3's 0.0008|phi|. The 11-square word of S4.2 is not the family core
  (as le4 already found for 31/57 variants via L2); the pocket is.
