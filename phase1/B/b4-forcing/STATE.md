# STATE b4-forcing (Milestone B-M4)
Start: 2026-09-25 23:21 CEST. Budget 150 min -> deliver by ~01:50.
## Done
- (nothing yet) created dir
## Next
- read BERICHT, b1-chain-lemma, b2 taxonomy, b3-max-tilt

## Update 23:31
- Read BERICHT, b1 chain_lemma.tex (layered-chain thm, local forcing at E1), b2 taxonomy.md/census.json, b3 STATE.
- code/search_push.py: push-down MBH (strand C engine, read-only import) from the 47 N/n-class (+L3,Cantrell,B062)
  basins < 4.70; polish + classify (C1/C2 straight, C3, C4). Test: Cantrell seed -> E1 in 15 s (FLOAT).
- RUNNING (bg, nice 10): runs/push_w0.jsonl (mode push), runs/wide_w0.jsonl (mode wide), wall 3000 s each, started 23:30.
## Next
- code/turnbudget.py: grammar C3+k (<= k off-corner turns); reclassify N-class basins.
- tex/forcing.tex: conjecture (precise), usefulness lemma, positional forcing lemma, chain forcing thm, grammar validity.

## Update 23:50
- code/turnbudget.py: grammar C3+k (<= k off-corner = exact-mixing turns). runs/tb.json, tb.log (87 items < 4.70):
  tight(<=1e-6): k0 32/87, k1 76/87, k2 84/87, k3 85/87.  Below U+0.005 all tight at k1 (L3 10 sq, Cantrell 8 sq).
  Below 4.69 non-tight at k1: B012 1.5e-3, B024 8.6e-2 (vv-disjunction case), B035 1.6e-3, B038 1.9e-4; at k2: only B024. [FLOAT]
- code/cert_tree.py -> runs/cert_trees_B006_B004.txt: explicit level-1 certificates of Cantrell (arch, exact turn at sq13)
  and L3 (two diagonal chains, exact turn at floor square 11). [FLOAT]
- search_push (62 endpoints so far from 47 non-chain seeds): ALL polish to E1 or Burns (funnel). wide worker killed at 23:42
  (30 endpoints, same result). search_local.py (neighbouring-basin census) running since 23:45, wall 2600 s.
- tb_checks.py (VAL + NC1-3) to run after push worker ends (~00:20) [2-process limit].
## Next
- write tex/forcing.tex (conjectures, usefulness lemma, validity thm, octagon/link forcing, E1-word forcing thm, FULL-RING obstruction)

## Update 23:59
- tex/forcing.tex drafted: Thm valid (R0-R3, any level) BEWIESEN; Lemma turns; octagon lemma; link forcing lemma;
  Thm positional forcing; Thm E1-word forcing (global, (H1)-(H4)); Cor E1 margins (via B1); Prop Cantrell word
  F_C(phi) closed form (BEWIESEN), Prop L3 word F_L3(theta,gamma) (BEWIESEN); usefulness lemma; Conj level-0 (WIDERLEGT FLOAT),
  Conj adapted (VERMUTUNG), FULL-RING/SIX-TILT (VERMUTUNG) + Remark: Goebel 4-point reduction fails with slots (BEWIESEN).
- FLOAT: F_C = L_Cantrell at phi=52.95411 deg, F_C=U at tilt 37.711 (margin 0.665 deg); F_L3 = L3 (2e-16), F_L3=U at gamma=36.706 (+0.567 deg).
- X000 (4.682461): level-1 tight (10 sq). local census so far: 3 new levels (4.689876 L2, 4.694315 L1, 4.697256 L1), no abort candidate.
## Next
- 00:20 push ends -> run tb_checks.py (1 rep); start chainbreak census (search_local ... chain, sc 2) ~25 min.
- fill RESULTS/CHECKS/ABORT placeholders; compile check; MANIFEST.json; final StructuredOutput.

## Update 00:31
- search results final (FLOAT): push 102 + wide 34 endpoints -> all E1 (95) / Burns (41). local census: 692 samples,
  689 feasible, 531 < 4.70, 71 levels, 4 new (4.689876 L2, 4.694315/4.697256/4.699374 L1), min L = U, below U+0.005 only
  E1/Burns/L3/M2/Cantrell, no abort candidate; level tight counts 61/453/521 (L0/L1/L2) of 531; only 4.698576 not L2.
- strand C blind catalogue (383 entries): 17 levels < 4.70, all level-1 tight (<=10 sq) -> runs/classify_C.json.
- turnbudget.py back-trace made memoised (exponential tree unfolding hung tb_checks on loose packings; bounds unchanged).
- tex: RESULTS + ABORT sections filled. RUNNING: tb_checks.py (VAL+NC, started 00:28), chainbreak census (00:28, 1500 s).
## Next
- fill CHECKS + CHAINBREAK; compile check (tex/build/mk.sh); MANIFEST.json; final report.

## Update 00:43
- tb_checks CHECKS_OK: VAL 83 packings/249 evals max(bound-L') = -0.0027; NC1 87/87, NC2 87/87 (+0.12), NC3 79/87.
- e1word_margins.py: (H1)-(H4) at E1 interval-certified (exact P_t sign change), NC fails as expected -> Cor VERIFIZIERT-EXAKT.
- verify_words.py: Cantrell/L3 word separations |gap|<=5e-15, F_C, F_L3 = L to 1e-15 (FLOAT, independent of DP).
- tex: CHECKS filled; Prop FULL-RING-without-protrusion (given s(5)); caveat on finite direction set (B072 example).
- chainbreak census running until ~00:53.

## Update 01:00 (FINAL)
- DIRECTION-SET ARTEFACT found and fixed: tilt-group mean directions miss exact face normals (~1e-3 deg) -> tight links
  rejected at tol 1e-7. With exact face normals (D+): catalogue <4.70 level-tight counts 33/79/87/87 (L0/L1/L2/L3),
  B024 L0-tight, B081 (4.698576) L1 (11 sq), B072 L1; all 87 items (2,12)-determined (runs/tb_exactdirs.json).
  census endpoints re-evaluated (runs/census_exactdirs.json, odd_fix.json): all 855 endpoints <4.70 level-2 tight (<=13 sq);
  local: L1 463/531; chainbreak: L1 323/324.
- chainbreak census final: 411 samples, 409 feasible, 324 <4.70, 35 levels, 1 new (4.693240), min L = U, no abort cand.
- tex/forcing.tex complete (compiles to xdv via tex/build/mk.sh, no errors); conjecture (a) (1,11) below U+0.0074, (b) (2,12) below 4.69.
- Unfinished: covering (forcing) half of Conj (c); MAX-TILT for Cantrell/L3 words; exact certification of Cantrell/L3
  (refutation of level-0 conjecture is FLOAT); FULL-RING/SIX-TILT not proved (only obstruction remark + no-protrusion prop).
