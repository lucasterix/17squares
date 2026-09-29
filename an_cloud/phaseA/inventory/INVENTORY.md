# INVENTORY — local theorems per basin/type for Step 3 (a1-inventory, 29 Sep 2026)

Sources: the 13 strand files in `results/` (wave E le1..le7, R/rv-bisector, N/n4, n5-gs, n5-gp), the finished G/S strands they build
on (S1.3 SEMI-E1, S3 LOCAL-E1, S1.6 E1 open type, S1.5 window lemma, S4.2 Burns, g4a atlas/M2/LOCAL-h, g4b L3/Cantrell, g10 local
tables), le4's exact atlas table (`E/le4-atlas-exact/runs/level_table.md`), and Astra's 27 Sep audit. Labels: BEWIESEN,
VERIFIZIERT-EXAKT (V-E), FLOAT, VERMUTUNG, WIDERLEGT, OFFEN. "primary" = exact/interval computation by one code path only.

Conventions used in every row:
- U = 4.675530093604550951634..., T = 4675530093604551/10^15, U_HI = T. Windows are HALF-widths.
- "open type" = word with OPEN forcing cells as hypotheses; tree coordinates = hub/group angle(s) (a family parameter with a domain),
  relative block angles (window) and frame tilts (window). No position window unless stated. Nothing on the other squares.
- "local box" = explicit neighbourhood of a basin representative in absolute coordinates (positions +-r, angles +-w).
- Chart distance delta (LOCAL-E1 Def. 4.1): 13 core squares {0,1,3,5,6,7,8,10,11,12,14,15,16}, sup over centre deviation (length)
  and angle deviation (rad, mod pi/2), min over D4 and injective labellings, corner-anchored, container NOT rescaled.

## 0. Frame patterns (FRAMEWORK.md sect. 0/1: centres x T/L about the origin, near wall iff scaled distance < 4/5)

Computed by a1 (`frame/frame_patterns.py`, exact Fractions on the stored float representatives of the le4 atlas
`E/le4-atlas-exact/data/atlas_configs.jsonl` and of `work/probe-structure/basins_all.json`; independent re-check
`frame/check_frame.mjs` in IEEE double): **137 variants (117 le4 + 20 basins_all) of all 18 tier-1 levels have f = 11, all four
corners occupied and side counts {1,2,2,2}, i.e. E1's frame pattern.** Agreement 137/137, exit 0; 4 negative controls behave
(side square moved to the centre -> f = 10; threshold 1/2 -> f = 0; side length L/2 -> f = 15; mirror consistency). Status
V-E for the stored representatives (margins below). X000 (4.682461) is not in basins_all.json; its 2 le4 variants were used.
Smallest margin min |d_T - 4/5| over the variants of a level: E1 0.0958, Burns 0.0290, L3 0.0956, M2 0.0909, Cantrell 0.1004,
S007 0.0948, 4.681980 0.0955, 4.681990 0.0955, X000 0.0943, 4.682716 0.0957, B012 0.0944, 4.683014 0.1336, 4.683018 0.1335,
4.683028 0.0654, 4.683484 0.0947, 4.683507 0.1340, 4.683831 0.2454, 4.685293 0.3010.
Consequence: every tier-1 basin falls into Step 2b's surviving pattern (f = 11, E1's pattern), so Step 2c's residual boxes can be
expected around ALL of them, not only around E1.

## 1. Overview (all 18 tier-1 levels, L - U <= 0.01)

| level | name | L - U | frame | best open-type theorem (rel/frame window) | best local box (pos / angle) | exact-pattern | status of best | main gap |
|---|---|---|---|---|---|---|---|---|
| 4.675530 | E1 | 0 | 11, E1 | S1.6 T_E1: W* 1/50..3 deg (1/50 near E1) | SEMI-E1: delta <= 3/100 (17/500) | S1.5 window lemma | BEWIESEN mod V-E | type forcing; le5a 43 tiles |
| 4.677648 | Burns | 0.002118 | 11, E1 | h-word w 0.15 deg (hub slack 0.132 deg); S4.2 0.1 deg (26/57 var.) | g10 reach r 1/20, w* 1/30 rad; LOCAL-h r_p 0.050, 0.07 deg | h(b) > U (V-E) | V-E (le4 membership) | window 0.15 vs ~1 deg; hub slack |
| 4.678575 | L3 | 0.003045 | 11, E1 | g4b B-bis: (phi6, phi5) in [49,50]x[35.5,36.5], 0.1 deg | SEMI-E1 ball (delta(L3) = 0.0105 -> radius 0.0195 / 0.0235); g10 1/20, 1/50 rad | H_L3 pocket (BEWIESEN) | V-E | L3 family valley 203 cells |
| 4.678926 | M2 | 0.003396 | 11, E1 | h-word 0.1/0.15 deg (hub slack 1.001 deg); le2 region B (full word) | LOCAL-h r_p 0.044, 0.07 deg; g10 1/20, 1/30 rad | F(b) > V > U (V-E) | V-E | non-pocket case hub (34,38.5) (H2 checked by a1) |
| 4.680125 | Cantrell | 0.004595 | 11, E1 | g4b A: tilts [35,39]^2, 0.1 deg (slack 1.954); A-far/A-far-bis; le1 valley | g10 1/20, 1/30 rad | H_C (BEWIESEN) | V-E; le1 family theorem now BEWIESEN mod V-E (a1 check) | near-axis tilts; windows > 0.1 deg |
| 4.681690 | S007 | 0.006160 | 11, E1 | h-word 0.1/0.15 deg (slack 2.428) | LOCAL-h 0.045, 0.07 deg; g10 1/20, 1/30 rad | F(b) | V-E | windows |
| 4.681980 | arch | 0.006450 | 11, E1 | g4b A-ext 0.1 deg (slack 0.159); A-far/bis (0.069) | g10 1/20, 1/20 rad | H_C | V-E | windows |
| 4.681990 | arch | 0.006460 | 11, E1 | g4b A-ext (0.146); A-far/bis (0.066) | not in g10 scan | H_C | V-E | windows |
| 4.682461 | X000 | 0.006931 | 11, E1 | 1 of 2 variants in S1.6 T_E1 far_pocket W* 1/10 | none | g4a +-10 deg (V-E) | PARTIAL | variant local_w0_284; le3a valley |
| 4.682716 | arch | 0.007186 | 11, E1 | g4b A-ext (0.242); A-far/bis (0.008!) | g10 1/20, 1/20 rad | H_C | V-E | windows |
| 4.682975 | B012 | 0.007445 | 11, E1 | none (near miss: S4.2 word with L2, L11 degenerate) | none (le3a 4/512 shell cells primary) | g4a +-1 deg (V-E) | none | everything |
| 4.683014 | BA013 | 0.007484 | 11, E1 | le3b T014t local: 17 angles +-0.1 deg, dpos 1/20 (V-E, a1) | g10 1/20, 1/50 rad | g4a +-1 deg (V-E) | V-E | kinked block 0.97 deg; wider windows depth-fail |
| 4.683018 | BA014 | 0.007488 | 11, E1 | le3b T018t local: 17 angles +-0.1 deg, dpos 1/20 (V-E, a1) | not in g10 scan | g4a +-1 deg (V-E) | V-E | degenerate h-word cells; wider windows fail |
| 4.683028 | h | 0.007498 | 11, E1 | h-word 0.1/0.15 deg (slack 3.00) | LOCAL-h 0.043, 0.07 deg; g10 1/20, 1/30 rad | F(b) | V-E | windows |
| 4.683484 | h | 0.007954 | 11, E1 | h-word (slack 3.18) | LOCAL-h 0.042, 0.07 deg | F(b) | V-E | windows |
| 4.683507 | — | 0.007977 | 11, E1 | none (near miss: h-word degenerate) | g10 1/20, 1/50 rad; le3a wwin w 1/5 deg basin box (primary) | not certified at +-1 deg | V-E (g10) | type theorem |
| 4.683831 | h | 0.008301 | 11, E1 | h-word (slack 3.32) | LOCAL-h 0.042, 0.07 deg | F(b) | V-E | windows |
| 4.685293 | BA019 | 0.009763 | 11, E1 | le3b T293 LOCAL: all 17 angles +-1/2 deg, positions +-1/20 (V-E) | same; T293t ladder (V-E, a1); g10 1/20, 1/50 rad | g4a +-1 deg (V-E) | V-E | sub-word family checks |

"frame" = f, E1 pattern (4 corners, sides {1,2,2,2}). "slack" = distance (deg) of the basin's hub/tilt from the edge of the
certified hub domain (le4, min over stored variants). g10 reach boxes: all 17 squares, centres +-r around the basin scaled by
U/L_k about the origin, angles +-w* (rad) around Pythagorean references; each closed box excludes L <= U_HI (V-E, g10 checker).

## 2. Per-basin tables

### 2.1 E1 (4.675530, 6 le4 variants, delta <= 8.2e-41)
| theorem | exact scope | status / checker | open gaps |
|---|---|---|---|
| LOCAL-E1 (S3, local_e1_v2.tex) | delta(P) <= 1/100 and L <= U => delta = 0 (core isolated; family Fam); 0 < delta <= 1/125 => L - U > 0.006741 delta; manuscript L - U > 0.006 delta up to 1/100 | BEWIESEN mod V-E (bootstrap replays; Astra fresh: 32/32 classes, NC without strut 0/32) | large SLOT leaf files not re-replayed by Astra |
| SEMI-E1 Thm C/D (S1.3) | any packing in [0,U]^2 with delta <= 3/100 lies in Fam; none with L < U; 1/100 < delta <= 3/100 => L - U > g_cert(delta) (>= 0.006 delta overall) | BEWIESEN mod V-E (STRUT-4, SLIDE-4 discharged; rv-semi-e1 review) | — |
| SEMI-E1 Thm x | same up to delta <= 17/500 = 0.034; 3/100 < delta <= 17/500 => L - U > 3/10000 | BEWIESEN mod V-E (STRUT-4 D034 third checker) | — |
| 2c interface (SCHNITTSTELLE_2c_E1) | residual box at side T handed over iff injective core labelling + D4 element with angle interval within theta_i^E1 +- r and |x^T L/T + (U-L)/2 - a_i| <= r at L in {L_min, U}; uniform: delta_pos(P_T) <= 0.02389 (r = 3/100) / 0.02789 (r = 17/500), angles +-1.719 / +-1.948 deg | BEWIESEN (elementary, lead draft), review pending | squares 2, 4, 9, 13 must NOT be localised |
| S1.6 T_E1 (Thm 5.5) | 16 word squares, 19 OPEN cells, theta = phi8 in [10,80] deg, 5 <= phi7 <= theta - 5; five relative block angles + nine frame tilts <= W*(theta, phi7): 1/50 deg near E1 (N_H: theta - theta0 in [-0.383, +0.039], phi7 - phi7^0 in [-0.077, +1.564]), 1/10 in the pocket band [45,48], up to 3 deg far; conclusion L >= U + 5e-6 or (in N_H) delta_id <= 3/100 | BEWIESEN mod V-E (check_e1v3.cpp, 281,220 node certs, 28/28 NCs) | angular gap between W* and 0.03 rad; outside-type regions |
| S1.5 window lemma (+ v2 Thm 17) | exact pattern (axis-parallel frame, struts at block angle, E1 separation types, band P7a): no pose of S7 for theta in [0.45, 0.65] rad -> E1's type without chain tightness closed for all theta in (0, pi/2) | V-E (3 verification paths, 10 tampers) | no review of window_lemma.tex; exact pattern only |
| le5a tiles | 19 open cells as hypotheses, fixed E1 frame, theta0 +- 1 deg x phi7^0 +- 3/2 deg in 117 tiles (a = 1/8 deg), 14 stiff angles +- 1/4 deg; 44 EMPTY + 30 LOCAL (delta_id <= 3/100) => no L < U; absolute corollary: all 16 word angles within 1/8 deg | V-E (Astra replay 74/74, 12 NCs; scope guard) | 43 tiles; R034 pilot rejected (E1-relative hull 0.0555) |
| le5b | Thm A chain (theta in [0,10] u [80,90], windows 1/2-3 deg), Thm B pocket-frame face-to-face (theta in [10, 3215/64], abs(phi7) <= 6, windows 1/10-1 deg): L >= U + 1e-5 | V-E (a1 re-run exit 0 + NCs) | Thm C (abs(phi7 - theta) <= 6): 520/533 core_i cells V-E (a1), 5 checker-rejected ('box solve failed') + 8 primary-failed, 9 theta-slabs with phi7 gaps; end_i 61/63; far_i, end_ii, far_ii unchecked (> 5 CPU-min) |
| g10 E1 window | core within 0.05 (centres) and 0.03 rad of E1, squares 2, 4, 13 within 0.1 / 0.1 rad, rattler 9 within 0.1 at any angle => no L < U | BEWIESEN mod LOCAL-E1 Thm A (V-E instances, 47 + 47 chains) | needs 2, 4, 13 localised |

### 2.2 Burns (4.677648, 57 variants)
| theorem | exact scope | status / checker | open gaps |
|---|---|---|---|
| S4.2 Thm 5.1 / Cor 5.2 | 11 Burns-word squares 3,14,1,4,6,8,11,10,9,13,16 (Burns frame), 45 <= phi4 <= 58 (Cor: [10,80]), |phi1-phi14|, |phi4-phi1|, |phi11-phi14|, |phi10-phi11|, |phi10-phi4| <= 0.1 deg, frame tilts (3,6,8,9,13,16) <= 0.1 deg, 11 open cells => L >= U + 1e-5 | BEWIESEN mod V-E (check.cpp 167,902 node certs) | only 26/57 variants inside (31 fail link L2, 11 of them only by degeneracy) |
| h-word open type (g4a; = S4.2 pocket sub-word via sigma(x,y) = (L-y, L-x)) | 8 squares, 7 cells; M2-frame hub phi13 in [10,33] u [39.5,80] at window 0.1 deg, [39.5,80] at 0.15 deg (= Burns hub <= 50.5); le2 H1a/H1b extend to M2 hub [39,39.5] at 0.1 and [38.5,39] at 0.05 (= Burns [50.5,51.5]) | V-E (g4a regC, w15 re-check; le2 H1a/H1b checker exit 0) | Burns hub 50.368 deg: slack 0.132 deg at w = 0.15, 0.632 deg at w = 0.1 (with le2) |
| LOCAL-h (g4a) | 8 h-word squares within |z - z0|_inf <= 0.050 and 0.07 deg of the basin representative (D4 image as hword_ident) | V-E (two interval codes, NC 15/15) | angle window 0.07 deg |
| g10 reach (B1s) | all 17 squares, r = 1/20, w* = 1/30 rad (1.91 deg); at w = 1/100: r* = 1/20 | V-E | needs all 17 squares localised (3 rattlers) |
| exact pattern h(b) > U for all b | B3 pocket function, min h = 4.67565684 at 53.425 deg | V-E | exact pattern only |

### 2.3 L3 (4.678575, 3 variants)
| theorem | exact scope | status / checker | open gaps |
|---|---|---|---|
| g4b Thm B | 12 squares, (phi6, phi5) in [49.5,49.75] x [36,36.25], five relative <= 0.1 deg, frame (8,11,13,14,16) <= 0.1 deg, 12 open cells | BEWIESEN mod V-E (177,174 node certs) | — |
| g4b Thm B-bis (bisector engine) | (phi6, phi5) in [49,50] x [35.5,36.5] (basin (49.594, 36.139), radius >= 0.36 deg), windows 0.1 deg | BEWIESEN mod V-E; rv-bisector ACCEPT with minor repairs, re-run exit 0 (89,195 certs) + 9 variant NCs | M2 finding: rhs cos(r/2) - 1e-5 valid only for abs(r) <= 0.2 deg |
| g4b B-far / B-far-bis | 457 / 4697 one-degree cells of [10,80]^2, full window box 0.1 deg | BEWIESEN mod V-E | L3 family open on 203 valley cells (~110 CPU-h estimate) |
| SEMI-E1 (via le4) | delta(L3) = 0.010495 (V-E) => every packing within chart distance 0.0195 (0.0235 at 17/500) of L3's core lies in the SEMI ball of E1 | V-E + BEWIESEN | handover needs the 13 E1 core labels |
| g10 reach (B4s) | 17 squares, r = 1/20, w* = 1/50 rad (1.15 deg) | V-E | all 17 squares |

### 2.4 M2 and the h-word basins (M2 4.678926; S007 = 4.681690; 4.683028; 4.683484; 4.683831)
| theorem | exact scope | status / checker | open gaps |
|---|---|---|---|
| h-word open type (see 2.2) | hub slack: M2 1.001, S007 2.428, 4.683028 3.00, 4.683484 3.18, 4.683831 3.32 deg; windows 0.1/0.15 deg; cell margins 0.1288 / 0.0758 / 0.1257 / 0.1236 / 0.1220 | V-E (le4 946/946 membership claims) | window only 0.1-0.15 deg |
| le2 region B (M2 full word, 14 squares, 16 cells) | hub [33,38.5] with slab windows 1/32..3/32 deg, pocket phi4 in [-54,-30], phi7 in [30.625,54.625]; + h-word alone on [38.5,39.5] | V-E (1408/1408, 6 NCs; H1a/H1b; slab 20 at 1/16 and H2 = hub [33,34] alone checked by a1) | non-pocket h-word with hub in (33,38.5) OFFEN; H1c 2 fails; H2 primary |
| Theorem F (exact pattern) | L >= F(b) > V = 11689/2500 > U for every hub b | BEWIESEN + V-E | — |
| LOCAL-h | r_p = 0.044 (M2), 0.045 (S007), 0.043 (4.683028), 0.042 (4.683484, 4.683831); angles 0.07 deg | V-E | — |
| g10 reach | M2 (B5s) 1/20, 1/30 rad; S007 (B7s) 1/20, 1/30 rad, r* 1/10 at w 1/100; 4.683028 (B15s) 1/20, 1/30 rad; 4.683484, 4.683831 not scanned | V-E | — |

### 2.5 Cantrell and the double-arch basins (Cantrell 4.680125; 4.681980; 4.681990; 4.682716)
| theorem | exact scope | status / checker | open gaps |
|---|---|---|---|
| g4b Thm A | 9 squares (9,3,13,15,1,16,14,4,10), tau_R = 90 - phi13, tau_L = phi14 in [35,39], relative (15-13, 16-14) and frame (9,3,1,4,10) <= 0.1 deg, 8 open cells | BEWIESEN mod V-E (332,585 node certs); Cantrell slack 1.954 deg, cells 0.2976 | — |
| g4b A-ext | one tilt in [35,39], the other in [40.5,41.25] | BEWIESEN mod V-E; slack 0.159 / 0.146 / 0.242 (4.681980 / 4.681990 / 4.682716) | — |
| g4b A-far / A-far-bis | 2172 + 223 one-degree cells of [10,80]^2, full window 0.1 deg | BEWIESEN mod V-E; arch basins slack 0.069 / 0.066 / 0.008 deg | — |
| le1 valley core | 80 one-degree pairs (tau in [26,40]), quarter slabs x 32 frame orthants, 0.1 deg | V-E: 8 pairs (le1 checker) + 72 pairs (a1 re-run of le1's checker copy, 282,960 node certs, exit 0, 3 NCs) | TeX placeholders |
| family theorem (le1) | double arch excluded for all tilts in [10,80]^2, window 0.1 deg: coverage 2485/2485 one-degree pairs (A 10, A-far 2172, A-far-bis 223, valley 80; a1 run of le1's coverage.py copy, exit 0) | BEWIESEN mod V-E | near-axis tilts; windows > 0.1 deg (FLOAT: 0.5 deg already fails the LP) |
| g10 reach | Cantrell (B6s) 1/20, 1/30 rad; 4.681980 (B9s) and 4.682716 (B11s) 1/20, 1/20 rad (2.86 deg); 4.681990 not scanned | V-E | all 17 squares |
| le7 box certificates | 110 transit records in these funnels (L - U 0.005-0.011): all centres +-1/20, angles +-1/50 or 1/100 rad | V-E (110/110, 12 NCs) | 41 records uncovered |

### 2.6 X000 (4.682461, 2 variants), B012 (4.682975), 4.683014, 4.683018, 4.683507, 4.685293
| level | theorems (scope) | status | open gaps |
|---|---|---|---|
| X000 | variant C425 in S1.6 T_E1 (theta 46.868, phi7 36.148, far_pocket, W* 1/10 deg, T3 slack 0.092); g4a exact-pattern word certificate, group angles +-10 deg (relative angles 0); le3a open type T_X000(D, 0.1 deg): 1070 far + 100 diagonal 2-deg cells of [10,80]^2 (95.5 %; valley 220 deg^2 incl. the basin uncovered) | C425 V-E (le4); exact pattern V-E; le3a V-E (exit 0, a1 re-run) | variant local_w0_284 in no type; basin valley; delta(X000) >= 0.058 (outside SEMI) |
| B012 | g4a exact pattern +-1 deg (V-E); le3a: 4 of 512 shell cells (primary) | no open-type theorem | S4.2 word with L2, L11 degenerate (le4 near miss): boundary-branch extension needed; delta >= 0.107 |
| 4.683014 | g4a exact pattern +-1 deg (V-E); le3b T014t local: all 17 absolute angles +-1/10 deg, positions +-1/20 (basin frame), 23 open cells (V-E, a1 check exit 0, NC exit 1); wider windows depth-fail (primary); g10 reach 1/20, 1/50 rad (V-E) | V-E | kinked block 0.97 deg (le4 WINDOW near miss) |
| 4.683018 | g4a exact pattern +-1 deg (V-E); le3b T018t local: all 17 absolute angles +-1/10 deg, positions +-1/20, 23 open cells (V-E, a1 check exit 0, NC exit 1) | V-E | h-word degenerate cells; wider windows fail (depth/cap); not in g10 scan |
| 4.683507 | le3a shells 9/750 cells primary, basin box at w 1/5 deg primary (1 node); g10 reach 1/20, 1/50 rad (V-E); g4a +-1 deg NOT certified | g10 V-E | no type theorem |
| 4.685293 | le3b T293 LOCAL: all 17 absolute angles +-1/2 deg, positions +-1/20 (absolute basin frame), 22 open cells => L >= U + 1e-5 (V-E, a1 re-run exit 0, NC exit 1); T293t ladder (tau rows) w = 1/10, 1/4, 1/2 deg at dpos 1/20 and 1/2 deg at dpos 1/50 (V-E, a1 check exit 0, NC exit 1); sub-word family T293S12 hub box 4x5x5 deg at 0.1 deg (primary); g4a exact pattern +-1 deg (V-E); g10 reach 1/20, 1/50 rad | V-E | family / type forcing |

## 3. What Step 3 needs (all 18 basins have E1's pattern and L - U <= 0.01)

Residual boxes of Step 2c (SCHNITTSTELLE_2c_E1 sect. 4): res_pos 0.02-0.05 FULL width at side T (half-width 0.01-0.025) and
res_deg ~ 2 deg full width (half-width ~1 deg = 0.01745 rad). Transfer P_T -> P costs at most (1 - L_min/T)(T/2 - 1/2) = 0.0061 in
position with the centring translation (valid for SEMI-E1 by the translation lemma and for g10 boxes because a translate of a
packing of side L < U is a packing in [0,U]^2); angles are unchanged. "angle gap" = 1 deg / (certified half-window);
"pos gap" = 0.025 / (certified position radius - transfer term); values <= 1 mean a centred residual box fits. Transfer term 0.0061
for references at side U (g10 scaled references, SEMI-E1 via the 2c criterion, which already contains it); for boxes referenced at the
basin's own side L_k (LOCAL-h, le3b dpos, le7) conservatively (L_k - L_min)/L_k (L_k/2 - 1/2) <= 0.0099 (L_k <= 4.6853, L_min = 4.66001).
All gap numbers are elementary arithmetic on the certified radii (BEWIESEN-level bookkeeping, not a new theorem); they assume the
residual box is centred on the basin representative in the right D4 frame and labelling.

| basin | best certificate usable for a residual box | angle gap | pos gap | caveats for 2c -> Step 3 |
|---|---|---|---|---|
| E1 | SEMI-E1 via 2c criterion: 0.02389 (C) / 0.02789 (x) uniform at side T, 1.72 / 1.95 deg | 0.58 / 0.51 | 1.05 / 0.90 (res_pos 0.05); 0.42 (0.02) | only 13 core squares; boxes straddling the ball edge need splitting; S1.6/le5a/le5b cover larger angle ranges only under the 19-cell hypothesis |
| Burns | g10 reach 1/20, 1/30 rad | 0.52 | 0.57 | all 17 squares (3 rattlers) + labelling; type windows are 0.15 deg (gap 6.7), LOCAL-h 0.07 deg (gap 14) |
| L3 | SEMI-E1 ball around E1 (L3 at delta 0.0105): remaining 0.0134 pos (C) / 0.0174 (x), 0.0195 rad = 1.12 deg (C) / 0.0235 rad = 1.35 deg (x); or g10 1/20, 1/50 rad (1.15 deg) | 0.89 (C) / 0.74 (x) / 0.87 (g10) | 1.87 / 1.44 (res 0.05) and 0.75 / 0.57 (res 0.02) via SEMI C / x; 0.57 via g10 | g10: all 17 squares; type windows 0.1 deg (gap 10) |
| M2 | g10 1/20, 1/30 rad | 0.52 | 0.57 | all 17 squares; type 0.15 deg (gap 6.7); LOCAL-h 0.07 deg (gap 14) |
| Cantrell | g10 1/20, 1/30 rad | 0.52 | 0.57 | all 17 squares; type 0.1 deg (gap 10) |
| S007 4.681690 | g10 1/20, 1/30 rad | 0.52 | 0.57 | as M2 |
| 4.681980 | g10 1/20, 1/20 rad | 0.35 | 0.57 | all 17 squares; type 0.1 deg |
| 4.681990 | g4b A-ext / A-far, 0.1 deg (not in g10 scan) | 10 | — (no position window) | needs a g10 reach run (expected w* ~ 1/20 like 4.681980) |
| X000 | S1.6 far_pocket W* 1/10 deg for variant C425 only | 10 (C425), inf (other variant) | — | no local box; needs g10 reach run or le3a valley |
| 4.682716 | g10 1/20, 1/20 rad | 0.35 | 0.57 | all 17 squares; A-far slack only 0.008 deg |
| B012 | none (exact pattern only) | inf | inf | needs g10 reach run and/or boundary-branch S4.2 type |
| 4.683014 | g10 1/20, 1/50 rad | 0.87 | 0.57 | all 17 squares; marginal angle fit |
| 4.683018 | le3b T018t w 1/10 deg, dpos 1/20 (V-E, a1) | 10 | 0.62 (basin frame) | needs a g10 reach run for a 1-deg window |
| 4.683028 | g10 1/20, 1/30 rad | 0.52 | 0.57 | all 17 squares |
| 4.683484 | LOCAL-h 0.042, 0.07 deg / h-word 0.15 deg | 14.3 / 6.7 | 0.77 (LOCAL-h, basin frame) | needs g10 reach run |
| 4.683507 | g10 1/20, 1/50 rad | 0.87 | 0.57 | all 17 squares; no type theorem |
| 4.683831 | LOCAL-h 0.042, 0.07 deg / h-word 0.15 deg | 14.3 / 6.7 | 0.77 (basin frame) | needs g10 reach run |
| 4.685293 | le3b T293 local: 17 absolute angles +-1/2 deg, positions +-1/20 (V-E); g10 1/20, 1/50 rad | 2 (T293) / 0.87 (g10) | 0.62 (T293, basin frame) / 0.57 (g10) | T293 is absolute (basin frame, no scaling): transfer term applies |

Summary for Step 3:
1. Word-type windows (0.05-0.15 deg relative/frame) are 7-20x too narrow for 2-deg residual boxes; type theorems help only through
   their hub DOMAINS (family parameters), never through their windows. Wider windows fail at the LP level (le1: 0.5 deg LP below U, FLOAT).
2. The g10 reach boxes (r = 1/20, w* = 1/50-1/20 rad) already match the residual size for 11 levels (Burns, L3, M2, Cantrell, S007,
   4.681980, 4.682716, 4.683014, 4.683028, 4.683507, 4.685293); with E1 via SEMI-E1 that is 12 of 18. A centred fit leaves little
   room (e.g. L3: box centre within 0.15 deg and 0.019 of the reference), so the 2c grid must be aligned with the references. They
   require ALL 17 squares (incl. rattlers/sliders) to be localised and labelled, whereas the 2c B&B should not localise E1's
   squares 2, 4, 9, 13 (SCHNITTSTELLE sect. 4). A "rattler any angle" variant exists only for E1 (g10 E1 window).
3. Missing g10 reach runs: 4.681990, X000, B012, 4.683018, 4.683484, 4.683831 (and a D4/labelling handover lemma for g10 boxes).
4. Hub slack below the residual half-width (1 deg): Burns 0.132 (h-word w 0.15; 0.632 at w 0.1 with le2), arch A-far 0.008-0.069,
   A-ext 0.146-0.242, L3 B 0.094 (B-bis 0.361) — irrelevant if g10 boxes are used, blocking if type theorems are used.
5. The 38 FLOAT near misses of le4 (degenerate forcing cells) show that basins sit on cell BOUNDARIES; open-cell types cannot cover
   them; closed-cell (boundary-branch) versions are needed for B012, 4.683018, 4.683507, 4.685293, X000/local_w0_284.

## 4. a1's own computations (all on COPIES under `rerun/` and `frame/`, each run <= 5 CPU-min, nice 15, one at a time)
| run | result | CPU |
|---|---|---|
| frame patterns (`frame/frame_patterns.py` + `frame/check_frame.mjs`) | 137/137 agree, all E1 pattern, 4 NCs behave, exit 0 | < 1 s |
| le3a `code/coverage.py` on the checker lists | 4680/4900 deg^2 of [10,80]^2 covered for X000 | 0.2 s |
| le3b T293 (w 1/2, dpos 1/20) re-check + NC | exit 0 ALL VERIFIED; NC exit 1 | 105 s |
| le3b ladder T014t, T018t, T293t (converted by a copy of export_check.py) + 3 NCs | all exit 0 ALL VERIFIED; NCs exit 1 | 38 s + NCs |
| le5b chain + core_ii re-check + NC target, NC cover | exit 0 ALL VERIFIED; NCs exit 1 | ~65 s |
| le5b core_i | 520/533 verified, 5 rejected, 8 OFFEN, exit 1 | 248 s |
| le5b far_i + end_ii + far_ii + end_i | killed at the 300-s CPU cap (exit 152), no result | 296 s |
| le5b end_i (default / MAXSPLIT 10 / debug) | 60/63 resp. 61/63, exit 1; failures = box solve | 50 s |
| le1 chunk B (72 pairs) + 3 NCs + coverage.py | 72/72 ALL VERIFIED exit 0; NCs exit 1; coverage 2485/2485 exit 0 | 287 s + 6 s |
| le2 H2 (M2 hub [33,34] h-word alone) + 2 NCs | exit 0 VERIFIED; NCs exit 1 | 168 s + ~50 s |
| le2 F_up20 (slab 20 at w 1/16) + 2 NCs | exit 0 VERIFIED; NCs exit 1 | 37 s + small |
| le3a X000 far2 + diag2 re-check + 2 NCs | exit 0 / exit 0, lists identical to le3a's; NCs exit 1 / 3 | 19 s + small |
Total about 0.40 CPU-h (cap 0.5).
