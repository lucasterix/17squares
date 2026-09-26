# RESULT rv-window-pocket -- adversarial review of (1) the window lemma S1.5 and (2) pocket_theorem_v2 / check_tree_v2 (S3.2)

label: rv-window-pocket
dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-window-pocket
cpu_hours_used: 0.13 (wall 26.09.2026 20:01 -> 22:25 CEST)

## gate_report
verdict=accept with repairs, fatal=0, serious=0, minor=4 (+5 doc); key findings= (M1) check_window.py takes the
theta-domain and the tree SHA-256 from the command line (TREES dict with sha256=None is dead code), so the "pinning"
claimed in window_lemma.tex is by invocation/log, not hard-coded; (M2) the code-flip tampers T1/T9 are meaningful only
when the flipped obstacle does not also overlap (double overlaps exist, e.g. leaf 168: O15 and H3 both meet S7);
(M3) generator and checker of S1.5 are by the same author (checker arithmetic layer is v2's); (M4) in Prop. red the
identification Y^gen = max(3, 1+T_3(P_3)) fails at t_Q = 0 (harmless, monotonicity in L holds from the formula).
NO mathematical or computational defect found: the reviewer's OWN checker (absolute coordinates, direct definitional
forms of Y^gen/X^cl, no mean-value forms, own U from e1_exact.json, arb bisection) re-verifies ALL 1621 leaves /
1963 claims of treeWIN.json (0 refuted, 0 inconclusive), the stored checkers are reproduced (exit 0), (V') is
certified independently, the theta-domains tile without gaps, E1 satisfies every hypothesis under the stated sign
conventions with the tex's slacks (P7b S3 0.041, band 0.727/1.067), and own negative controls behave as required.

## Objects reviewed (read-only; hashes observed)
- phase2/S1/s15-window: runs/treeWIN.json sha256 5c8ad7eb..c200dc (= MANIFEST), exact/gen_window.py 3917c9bd..,
  exact/check_window.py ac27cf10.., exact/check_tree_v2_pinned.py 9b9aebea..da18 (byte-identical to
  phase2/S3/s3-repairs/b3/check_tree_v2.py), tex/window_lemma.tex, logs, tamper_tests.py, nc_perturb.py,
  b3copy/validity_lemma.py (= B3 MANIFEST hash 5a442cec..).
- phase2/S3/s3-repairs: tex/pocket_theorem_v2.tex, b3/check_tree_v2.py, b3/neg_controls_v2.py (docstring), RESULT.md,
  REPAIRS.md, b3/inputs/tree*.json (hashes pinned in the checker).

## What was checked (with evidence)
1. Hypotheses explicit and used as stated (window_lemma.tex Sec. 1-2, pocket_theorem_v2.tex Def. 2, Lemmas 3, 7, 8, 9,
   16, Remarks 5, 6): read line by line. (F) exactly axis-parallel frame, (B) all six block squares incl. the struts
   at theta (load-bearing, stated), (C') chain order, (S) struts, (P) separation types, closed squares, contact allowed,
   one D4 normal form, orientation mod 90 deg. Each hypothesis is used exactly once where the proof says: (B),(S) in
   Lemma struts; (P15),(P10) + S_3,S_0 in Q_L in the slider bounds; (P7a-c) in Lemma relax; L <= U only in d <= Sigma.
2. Reduction (Prop. red) and sign conventions: d = u_0 - u_3^t - 2 <= (L - f)(c+s) re-derived; the direct forms
   m_Q = V1 + min(1,t_Q)u and m = V1 + max(0, off_R + 1/2)u re-derived from the square geometry (V1 = leftmost vertex,
   +v face runs up-right with slope s/c, y(V1 + tau u) = y(V1) + tau s, x(V1 + tau u) = x(V1) + tau c); Lemma ident (i),(ii)
   re-proved by hand; monotonicity in L of Y^gen (t_Q decreasing, y(m_Q) decreasing, drop to 3 is a decrease) and of
   X^cl (both branches increasing) re-proved; Lemma cells (iota map, ordered cells) and Lemma Wcell (subset obstacles,
   corners P,Q,R, V3 = vertex of minimal v-coordinate, W_2 = sigma(a_lo+1/2)+kappa(b_hi-1/2)-P_8-1/2 re-derived, worst
   cases X = sup X^cl, Y = inf Y^gen) checked. Own float check at E1 (code/rv_hyp_e1.py): all 34 inequalities of
   (F),(B),(C'),(S),(P) hold, slacks P7b(S3) = 0.0409, band 0.727 / 1.067 (= tex), chain/struts tight to 4e-16.
   Own model (code/rv_geom.py) at E1: O1, O15, O10, H8 tangent to 1e-16, W1 = W2 = 0, H3/H0/BL/BH/container strictly
   separated, y15+1/2 = Yq, x10-1/2 = Xr, p_k = P_k. => every genuine packing of the type is captured, signs are right.
3. Interval rigour: check_tree_v2.py -- outward rounding (nextafter) after every op, division by intervals containing 0
   raises, sin/cos enclosed by mpmath.iv at endpoints with correct handling of the extrema at 0 and pi/2 (cos_sin: cases
   lo>=0 / hi<=0 / straddle -> c_hi = 1; inc/dec via HALFPI_DN/UP -> s_hi = 1), f unimodal with a certified bracket of
   theta_m and a lower bound of f(theta_m), U from an own rational isolating interval (Sturm count 1), SAT strict
   overlap with the non-emptiness guard, W test conservative in (X_r, Y_q) intervals, W1 closed forms only in
   chain-tight unperturbed mode (sympy identities re-derived). gen_window.py (arb 80 bits) -- endpoint monotone
   cos/sin inside [0, pi/2), ball evaluation otherwise, hand derivatives of u3t, P3, P8, P0, Yq, Xr, gq, gx
   re-derived by the reviewer (all correct), mean-value form g(m) + g'(Theta)(Theta - m) with the naive box for g',
   S = dyadic_up(Sigma) asserted > Sigma, arb comparisons are 'certain' comparisons. check_window.py -- forward-mode AD
   duals (product/quotient rules correct), MV form intersected with naive, own relative SAT/W, own coverage check,
   S >= Sig_hi per leaf, checker-side subdivision keeps the same claims (valid: claims are universal over the box).
4. Tree coverage: own replay (code/rv_spot.py) of the 3241-token DFS from the pinned domain: 1621 leaves, volume
   identity 1.000000000000000, bisection at float midpoints => exact tiling of [fl(0.45), fl(0.65)] x [-0.001, 1.5708] x
   [0.5, 4.2]^2. theta-domains abut: NT_C ends at fl(0.45) = 0.45000000000000001110, WIN starts there; WIN ends at
   fl(0.65) = 0.65000000000000002220, NT_A starts there. The 2.2e-17 interval [0.65, fl(0.65)) is inside WIN; (0.45,
   fl(0.45)] is inside NT_C. phi domain covers a full period (1.5708 > pi/2), centre box covers [1/2, U-1/2]^2.
   Own structural checks on all 1330 K leaves: parse, N in {1,4,16}, S dyadic (24 bits), ordered cells, coverage of
   every ordered triple, S >= Sigma(theta) with own f/U: 0 problems.
5. Checker independence / code sharing: generator (arb, relative coordinates, hand derivatives) shares no code with
   check_window.py (numpy/mpmath intervals, AD, own SAT/W); check_window.py imports the arithmetic/trig/U/f_box/
   container/validity layer of v2's check_tree_v2.py (other author, hash-pinned) and in --v2abs mode v2's whole
   geometry. Both S1.5 programs are by the same author (same reading of the tex) -- see M3.
6. Negative controls: S1.5 tampers T1-T10 rejected / P1 accepted (reproduced from logs; T2, T3, T5, T6, T7, T10 are
   structural, T1, T4, T8, T9 semantic), perturbation -0.08 with a FLOAT-feasible pose (checker rejects 421 leaves,
   generator cannot close, no claim certified at the feasible configuration) -- meaningful but coarse (the relaxation
   becomes feasible already at about -0.055 at theta = 0.65). v2: T3 tamper rejected three ways, struts -0.01 fail
   (B3 25,164 leaves), W1-only control, synthetic W leaves, 60 feasible boxes never certified -- meaningful.
   OWN controls (code/rv_nc.py): (a) perturbed -0.08: no claim true at the feasible configuration, its leaf 961
   not verifiable (exit 1, 4/4 claims inconclusive); (b) box of radius 1e-9 around E1: no claim certified; (c) 73
   FLOAT-false claims on 12 random K1 leaves: 71 REFUTED, 2 INCONCLUSIVE, 0 VERIFIED.

## Re-runs of the stored certificates (all mine, nice -n 5, 1 thread)
| run | result | CPU |
|---|---|---|
| check_window.py treeWIN.json --theta 0.45 0.65 --sha256 5c8ad7eb.. (relative mode) | exit 0, 1102 direct + 519 subdivided, 0 failed | 1.1 s |
| check_window.py --v2abs --maxdepth 32 | exit 0, 59 direct + 1562 subdivided, 0 failed | 122 s |
| check_tree_v2.py on A, B3, C, D, NT_A, NT_B, NT_C (hash-pinned inputs) | exit 0 each, 3,175,940 leaves, 0 failed | 14 s |
| own (V') check code/rv_validity.py | certified on the window; FLOAT max off_R = -0.070 (room 0.57) | 0.1 s |
| own spot-checker, 81 hard leaves, direct forms, no refinement | 291/299 VERIFIED, 0 REFUTED, 8 W INCONCLUSIVE (budget; own enclosure loss) | 44 s |
| own checker, FULL tree, identity forms + theta-refinement | 1621 leaves, 1963 claims VERIFIED, 0/0 | 63 s |
| own checker, FULL tree, DIRECT definitional forms + theta-refinement | 1621 leaves, 1963 claims VERIFIED, 0/0 | 115 s |
| own negative controls code/rv_nc.py | as required | 9 s |

## Findings (severity: fatal / serious / minor / doc)
- M1 (minor, S1.5 checker): `exact/check_window.py` lines 42-46 define `TREES = {'WIN': dict(theta=(0.45,0.65),
  sha256=None)}` but never use it; the theta-domain comes from `--theta` and the hash from `--sha256` (lines 389-419);
  only containment in the window is enforced, so a tree for a sub-range would also print "WINDOW TREE VERIFIED".
  window_lemma.tex Sec. 5 ("own replay from the pinned domain", "SHA-256 of each tree file (pinned after generation)")
  overstates this. The stored logs show the correct invocation (theta (0.45, 0.65), hash 5c8ad7eb..) and I re-ran it.
  Repair: hard-code (fl(0.45), fl(0.65)) and the hash; refuse any other range unless --control.
- M2 (minor, negative controls): tamper_tests.py T1/T9 flip an obstacle code without checking that the flipped claim is
  false (T4/T8 do check with the FLOAT model). Double overlaps are real: leaf 168 (theta [0.45,0.65], phi
  [0.785,1.178], C in [0.96,1.43]x[2.35,2.81], certificate O15 for all a) is ALSO rigorously certified by H3 for all a
  (my checker). T1/T9 happened to hit false claims (they were rejected), but the control is not meaningful by
  construction. Repair: pick flip targets with a FLOAT violation, as for T4/T8. The -0.08 perturbation control is
  meaningful for soundness but coarse; a control at about -0.06 would probe tightness as well.
- M3 (minor, independence): gen_window.py and check_window.py were written by the same agent from the same reading of
  the tex; the checker's arithmetic layer is v2's (other author), and the third verification (--v2abs) is v2's
  geometry on window data. A shared misreading (e.g. of a sign in the slider bounds) would not have been caught by
  the pair. Mitigation supplied by this review: an independent reading (absolute coordinates, direct definitional
  forms, no mean-value forms, own U) reproduces E1 and verifies all 1963 claims.
- M4 (minor, proof hygiene, window_lemma.tex Prop. red, "From L to U"): "Y^gen = max(3, 1 + T_3(P_3))" is false at
  t_Q = 0 exactly (formula gives 3, 1 + T_3 = 1 + y(V_1) may exceed 3); the needed monotonicity in L holds anyway
  (t_Q decreasing in L at fixed u_3; y(m_Q) = y(V_1) + min(1,t_Q)s decreasing; the drop to 3 is a decrease) and
  X^cl = max(X_r, x(V_1)-1) is increasing in L in both branches. Suggest proving monotonicity from the formulas.
- D1 (doc, pocket_theorem_v2.tex): abstract, Theorem 17, Section 11 still carry the window as OFFEN/VERMUTUNG; a v3 or
  an errata line should reference window_lemma.tex; S1.5's remark that v2's trees do not contain [0.65, fl(0.65)) is
  correct.
- D2 (doc, window_lemma.tex Sec. 5): the pinning sentence (see M1).
- D3 (doc, window_lemma.tex Sec. 4): state that S is obtained from the unimodality of f (theta_m) and that the checker
  re-derives Sigma with v2's f_box; both do, the text does not say so.
- D4 (doc, pocket_theorem_v2.tex Sec. 6 (iv)): fine as stated; note that under NONTIGHT+YQGEN only (VR') is checked
  (correct: Remark yqgen needs no validity condition) -- worth one sentence.
- D5 (doc): the 60-fold naive-vs-true overestimate of X_r is confirmed independently (naive radius 0.065 on a theta-box
  of width 0.003 against a true variation of 0.0015, i.e. about 80x); this is why my first-pass naive checker needed
  theta-refinement, and it explains the failure of the old trees NT_D/NT_D7a/b.

## Verdict
ACCEPT WITH REPAIRS (minor). The window lemma is a valid, independently re-verified certificate; Theorem all (E1's
type without chain-tightness, all block angles) is proved modulo the certified computations of v2 and of S1.5, within
the stated scope (exactly axis-parallel frame, struts at the block angle, E1's separation types, band (P7a)).
Repairs M1, M2 are code/doc changes that do not touch the certificate.

## Claims
1. [VERIFIZIERT-EXAKT] treeWIN.json (sha256 5c8ad7eb..c200dc) is a valid certificate of the window lemma: the
   reviewer's own checker (code/rv_geom.py, rv_spot.py; absolute coordinates, direct definitional forms, arb balls,
   adaptive bisection, own replay/coverage/S>=Sigma) verifies all 1621 leaves and all 1963 claims, 0 refuted,
   0 inconclusive, both with the direct forms (runs/rv_spot_full_direct.json, 114.6 s CPU) and with the identity forms
   (runs/rv_spot_full.json, 62.6 s CPU). Negative controls of the own checker as required (runs/rv_nc_*.json).
2. [VERIFIZIERT-EXAKT] Stored checkers reproduced: check_window.py relative mode exit 0 (1102 + 519, 0 failed),
   --v2abs --maxdepth 32 exit 0 (59 + 1562), check_tree_v2.py on all 7 v2 trees exit 0 (3,175,940 leaves); tree and
   code hashes match the manifests; b3copy/validity_lemma.py hash = B3 MANIFEST.
3. [VERIFIZIERT-EXAKT] (V'): off_R < 1/2 for all theta in [fl(0.45), fl(0.65)], L in [f(theta), U], d in [0, Sigma^+]
   (own code, 9 theta-boxes; v2's validity_cover and b3's validity_lemma.py agree). FLOAT max off_R = -0.070.
4. [BEWIESEN] (hand-checked) Prop. red, Lemma ident (i),(ii), Lemma cells, Lemma Wcell, the L-monotonicity of the
   general bounds, Lemma lp's W_2, the SAT criterion with the non-emptiness guard, the derivative formulas of
   gen_window._theta_derivs, the AD rules of check_window, the trig extrema handling of check_tree_v2.cos_sin.
5. [BEWIESEN] Tiling: the leaves tile the pinned domain exactly; the theta-ranges of NT_C, WIN, NT_A abut at fl(0.45)
   and fl(0.65); no real theta in (0, pi/2) with f(theta) <= U is uncovered.
6. [FLOAT] E1 satisfies all hypotheses (F),(B),(C'),(S),(P) with the tex's slacks (34 inequalities, 1e-12 tolerance),
   and in the reviewer's model E1 is exactly tangent to O1, O15, O10, H8 with W1 = W2 = 0 (consistency of the sign
   conventions; the authors' 60-digit check_hypotheses.py is the exact version).
7. [OFFEN] The local lemma behind v2's R leaves (local_lemma.py, rev_local.py) was not re-checked here (outside the
   review objects); the FLOAT margins -0.1536..-0.054 were not recomputed (not load-bearing).

## Files (all under the dir; SHA-256 in MANIFEST.json)
code/rv_geom.py, code/rv_spot.py, code/rv_validity.py, code/rv_nc.py, code/rv_hyp_e1.py, code/run_v2_trees.sh,
code/run_spot_chain.sh, code/make_manifest.py; runs/*.json (rerun summaries, spot-check results, controls);
logs/*.log; STATE.md; RESULT.md.
