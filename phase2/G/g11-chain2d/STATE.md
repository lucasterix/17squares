# STATE g11-chain2d
Start: Sat Sep 26 20:01:10 CEST 2026. Wall-clock 480 min -> deliver by 04:01 Sep 27; stop new computations at 02:01.
CPU cap 4 CPU-h. CPU used: 0.
## Done
- (nothing yet)
## Next
- read GLOBALPROGRAMM, PLAN 0a, G1 report, B1 chain lemma + tex, pocket theorem, Burns h-bound
## 20:45 progress
- code/g11core.py: relations (sat / D+ / explicit dirs), AC = arc consistency with exact polygon domains (tree certificates,
  conic turns everywhere, closure=empty domain; numba), fixed-angle LP (scipy highs). code/candidates.py: K1 b1 (chainlib copy),
  K2 uv (two-direction DP), K3 ac_sat, K4 ac_dplus, K5 lp_sat, K6 lp_dplus. code/typefam.py: type spec (one face per pair),
  LP-generated genuine packings of a word type at prescribed angles.
- FLOAT: E1: AC_sat = LP = U (|err| 6e-12); Burns AC_sat = L_B (1.3e-11).
- FLOAT KEY: E1 family (block angle th0+dth, 7's angle optimised, frame axis): L*-U = .006144/.001826/.000524/0/.003685/.012524 at
  dth = -3/-1/-0.3/0/+0.3/+1 deg; B1 = f(th) (fails for dth<0); uv fails at -1,-0.3 (=f), +0.0026 at -3;
  AC_sat = AC_dplus = LP = L* on every point: tree certificates see the pocket.
## 20:42 progress (CPU so far ~0.15 CPU-h)
- VERIFIZIERT-EXAKT: code/tree_identities.py (sympy, exit 0, 3 NCs): P3,P8,P0 (struts), sliders Q,R, W1, W2 (pocket_theorem_v2)
  and Burns's h are closures of TREE certificates of the universal support-potential lemma; E1 chain identity.
  Second path code/tree_lp_check.py (LP over only the tree's relations vs closed forms, 60 random (th,phi), max dev 1.8e-15, NCs ok).
- FLOAT: e1grid (runs/e1grid.jsonl): E1 spec, frame axis, block th0+dth (dth -20..+3 deg), phi grid 81 pts: AC = LP (<=1.3e-12)
  everywhere; min_phi AC - U: .1508(-20) .0564(-10) .0112(-5) .0061(-3) .0018(-1) 8.6e-5(-.05) 0(0) f-U(>0).
  burnsgrid: AC = LP everywhere, min = L_B at b_B.  e1free (all 17 angles random +-R, random E-E faces, 300/R):
  min LP-U = min AC-U = 2.1e-3/5.2e-3/1.0e-2/2.1e-2/5.1e-2 (R=.2/.5/1/2/5 deg); AC<LP only in 2-8/300, max gap 1.2e-4 (R=5).
- FLOAT frames grid (runs/frames_grid.jsonl, 135 E1-type packings): only F0+Fb+F7 (all three frames) tight everywhere;
  F0+Fb fails 103/135 (min -3.35e-2), F0+F7 135/135, Fb+F7 63/135, single sandwich F0+Fb+e1 7/135 (min -1.8e-4), F0+Fb+e2 97/135.
- VERIFIZIERT-EXAKT: 6 exact ceiling witnesses certs/witness_*.json (generator code/witness.py, Fractions; independent checker
  code/check_witness.py gmpy2 vertex-based, exit 0, 4 NCs each fire): at exact genuine E1-type packings P_A (dth=-.5, L-U=9.1e-4)
  and P_E (dth=-.02, dph=-1, L-U=5.2e-3) every certificate confined to F0+Fb / F0+F7 / Fb+F7 / F0+Fb+e2 / F0+Fb+e1 gives
  <= L' < U (margins 6.0e-3, .108, 2.5e-3, 6.0e-3, 1.8e-4; F0+Fb at P_E 2.4e-4).
- running: eval_sound.py (restarted 20:33, lean) -> runs/sound.jsonl
## 20:42
- VERIFIZIERT-EXAKT: three-tree theorem in E1's branch: code/three_tree_bnb.py (arb 120 bits): local lemma sign pattern on N
  (60 sub-boxes, L in [U_lo,U_hi]) + B&B 19399 leaves (W1 14636, W2 2182, F 2290, N 206, X 85), 0 fails, 2.6 s;
  certs/three_tree_leaves.json. Independent checker code/check_three_tree.py (mpmath.iv + sympy.diff, tiling by exact area +
  bucket overlap test): 19399/19399, local lemma 16x32 grid ok, 3 NCs fire, exit 0 (logs/check_three_tree.log).
  Domain: th in [0.2429, th0+0.01] (outside: f>U), 0<=phi<=th. => every family with the 19 tree relations and angle pattern
  (9 axis squares, 6 block squares at th, 7 at phi<=th) has L >= U, equality only at (th0,phi0).
- FLOAT: three_trees scan: min G-U = 4.4e-6 at E1 (grid); single sandwich (f,W1 only, phi free): min -2.834e-4 at (-.03,-2.48 deg);
  (f,W2 only): -5.37e-2.  Burns frames (runs/frames_burns.jsonl, 63 configs): F0+Fb >= L_B everywhere (two frames suffice),
  F0+F2, Fb+F2 fail; 'all' tight.
- next: LaTeX (tex/chain2d.tex), then adv_free.py after sound run, then RESULT/MANIFEST.
## 20:53
- tex/chain2d.tex compiled (tectonic, PDF 132 KiB): universal lemma, tree identities, three-tree theorem, Burns two trees,
  frame ceilings, FLOAT section, open issues.
- soundness run DONE (runs/sound.jsonl, runs/sound_summary.txt): 2660 genuine packings (194 basins, 466 catalogue, 2000 C path
  records stratified L-U<0.03); violations(bound > L+1e-9) = 0 for b1(379), uv(40), ac_sat, ac_dplus, lp_sat, lp_dplus (2660);
  tree-sat tight (slack<1e-7) on 194/194 basins, 466/466 catalogue, 195/2000 paths (median slack 5.4e-7, max 2.2e-4);
  B1 tight 57/194 basins (L3 slack .0102, M2 .0117, Cantrell .0486).
- FLOAT: at P_A: B1 (all psi, .1 deg grid+refine) = U-6.0e-3, uv (psi grid .25) = U-1.04e-3 (psi 49.5); at P_E: B1 = U-2.4e-4
  but uv = U+3.5e-3 at psi=49.5 (non-face direction helps at a non-optimal packing) -> ceiling stated for face-normal frames.
- running: frame_census.py (basins L<U+.05) -> runs/frame_census.jsonl; next adv_free.py.
- CPU so far ~0.45 CPU-h.
