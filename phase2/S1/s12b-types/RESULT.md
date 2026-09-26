# p2-s12b-types — RESULT (S1.2 type forcing to delta = 0.03, except STRUT-4)  [%STAMP%]

Dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s12b-types (code/, data/, logs/, tex/, STATE.md, MANIFEST.json).
LaTeX section: tex/type_forcing_003.tex (PDF tex/build/type_forcing_003.pdf, tectonic exit 0).
No packing with side < U was found or constructed (no ALERT).

gate_report: types to 0.03: SAT lines = 94/94 non-tight core lines excluded at r = 3/100 (both checkers; also 7/100),
3 genuine alternatives; branch completion = 1024 raw branches (b, A), exhaustive (BEWIESEN given T1); capacity = no
split of 12 needed, exact hull diam 0.90142 < 1 (0.91232 at 0.034); shelf/STRUT-13 = VERIFIZIERT-EXAKT at 0.03 and
0.034 (shelf margin 0.0623 / 0.0399; STRUT-13 slack >= 0.020 after stage 5b); labelling = unique for rho <= 1/30
(covers 0.03), existence suffices beyond; cpu = %CPU% CPU-h.

## Statements for S1.3 (hypotheses the node test may use)

Conventions: closed unit squares, pairwise disjoint interiors, contact allowed, container [0,L]^2 anchored at (0,0);
chart distance = local_e1_v2.tex Def. 4.1 (sup over the 13 core squares of |Dx|, |Dy| (length units) and |Dtheta|_{pi/2}
(radians)), D4 acting on [0,L]^2, ONE fixed labelled E1 frame (signed angles, never folded per square).
All statements are for gP with (g, pi) a pair with delta_{g,pi}(P) <= rho (g = id below). **Container bound for T3:
L <= U + 1/1000** (rigorously L_max = U_hi + 1/1000). T1, T2 need no bound on L.

**T1 core SAT validity (item a) — VERIFIZIERT-EXAKT, r = 3/100, also r = 17/500, 1/20, 7/100.** If the two squares of
a core contact pair are within r of their E1 poses and interior-disjoint, every separating edge line is one of its
E1-tight lines or, for (3,6), (3,15), (7,8) only, the alternative line 6:0|3, 15:0|3, 7:3|8 (owner:edge|other).
15 pairs, 23 tight, 94 non-tight non-alternative lines, all 94 excluded. Pure pairwise statement.
- Checker A `code/satA.py` (python-flint arb 200 bit, support form, first-order box enclosure): at 3/100 all 94 at the
  ROOT box, worst upper bound -0.11075 (5:3|16); exit 0 at 3/100, 1/20, 7/100 (worst -0.00078 at 7/100, 15:0|7).
- Checker B `code/satB.py` (mpmath.iv 60 digits, vertex form, own loader and own contact inventory 15/23/94/3):
  verifies A's certificates at 3/100 (94/94), 1/20 (97 leaves), 7/100 (226 leaves), exit 0.
- Negative controls: A fails at 3/40 (5:3|16) and 2/25; B search fails at 2/25; genuine at 2/25 (code/witness.py:
  certified rational pair pose within 2/25 where 5:3|16 separates, min_k g >= +0.01035). 5/5 tampered certificates
  rejected by B (logs/exit_codes_negctl_sat.txt).
- Per-pair margins: data/sat_margin_table.json (tex Margins table).

**Remark (alternatives are genuine) — VERIFIZIERT-EXAKT.** Within 3/100 each alternative line separates its PAIR at a
certified rational pose: min_k g = +0.02377 (6:0|3), +0.02565 (15:0|3), +0.04903 (7:3|8) (data/witness_r3_100.json).
So pairwise forcing to tight lines alone is false at 0.03 for exactly these pairs; branch completion is necessary.

**T2 branch completion (item b) — BEWIESEN given T1 (valid for r <= 7/100).** Branch (b, A): b one of the 128 raw
branches of chart B', A subset of {(3,6), (3,15), (7,8)}; for each p in A the single tight row of p is replaced by the
4 vertex rows of its alternative line (1024 raw branches):
- (3,6): remove pair:3:2:6:0; add pair:6:0:3:k = u_6.(P_{3,k} - a_6) - 1/2 >= 0, k = 0..3
- (3,15): remove pair:3:1:15:3; add pair:15:0:3:k = u_15.(P_{3,k} - a_15) - 1/2 >= 0
- (7,8): remove pair:8:1:7:3; add pair:7:3:8:k = -v_7.(P_{8,k} - a_7) - 1/2 >= 0
Exhaustive: every packing with core within r satisfies the pair rows of some (b, A) (choose a separating line per
pair; T1; vertex form). At E1 exactly one added row per alternative line is negative (k=1: -0.05580; k=1: -0.05580;
k=0: -0.07071; others >= 0.1639), so all A != {} branches are infeasible at E1. Relaxation: for A != {} one may drop the
rows of the other two pairs. Machine-readable: data/branch_completion.json.

**T3 SLOT-CONFINEMENT at rho = 3/100 and at rho = 17/500, L <= U + 1/1000, WITHOUT STRUT-4 (items c, d) —
VERIFIZIERT-EXAKT.** The four non-core squares can be labelled 2, 4, 9, 13 such that:
(a) only designated lines separate (2,6) [edge 1 of 2, edge 3 of 6], (3,13) [edge 3 of 3, edge 1 of 13],
(12,13) [edge 3 of 13], (4,8) [edge 3 of 8, edge 1 of 4];
(b) STRUT-13: tan(|phi_13|/2) <= 1/2 - |beta_13| (slack >= 0.020), |f_13| <= 1/2, h_13 >= 1/2;
(c) SHELF midpoint: |phi_2| < pi/4, |x(M6) - x2| <= (cos phi2 - |sin phi2|)/2;
(d) enclosures: poses in the certified final bins (data/final_bins_r0.03_L4.npz, data/final_bins_r0.034_L4.npz; bin
(i,j,k) = [i/128,(i+1)/128] x [j/128,(j+1)/128] x [k/128 - 1, (k+1)/128 - 1] (x, y, theta rad; labels 2, 13, 4);
1/64 for 9; cells live in theta in [-1, 5/8] (length > pi/2) and the enclosure holds for EVERY representative
of the orientation in [-1, 5/8]).
Consequences (BEWIESEN given T1-T3, LE1 Cor. 7.2/8.2): strut row S_13 >= 0 and midpoint shelf row y(M6) >= 1 hold
exactly; with T2 all rows of some (b, A) except S_4 hold.
NOT claimed: SAT validity of (4,16) and STRUT-4 -> p2-s12a-strut4.
- Capacity (item c): NO split of square 12 needed. Oblique 4-region {16 cx + 19 cy > 71, cy > 27/20} and the EXACT
  hull diameter of the 4-region centre set: 0.90142 < 1 at 0.03 (15 hull vertices), 0.91232 at 0.034 (17). (a4b's
  split cx > 5/2: exact hull diam 1.0566 at 0.03; 27 sub-boxes of 12 still 0.997-1.050, FLOAT.)
- rho = 3/100: Layer 1 slot_search; checker A `code/check_slotA.py` (arb, support form) PASS exit 0, 1168 s wall /
  600 s CPU; checker B `code/check_slotB.py` (vertex form, own hull, own everything) PASS, 2356 s wall / 1508 s CPU.
  234440 stage-1 exclusions; 3 pocket comps (282/1317/475), no inner edge; 9 arc steps, 45356712 witness pairs;
  final bins 2/9/13/4 = 4918/7610/21992/17033. Stage 5: SAT slot pairs 0 undecided (A and B); SHELF min margin
  0.06225; STRUT-13 level-4 slack 0.000462 (A) / 0.00881 (B), after stage 5b >= 0.02026 (A), 0.02086 (B), 0.02026 (A2).
  f13 in [-0.3494, -0.0416], h13 >= 1.3452. (4,16): 3478 (A) / 503 (B) undecided bins; STRUT-4 2813 / 2512 failing.
- rho = 17/500: 240218 exclusions; comps 313/1353/521; 9 arc steps, 56751321 witness pairs; final bins
  6212/8644/28233/21885. Checker A: stages 1-4 PASS; stage 5 SAT slot pairs 0 undecided, SHELF 0.03987, STRUT-13
  fails on 73 level-4 bins (exit 1 as expected) -> stage 5b: impl A2 (A primitives + adaptive split of the core
  rho-box) exit 0, slack >= 0.02003; impl B exit 0, slack >= 0.02001; plain impl A (no core-box split) FAILS (too
  coarse). f13 in [-0.3704, -0.0206], h13 >= 1.3241. Checker B: stages 1-4 PASS (240218 exclusions re-verified, 18250 bisections; hull 0.91232; comps 313/1353/521; all 56751321
  witness pairs re-verified; final bins identical); stage 5: SAT slot pairs 0 undecided, SHELF 0.03987, STRUT-13 fails on
  36 level-4 bins (exit 1 as expected; closed by stage 5b impl B above); (4,16) 1135 undecided, STRUT-4 4544 failing
  (not claimed); 1973 s wall / 1814 s CPU.
- Negative controls (logs/exit_codes_negctl.txt, logs/exit_codes_refine*.txt; all must-fail runs exit 1 for the
  right reason): stage-1 cell containing the E1 pose of 13 falsely excluded (A, A-flag, B); stage-4 removal of the
  E1 bin of 4 with copied witnesses (A, B); invalid enclosure without Lipschitz/rotation terms (A, B at level 0);
  core square 5 dropped (search, A, B: hull diam 2.038); STRUT refinement with an appended violating bin of 13
  (A, B, A2 at 0.03, A2 at 0.034). Must-not-exclude (FLOAT falsification, code/negctl_genuine.py, exit 0 at 0.03 and
  0.034): 113 genuine scout packings (L-U <= 1e-3, dz <= 0.03) + 600 equality-family members (as is and spread to
  U+1e-3): 0 of 4*713 non-core poses outside kept cells or final bins; the depth-4 cells of the 713 poses of 13 are
  discarded by none of A, B, A2.
- For p2-s12a-strut4 (square 4 at 0.03, VERIFIZIERT-EXAKT with T3): u_B.(a_4 - a_8^{E1}) in [-0.19164, 0.04843],
  centre x in [2.9922, 3.2266], y in [1.9688, 2.2188], |phi_4| <= 22.82 deg, beta_4 in [0.0637, 0.5864];
  f4 in [0.0588, 0.3666], h4 >= 1.3475. Use the 17033 final bins of label 4 directly (recommended).
- Square 9 centre box at 0.03: [1.46875, 1.921875] x [0.5, 0.90625].

**T4 labelling (item e) — BEWIESEN given Prop. d4 (VERIFIZIERT-EXAKT; re-run here: data/d4_arb.json, exit 0).**
For rho <= 1/30 and L <= U + 1/1000 the minimising (g, pi) is unique: |L - U| <= max(rho, 1e-3), each of the >= 9
shared squares gives dist <= 2 rho + max(rho, 1e-3) = 3 rho <= 0.09 < 1/10, N(h, 1/10) <= 7 < 9 forces h = id, then
2 sqrt2 rho = 0.085 < 1 forces pi = pi'. This covers 0.03. For 0.034 (> 1/30) uniqueness is NOT proved; T1-T3 and
S1.3 only need existence of a minimising pair (finite minimum), which always holds.
How the chart distance is measured: delta(P) = sup-norm of the 39-vector z = (x_i - x_i^E1, y_i - y_i^E1, phi_i),
i in core, of gP for the minimising (g, pi); positions in length units, phi_i the signed deviation (radians) of the
angle representative closest to theta_i^E1, in the fixed labelled E1 frame; D4 acts on [0,L]^2; container not
rescaled. S1.3's pose coordinates P13 = (phi0, phi3, phi8, phi7) are components of z.

## Margin table (compact; full table in tex section "Margins")
| statement | quantity | rho = 0.03 | rho = 0.034 | threshold |
|---|---|---|---|---|
| T1 | max sup G over 94 non-tight core lines | -0.11075 (root box) | pass (r = 1/20, 7/100) | < 0 |
| T1 | first checker failure / genuine failure | r = 3/40 / 2/25 | | |
| T2 | alternative rows at E1 | -0.0558, -0.0558, -0.0707 | same | < 0 |
| T3 | exact hull diameter 4-region | 0.90142 | 0.91232 | < 1 |
| T3 | SAT slot pairs undecided bins | 0 | 0 | 0 |
| T3 | STRUT-13 slack (after 5b) | >= 0.020 | >= 0.020 | >= 0 |
| T3 | SHELF margin | 0.06225 | 0.03987 | >= 0 |
| T4 | 3 rho vs 1/10; 2 sqrt2 rho vs 1 | 0.09; 0.085 | 0.102 (fails: uniqueness not claimed) | |

## Unfinished / open
- SAT (4,16) and STRUT-4 are not claimed here (p2-s12a-strut4).
- STRUT-13 slack >= 0.020 is the refinement threshold, not the true minimum (FLOAT: true minimum larger).
- The genuine-packing controls are FLOAT falsification tests (they can refute, not prove).
