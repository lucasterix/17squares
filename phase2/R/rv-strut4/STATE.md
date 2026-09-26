# STATE rv-strut4 (adversarial review of STRUT-4 certificates, S1.2 / s12a-strut4)

Start: Sat Sep 26 20:01 CEST 2026. Wall-clock budget 240 min -> hard deadline 00:01; stop launching new computations at 23:01 (75%).
CPU cap: 2 CPU-h (heavy runs under nice -n 5, one at a time).

## Done
- 20:01 start; dir created; read s12a RESULT.md + STATE.md; listing of cert/code/tex/data.

## CPU used
- 0

## Next step
- Read tex/strut4_lemma.tex (statement + hypotheses), code/check1.py, code/check2.py, code/search.py, negctl.py, tamper.py, witness.py.
- Then: independent re-derivation of the STRUT statement; probe the certificate domains; independent witness check; independence of checkers.

## Log
- 20:01-20:20 read s12a RESULT/STATE/tex/check1/check2/search/tamper/witness/negctl; local_e1_v2.tex (chart distance def, STRUT lemma, SLOT thm, chart B' rows, validity table); PLAN S1; s1-scout gate; s12b/s12c/s13 STATE; GLOBALPROGRAMM. MANIFEST hashes of the 4 certificates MATCH.
- Math review so far: T3 leaf test == STRUT lemma cases A/B (own derivation); (H1) == chart-distance def (max-norm, angle mod pi/2, closest representative); enclosure Lemma (support form, Lipschitz terms) re-derived: sound.
- Emerging findings: (F1) SLIDE-4 stated with L<=U+1e-4 but s12b bins use L<=U+1e-3 and SEMI-E1 growth g(0.03)~5.4e-4>1e-4 -> statement too narrow. (F2) s12b 4-region is oblique {16cx+19cy>71, cy>27/20}; need to check containment in (H3) box.
- 20:20-20:25 own tools: code/witness_check.py (mpmath 60 digits, own E1 via bisection of P_t; exit 0: witness valid, h=1.49513<3/2, min sep margin 9.9999998e-6, phi=27.77 deg, no representative in D03 window; E1 control h=3/2 exactly), code/leafsample.py (point-sampling falsifier of every leaf claim, vertex-form SAT, own spec from tex), code/tiling_indep.py (exact volume + random-point cover/overlap + duplicates).
  Results: D02 0 violations (503k samples), D03 0 violations (1.7M samples; feasible min h 1.5029); negative controls TA/TB/TF give T2/T1/T2 violations, TC gives volume defect -> my tools detect tampering. Reproduced s12a check1/check2 on D02: exit 0/0 (CPU 62 s).
  Spec anchors verified against local_e1_v2.tex: STRUT lemma cases A/B; row 23 gradient of chart B' (0.212811 dphi8 -0.768228 dx8 ...) reproduced from my h formula; E1: square 4 flush (n8.(a4-a8)=1, P_{16,1} on edge 3 of 4, beta=0.293).
- 20:19 launched background run_big.sh: leafsample + tiling_indep on D03u18 and D02u18 (nice 5, sequential).
- CPU used so far: ~0.05 CPU-h (witness 0.2 s, samplers 60 s, tiling 30 s, repro 62 s).
- 20:33 D03u18: leafsample 0 violations (9.65M samples; feasible min h 1.5017, min caseA slack 0.0020, T0 slack 8.6e-5), CPU 173 s; tiling_indep exit 0 (exact volume, 712 pts covered once), CPU 103 s.
- 20:50 D02u18: leafsample 0 violations (14.9M samples; feasible min h 1.5052, min caseA slack 0.0006), CPU 268 s. tiling_indep D02u18 running; then run_counterex.sh (SLSQP global search, controls first).
- CPU used so far: ~0.20 CPU-h.
