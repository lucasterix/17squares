# STATE rev-b1-b4-chain-forcing (adversarial referee of b1 chain_lemma.tex and b4 forcing.tex)
Start: 2026-09-26 00:58 CEST. Budget 90 min -> deliver by ~02:25.
## Done (01:40)
- Read chain_lemma.tex (B1) and forcing.tex (B4) fully; hand-checked proofs of B1 Thm 5.2/5.4/6.4, Lemmas 2.3-3.3,
  Cor 3.4, Prop 5.7; B4 Thm 2.2, Lemma 2.3, 3.1, 3.2, Thm 3.4, Thm 3.7, Props 3.9/3.10 (step by step), Rem 4.6.
- KEY FINDING (FLOAT, two independent code paths agree to 1e-6):
  level-0 slack depends strongly on the direction set. b4 used D+ (axes + face normals); level-0 mechanisms may use ANY
  direction (b4 Def 2.1/2.4).  Adding a uniform 10-deg grid of directions:
    Cantrell B006: 0.026349 -> 0.005576 (< 0.01!)   margin L-U = 0.004595
    L3 B004:       0.010075 -> 0.004755 (10 deg) -> 0.002314 (5 deg, b4 DP)  margin 0.003045  => slack < margin!
  => b4's WIDERLEGT of Conj 4.2 (via Cantrell 0.0263) not established; usefulness-lemma conclusion for L3 contradicted.
  code: code/dinkelbach_level0.py (vendored b4 DP + Dinkelbach), code/my_level0.py + run_my_level0.py (own DP, bisection)
  runs: runs/dinkel_B006.json, runs/dinkel_B004.log, runs/my_level0_B006-B004_0-10.json
  validity control: runs/validity_grid10.json (E1 bound = U to 3e-14; 10 dilated feasible packings 0 violations)
- b4 DP selects mechanism by value at L (not max bound); Dinkelbach check: same numbers here (no effect on B006/B004).
- b4 back-pointer graph can be CYCLIC with grid dirs (tree_verify.py raised cycle) -> 'certificate tree' printout /
  size counts are not trees; values still sound (least-fixed-point iterates).
## Running
- runs/my_level0_g5.log (own code, 5 deg grid, B006,B004)
## Next
- E1 margins independent; Thm 5.4 psi=0 counterexample; Cor 3.4 range claim; abort-criterion review; MANIFEST; report

## Update 01:27
- Real clock: started 00:58; now 01:27 (deadline ~02:25).
- Fine grids (vendored b4 DP + Dinkelbach): Cantrell 2.5deg: 0.002428; local refine round0 (step 0.1 deg around the
  non-normal direction 27.5): 0.001046  (margin 0.004595).  L3 2.5deg: 0.001975 (margin 0.003045).
  own code confirms L3 5deg 0.002314, Cantrell 5deg 0.005576 (runs/my_level0_g5.log).
- census_grid10 (levels 0,1; D+ vs D+ + 10deg grid) running -> runs/census_grid10_k1.json; e.g. B009 5.96e-3 -> 4.9e-4,
  B010 1.85e-2 -> 4.9e-4, B014 3.7e-4 -> 7.1e-5 (level 0); B012 level-1 1.48e-3 unchanged.
- dag_check.json: with D+ (b4 set) B000-B015 certificate DAGs acyclic; own re-evaluation = DP bound to 1e-15.
- b1_checks.json: E1 margins (60 digits, vertex projections) 1.0/0.0557998465751972/0.871948073543497/0.72357323317962/
  0.268158661659293 = B1 table; E1 nine residuals <= 1.3e-60; Thm 5.4 psi=0 counterexample; Cor 3.4 range OK numerically.
- words_check.json: Cantrell/L3 trees = closed forms (1.8e-40); crossings 37.7105 / 36.7057 reproduced; F_L3 is 2-angle
  (dF/dtheta=-0.055), min over domain 4.5709 -> 'one angle bound' overstated.
## Next
- adv_tests.py (T37, T64) after census finishes (2-process limit); MANIFEST; final StructuredOutput.

## Update 01:40 (near-final)
- Cantrell level-0 slack with ONE extra direction 27.12 deg: 0.000677 (own code confirms 0.0006770461; margin 0.004595);
  robust variant 27.5 deg (link gap 0.0185): 0.002428.  L3 with ONE extra direction 132.5 deg (link gap 0.0144): 0.001975
  (margin 0.003045). Trees: runs/tree_B006_27.12.txt, runs/tree_B006_27.5.txt, runs/tree_B004_132.5.txt;
  confirmations: runs/confirm_*.json. refine log: runs/refine.log (B004 refine killed after start: time).
- census_grid10 (85 basins < 4.70, levels 0/1): TIGHT counts unchanged (L0 31, L1 77) -> tightness-level taxonomy robust
  to a 10-deg grid; but slack magnitudes drop (median factor 0.37, up to 100x): level-0 slack <= margin 74 -> 81/85,
  <= 0.01: 68 -> 81/85.  runs/census_grid10_k1.json, runs/census_grid10_summary.json.
- adv tests: T37 (b4 Thm 3.7) 3406 random hyp-valid configs + 12 NM runs: 0 violations; T64b/T64c (B1 Thm 6.4):
  0 violations (2445 valid configs with forced relations; NM min slack 0.022); ball-constrained samples mostly infeasible
  (E1 jammed; wall squares cannot rotate in place) -> weak test.
- e1_qt_identity.json: 5 chain identities = 0 in Q(t) (sympy, own transcription check).
- No configuration below U produced (only lower bounds / 6-square configurations) -> no ALERT.
## Unfinished
- finer-than-10-deg census for tightness changes; B004 refinement; exact (interval) re-evaluation of the level-0
  certificates (they are FLOAT, like b4's numbers they contradict).

## FINAL (01:45)
Verdict: accepted-with-repairs for the rigorous content of B1 and B4; B4's FLOAT verdicts 'Conj 4.2 WIDERLEGT',
'route dead in level-0 form' and 'no level-0 argument can prove L>=U near Cantrell/L3' are REFUTED (FLOAT, two
independent code paths): Cantrell level-0 slack 0.000677 (<0.0046 margin), L3 0.001975 (<0.00304 margin) with one
extra non-face-normal direction each.  Report returned via StructuredOutput; MANIFEST.json regenerated.
