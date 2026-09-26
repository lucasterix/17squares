# STATE — rv-chain-forcing (adversarial review of chain_lemma_v2.tex + forcing_v2.tex)
Start: 2026-09-26 20:01 CEST. Wall-clock 300 min -> deadline 01:01 (27 Sep). 75% mark (no new heavy runs): 23:46.
CPU cap: 2 CPU-h. CPU used so far: ~0.15 CPU-h (all runs light: float test 87 s, exact test 193 s, lemmas 9 s,
catalogue 14 s, words 3 s, climb running ~5 min).
Last update: 20:31 CEST (earlier stamps were estimates; actual elapsed at this point 30 min).

## Done
- Line-by-line reading of chain_lemma_v2.tex (DP Def 4.1, Thm 4.2, Thm 4.5 + Rem 4.6, Lemmas 1.2-3.3, Cor 3.4,
  Prop 4.10, Sec 5-6) and forcing_v2.tex (Def 2.1, Thm 2.2, Lemma 2.3, Lemmas 3.1-3.2, Thm 3.4, Thm 3.7, Cor 3.8,
  Props 3.9-3.10). All proofs re-derived by hand: no fatal or serious error found.
- code/mychain.py: INDEPENDENT chain_psi (vertex support functions, Bellman-Ford, min-form links; float + exact Fractions).
- runs/test_chain_float_20260926.json: 4000 random families (1-20 squares, 3555 overlapping, extreme angles, wall snaps,
  tau in {0,1e-9,1e-6,0.05,0.5,0.999}), 70828 evaluations incl. reflected class: 0 violations, min slack -3.6e-15,
  max |mychain - chainlib| = 3.6e-15. Negative controls A-D produce violations; positive control E (tau=0.3 with
  correction) 0 violations. exit 0. [VERIFIZIERT numerically; FLOAT]
- runs/test_chain_exact_7.json: 1500 rational families (9787 squares), 9000 exact evaluations, tau=0: 0 violations,
  min slack exactly 0; 6 chain-tight examples give slack exactly 0; negative control 113/200. exit 0. [VERIFIZIERT-EXAKT]
- runs/e1word_margins.json + runs/e1_exact_check.json: E1 margins (H1-H4) reproduced to 1e-16 (third code path);
  exact K-arithmetic: all nine certificate equalities, L(c+s)=3+2c+3s, angle pattern, strict (H1)-(H4) [VERIFIZIERT-EXAKT].
  mychain at E1, psi=theta, tau=1e-80: defect 2.3e-97 (tau=0 rejects the tight links: gaps evaluate to -3e-95).
- runs/e1_qt_identity.json: SOLUTION-file rational functions: the four link equalities + identity vanish in Q(t) [sympy].
- runs/words_check.json: tree evaluator (R0-R3) reproduces F_C and F_L3 to 1e-50; F_C(52.954 deg)=4.68012531129,
  F_C=U at 52.28946 deg (tilt 37.7105), slope 0.3939, F_C increasing on [45,90); F_L3(B004)=4.678574827120,
  dF/dtheta=-0.0545, dF/dgamma=-0.3056, F_L3=U at gamma=36.70571 deg.
  FINDING (minor): 'minimum of F_L3 over the domain = 4.5709 at (58,57)' is a 1-degree-grid artefact: the infimum
  over 0<gamma<theta<90 is 5/2+sqrt(17)/2 = 4.56155 (boundary gamma->theta, theta=58.633 deg; interior values <= 4.56203).
- runs/test_lemmas.json: Lemma 2.7 (20000, 0 viol), Lemma 3.3 (12848, 0 viol, 2972 tight), Cor 3.4 (11103, 0 viol),
  Lemma 3.2 (10000, 0 viol both forms), Thm 4.5 (674 tight families: all argmax trees tight), Thm 3.7 (5000 configs
  satisfying H1-H4: 0 violations, 0 forcing failures; negative control H2 broken: 64/2000 violations). exit 0.
- runs/catalogue_check.json: Burns F2 defect 9.35e-12 at 50.368 deg (class Q1); 194 catalogue basins: 0 violations,
  40 chain-tight; FULL-RING slot-square geometry (Rem 4.6) confirmed at 5 values of g.
## Running
- code/adversarial_climb.py (150 restarts x 250 steps hill-climb on the excess; expect <= 0) -> logs/climb.log
## Findings so far (all minor): see RESULT.md when written
## Next
- collect climb result, MANIFEST.json, RESULT.md, structured output

## Update 20:29 CEST
- code/test_clusters_exact.py (300 pathological exact families: coincident/near-coincident clusters, exact abutments,
  tau in {0,1/1000,1/2,999/1000}) running in background (harness-backgrounded); results -> runs/test_clusters_exact.json
- adversarial_climb.py still running (~2 min CPU so far). No further launches until both finish (one-heavy-process rule).
- runs/e1_qt_identity.json: OK (all five identities vanish in Q(t), sympy cancel).

## FINAL 20:38 CEST (37 min wall of 300; CPU total ~0.20 CPU-h, all under nice -n 5, one heavy process at a time except
## the harness-backgrounded cluster test overlapping the climb for ~8 min)
- adversarial_climb: worst excess -2.05e-5 over 150x250 steps (never > 0); invalid variant +0.556. exit 0.
- test_clusters_exact: 300 pathological exact families, 9600 evaluations, 0 violations, min slack 0. exit 0.
- Verdict: accepted, fatal 0, serious 0, minor 3 (F1 F_L3 infimum 4.5616 not 4.5709; F2 Lemma 2.3(iii) needs positive
  coefficients; F3 Alg 4.7(1) detection claim), cosmetic 4. RESULT.md written; MANIFEST.json (SHA-256) rebuilt.
- Numbering: forcing_v2 Cantrell/L3 propositions are 3.11/3.12 in the compiled v2 (3.9/3.10 was v1).
