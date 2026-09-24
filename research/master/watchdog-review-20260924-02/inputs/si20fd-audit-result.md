<!-- Materialized by the Team A spawner from the worker's structured final output (wf_23f6c87d-2d9). -->

# Result: xaudit-c14-si20-freedisk (non-author)

## Verdicts

- **SI20FD**: SOUND. Class K and Lemma 0 re-derived: the third T square's inscribed disk is free. Lemma RC is H16-R3 Theorem R3, and SL/SYM restrict the disk centre to F'. The job semantics are sound: a leaf is a Farkas combination, a dead option or an empty box; dropping squares only weakens the system; a single-T job is independent of the other T square. The CONDITIONAL label on C14X is correct. Observation O1: for si 20 the typing rows follow from accepted Fix, W1 and the chord formula alone (REPORT.txt s.2.2). E1 is not in C14. Repair/counterexample: None needed. Optional: the master may drop the C14X condition per O1.
- **SI20FD-CERT**: SOUND. My independent exact Fraction verifier (own W+ boxes, rows, realisation, tree semantics, tilt sweep and F' slab cover) replays all 8 certificate files. Result: 469 p-boxes, 17,321 jobs, 2,413,019 Farkas and 15,279,793 dead-option leaves, 0 failures, 0 missing; XA TREES PASS and XA COVER PASS. There are no pair-tilt jobs. My verifier rejects 13 of 13 corruptions. Repair/counterexample: Finding F1 is latent: fd_core.phi_rel_low (T-T bound) is unsound for opposite signs near 45 deg, with an exact counterexample in xa_ttlatent.py. The certificate never uses it. Repair: return 1 when cos D changes sign across the four corners.
- **SL/SYM/RC/CL/SAT/ROT**: SOUND. Each lemma is re-derived in REPORT.txt s.2. Exact checks: SL margin 1.008e-4, half-turn identities, w(R) < W0, and the S2 bound W concave-endpoint argument. Randomized and adversarial exact tests against actual rational-rotation geometry found no counterexample for CL (4000), circle (3000), W/frames (3000), SAT (1253) or ROT and the dead test (3000).
- **STRESS9**: SOUND. My own replay uses a Lipschitz cell criterion rather than the producer's corner test. None of the nine configurations has a free radius-1/2 disk. Bounds: 3/25 for 4 files, 3/10 for 4 files, 1/5 for 1 file. All nine are verified exactly as actual packings in [0,V]^2, and all non-disk and disk row families admit the actual data. Repair/counterexample: Wording only (W1): in exact_pp_rplus the second square has tilt 2 atan(1/128) < 1/64, so that file is not a (0101,0202) T-pair packing.

## Report

# xaudit-c14-si20-freedisk: non-author adversarial audit of TEAM-A-R02-SI20FD

The harness refused a REPORT.md write, so the full report is in REPORT.txt. This summary gives its conclusions; its sections 2 to 7 hold the derivations and replay details.

## Scope and independence
- **Object:** teams/team-a/runs/20260924-01/c14-si20-freedisk/, read-only.
  - It is not committed; only BRIEF.md is, at 950e8d9.
  - I pinned it by the producer's MANIFEST_SHA256.txt and re-checked all 32 hashes OK, including the 8 certificate files.
- **Inputs:** MASTER_LEMMAS.tex and H16_v2.tex (Theorem R3) at f2ed548, and C14X.md (identical at f2ed548).
- **Independence:** all evidence comes from my own Fraction code (xa_*.py), which imports nothing from the producer. For information only, I ran the producer's fd_mutations.py on a copy (9/9 rejected); it is not used as evidence.

## Verdicts
- **SI20FD: SOUND**, as the CONDITIONAL statement it claims to be.
- **SI20FD-CERT: SOUND.** My own exact replay of every tree matches the producer's counts exactly:
  - 469 p-boxes and 17,321 jobs;
  - 2,413,019 Farkas leaves and 15,279,793 dead-option leaves;
  - 0 empty, 0 missing, 0 failures.
- **Own cover check passes:**
  - F' is covered;
  - every p-box radius condition holds;
  - tilt coverage holds for all 4 sign pairs;
  - the certificate has no pair-tilt job.
- **SL/SYM/RC/CL/SAT/ROT: SOUND.** Each is re-derived from the definitions and the accepted foundations.
- **STRESS9: SOUND.** I used a different acceptance criterion (Lipschitz rather than corners) and got the same bounds. All 9 configurations are actual packings.
- **Centre-box witness: SOUND.** It has 460 strip jobs, each strip union exactly [R, MMAX]. All 460 trees were re-checked: 207,678 Farkas and 1,053,749 dead-option leaves.

## Author's weakest steps
All seven are answered SOUND:
- ROT and the chord of |Y|;
- the CL cones and kappa;
- W and its test sin t0 > 1/64;
- the half-turn typing identities;
- tilt coverage;
- the slab margin, (1-gam^2) - (2e_r)^2 = 1.008e-4;
- Fix and the typing rows are exactly the accepted C14-TOK (c),(e),(g) and C14X B2/B3.

## Findings
- **F1 (latent defect, no impact).** fd_core.phi_rel_low overstates the T-T bound for opposite signs near 45 deg.
  - Counterexample: with boxes [41/100, MMAX] and signs (+,-) the bound is 1.0000219. At m1 = m2 = 828427/2000000, which is below sqrt2-1, the actual value is 1.0000002.
  - The certificate has no pair-tilt job, so SI20FD is unaffected. However, fd_verify would accept such jobs.
  - Repair: return 1 when cos D changes sign over the four corners.
- **O1 (observation).** For si 20 the rows of K follow from accepted Fix, W1 and the chord formula alone. The C14X label is correct and conservative; the master may drop it.
- **W1 (wording).** In exact_pp_rplus the second square has tilt 2 atan(1/128) < 1/64, so it is not a T square. The STRESS9 statement itself is true for all nine configurations.

## Controls
- **E1:** E1 has 7 tilts > 1/64 and only 10 near-axis squares, so it is not in C14 and contains no element of K.
- **Packing implies relaxation:** on the nine actual packings, every row family admits the actual configuration.
- **My verifier is not vacuous:** it rejects 13 of 13 corruptions.

## Remaining gap
- For si 20, the multisets without the (0101, 0202) pair remain, for example (0101)^3 and (0202)^3.
- The transfer to the other orbit representative, {(1,2),(2,1)}, is a separate coverage step.
- G is unresolved: 147/32 <= s_17 <= U.
