# c14r2-kernelA-coupled — non-author coupled-row extension of kernel A (Team A; run 20260923-03, resumed in run 20260923-04)

STATUS: RESUMED 2026-09-23 23:40 (run 20260923-04, queue revision 4 at be99299). In progress; this file is
updated after every result. It supersedes REPORT.txt (interim run-03 state, kept as evidence).

- Claim / family: TEAM-A-R02-C14X-COUPLED (claim.json), family A-14 (R14 AND X14, coupled mode).
- Producers of the checked certificates: c14-struct-decide (C14X.md s3), c14-merge (cbdaffe),
  round-2 shards c14r2-shards/* (uncommitted working state). This worker authored none of them.
- Everything is CONDITIONAL on the candidates C14-TOK and C14X (W14/X14), not master-accepted.
  Master-ACCEPTED results (WP147, CM9, F15 via I-X, RC1) are not used by the rows.

## Resume state (read from INTERRUPTED.md, logs/, kc_out/)
- Derivation (DERIVATION.md) complete for ch, coupled tc, lc/hc (Lemma LW). Kernel extension kc_coupled.py.
- Validation done in run 03: KC_WITNESS, KC_ROWTESTS, 3 row mutants detected, KC_CONTROLS(_MOVING),
  KC_MUTATE, KC_TRIPLE_SELFTEST, KC_E1 all PASS.
- Verified in run 03: c14-merge 29 coupled PASS (incl. the 8 si-20 cpairs), 13 INCOMPLETE; mov-c 36 PASS
  (si 185) + 1 INCOMPLETE; mov-a 40 PASS + 1 INCOMPLETE; mov-coupled 88 PASS + 12 INCOMPLETE; 0 FAIL.
- 23:40 check: no verified certificate file changed since verification (stale files 0; manifest
  mismatches 0).

## Run-04 work (in progress)
1. Replay of the new coupled jobs: const12 cpairs (si 12), mov-a (7 new), mov-d.
2. Extension of the derivation to Lemma S1 (A-A separation), Lemma W+ (full-chord insets) and Lemma S2,
   so that the S1-augmented certificates of c14-orbit20(-2) can be checked.

## Run-04 results so far (00:15)
- const12 cpairs (si 12): 6 PASS (0001-0101 mm/mp, 0001-010B mm/mp/pm/pp), 3 INCOMPLETE (own summary lists
  open boxes: 0001-0101 pm/pp, 0102-0102 pm); 0 FAIL. F-domains of the 6 needed si-12 singles rebuilt by
  kernel A (all ok).
- DERIVATION_STRONG.md: own derivation of Lemma S1 (aa), Lemma W+ (wl boxes, constant structures), Lemma S2
  (ta). kc_strong.py implements them on top of kc_coupled.py.
- `python3 kc_strong.py point ../c14-orbit20/certs_point/*.json` -> 12/12 CERT OK, KC_STRONG PASS
  (the point certificates of c14-orbit20 at the witness tilts, 'aa' and 'wl').
- `python3 kc_strong.py tile ../c14-orbit20/certs_tile/H1H1_pp ../c14-orbit20/certs_tile/H1H1_pm` ->
  all 163 + 83 records verified (162,312 + 60,640 exact leaves, rows aa, lc, hc, ch with wl boxes);
  covered fraction pp 0.4062, pm 0.2080 of the tilt square: INCOMPLETE (partial tilings, as reported).
- `python3 kc_strong_tests.py 200` -> KC_STRONG_TESTS PASS: 200 exact S1 and 200 exact S2 near-contact
  configurations satisfy some option (point and interval form); two actual si-20 configurations lie in
  my W+ boxes; mutants aa_K, ta_K, ta_noeps, wl_wall, wl_Wplus_const all DETECTED; negative controls on
  the 12 point certificates (strip aa / wl, scale an aa multiplier, delete an aa option) all REJECTED.
