# RESULT g11-chain2d (strand G11: universal 2-D chain/pocket inequality, or a ceiling)

Directory: `/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g11-chain2d` (attempt 1 20:01-21:05; attempt 2
22:57-01:05 after the usage-limit restart). Main document: `tex/chain2d.tex` / `tex/chain2d.pdf` (English; all hypotheses
explicit: closed unit squares, contact allowed, disjointness never used by the inequalities, signed angles in one fixed
frame, one D4 element applied to the whole family). SHA-256 of every file: `MANIFEST.json`.

## gate_report
candidates tested = 6 universal inequalities (B1 in all directions; two-direction DP "uv"; tree value and LP over the
separating-axis (SAT) relations; tree value and LP over all face normals) + about 330 restricted certificate classes
(frame classes, drop-one-direction / drop-one-square classes with all, SAT and type-forced relations, frame classes of all
19 further atlas words below U+0.01, type-level drop classes of all 20 words, R_E1 on the open type);
**best universal bound** L >= L_tree(R_sat(P)): **E1 = U exactly** (tight; VERIFIZIERT-EXAKT), **Burns = L_B** (tight at
the basin, FLOAT; >= L_B on Burns's word type, BEWIESEN), **basins: tight on 194/194 KKT basins and 466/466 catalogue
entries** (slack < 1e-7, FLOAT) and >= U on all 2660 genuine test packings; **soundness violations = 0** (2660 genuine
packings + 240 random jammed packings, all 6 candidates); **proof status**: universal lemma BEWIESEN; three-tree theorem
for E1's word type with the angle pattern, now for every orientation of S7, VERIFIZIERT-EXAKT (19399 + 1668 leaves,
independent checkers); Burns word by two trees BEWIESEN; universal inequality >= U on both word types (patterns fixed)
VERIFIZIERT-EXAKT; ceilings VERIFIZIERT-EXAKT (26 E1 + 110 atlas-word + 171 type-level + 5 open-type witnesses, B1 in all
directions; one independent vertex-based checker with negative controls; all 12 final checks exit 0,
logs/final_checks.log); the angle pattern is necessary for the 19 pocket relations (exact); open (angle-window) types OFFEN
here (s16 / S4.2).

## Answer to the task in one paragraph
The universal generalisation of B1 is the **support-potential (tree) lemma**: support bounds of the centres in any
directions, propagated along admitted separations, combined by conic turns at any square and closed at any square;
L >= L_tree(R) for every family of unit squares in [0,L]^2 and every set R of admitted relations (BEWIESEN). With
R = R_sat(P) (all separating-axis relations of P) this single inequality is tight at E1 and at Burns and gives L >= U on
the whole word types of E1 (three trees: chain, sandwich W1, closure W2 at the pocket square S7) and of Burns (two trees),
angle patterns fixed. It is not a DP in one or two fixed directions, and it cannot be: the **ceilings** show that on
E1's word type every type-level certificate must use all six face-normal directions (both axes of the axis frame, of the
block frame and of S7's frame) and all 16 non-rattler squares; every two-frame class, and B1 in every direction, stays
below U at explicit genuine E1-type packings with L > U. The "two-direction DP with a free direction" has no ceiling at
a fixed packing only because free directions are position-dependent: a two-square certificate (S1 and the rattler S9
along a common tangent direction) already proves L > U at such a packing (exact), which is useless at type level.
Burns-type words (Burns, M2) are closed by 3 directions and 7 squares (FLOAT sufficiency, exact necessity). The three-tree
theorem now holds for every orientation of S7 (new closure W2'), but the angle pattern itself is essential for the 19 pocket
relations: rotating one block square by 0.02 deg gives genuine packings with L > U at which R_E1 admits a family of side < U
(exact); an open-type certificate must use further type-forced relations. Of the 20 atlas words below U+0.01, 9 need two
orientation classes, 10 need three (incl. E1), one needs four (exact lower bounds).

## Claims (label; evidence; files)
1. **Support-potential (tree) lemma**, valid for every finite family in [0,L]^2, any tau >= 0 with the min(0,g)
   correction: L >= L_tree(R). **BEWIESEN** (tex Theorem thm:tree, human proof). B1 is the special case of paths with turns at the
   two ends.
2. **Tree identities**: E1's chain, struts P3/P8/P0, sliders Q/R, pocket closures W1, W2 and Burns's h are closures of
   explicit trees. **VERIFIZIERT-EXAKT** (code/tree_identities.py sympy exit 0 with 3 NCs; second path
   code/tree_lp_check.py, LP over the tree's relations, 60 random (theta,phi), max dev 1.8e-15).
3. **Three-tree theorem** (E1 branch): every family with E1's angle pattern (A_E1), phi <= theta, containing the 19
   relations R_E1 has L >= max(f, L_W1, L_W2) >= U, equality only at E1's angles. **VERIFIZIERT-EXAKT**
   (code/three_tree_bnb.py arb, 19399 leaves; independent code/check_three_tree.py mpmath.iv, tiling by exact area,
   3 NCs, exit 0; certs/three_tree_leaves.json). Uses the exact closing of the pocket theorem.
   **Extension (new in attempt 2): the same holds for every orientation phi in [0, pi/2] of S7**, with the new closure
   W2' = sigma (R.e1' - 1) + kappa (P.e2' - 1) - P8 - 1/2 for phi > theta (tree: links 8->7 v, 7->10 e1', 7->1 e2', slider
   R, turn -v = sigma(-e1') + kappa(-e2')). **VERIFIZIERT-EXAKT** (code/tree_identities2.py sympy + 3 NCs;
   code/tree_lp_check2.py LP path, dev 2.7e-15; code/three_tree_x_bnb.py arb 1668 leaves; independent
   code/check_three_tree_x.py mpmath.iv, 3 NCs, exit 0; certs/three_tree_x_leaves.json).
3b. **The angle pattern is necessary for R_E1-certificates**: genuine packings of E1's full separation type with one block
   square rotated by 0.02 deg (S3 forward, S13 backward) or 0.1 deg (S3, S13, S2), L_P - U = 1.2e-4 ... 2.7e-3, at which the
   19 relations of R_E1 (along the packing's separating faces) and the walls admit a family with side < U (margins 1.45e-4 ...
   1.0e-3). **VERIFIZIERT-EXAKT** (code/re1_open_witness.py; check_witness.py generic type mode with RE1 mask check,
   5/5 OK, 5 NCs each, exit 0; certs/open/). An open-type certificate must use further type-forced relations.
4. **Burns word by two trees**: L >= max(f(beta), h(beta)) >= L_B. **BEWIESEN** (with pocket_theorem_v2 Thm 18).
5. **Corollary (universal inequality on the word types)**: L >= L_tree(R_sat(P)) for every family; >= U on E1's word type,
   >= L_B on Burns's; = U at E1. **VERIFIZIERT-EXAKT** (from 1, 3, 4; R_E1 are type-forced SAT relations, 19/19 checked).
6. **Frame ceilings** (attempt 1): every certificate confined to two of the three frames of E1's pattern, or using S7's
   frame in one direction only, gives < U at P_A (theta0-0.5 deg, L-U = 9.1e-4) or P_E (theta0-0.02, phi0-1 deg,
   L-U = 5.2e-3). **VERIFIZIERT-EXAKT** (6 witnesses).
7. **Direction minimality** on E1's word type: for each of the six face-normal pairs +-e1, +-e2, +-u, +-v, +-e1', +-e2'
   there is a genuine E1-type packing with L > U at which no certificate from walls and SAT relations (for e2, u, v, e1',
   e2' even with all cross relations) along the other five pairs reaches U (margins 1.90e-2, 9.68e-3, 2.93e-3, 3.35e-2,
   6.00e-3, 1.81e-4). **VERIFIZIERT-EXAKT** (code/witness2.py, code/check_witness.py SAT mode; certs/witness_*.json).
8. **Square minimality**: every SAT certificate for E1's word type involves S0, S1, S3, S4, S5, S6, S7, S8, S10, S12, S13,
   S14, S15, S16 (14 witnesses); every type-level certificate additionally involves S2 and S11 (2 type-level witnesses,
   margins 5.13e-3, 2.46e-2). **VERIFIZIERT-EXAKT**. With position-dependent SAT relations S2, S9, S11 are replaceable
   (FLOAT, 220 packings; e.g. (12,6,e2) at E1), with type-forced relations only S9 is (FLOAT).
9. **B1 ceiling in all directions**: chain(P_A) and chain(P_E) (sup over psi of B1, both reflections, tau = 0) < U;
   checker upper bounds U-3.36e-4 and U-2.3e-6; float values U-6.0e-3 and U-2.4e-4. **VERIFIZIERT-EXAKT**
   (code/b1_ceiling.py arb + independent code/check_b1_ceiling.py mpmath.iv/Fractions, 818/845 verified sub-intervals,
   3 NCs, exit 0).
10. **Position dependence of free directions**: at P_A the pair (S1, S9) along psi = 2 atan(2723/8192) = 36.773 deg with
   (1,9,e1) and walls gives L >= 2 + 2 cot psi = U_hi + 5.19e-4. **VERIFIZIERT-EXAKT** (code/tautology_cert.py, two paths,
   NC, exit 0). Consequence: the two-direction DP with a free direction has no ceiling at a fixed packing.
11. **Frame counts of all 19 further atlas words below U+0.01** (lower bounds): for every word, every set of k-1
   orientation classes fails at an explicit genuine packing of the word's type, where k = 2 for 9 words (Burns and its two
   variants, M2, the two 4.681690 variants, 4.683028, 4.683484, 4.683831), k = 3 for 9 words (L3, Cantrell, 4.681980,
   4.681990, 4.682716, 4.682975, 4.683014, 4.683018, 4.683507) and k = 4 for 4.685293. **VERIFIZIERT-EXAKT**
   (code/generic_witness.py, certs/words/, 110 witnesses, check_witness.py generic mode 110/110 OK, exit 0). That k classes
   suffice on the perturbation families: FLOAT (exact for Burns and E1).
12. **Type-level certificate complexity** (type-forced relations only; necessary = removing the item lets the class drop
   below U somewhere on the word's perturbation family, with an exact witness; dispensable = never below U there, FLOAT):
   E1 6/6 direction pairs and 16 squares (all but the rattler; family 220 packings); L3 4 pairs, 10 squares; Burns 3 pairs,
   7 squares; M2 3 pairs, 7 squares; the other 15 words 1-4 pairs and 1-7 squares (their families stay >= L_w - U above U,
   so fewer items are needed for L >= U). **VERIFIZIERT-EXAKT** for necessity (certs/types/, 171 witnesses,
   check_witness.py type mode + independent mask check + tampered-mask NC, all OK, exit 0), **FLOAT** for dispensability.
13a. **Frame tilt** (FLOAT, runs/tilt_scan.txt): a common tilt alpha of the ten axis squares raises the 19-relation LP
   minimum by about 0.7-1.0 per radian (U+6.1e-4 at alpha = +0.05 deg, U+1.37e-2 at +1 deg): V-shaped gain.
13. **Three trees = pattern-level optimum near E1**: the LP over R_E1 equals G = max(f, L_W1, L_W2) to 1.8e-15 on 129 grid
   points; the LP of E1's full separation type equals G for theta >= theta0 - 5 deg and exceeds it only at theta0 - 10 deg.
   **FLOAT** (code/g_vs_lp.py, runs/g_vs_lp.txt).
14. **Numerical picture**: tree = LP on the E1 and Burns word grids (<= 1.3e-12); free-angle E1-type samples: tree >= U
   (min 2.1e-3 at R = 0.2 deg), tree < LP in 2-8 of 300 samples by <= 1.2e-4; soundness 0 violations; census as above.
   **FLOAT**.
15. **WIDERLEGT (own earlier claim)**: attempt 1 stated that the uv class stays below U at P_A for all psi (0.25-deg grid,
   U-1.04e-3); the fine scan (3282 directions) reaches U+8.66e-4 at psi = 36.7698 deg (claim 10 explains it).

## Key numbers
- E1: L_tree(R_sat) = U exactly; three-tree B&B 19399 leaves (W1 14636, W2 2182, F 2290, N 206, X 85).
- Ceiling margins (U - L'): two-frame F0+Fb 6.00e-3 (P_A) / 2.43e-4 (P_E); single sandwich 1.81e-4 (P_E); B1 all psi
  >= 3.36e-4 (P_A, rigorous); drop-one-direction 1.81e-4 ... 3.35e-2; drop-one-square 1.81e-4 ... 5.25e-2.
- Tautology certificate at P_A: U_hi + 5.19e-4 from 2 squares.
- Soundness: 0 violations / 2900 packings; tree-sat tight 194/194 basins, 466/466 catalogue, median slack 5.4e-7 on paths.
- Certificate complexity (type level): E1 6/16, L3 4/10, Burns 3/7, M2 3/7 (direction pairs / squares); 171 witnesses.
- Frame counts below U+0.01 (20 basins): 9 words need 2 orientation classes, 10 need 3 (incl. E1), 1 needs 4 (4.685293).

## Corrections to prior work
- Attempt 1 (this strand): "uv (psi grid .25) = U - 1.04e-3 at P_A" and the tex sentence that the uv-DP stays below U
  for all psi at P_A: WIDERLEGT by the fine scan; the peaks are narrow common-tangent directions (position-dependent).
- Attempt 1: "only F0+Fb+F7 is tight / two frames fail" remains correct; refined: all six directions and all 16
  non-rattler squares are necessary at type level.
- The FLOAT observation "e1 can be dropped" (cross relations) and "S2, S11 can be dropped" (SAT relations) are artefacts
  of position-dependent relations; they disappear with type-forced relations.

## Open issues
- Angle pattern: the universal inequality is proven >= U on the word types with fixed patterns only; the open types
  (windows) are s16 (E1) and S4.2 (Burns, proved with cell constraints that are not part of the universal inequality).
  FLOAT (runs/dev_scan.txt, runs/dev_full_check.txt): the 19 relations of R_E1 are NOT robust to individual rotations of
  S3 (+), S13 (-), S2 (+): LP19 drops below U at first order (-1.7e-4 at 0.02 deg, -1.0e-3 at 0.1 deg), while the full
  separation type stays above U (+4e-5 ... +2.6e-4): an open-type tree certificate needs further type-forced relations.
  The common frame tilt is harmless (gain ~0.7-1.0/rad).
- Other branches of S7's contacts (phi > theta, other faces): pocket theorem only.
- Forcing (layer B): nothing here forces R_E1 from an arbitrary packing with L <= U.
- Sufficiency of the minimal sets for L3, Burns, M2 at type level: FLOAT on finite families.
- The atlas-word families are finite (30 / 176 packings); dispensability claims are FLOAT on those families only.

## Next steps (for the programme)
- Node design for separation-type covering (S2/g6/g8): an E1-type node can only close after the separations of all 16
  non-rattler squares in all six pocket directions are resolved; h-word nodes after 7 squares / 3 directions. Relations
  along free directions or between non-adjacent squares are usable only when forced by the node's localisation.
- The universal SAT-tree/LP inequality is the natural node bound inside separation-type nodes (tight at all 194 basins);
  use tree certificates (closed forms, exact identities) for cheap exact re-verification of LP node certificates.
- L3: its pocket square is needed in one direction only (FLOAT); a pattern-level L3 theorem with fewer trees may exist
  (hint for g4b).

## CPU
~2.7 CPU-h cumulative (attempt 1 ~0.8, attempt 2 ~1.9; estimates from run times of single-threaded processes under
nice on a loaded machine; cap 4 CPU-h).
