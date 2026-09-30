# SEMI-Burns, part 1: chart and FLOAT feasibility (sb1-chart)

Dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/F2/sb1-chart (code/, data/, runs/, ub/).
Status labels as in the programme: BEWIESEN, VERIFIZIERT-EXAKT, FLOAT, VERMUTUNG, WIDERLEGT, OFFEN.
No packing with side < U was found anywhere (no ALERT). The smallest values found are E1 itself (L = U to 1e-15,
FLOAT) in balls that are too large, see Section 4.

**Kurzfassung (deutsch).** Starr über die ganze Burns-Familie ist nur die Tasche (h-Wort, Glieder L1, L6-L11):
Kern C = {3, 14, 11, 10, 16, 13, 9, 4}. Die Kette {1, 6, 8} und die losen Steine {0, 2, 5, 7, 12, 15} sind frei, liegen
aber in allen 207 Familienmitgliedern (L - T < 0,01) in je genau einem festen Slot. Die Karte ist LOCAL-E1 Def. 4.1
mit drei Gleitschienen (S14 längs u, S4 längs v, S16 längs der Oberwand) und dem Familienparameter beta (kollektive
Drehung des Blocks). Empfohlen: r_p = 0,15, r_a = r_f = 2°, beta in [-6°, +3°]. FLOAT: minimales L über diese Kugel
ist L_B = U + 2,118e-3 (Burns selbst); beide Schatten und das ganze Band liegen innen (Maß <= 0,57). Einzige
begrenzende Konfiguration: E1, erreichbar über beta = -10,56° (Blockdrehung) bzw. über eine Positionskopie bei
r_p = 0,58. Die 2c-Restboxen (0,05 / 1-2°) passen; die e3-Randgeschwister passen in der Position (Bedarf <= 0,105),
ihre Winkelklassen müssen aber erst auf <= 2° geteilt und die gebundenen Klassen (Ecken n = 4, mid n = 2) aufgelöst werden.

## 1. Burns data

- **Reference packing F2** (chart origin): `/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact/data/burns_F2_exact.json`,
  SHA-256 c84301ab5af66bffc84bba9cb0a9e2ba2c71120343cf3b77fbf8d5dd0f2bb0bc. Exact rational centres and exact rational
  Pythagorean (cos, sin); side L_F2 = 4677648294974493/10^15 = L_B + 9.4e-12, L_B = 4.677648294965133020 (le4 polish;
  Burns quintic root 4.67764829496513302001..., S4.1). Labels = S4.1/S4.2 labels, Burns frame (burns_open.tex Sec. 1).
  - VERIFIZIERT-EXAKT: F2 is a packing of 17 unit squares in [0, L_F2]^2 (code/exact_ref.py, Fraction SAT, 136 pairs,
    exit 0; negative controls "L - 1e-9" and "S14 moved by 1e-3" rejected). le4 verified it independently before.
- **Family data used** (data/family.json, 304 FLOAT configurations; all but the atlas ones were exact-verified by their producers):
  F2; the 57 atlas Burns variants (le4 atlas_configs.jsonl); the exact shadows f10_c4 r.0.4 (L_B + 1.9e-9) and
  f11_c3 r.1 (L_B + 2.23e-4) from fa-nearpack; e3's 24 band configurations and 219 census configurations (L - T < 0.03,
  exact-verified by e3) and e3's mirrored copy (T + 0.00393). Plus all 235 atlas configurations (data/atlas_all.json).
- **Burns structure (FLOAT unless stated).**
  - Burns word (S4.1): 11 squares {3,14,1,4,6,8,11,10,9,13,16}, chain 3-14-1-4-6-8 (bound f(b)), pocket 3-14-11-10-16 with
    strut 13-9-4-10 (bound h(b)); L_B = f(b_B) = h(b_B), b_B = 50.368 deg (signed block angle -39.632 deg).
  - The full word is NOT rigid over the family: in 9 of the 57 atlas Burns variants (exactly L_B) the chain part is
    rearranged (word chart distance > 0.3 / 10 deg); in f11_c3 the 2-stack S6/S8 slides 0.30 down the right wall and S1, S4
    slide 0.18 along the block faces. f11_c3's L equals h(50.20 deg): the pocket is binding, the chain slack.
  - f10_c4 shadow = Burns (L_B + 1.9e-9), with S14, S1, S4 slid about 0.1 along the block face and the rattler moved.
  - The **pocket** {3,14,11,10,16,13,9,4} is common to all 304 configurations. Up to three slides it is rigid:
    S3, S11, S10, S13, S9 fixed to 3e-3 at the Burns level (L - T < 0.0025, 88 configurations).
  - Burns, M2, L3 and E1 lie on ONE collective-rotation axis of the pocket block (same frame S3, S13, S9; S16 slid along
    the top wall): beta = 0 (Burns, L_B), -0.87 deg (M2, 4.678926, positions <= 0.009), -9.96 deg (L3, 4.678575,
    positions <= 0.081), -10.56 deg (E1 = U, positions <= 0.083, S11 dx = +0.083, S16 dx = -0.099).
  - h(b) > U for all b (S4.1, VERIFIZIERT-EXAKT), min h = U + 1.27e-4 at b = 53.43 deg (beta = +3.06 deg).

## 2. Core, free squares, slides and slots

**Core** C = {3, 14, 11, 10, 16, 13, 9, 4} (the h-word/pocket squares). Block K = {14, 11, 10, 4}, frame F = {3, 16, 13, 9}.

Reference poses (F2, float display; exact data in the file):

| square | role | x | y | theta (deg) |
|---|---|---|---|---|
| S3 | corner BL, L1 | 0.500000 | 0.500000 | 0 |
| S14 | block, L1/L6 | 1.255555 | 1.437564 | -39.6319 |
| S11 | block, L6/L7 | 1.795552 | 2.288767 | -39.6319 |
| S10 | block, L7/L8/L11 | 2.536377 | 2.973643 | -39.6319 |
| S4 | block, L8/L9 | 3.306536 | 2.335790 | -39.6319 |
| S16 | top wall, L11 | 2.161452 | 4.177648 | 0 |
| S13 | corner BR, L10 | 4.176083 | 0.500000 | 0 |
| S9 | right wall on S13, L9/L10 | 4.177648 | 1.500000 | 0 |

**Slides of the core** (FLOAT, over the family, displacement from F2 after the best D4/labelling; u = direction of S14's
axis at -39.63 deg, v = u rotated by +90 deg):

| square | slide direction | Burns level (L-T<0.0025) | L-T<0.01 | L-T<0.03 | normal coordinate |
|---|---|---|---|---|---|
| S14 | u (along the L1/L6 faces) | [-0.127, +0.021] | [-0.159, -0.072] | [-0.184, -0.064] | v: <= 0.017 (0.039) |
| S4 | v (along the L8/L9 faces) | [-0.230, 0] | [-0.255, -0.004] | [-0.283, -0.018] | u: <= 0.010 (0.027) |
| S16 | x (top wall) | [-0.054, +0.016] | [+0.001, +0.024] | [-0.032, +0.044] | y: <= 0.007 (0.028) |
| block | collective rotation beta | [-0.17, 0] deg | [-3.7, +1.0] deg | [-5.4, +3.2] deg | relative: <= 0.2 / 3.7 / 5.4 deg |

e3 also reported (FLOAT, single-square slide analysis in its own labels) an S16 slide of dy -0.14 at the shadow level:
covered by SB-rec/SB-rec3 (slot [-0.08, 0.05] + r_p 0.15 = [-0.23, 0.20]), only just by SB-core ([-0.14, 0.11]).
Its slides {1,2,13} (f10_c4 labels) are S4 (in its slot), S1 and S6 (free); slot 12 and the rattler 6 are free squares.

**Free squares and their slots** (FLOAT, code/slots.py): after matching the core, each of the 207 family configurations
with L - T < 0.01 has exactly one free square in each of nine slots (207/207 for every slot, 0 unassigned):

| slot (F2 square) | kind | x range | y range | theta range (deg) |
|---|---|---|---|---|
| S1 | chain slider (block face) | [2.410, 2.567] | [1.440, 1.651] | [-43.6, -38.8] |
| S6 | chain 2-stack, right wall | [3.958, 4.185] | [2.829, 3.184] | [-43.0, +44.9] |
| S8 | TR corner (slides down the wall) | [4.169, 4.185] | [3.857, 4.184] | [0.0, +1.0] |
| S2 | rattler (interior) | [1.310, 1.377] | [3.273, 3.317] | [-44.2, +44.8] (free) |
| S0 | top wall | [3.157, 3.185] | [4.000, 4.184] | [-1.3, +2.2] |
| S5 | bottom wall | [3.175, 3.185] | [0.500, 0.509] | [-1.0, 0.0] |
| S12 | bottom wall | [1.731, 2.065] | [0.500, 0.802] | [-44.6, +44.5] |
| S7 | left wall | [0.500, 0.707] | [2.380, 2.550] | [-43.3, +0.1] |
| S15 | TL corner | [0.500, 0.521] | [4.112, 4.185] | [-1.0, +1.0] |

The free squares are NOT part of the chart (the chain breaks in the family, the others rattle or slide); the slot table
is the input for a slot-confinement statement in sb2 (analogue of SEMI-E1's SLOT-CONFINEMENT), should the certificate
need the chain (it does for beta > 0, Section 6).

## 3. Chart definition (LOCAL-E1 Def. 4.1 with slides and the family parameter beta)

Let P be a packing of 17 closed unit squares in [0, L]^2. For g in D4 (acting on [0, L]^2, not rescaled: anchored at
the corner (0,0) exactly as LOCAL-E1), an injective labelling pi: C -> P and beta in R put, for q in C,
Delta z_q = centre(g pi(q)) - z_q^B and Delta theta_q = theta(g pi(q)) - theta_q^B reduced to (-pi/4, pi/4]
(the angle of a square is defined mod pi/2). u = (c14, s14) is the exact rational orientation of S14 in F2
(c14 = 296762401146601164/385326428527875085, s14 = -245781475680636677/385326428527875085), v = (-s14, c14).

Chart rows (all linear in the centres):
- rigid rows: q in {3, 11, 10, 13, 9}: e_x . Delta z_q and e_y . Delta z_q; q = 14: v . Delta z_14; q = 4: u . Delta z_4;
  q = 16: e_y . Delta z_16;
- slide rows: u . Delta z_14 in sigma_14, v . Delta z_4 in sigma_4, e_x . Delta z_16 in sigma_16, with slots
  sigma_14 = [-0.15, 0.05], sigma_4 = [-0.26, 0.05], sigma_16 = [-0.08, 0.05];
- angle rows: Delta theta_q - beta for q in K, Delta theta_q for q in F.

For radii r = (r_p, r_a, r_f) and a closed family interval I_beta:

    delta^B_{g,pi,beta}(P) = max( |rigid row|/r_p , dist(slide row, sigma)/r_p ,
                                  |Delta theta_q - beta|/r_a (q in K) , |Delta theta_q|/r_f (q in F) ),
    delta^B(P) = min over g in D4, injective pi, beta in I_beta,

and the SEMI-Burns ball is SB(r; I_beta) = { P : delta^B(P) <= 1 }. The minimum is over a compact set, so a minimising
triple exists; as in LOCAL-E1 nothing needs uniqueness of the labelling.

- **Invariance** under the family freedoms: slides of S14, S4, S16 inside their slots and the collective block rotation
  beta inside I_beta change nothing (distance 0 part); the free squares do not enter; D4 and relabelling are quotiented out.
- **Recommended parameters (SB-rec):** r_p = 0.15, r_a = r_f = 2 deg, I_beta = [-6 deg, +3 deg], slots as above.
  Absolute block angles then range over [-8, +5] deg around Burns's -39.632 deg. Variant **SB-rec3** = (0.15, 3 deg,
  [-5, +2] deg), same absolute block range, preferred when the residual boxes have 2 deg angle resolution (Section 6).
  Minimal variant **SB-core** = (0.06, 2 deg, [-5, +2] deg).
- For exact work (sb2): positions are exact rationals, u and v exact; angle rows can be tested with exact tan-half-angle
  bounds (the family parameter beta is a free real in I_beta; for a box of poses one needs
  max_K(theta_hi) - r_a <= beta <= min_K(theta_lo) + r_a intersected with I_beta non-empty).
- **Handover transfer** (as SCHNITTSTELLE_2c_E1 Section 3, centred placement): SEMI-Burns is a lower bound on L, so
  a packing P of side L < U + mu may be translated by any t in [0, U + mu - L]^2; with the stretched packing P_T of
  the frame programme and L in [L_min, U] (L_min = 466001/100000, Kleddamag, EXTERN) the uniform transfer term is
  (1 - L_min/T)(T/2 - 1/2) = 0.0061 (anchored without translation: 0.0139). It adds to r_p only.

## 4. FLOAT feasibility: minimal L over chart balls

Method (code/nlp.py, explore.py, profile.py, stress.py). All 17 squares free; the chart rows are linear constraints on
the core poses plus beta as a variable in I_beta; separation by one separating line (angle, offset) per near pair
(8 vertex inequalities per pair), containment by vertex inequalities; SLSQP minimises L; the pair set is re-selected
up to 3 times; every endpoint is re-checked by an independent float SAT test (tolerance 1e-9) and by the chart test.
Starts: family members and atlas basins (relabelled by the best D4/matching of the core, then projected into the ball),
the E1/Burns copies for every D4 element whose pocket angles match within 5 deg (SB1_ALLG), random perturbations and
basin hops. Controls: from Burns the solver stays at L_B to 1e-11; ball (0.10, 11 deg, beta = 0) and ball (0.2, 6 deg,
I_beta = [-6, 3]) contain E1 and the search finds U (positive controls for the search).

**4.1 Profiles in beta** (P1: r_p = 0.05, r_a = r_f = 1 deg, beta fixed; 85 starts + 8 hops each; min L - U):

| beta (deg) | -10.5 | -10 | -9 | -8 | -6 | -4 | -2 | 0 | +1 | +2 | +3 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| min L - U | 2.63e-3 | 2.50e-3 | 2.91e-3 | 4.38e-3 | 7.94e-3 | 7.82e-3 | 3.62e-3 | 2.118e-3 | 2.118e-3 | 1.19e-2 | 2.16e-2 |
| branch | E1 (S11 at r_p) | E1 | E1 | E1 | E1 | Burns band | Burns band | Burns | Burns | chain | chain |

The Burns band costs about 7.5e-4 per degree for beta < 0 (as e3's band) and about 1e-2 per degree for beta > 0 (the chain
f(b) binds, although the chain squares are free in the chart). The E1 branch descends to U towards beta = -10.56 deg.

**4.2 Ladders (beta free in I_beta; 30 starts + 10 hops, or more; min L - U):**

| r_p | r_a = r_f | I_beta (deg) | lowest block angle | min L - U | limiting configuration |
|---|---|---|---|---|---|
| 0.05 | 2 | 0 | -2 | 2.118e-3 | Burns (344 starts) |
| 0.075, 0.1, 0.15, 0.2 | 1, 2, 3 | [-6, 3] | -7 .. -9 | 2.118e-3 | Burns (all 12 balls) |
| 0.3, 0.4, 0.5 | 2 | [-6, 3] | -8 | 2.118e-3 | Burns |
| 0.3 | 3 | [-6, 6] | -9 | 2.118e-3 | Burns |
| 0.1 | 2 | [-6, 6], [-6, 9] | -8 | 2.118e-3 | Burns (block up to +11 deg) |
| 0.6 | 2 | [-6, 3] | -8 | 0 (U) | far E1 copy (positions 0.581, beta -0.17, relative 0) |
| 0.2, 0.3 | 4 | [-6, 3] | -10 | 1.00e-3 | E1 branch at the angle bound |
| 0.2 | 6 | [-6, 3] | -12 | 0 (U) | E1 inside |
| 0.1 | 1 | [-8.5, 3] | -9.5 | 1.95e-3 | E1 branch |
| 0.1 | 1 | [-9, 3] | -10 | 1.00e-3 | E1 branch |
| 0.1 | 1 | [-9.25, 3] | -10.25 | 5.47e-4 | E1 branch |
| 0.1 | 1 | [-9.5, 3] | -10.5 | 1.085e-4 | E1 branch |
| 0.1 | 0.5 | [-10, 3] | -10.5 | 1.085e-4 | E1 branch |
| 0.05 | 1 | [-9.5, 3] | -10.5 | 2.118e-3 | Burns (E1 branch held at U + 2.6e-3 by S11) |
| 0.065 | 1 | [-9.5, 3] | -10.5 | 1.165e-3 | E1 branch |
| 0.075 | 1 | [-9.5, 3] | -10.5 | 5.31e-4 | E1 branch |
| 0.52, 0.55, 0.57 | 2 | [-6, 3] | -8 | 2.118e-3 | Burns (with the far E1 copies as starts) |
| 0.15 | 2, frame r_f = 5, 10, 20 | [-6, 3] | -8 | 2.118e-3 | Burns |
| 0.15 | 6 | [-2, 2] | -8 | 2.118e-3 | Burns (relative block spread up to 12 deg) |
| 0.15 | 8 | [-2, 2] | -10 | 1.00e-3 | E1 branch |
| 0.15 | 4 | [-4, 3] | -8 | 2.118e-3 | Burns |

**Random stress tests** (not exhaustive; code/stress.py: core poses uniform in the chart box, beta uniform in I_beta, free squares uniform in
their slots with random angles, then SLSQP): SB-rec 150 starts -> min L_B (62 endpoints at L_B, none below);
(0.3, 2 deg, [-6, 3]) 100 starts -> L_B; (0.15, 2 deg, r_f = 10 deg, [-6, 3]) 100 starts -> L_B (5 endpoints with frame tilts
2-5.2 deg, all >= L_B + 0.043).

**4.3 Exact upper bounds for the limiting cases** (VERIFIZIERT-EXAKT, two paths: code/verify_ub.py = Fraction SAT +
arb angles, writes a rational certificate; code/verify_ub_arb.py = independent arb re-implementation of containment,
SAT and chart rows. Both exit 0 for each; negative controls rejected in both paths: shrink L' by 1e-6, push the
tightest pair together by 1e-6 / swap S14 and S11, radii reduced by 1e-3 / 0.01 deg, beta shifted by 3 deg.)
The ball (radii + 1e-8) contains a packing of side L':

| ball (r_p, r_a = r_f, I_beta) | L' - U | files |
|---|---|---|
| (0.1, 1 deg, [-9.5, 3]) | 1.0848e-4 | ub/ub_rp0.1_blk-10.5.* |
| (0.075, 1 deg, [-9.5, 3]) | 5.3057e-4 | ub/ub_rp0.075_blk-10.5.* |
| (0.1, 1 deg, [-9.25, 3]) | 5.4704e-4 | ub/ub_rp0.1_blk-10.25.* |
| (0.1, 1 deg, [-9, 3]) | 1.00011e-3 | ub/ub_rp0.1_blk-10.0.* |
| (0.065, 1 deg, [-9.5, 3]) | 1.16512e-3 | ub/ub_rp0.065_blk-10.5.* |
| (0.2, 6 deg, [-6, 3]) (E1 near copy inside) | 7.35e-9 | ub/ub_E1near_rp0.2_ra6.* |
| (0.6, 2 deg, [-6, 3]) (E1 far copy inside) | 7.35e-9 | ub/ub_E1far_rp0.6_ra2.* |

For the two E1 certificates the "radius" control is not meaningful (E1 is interior); instead the same configurations are
checked against SB-rec and correctly rejected (near copy: angle rows; far copy: position rows; ub/*_NC_SBrec.log).

Consequence (VERIFIZIERT-EXAKT): no SEMI-Burns theorem with margin 5e-4 can hold on SB(0.1, 1 deg, [-9.5, 3]); on
SB(0.1, 1 deg, [-9.25, 3]) and SB(0.075, 1 deg, [-9.5, 3]) a margin above 5.47e-4 resp. 5.31e-4 is impossible.

**4.4 Largest radii (FLOAT) and what limits them.**
- Positions, recommended angle shape (beta in [-6, 3], r_a = 2 deg): r_p up to 0.57 keeps min L = L_B = U + 2.118e-3
  (both margins met with 2.1e-3 to spare); at r_p = 0.6 the far E1 copy (positions 0.581, beta -0.17 deg, relative
  angles 0) enters and the minimum is U. Largest r_p: 0.57 (both margins), limit E1 far copy.
- Block angles: the only limit is the lowest absolute block angle beta_lo - r_a (E1 near copy at -10.56 deg):
  margin 5e-4 needs beta_lo - r_a >= about -10.27 deg (for r_p >= 0.083), margin 1e-4 about -10.5 deg
  (1.085e-4 at -10.5 with r_p = 0.1, borderline). With r_p <= 0.05 the E1 branch stays above U + 2.5e-3 for every beta
  (S11 cannot reach E1's +0.083). The relative spread (r_a with beta fixed) is not a limit by itself: r_a = 6 deg with
  beta in [-2, 2] still gives L_B.
- Upward (beta > 0): no limit found up to block +11 deg (chain binds).
- Frame angles: no limit found up to r_f = 20 deg (weak test) / 10 deg (stress test with tilted frames).
- Summary of largest radii (FLOAT):

| margin | r_p (with beta in [-6,3], r_a = 2) | lowest block angle beta_lo - r_a (r_p = 0.1) | r_p at block -10.5 | highest block angle | r_f |
|---|---|---|---|---|---|
| 5e-4 | 0.57 | -10.27 deg | 0.075 (5.31e-4; 0.1 gives 1.1e-4) | >= +11 deg | >= 10 deg |
| 1e-4 | 0.57 | -10.5 deg | 0.1 (1.085e-4, borderline) | >= +11 deg | >= 10 deg |
- Limiting configuration in every case: E1 (near copy: block rotated by -10.56 deg, S11 +0.083, S16 -0.099 in its slot;
  far copy: positions 0.581 at beta -0.17). L3 (beta -9.96) and M2 (beta -0.87) lie on the same axis but above L_B.

**4.5 Independent formulation** (code/feas.py, FLOAT): fixed side L, minimise the overlap penalty (penetration along
the best of the 4 face normals) + containment + chart-row violations with L-BFGS-B (analytic gradient, checked to
3.6e-10); "feasible" = float SAT test (1e-7) and chart test pass.

| ball | L | starts | feasible | reading |
|---|---|---|---|---|
| SB-rec | L_B + 1e-4 | 60 | 19 | control: Burns fits |
| SB-rec | L_B - 1e-4 | 120 | 0 (min E 8.5e-9) | agrees with min L = L_B |
| SB-rec | U + 5e-4 | 120 generic + 30 E1-seeded | 0 + 0 | margin 5e-4 holds (FLOAT) |
| (0.3, 2 deg, r_f 10 deg, [-6, 3]) | U + 5e-4 | 120 | 0 | |
| (0.2, 6 deg, [-6, 3]) (contains E1) | U + 1e-4 | 150 generic / 30 E1-seeded | 0 / 12 | control; generic starts miss E1 (coverage limit of random seeds) |
| (0.1, 1 deg, [-9.25, 3]) | U + 5e-4 / U + 6e-4 | 30 / 30 E1-seeded | 0 / 3 | ball minimum in (5e-4, 6e-4]: matches SLSQP 5.47e-4 and the exact bound 5.4704e-4 |

**4.6 Per-direction stiffness inside SB-rec** (code/rates.py, FLOAT; one chart row pinned at +-0.05 resp. +-2 deg,
everything else free in SB-rec, 3 Burns-family starts; entries = min L - L_B; "inf" = infeasible):

| square | rows (-0.05 / +0.05 or -2 / +2 deg) |
|---|---|
| S3 | x inf / 1.5e-2; y inf / 1.9e-2; theta 1.0e-2 / 1.3e-2 |
| S14 | v inf / 2.3e-2; theta 3.4e-3 / 4.1e-3; u-slide at the slot+r_p ends -0.30 / +0.20: 8.9e-2 / 1.0e-1 |
| S11 | x 7.4e-2 / 1.3e-2; y 8.7e-2 / 1.1e-2; theta 3.4e-3 / 2.0e-2 |
| S10 | x 3.2e-2 / 2.7e-2; y 1.0e-1 / 4.2e-2; theta 3.4e-3 / 5.2e-3 |
| S4 | u 2.5e-2 / 4.2e-2; theta 3.4e-3 / 3.4e-3 |
| S16 | y 4.5e-2 / 5.0e-2; theta 1.7e-2 / 3.2e-3 |
| S13 | x 3.8e-3 / 4.8e-2; y inf / 1.2e-2; theta 1.0e-2 / 1.0e-2 |
| S9 | x 2.1e-2 / 5.0e-2; y inf / 1.2e-2; theta 7.9e-3 / 1.0e-2 |

Every single rigid direction costs at least 3.2e-3 at 0.05 / 2 deg (cheapest: block angles at -2 deg = the band,
S16 tilt +2 deg, S13 away from the right wall). Zero-cost directions are exactly the slides and beta near 0 (by design
chart parameters). This is the stiffness a 17-square certificate can use near Burns (L_B - U = 2.118e-3).

## 5. Family, band and shadows inside SB-rec

**VERIFIZIERT-EXAKT** (code/member_cert.py; path A = Fraction containment/SAT/rows + arb angles, path B =
verify_ub_arb.py): all 149 stored EXACT family members with L - T < 0.01 (both fa-nearpack shadows, e3's band, census
and mirrored-copy configurations) are packings and lie in SB-rec (radii + 1e-8): 149/149 in both paths, exit 0; the
same 149/149 for SB-core (0.06, 2 deg, [-5, 2]) and for SB-rec3 (0.15, 3 deg, [-5, 2]). Certificates: cert/members/*.json,
cert/members_SBcore/*.json, cert/members_SBrec3/*.json.
Negative controls: radii (0.001, 0.01 deg) -> 0/149 in both paths (exit 1); beta interval moved to [+2, +3] ->
path A 29/149 (legitimate: members with block angles at 0 are within 2 deg of beta = 2), path B 0/149 (conservative
arb comparison at the boundary beta = 2 exactly) -> INFO, no unsound acceptance.
The 57 atlas Burns variants are float data (le4 polish tolerance): FLOAT membership only.

FLOAT gauge values (code/famgauge2.py; 1 = boundary):

| group | L - T range | n | inside | max delta^B | beta* range (deg) |
|---|---|---|---|---|---|
| F2 (Burns) | 0.0021182 | 1 | 1 | 0.000 | 0 |
| shadow f10_c4 r.0.4 | 0.0021182 | 1 | 1 | 0.010 | 0 |
| shadow f11_c3 r.1 | 0.0023413 | 1 | 1 | 0.017 | -0.168 |
| atlas Burns variants | L_B | 57 | 57 | 0.01 | 0 |
| e3 band f10_c4 | < 0.01 / < 0.03 / >= 0.03 | 7 / 2 / 3 | 7 / 2 / 2 | 0.09 / 0.39 / 1.49 | [-1.7, +3.0] |
| e3 band f11_c3 | < 0.01 / < 0.03 / >= 0.03 | 6 / 4 / 2 | 6 / 4 / 1 | 0.24 / 0.57 / 1.42 | [-4.2, +3.0] |
| e3 census f10_c4 siblings | < 0.0025 / < 0.01 / < 0.03 | 19 / 76 / 59 | 19 / 76 / 54 | 0.01 / 0.51 / 1.58 | [-5.4, +3.0] |
| e3 census f11_c3 siblings | < 0.0025 / < 0.01 / < 0.03 | 7 / 31 / 27 | 7 / 31 / 25 | 0.02 / 0.51 / 1.57 | [-5.4, +1.4] |
| e3 mirrored copy | 0.00393 | 1 | 1 | 0.08 | -1.18 |

All 207 configurations with L - T < 0.01 are inside (max gauge 0.51); outside are only 7 census and 3 band members with
L - T >= 0.01 whose block angles spread by more than 4 deg. f11_c3 r.2 is the mirror image of r.1 (fa-nearpack, FLOAT),
hence at the same chart distance (D4 is quotiented out).

Chart coordinates of the shadows (SB-rec): f10_c4: S14 u-slide -0.126, S4 v-slide -0.102, S16 x-slide +0.016, beta 0,
all rigid rows <= 0.002; f11_c3: S14 u-slide -0.127, S4 v-slide -0.230, S16 +0.016, beta -0.168 deg, rigid rows <= 0.003.
Over the family with L - T < 0.01: beta* in [-3.7, +0.6] deg, slides S14 [-0.155, +0.021], S4 [-0.255, 0], S16 [-0.054, +0.024],
rigid rows <= 0.031 (FLOAT). The chart is therefore invariant along the whole delta-family (slides and band are chart
parameters, not deviations).

**Other atlas basins inside** (FLOAT gauge): SB-rec contains stored variants of 30 atlas levels, all h-word/Burns-type:
Burns (57/57), M2 4.678926 (10), 4.681690 (4), 4.683014, 4.683018, 4.683028 (15), 4.683484, 4.683507, 4.683831 (4), ...,
up to 4.694315; SB-core (0.06, 2 deg, [-5, 2]) contains 24 levels. All have L > L_B, so they do not lower the minimum;
a SEMI-Burns theorem on SB-rec would close their neighbourhoods as well. E1 and L3 are outside (beta -10.56 / -9.96 deg).

## 6. Handover needs

- **2c residual boxes** (res_pos 0.05, res_deg 1-2 deg, full widths): a box containing the family reference needs
  r_p >= 0.05 + 0.0061 = 0.056 in the worst alignment (0.031 when basin-centred), r_a, r_f >= 1-2 deg (beta absorbs the
  common block offset). Measured with the prototype test below: SB-rec covers 0.05/1 deg boxes (149/149); for 2-deg
  boxes use SB-rec3 (149/149).
- **e3 rim siblings** (tied tbnb nodes of f10_c4 r.0.4 and f11_c3 r.1; code/rimcmp.py, rimcmp2.py, FLOAT): for the 95 resp. 38
  sibling members with L - T < 0.01, every sibling has at least one pocket square in an angle class wider than 3.1 deg
  (typically [0, 45] or [38.6, 45] deg): 0/95 and 0/38 are angle-localised. Positions are localised (all pocket classes
  <= 0.13 wide) in 67/95 and 23/38; there the chart needs r_p = 0.072-0.075 (max 0.105) to contain the class boxes
  (+0.0061 transfer): met by SB-rec. The corner class is tied (n = 4) and S9 sits in a tied mid class (n = 2) in some
  siblings: the handover checker must resolve these ties (corner boxes of width 0.071 hold one square each).
  Verdict: handover needs are met in position; the rim siblings must first be split in the pocket-square angles to
  pieces of <= 2 deg (with beta absorbing the common offset) and their ties resolved.
- **Prototype handover test** (code/sb_handover.py = path A, Fractions + arb; code/sb_handover_iv.py = path B, mpmath
  interval arithmetic at 60 digits, separate code; semantics: T-scaled class boxes of the 8 core squares already in the
  Burns orientation, actual side L in [L_min, U], translation t = tau (U + mu - L)(1,1) with tau in {0, 1/4, 1/2, 3/4, 1},
  mu = 5e-4; rows checked at the 4 box corners x 2 L endpoints (rows are bilinear), beta feasibility for the block
  angles). Test (code/handover_test.py): around each of the 149 exact family members a box of the given widths with a
  random offset (member anywhere inside the box):

| chart | 0.05 / 1 deg | 0.05 / 2 deg | 0.10 / 2 deg | 0.20 / 2 deg |
|---|---|---|---|---|
| SB-rec (0.15, 2 deg, [-6, 3]) | 149/149 | 137/149 | 137/149 | 0/149 |
| SB-rec3 (0.15, 3 deg, [-5, 2]) | 149/149 | 149/149 | 149/149 | 0/149 |

  Smaller charts (same test, I_beta = [-5, 2]; both paths agree): (0.06, 1 deg) 93/149 at 0.05/1 deg, 0/149 at 0.05/2 deg;
  (0.06, 2 deg) 119 / 99; (0.075, 1 deg) 119 / 0; (0.075, 1.5 deg) 143 / 2. Reason: the members themselves deviate from
  F2 by up to 0.031 in the rigid rows and spread their block angles, so a random-offset box needs
  r_p >= 0.05 + 0.031 + 0.0061 ~ 0.087 and r_a ~ box width + spread.
  Both paths agree on every box. Negative controls (both paths, both charts): a 0.05/1 deg box around the E1 near
  copy (angle), the f10_c4 box with S11 shifted by +0.2 (position), width 0.4 (position), angle width 6 deg (angle):
  all rejected. The 12 failures of SB-rec at 2 deg are angle failures (block spread + box width > 2 deg); SB-rec3 fixes them.
- **SB-rec3 = (r_p 0.15, r_a = r_f 3 deg, I_beta [-5, +2] deg)** is the recommended chart if the 2c angle resolution
  is 2 deg: it has the same absolute block range [-8, +5] deg as SB-rec; it is contained in SB(0.15, 4 deg, [-4, 3])
  (take beta' = clip(beta, -4, 3)), whose FLOAT minimum is L_B (L5); direct FLOAT evidence: seeded multistart with far
  E1 copies (68 starts, L8) -> L_B, random stress test (100, S3) -> L_B, fixed-L penalty check at U + 5e-4 (100, F3) -> 0
  feasible; 149/149 exact members inside (member_cert, 2 paths).
- **What sb2 must prove** on SB-rec: L >= U + mu with mu = 5e-4 (the FLOAT minimum is U + 2.118e-3, attained on
  the whole Burns family; the nearest competing value in the ball is the E1 branch at the block bound -8 deg,
  U + 5.1e-3, FLOAT).

## 7. Notes for sb2-cert (VERMUTUNG unless stated)

- Relaxation strength: S4.1 found that the 11-square word LP loses at 0.27/rad per direction and keeps G >= U only on
  a common angle box of about 0.22 deg (FLOAT). SB-rec has r_a = 2 deg, i.e. the true minimum over the ball (all 17
  squares) is far above what the word LP alone can see. A certificate on SB-rec therefore needs either the free squares
  (slot confinement of S1, S6, S8 and the loose squares, Section 2) or a subdivision in relative angles of about
  0.1-0.2 deg (tree coordinates as S4.2), or the g10-type leaf with all 17 squares localised.
- For beta > 0 the pocket bound h alone (common angles) gives only U + 1.03e-3 (block +1 deg), U + 6.5e-4 (+1.5),
  U + 4.7e-4 (+1.8), U + 3.7e-4 (+2), U + 1.3e-4 (+3); the chain f carries the margin there (FLOAT NLP: +1e-2 per deg).
  A pocket-only certificate with margin 5e-4 must therefore keep the highest block angle at <= about +1.7 deg
  (e.g. I_beta = [-6, 0] with r_a = 1.5 deg), or bring in the chain squares via slot confinement (Section 2).
  With margin 1e-4 the pocket alone suffices at common angles for every b (min h = U + 1.27e-4, S4.1 VERIFIZIERT-EXAKT),
  but not with relative angle spread.
- Cost scaling (VERMUTUNG): a tiling certificate with boxes of half-width 0.05 / 1 deg (the g10 capacity reported by
  B2; e3 measured only +-0.5 deg as always closing near the shadow level) needs about (r_p/0.05)^13 boxes across the 13
  rigid rows and (r_a/1 deg)^8 across the 8 core angles, times the family parameters (slides about 36, beta about 4).
  SB-rec3 (0.15, 3 deg) would be about 3^13 x 3^8 ~ 1e10 boxes: far too many for plain tiling. sb2 should either certify
  with a relaxation that exploits the stiffness of Section 4.6 (>= 3.2e-3 per 0.05 / 2 deg in every rigid direction,
  against a margin L_B - U - mu = 1.6e-3) or use a smaller chart (r_p ~ 0.06-0.09, r_a ~ 1-1.5 deg, beta tiled in 2-deg
  steps) and let 2c split the residual boxes until they fit (the table above gives the hit rates).
- beta_lo = -6 deg keeps the E1 branch at >= U + 5.1e-3 (block >= -8 deg); pushing towards -10.27 deg is possible only
  with margin 5e-4 and a hard E1 neighbourhood.

## 8. Files

- Chart and gauge: code/chart.py, gauge.py, charts.py. NLP: code/nlp.py (SLSQP, separating lines), explore.py,
  profile.py, stress.py; independent fixed-L penalty check: code/feas.py; stiffness: code/rates.py.
- Family/slots/rim: code/family.py, famgauge2.py, pocketdev.py, slots.py, rimcmp.py, rimcmp2.py.
- Exact: code/exact_ref.py (F2), verify_ub.py + verify_ub_arb.py (upper bounds, 2 paths), member_cert.py (+ _core,
  _rec3 variants; membership, 2 paths), sb_handover.py + sb_handover_iv.py (prototype box handover, 2 paths),
  handover_test*.py; extract.py (run -> certificate input).
- Shell drivers: code/ladder.sh, run_prof.sh, L2.sh-L8.sh, F1.sh, F2.sh.
- Data: data/family.json (304 configs), data/atlas_all.json (235). Runs: runs/P1.*, L1-L8.*, S1-S3.*, F1-F3.*, rates*.jsonl,
  member_cert_*.log (every endpoint in JSONL). Certificates: ub/*.json, ub/*.cert.json, ub/*.A.log, ub/*.B.log,
  cert/members/, cert/members_SBcore/, cert/members_SBrec3/ (149 rational certificates each). MANIFEST.json (SHA-256).
