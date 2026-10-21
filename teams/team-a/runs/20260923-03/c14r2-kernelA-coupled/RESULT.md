<!-- Materialized by the Team A spawner from the worker's structured final output. -->

# Result — c14r2-kernelA-coupled (resumed)

## Summary

Resumed c14r2-kernelA-coupled (non-author; everything is CONDITIONAL on C14-TOK and C14X). The coupled-row derivation (DERIVATION.md) is re-read with no objection. New in this run: DERIVATION_STRONG.md, my own derivation of Lemma S1 (aa), Lemma W+ (wl boxes, constant structures only) and Lemma S2 (ta), implemented in kc_strong.py on top of kc_coupled.py and a byte-identical copy of kernel A. Validation passes (KC_STRONG_TESTS, KC_WITNESS, KC_ROWTESTS, KC_CONTROLS, KC_MUTATE, KC_E1 and the triple self-test, re-run). All mutants are detected and all negative controls rejected. Verdicts, with 0 FAIL and 0 UNSUPPORTED:
- The 8 si-20 cpairs pass.
- mov-c's 36 mcpairs pass. From my own replays, si 185 has 0 open multisets; all 9 that decoupled jobs leave open are closed by these coupled jobs.
- const12: 6 PASS, 3 INCOMPLETE. mov-a: 47 PASS, 3 INCOMPLETE. mov-coupled: 88 PASS, 12 INCOMPLETE. mov-d: 2 INCOMPLETE.
- The c14-orbit20 S1 certificates pass: 12 point certificates and 2 partial tile files.
- c14-orbit20-2 (live snapshot at 00:05): every tree passes, but no tiling covers its domain yet.
New information: the exact si-12 coupled witness violates S1 for 16 core pairs, the W+ boxes for 10 cores and S2 for 4 (T square, core) pairs.
Still open: si 12, si 20, si 138 and the moving patterns that are still running. G is unresolved.

## Report

c14r2-kernelA-coupled: non-author coupled-row kernel (Team A; run 20260923-03, resumed in run 20260923-04)
(The harness refuses REPORT.md writes; this REPORT.txt is the report. The run-03 interim report is kept
as kc_out/REPORT_run03_interim.txt. REPORT.md is an early skeleton, superseded by this file.)

STATUS: DONE for everything available at the end of this session (2026-09-24, 00:10 CEST). The
round-2 shards and c14-orbit20-2 were still running; later certificates are checked with the replay
commands in section 5.

- Claim ID / family: TEAM-A-R02-C14X-COUPLED (claim.json), family A-14 (R14 AND X14, coupled mode,
  plus the S1/W+/S2 strengthening of c14-orbit20).
- Producers of what is checked: c14-struct-decide (C14X.md s3, coupled mode, 08b11ad); c14-merge
  (cbdaffe); round-2 shards c14r2-shards/* (uncommitted working state, hashes in VERDICTS.json);
  c14-orbit20 (ORBIT20.md s3 lemmas and certificates, e07cb9d); c14-orbit20-2 (live, snapshot).
  I authored none of them.
- Status: candidate. Row derivations: PROVED by me (DERIVATION.md, DERIVATION_STRONG.md). Replays:
  COMPUTED_RIGOROUS (exact Fractions). Everything is CONDITIONAL on TEAM-A-R02-C14-TOK and C14X.md
  ss1-4, 6 (candidates, audited SOUND, not master-accepted).
- Domain: admissible packings of 17 closed unit squares in [0,L]^2, L <= V = 11689/2500 (container
  enlarged to [0,V]^2), interiors disjoint, boundary contact allowed, open chords, generic phases (TOK);
  exactly three unsigned tilts in (1/64, pi/4] (m = tan(t/2) in [1/128, 41422/100000], both signs); the
  other fourteen squares are the A squares (tilt <= 1/64) of a constant hole structure or a Lemma M
  moving pattern. t_max > 8.03 deg and the master-accepted CM9/WP147/F15/RC1 are not used.
- Not used: RP3/RP4 (Team-A-audited, not master-accepted), MP6/MP7 (unaudited), TEAM-A-R01-STRUCT,
  TEAM-A-R01-RP4O1 (candidates), SC1, TA1, FF1.

1. STATEMENTS AND PROOFS

(a) Coupled rows (DERIVATION.md, run 03, unchanged). For an actual packing of the class:
ch:ax:a:b (W2 between two cores; hypotheses (H1) spread <= d and (H2) ordered boxes, both checked on the
core boxes), coupled tc:i:c:opt (SAT between a T square and a closed core whose centre is a variable;
h_T = w/2 on axis normals, h_K = s w/2 on T normals; weakest over the tilt box with w >= w_lo), and the
linked window rows pk:i:S:mK:lc/hc (Lemma LW: exactly four covering cores with ordered other-axis boxes;
the same gap index m gives lo, hi, lc, hc; limit argument on the affine chord ends). Each row is
"packing => row"; proofs in DERIVATION.md ss2-4. Re-read in run 04; no objection found.

(b) Strengthening (DERIVATION_STRONG.md, new in run 04).
- Lemma S1 (aa:a:b): two A squares satisfy max(|dx| + |dy|/64, |dy| + |dx|/64) >= 1 (SAT: the other
  square's half-width is >= 1/2; an owner normal has |n.D| <= |dx| + sin(psi)|dy|, |psi| <= 1/64).
  8 linear options; the option set is invariant under D -> -D, so the naming convention cannot affect
  soundness.
- Lemma W+ (wl, constant structures only; CONDITIONAL on the Fix bounds of C14-TOK (e),(g)): a line in
  the open band (ks+d, (k+1)s) crosses every open core of column k; the A chords (length >= 1,
  containing the core chords) are disjoint and ordered, so q_kl >= b, q_kl + s <= V - a,
  q_kl' - q_kl >= s + n; the same along rows. I tighten the core boxes by my own fixpoint propagation of
  these difference constraints with W1/W2 (valid bounds only); X4/Y4, typing and poke ends stay the W14
  ones. Every coupled row stays valid with valid tighter boxes (ch hypotheses, LW covering sets).
- Lemma S2 (ta:i:c): T square versus full A square, W = w_lo(1 - eps^2/2) - |c-a|_hi eps, K = (1+W)/2,
  12 options (+-u.D >= K, +-v.D >= K, and the 8 axis-type options with K). The relative angle
  alpha = t - tau' lies in (-eps, pi/2) because t >= 2 arctan(1/128) > 0; there
  |cos a| + |sin a| >= cos a + sin a >= W. Implemented and tested; no available certificate uses ta.

(c) Certificate checks. A leaf is valid iff sum_i y_i rho_i^hi + sum_j max|S_j| hw_j < 0 over the leaf
box (T and core variables), with y_i > 0 and rows only from the options chosen on its path (plus ch
rows, valid unconditionally). Branches must list all options. Coupled c14x-format jobs: initial boxes
equal the product of MY F-domains (recomputed by kernel A from the singles), leaves pairwise
interior-disjoint in all N dimensions and filling each initial box exactly. c14-orbit20-format tile
files: every record's tree is checked; coverage is the exact union area of the certified tilt boxes
(with sym01 images, allowed only for equal cells and equal signs), COMPLETE iff it equals the whole tilt
square [1/128, 41422/100000]^2.

2. PER-JOB VERDICTS (VERDICTS.json; 0 FAIL, 0 UNSUPPORTED anywhere)

- c14-merge/certs (cbdaffe): 29 complete coupled jobs PASS, including the 8 si-20 cpairs
  cpairs_20_0102-0102_{mm,mp,pm,pp} and cpairs_20_0201-0201_{mm,mp,pm,pp} (43,632 exact leaves, min
  normalised margin 2.5e-4); 13 INCOMPLETE (si 3, 13, 15, 19; own summary lists open boxes).
- mov-c (si 185): 36 mcpairs PASS (33,462 leaves, min margin 4.2e-4); 1 INCOMPLETE
  (mcpairs_185_0e111e22-0e220e00_pp, not needed by the closure).
- const12 (si 12): 6 cpairs PASS (0001-0101_{mm,mp}, 0001-010B_{mm,mp,pm,pp}; 1,225,411 leaves, min
  margin 5.7e-8); 3 INCOMPLETE (0001-0101_{pm,pp}, 0102-0102_pm).
- mov-a (si 138): 24 mcpairs + 23 mctriples PASS (2,375,622 leaves, min margin 3.0e-7); 3 INCOMPLETE
  (mcpairs_138_1e220e22-1e220e22_pp; mctriples 1e110e11-1e110e22-1e220e22_pmm and
  1e220e22-1e220e12-1e120e22_ppp, which appeared at the final 00:04 sweep with open boxes: in progress).
- mov-coupled (si 111, 120, 155): 88 mcpairs PASS (276,758 leaves); 12 INCOMPLETE (si 120, 186).
- mov-d (si 4): 2 mcpairs, both INCOMPLETE (0e111e22-0e111e22_{pm,pp}).
- c14-orbit20 run 03, point certificates: 12/12 PASS (pt_{0101,0202}_{pp,pm,mp,mm}_aa,
  pt_{0101,0202}_{pp,mm}_wl).
- c14-orbit20 run 03, tile files: H1H1_pp 163 records (162,312 leaves) and H1H1_pm 83 records (60,640
  leaves), all trees PASS; exact coverage 0.40625 / 0.2080078125 of the tilt square: INCOMPLETE.
- c14-orbit20-2 (live), snapshot 1 at 23:55: H1H1_pp 187 records (175,752 leaves), H1H1_pm 93 records
  (72,528 leaves), all trees PASS; coverage 0.4765625 / 0.20947265625: INCOMPLETE (in progress).
- c14-orbit20-2 (live), snapshot 2 at 00:05: H1H1_pp 192 records (181,688 leaves; coverage 0.5078125,
  sym01), H1H1_pm 93 records (72,528 leaves; 0.20947265625), and the first cross job X_0101-0102_mm
  (strong aa, ta, wl; 1 record, 8 leaves; coverage 0.0625): all trees PASS, all INCOMPLETE (in progress).
  No S1-augmented job of c14-orbit20-2 was complete at the end of this session.

Every verified file's sha256 is recorded; no verified file changed after verification (stale_files
empty) and every c14-merge file equals MERGED_CERT_MANIFEST.json. Round-2 files are uncommitted: the
merge must confirm that it counts the same bytes (hashes in VERDICTS.json).

3. CLOSURE CONSEQUENCES (from my own replays only; kc_closure.py; CONDITIONAL)

- si 185 (moving): 0 open cell multisets with the coupled mcpairs (9 open with decoupled jobs only;
  all 9 are closed only by the coupled mcpairs verified here). Standard and refined sign-wise closure
  agree. All 384 mov-c files used are byte-identical to what I verified.
- si 182: 0 open (decoupled). si 30: 0 open. si 138: 15 open with coupled jobs (39 without); the triple
  1e110e11-1e110e22-1e220e22 has 7 of 8 sign vectors (pmm missing).
- si 20: 72 open with the round-1 coupled jobs (88 without); the S1 tilings of c14-orbit20(-2) are
  partial, so no closure change yet.
- mov-coupled, mov-d and const12 were still running; their closures belong to the merge.

4. VALIDATION (all exact unless labelled)

- kc_witness.py -> KC_WITNESS PASS (re-run in run 04): 23 relaxation witnesses (10 const-0 si 20,
  the const12 si-12 witness, 12 mov-coupled) satisfy my rows (I search the options myself). They are
  relaxation points, not packings.
- kc_rowtests.py 900 -> KC_ROWTESTS PASS (900 ch, 900 tc, 1,200 LW tests on actual exact
  configurations; re-run in run 04 with identical output); three mutant kernels DETECTED
  (logs/kc_rowtests_mutant_*.log).
- kc_controls.py, kc_controls_moving.py -> PASS (re-run in run 04; actual si-20 and moving
  configurations with strict pokes: the true gap index satisfies lo, hi, lc, hc).
- kc_mutate.py -> KC_MUTATE PASS (M1-M7 rejected on the 8 si-20 cpairs; re-run in run 04).
- kc_triple_selftest.py -> PASS; kc_e1_control.py -> KC_E1 PASS (E1 at U and Team B's rational E1 at V
  have 7 tilts > 1/64: outside the C14 class). Both re-run in run 04.
- kc_strong_tests.py 200 -> KC_STRONG_TESTS PASS: 200 S1 and 200 S2 exact near-contact configurations
  (pushed to contact by exact bisection; 1/4 of the S2 draws near m = 1/128 or 0.41) satisfy some
  option at the point tilt and in interval form (min slack 2.4e-5 and 9.8e-4); two actual si-20
  configurations (kc_controls, and a stacked one touching the walls; Fix checked) lie in my W+ boxes;
  mutants aa_K (95 detections), ta_K (127), ta_noeps (43: the eps-correction of S2 is needed), wl_wall
  (2), wl_Wplus_const (2) all DETECTED; negative controls on the 12 point certificates (strip aa / wl,
  scale an aa multiplier by 1/1000, delete an aa option) all REJECTED.
- kc_strong_witness.py (exact): all 8 coupled si-20 witnesses violate S1 (worst pair 12:21 by 0.0128 /
  0.0133; H2H2 10:21 by 0.73) and lie outside my W+ boxes, reproducing ORBIT20.md s3.1(a) with my own
  code. NEW INFORMATION FOR const12: the exact si-12 coupled witness wit_12_c_0102-0102_mm violates S1 for
  16 core pairs (worst 00:11 by 0.729), lies outside the W+ boxes for 10 cores and violates S2 for 4
  (T, core) pairs. So the S1/W+-strengthened relaxation excludes that point; whether a strengthened job
  0102-0102_mm closes is NOT established (no certificate exists).

Negative control (rule 7): no statement here excludes any packing outside the C14 class; E1 has seven
tilts above 1/64 and is not in the class. Relaxation witnesses are consistent with my unstrengthened
rows, so my kernel is not stronger than the relaxation it claims to check.

5. REPRODUCTION (from this directory, /opt/homebrew/bin/python3, standard library, never -O)

python3 kc_replay.py ../../20260923-01/c14-merge/certs merge_cbdaffe 2 --dc 20  [29 coupled PASS, 13 INC]
python3 kc_replay.py ../c14r2-shards/mov-c/certs r2_mov-c 2 --dm 182,185        [36 mcpairs PASS]
python3 kc_closure.py r2_mov-c m:182,185                                        [si 185: with coupled 0]
python3 kc_replay.py ../c14r2-shards/const12/certs r2_const12 1                 [6 PASS, 3 INCOMPLETE]
python3 kc_replay.py ../c14r2-shards/mov-a/certs r2_mov-a 1                     [47 coupled PASS]
python3 kc_closure.py r2_mov-a m:30,138                                         [si 30: 0; si 138: 15]
python3 kc_replay.py ../c14r2-shards/mov-coupled/certs r2_mov-coupled 1         [88 PASS, 12 INC]
python3 kc_replay.py ../c14r2-shards/mov-d/certs r2_mov-d 1                     [2 INCOMPLETE]
python3 kc_strong.py point ../c14-orbit20/certs_point/*.json                    [KC_STRONG PASS]
python3 kc_strong_replay.py ../c14-orbit20/certs_point o20r03_point            [12 PASS]
python3 kc_strong_replay.py ../c14-orbit20/certs_tile o20r03_tile              [2 PASS, INCOMPLETE cover]
python3 kc_strong_replay.py ../../20260923-04/c14-orbit20-2/certs_tile o20r04_snapN --snapshot
python3 kc_strong_tests.py 200 ; python3 kc_strong_witness.py ; python3 kc_witness.py
python3 kc_verdicts.py                                                          [VERDICTS.json]

kc_replay.py and kc_strong_replay.py are resumable and re-check any file whose bytes changed; the
--snapshot mode copies a live producer's files into kc_out/TAG/snap/ and verifies the copies. Code
hashes: CODE_SHA256.txt. Disclosure: xa_lib.py and xa_math.py are byte-identical copies of kernel A
(xaudit-c14-struct-decide, sha256 3104604... and 29a4210...); the producer verifiers (c14x_verify.py,
o20_verify.py) were read for the certificate FORMAT only and never imported or run as evidence.

6. COVERAGE GAINED AND EXACT REMAINING GAP

- Gain: coupled and S1/W+-augmented certificates now have a non-author exact check. In particular the 8
  si-20 cpairs and the 36 si-185 mcpairs pass, so si 185 closes in the round-2 merge (conditional).
- Gap: every certificate is a relaxation (one centre per core; the third T square ignored in pairs);
  si 12, si 20, si 138 and the running moving patterns remain open; the S1/W+ tilings of si 20 are
  partial; W+ is derived for constant structures only (a moving job with wl would be UNSUPPORTED);
  C14-TOK and C14X await master acceptance; my own derivations need a further reviewer. G is
  unresolved; the recorded interval 147/32 <= s_17 <= U is unchanged; E1 is untouched.

rows_validated: True

## Per job

- c14-merge cpairs_20_0102-0102_mm: PASS
- c14-merge cpairs_20_0102-0102_mp: PASS
- c14-merge cpairs_20_0102-0102_pm: PASS
- c14-merge cpairs_20_0102-0102_pp: PASS
- c14-merge cpairs_20_0201-0201_mm: PASS
- c14-merge cpairs_20_0201-0201_mp: PASS
- c14-merge cpairs_20_0201-0201_pm: PASS
- c14-merge cpairs_20_0201-0201_pp: PASS
- c14-merge other complete coupled jobs (21; si 13, 15, 18): PASS (21/21)
- c14-merge coupled jobs with open boxes (13; si 3, 13, 15, 19): INCOMPLETE (not usable; not checked)
- mov-c mcpairs si 185 (36 complete): PASS (36/36); si 185 closes from my own replays (conditional)
- mov-c mcpairs_185_0e111e22-0e220e00_pp: INCOMPLETE
- const12 cpairs_12_0001-0101_mm, _mp: PASS
- const12 cpairs_12_0001-010B_mm, _mp, _pm, _pp: PASS
- const12 cpairs_12_0001-0101_pm, _pp and cpairs_12_0102-0102_pm: INCOMPLETE
- mov-a si 138: 24 mcpairs + 23 mctriples: PASS (47/47)
- mov-a mcpairs_138_1e220e22-1e220e22_pp; mctriples_138 ..._pmm, ..._ppp (in progress): INCOMPLETE
- mov-coupled 88 complete mcpairs (si 111, 120, 155): PASS (88/88)
- mov-coupled 12 mcpairs (si 120, 186): INCOMPLETE
- mov-d mcpairs_04_0e111e22-0e111e22_pm, _pp: INCOMPLETE
- c14-orbit20 (run 03) 12 point certs (S1 'aa' / W+ 'wl'): PASS (12/12)
- c14-orbit20 (run 03) tile H1H1_pp, H1H1_pm (aa+wl): PASS (all trees); coverage 0.4062 / 0.2080 INCOMPLETE
- c14-orbit20-2 snapshot 00:05 H1H1_pp, H1H1_pm, X_0101-0102_mm (aa, wl, ta): PASS (all trees); coverage 0.5078 / 0.2095 / 0.0625 INCOMPLETE (in progress)
