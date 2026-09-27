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
## 20:56
- witnesses regenerated with E1 spec + (A_E1) + 19 pocket relations checked exactly (checker exit 0): Thm three-tree applies to
  P_A, P_E (L>=U provable with three frames) while two-frame classes give < U.
- frame census at basins (runs/frame_census.jsonl, 148 basins L<U+.05): k_U (frames needed to certify L>=U at the basin itself)
  = 1:18, 2:113, 3:17; k_tight = 1:5, 2:69, 3:64, 4:9, 5:1. E1/Burns basins: 2 frames suffice at the optimum; three-frame
  necessity for E1 appears only off-optimum (type level).
- adv_free (coordinate dirs, 150 random dirs at .1/.5 deg, 17 angles free): AC = LP (gap <= 3.3e-8), min AC-U = 4.6e-4 (.1 deg),
  2.3e-3 (.5 deg); only flat direction: rattler 9. NM runs slow (17-D), running.
- FLOAT: (B) for S5 is load-bearing for the tree certificate: psi5 = 0..5 deg -> 19-relation LP = f(th) < U (dth -2..-0.1);
  adding the 4|5 separation (any of the 8 faces, worst case) does not repair it (-2.3e-2..-1.2e-3); psi5 >= 10 deg: >= U.
- tex: anatomy section added; ceiling theorem sharpened.

## LEAD NOTE 2026-09-26 23:00 CEST (restart after the usage limit at about 21:05 and the internet outage 21:50-22:50)
- Your last attempt was killed at about 21:05 by the account usage limit, not by your work. You are the RESTARTED attempt: continue from this file.
- Remaining wall-clock budget: 425 min from your new start (run date). Stop new computations at 75 % of it. CPU caps are cumulative.
- Your background jobs may STILL BE RUNNING (nohup). Check your pid files and `ps` before launching anything. Never start a duplicate. Kill only explicit PIDs of your own jobs, never by pattern.
- News since your last attempt:
  - S4.2 PROVED the Burns open type (window 0.1 deg; /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S4/s42-burns).
  - g1 verdict: the chain bound is not a standalone global node bound; it is useful inside separation-type nodes (/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g1-chain-coverage/RESULT.md).
  - Reviews accepted the chain lemma and the window/pocket theorem (/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R).
- Token economy: short outputs, no full-file dumps.

## RESTART 2026-09-26 22:57 (attempt 2)
- New budget: 425 min from 22:57 -> deliver by 06:02 Sep 27; stop new computations at 04:16.
- No jobs of mine running (ps checked). CPU used by attempt 1 (estimate from logs): ~0.8 CPU-h (cap 4, cumulative).
- Found finished but unrecorded: runs/random_dense.jsonl (240 jammed random packings: ac_sat/ac_dplus/lp_sat/lp_dplus/b1
  violations 0; lp tight 240/240, ac tight 190-193/240, b1 tight 65/240, median b1 slack 0.080) FLOAT;
  runs/word_frames.jsonl (8 basin word types x 30 families): frames needed never-below-U: E1 3 (axis,S7,block), Burns 2,
  L3 3, M2 2, Cantrell 3, 4.681690 2, 4.681980 3, 4.682716 3 (FLOAT);
  certs/b1_ceiling_PA.json / _PE.json (code/b1_ceiling.py, arb): sup_psi B1 upper bound 4.6754517 (PA), 4.6754701 (PE) < U,
  407/419 psi-leaves; NO independent checker yet.
- Plan: (1) independent B1-ceiling checker; (2) uv (axis + one free frame psi) ceiling over all psi: FLOAT sweep, then exact;
  (3) tex + RESULT.md + MANIFEST.json.
## 23:08 (B1 checker)
- VERIFIZIERT-EXAKT: B1 ceiling at P_A and P_E. Generator code/b1_ceiling.py (arb) + independent checker
  code/check_b1_ceiling.py (mpmath.iv 113 bit, exact Fraction axis DP by fixpoint iteration, vertex-based exact packing
  check, psi-cover re-checked exactly, own bisection where its enclosure is looser: PA 818, PE 845 verified sub-intervals,
  max split depth 1): sup_psi B1 < U_lo; checker max upper bounds U - 3.36e-4 (PA), U - 2.3e-6 (PE); 3 NCs each rejected
  (threshold U-7e-3 below float sup, dropped leaf, overlapping square); ALL_OK, exit 0 (logs/check_b1_ceiling.log).
- next: FLOAT uv sweep (axis + one free frame psi) at P_A (code/uv_sweep.py), then exact uv ceiling if margin allows.
## 23:20
- CORRECTION (FLOAT, runs/uv_sweep_PA.jsonl, 3282 psi, 0.05 deg grid + 0.002 deg zoom at face angles): the uv class
  C(F0 u F_psi) is NOT below U at P_A for all psi: max LP - U = +8.66e-4 at psi = 36.7698 (also +8.2e-4 at 50.031, +7.9e-4
  at 49.483). The 0.25-deg grid of attempt 1 (U - 1.04e-3) missed the peaks. Mechanism (code/uv_dual_diag.py): the LP
  uses only (1,9,n_psi), (1,9,e1) and walls y1<=L-1/2, y9>=1/2 (S9 = rattler): a common-tangent direction of a pair
  spanning the box -> tautological (position-dependent) certificate. VERIFIZIERT-EXAKT (code/tautology_cert.py, two paths:
  width formula + vertex test, NC fires, exit 0; certs/tautology_PA.json): r = tan(psi/2) = 2723/8192, psi = 36.77335 deg,
  bound 2 + 2 cot psi = U_hi + 5.19e-4.  => exact uv ceiling over all psi is impossible at P_A; ceilings only make sense
  for type-determined (SAT) classes.  code/uv_ceiling.py (interval witness generator) written, NOT used.
- FLOAT drop scans on 220 E1-type packings (dth -10..+5 deg, dph -10..+10): classes C(D minus one pair +-x), D = all six
  face-normal pairs {e1,e2,u,v,e1',e2'}:
  * with ALL admitted relations along the directions (incl. cross relations such as (12,16,e1')): below U somewhere for
    x = e2 (67), u (21, chain side dth>0), v (98), e1' (84), e2' (6); NEVER for x = e1 (cross relations substitute).
    runs/drop_scan*.jsonl.  K4 = {e2,v,e1',e2'} >= U for dth <= 0 but fails for dth >= 1 (runs/drop_scan2*.jsonl).
  * with SAT relations only (face normal of S_i or S_j; type-determined; runs/drop_scan_sat.jsonl, 208 packings): all six
    pairs necessary: below U for e1 60, e2 154, u 25, v 110, e1' 100, e2' 6; full SAT class tight (slack <= 4.4e-15).
- running: code/witness2.py -> exact witnesses D-e2 (-1,2), D-u (2,0.5), D-v (-3,-1), S-e1 (-2,4, SAT-only);
  check_witness.py extended with a SAT mode (face normal = two vertices tie for the max; different from generator).
- CPU: attempt 2 so far ~0.25 CPU-h (checkers, sweeps, scans) -> cumulative ~1.05 CPU-h.
## 23:32
- VERIFIZIERT-EXAKT direction minimality (Thm minimal): exact witnesses D-e2 (-1,2; 9.68e-3), D-u (+2,0.5; 2.93e-3),
  D-v (-3,-1; 3.35e-2), S-e1 (SAT-only, -2,4; 1.90e-2) + existing F0+Fb+e2 (=D-e1'), F0+Fb+e1 (=D-e2').
- VERIFIZIERT-EXAKT square minimality (Thm squares): 14 witnesses Q-k (SAT relations among squares != k), k in
  {0,1,3,4,5,6,7,8,10,12,13,14,15,16}; FLOAT: S2, S11, S9 dispensable (runs/square_drop_scan.jsonl, 220 packings).
- checker code/check_witness.py (+SAT mode: face normal = two vertices tie; +drop-square mode): 24/24 OK, 4 NCs each,
  ALL_OK, exit 0 (logs/check_witness3.log).
- FLOAT SAT census (runs/word_frames_sat.jsonl): min #frames E1 3, Burns 2, L3 3, M2 2, Cantrell 3, 4.681690 2,
  4.681980 3, 4.682716 3 (same as with all relations).
- tex/chain2d.tex: new section sec:minimal (Def SAT, Cor universal, Thm minimal, Rem cross, Thm squares, Rem squares,
  Thm b1ceil, Prop taut, Rem taut), abstract/summary/open/FLOAT updated. Not yet compiled.
- CPU cumulative ~1.4 CPU-h (estimate).
- next: compile tex; optional Burns direction minimality; RESULT.md, MANIFEST.json.
## 23:45
- VERIFIZIERT-EXAKT frame counts of 7 atlas words (Thm words; code/generic_witness.py, certs/words/, 39 witnesses,
  check_witness.py generic mode 39/39 OK, NCs fire, exit 0): L3, Cantrell, 4.681980, 4.682716 need >= 3 classes;
  Burns, M2, 4.681690 >= 2 (SAT classes).
- KEY REFINEMENT: SAT relations != type-forced. R_type (spec, one per pair) subset R_sat. With R_sat, S2, S9, S11
  (even jointly) are replaceable via position-dependent SAT relations such as (12,6,e2) (FLOAT). With R_type
  (runs/type_drop_scan.jsonl, 220 packings): every direction pair (e1 62, e2 220, u 29, v 110, e1' 107, e2' 11) and every
  square except the rattler S9 (S2 29, S11 110) is necessary. Exact type-level witnesses T-2 (5,2; 5.13e-3),
  T-11 (-5,-10; 2.46e-2); check_witness type mode; all 26 E1 certs OK, exit 0 (logs/check_witness4.log).
  R_E1 (19) = spec relations (19/19 checked at E1) -> three-tree certificate is type-level and minimal (16 squares, 6 dirs).
- tex compiled (sections minimal/squares/words/b1ceil/taut).
- next: Burns type-level minimality (generic type mode), RESULT.md, MANIFEST.json.
## 00:02
- Type-level certificate complexity (code/generic_type_witness.py, coarse 30 + fine 176 families; certs/types/ 85
  witnesses; check_witness.py type mode + mask verification + tampered-mask NC: 85/85 OK, ALL_OK, exit 0):
  necessary (exact) / dispensable (FLOAT): L3 4 dir pairs (axis v, pocket v, block u, v), 10 squares {0,1,2,3,5,6,11,13,14,16};
  Burns 3 pairs (axis u, block u, v), 7 squares {0,3,11,12,13,14,15}; M2 3 pairs, 7 squares {0,3,8,12,13,14,15}
  (basin labels). E1 (type_drop_scan, E1 labels): 6 pairs, 16 squares.
- ALERT guard (logs/family_min_check.log): all family minima at the basins; nothing below U.
- tex: Rem complexity + alert item; compiled (logs/tectonic5.log).
- CPU cumulative ~1.6 CPU-h (estimate; attempt 1 ~0.8, attempt 2 ~0.8).
- next: RESULT.md, MANIFEST.json; then optional research.
## 00:06
- VERIFIZIERT-EXAKT frame counts for ALL 19 non-E1 atlas words below U+0.01 (Thm words; certs/words 110 witnesses,
  110/110 OK, exit 0): k=2 for basins 1,2,3,5,7,8,15,16,18 (h-words); k=3 for 4,6,9,10,11,12,13,14,17; k=4 for 19
  (4.685293). Lower bounds exact, upper bounds FLOAT (runs/word_frames_sat2.jsonl).
- FLOAT (runs/g_vs_lp.txt, 129 pts): LP over R_E1 = G = max(f,L_W1,L_W2) to 1.8e-15 everywhere; full-type LP = G for
  dth >= -5 deg; exceeds G only at dth = -10 (0.007-0.033). Three trees = pattern-level optimum near E1.
- running: code/tilt_scan.py (frame tilt alpha of the axis squares; LP19 and type LP) -> runs/tilt_scan.txt.
## 00:17
- VERIFIZIERT-EXAKT Thm threex: three-tree theorem for EVERY orientation phi in [0, pi/2] of S7 (new closure W2' for
  phi > theta: code/tree_identities2.py sympy exit 0 + 3 NCs; code/tree_lp_check2.py 60 samples dev 2.7e-15, NC 60/60;
  code/three_tree_x_bnb.py arb 1668 leaves (W1 1447, O 93, W2P 109, W22 19); independent code/check_three_tree_x.py
  mpmath.iv, transcription dev 7.8e-33, tiling exact, 3 NCs, exit 0; certs/three_tree_x_leaves.json).
  FLOAT support runs/phi_range_scan.txt (53280 pts, none below U; min over phi>theta U+1.36e-2).
- FLOAT frame tilt (runs/tilt_scan.txt): common tilt alpha of the axis squares gains ~0.7-1.0/rad (V-shape).
- running: code/run_types_all.sh (type-level complexity, fine family, 16 remaining atlas words) -> certs/types, logs/type_word*_fine.log
## 00:55
- type-level complexity for all 19 atlas words done (logs/type_word*_fine.log; certs/types 171 witnesses; tex Rem complexity
  full table; caveat: families of words with L_w > U stay >= L_w - U above U).
- FINAL CHECKS (code/final_checks.sh, logs/final_checks.log): all 11 checkers exit 0: tree_identities, tree_lp_check,
  tree_identities2, tree_lp_check2, check_three_tree, check_three_tree_x, check_b1_ceiling, tautology_cert,
  check_witness E1 (26), words (110), types (171).
- CPU cumulative ~2.6 CPU-h (estimate).
- running: code/dev_scan.py (individual deviations at E1, 19-relation LP) -> runs/dev_scan.txt (FLOAT, for the open issues).
## 00:59
- VERIFIZIERT-EXAKT Prop patternneeded (code/re1_open_witness.py, certs/open 5 witnesses, check_witness generic type mode +
  RE1 mask, 5/5 OK, exit 0): one block square rotated by 0.02/0.1 deg -> genuine packing L>U where R_E1 admits side < U.
- FLOAT dev_scan / dev_full_check: 19-relation LP loses under S3+, S13-, S2+ rotations; full type stays above U (no alert).
- final_checks.sh re-running (adds certs/open); then MANIFEST, final RESULT/StructuredOutput.
## 01:04 FINAL
- all 12 exact checkers re-run: exit 0 (logs/final_checks.log). tex/chain2d.pdf compiled. RESULT.md written.
  MANIFEST.json regenerated. CPU cumulative ~2.7 CPU-h (estimate). Delivered.
