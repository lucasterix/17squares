# Result: p2-s6-scout

## label
p2-s6-scout

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S6/s6-scout

## gate_report
S6 target=FULL-RING-V as the most provable statement (SIX-TILT(alpha,5;V) for any alpha>=1/64 rad contains the repo's open k=3,4,5 tilt-count classes), class min FLOAT=4.707106781 (=4+1/sqrt2; SIX-TILT for alpha<=25 deg and FULL-RING, cross family), margin=0.0315 over V (0.0316 over U); principal SIX-TILT FALSE for alpha>=25.50001 deg (VERIFIZIERT-EXAKT witness L=4.705947 < 4+1/sqrt2: Burns block with one clamped square; FLOAT threshold alpha*~25.19 deg), route=none (SIX-TILT) / hybrid (FULL-RING-V: lemmas done, 15-dim B&B per protrusion pattern left), wave1 feasible=no, cost=FULL-RING-V >=80 CPU-h even optimistically (easiest pattern 3-5e8 nodes at V, Knuth estimator validated on complete trees up to L=4.58), >=1e3 CPU-h with measured means; SIX-TILT at least the unfinished repo k<=5 programme (~1e7 leaves spent so far)

## milestones
- {"name": "Restart continuity", "reached": true, "detail": "Resumed as attempt 3 from STATE.md and PROGRESS.md. The orphaned T1 campaign had finished (2032 CPU-s) and was evaluated; no finished work was redone."}
- {"name": "T1 class searches (FLOAT)", "reached": true, "detail": "325 chains for {at most 5 tilts > alpha} at 15/20/25/27.5/28.5/30 deg, plus m=3,4,6 at 20 deg. For alpha<=25 nothing was found below the cross; at 27.5/28.5/30 configurations below the cross were found."}
- {"name": "T2 FULL-RING search (FLOAT)", "reached": true, "detail": "Done in attempt 1: 50/50 chains end at 4+1/sqrt2, 28 of them with protrusions up to g/2."}
- {"name": "Threshold map in alpha", "reached": true, "detail": "Continuations: E1 and Burns with one block square clamped, and minimal clamps from 33 further basins. 548 in-class witnesses, all re-checked. alpha* ~25.19 deg (principal form), alpha_V ~38.89 deg (weak form)."}
- {"name": "Exact refutation of the principal form", "reached": true, "detail": "Rational certificate at alpha0=25.50001 deg (L=4.705947), checked by Python Fraction and node BigInt, with 4 negative controls. A subsumed 30 deg certificate has 5 negative controls."}
- {"name": "FULL-RING lemmas and exact Goebel certificate", "reached": true, "detail": "Slot lemma, R0 proposition and the equality configurations are proved by hand (the last two also checked in exact sympy arithmetic). The strict Goebel lemma is certified with arb and mpmath.iv. Corollary: at least one free square protrudes."}
- {"name": "B&B cost estimate validated", "reached": true, "detail": "Knuth estimates were compared with complete trees for pattern P0123:B at L=4.40..4.58: 1.0e5..1.5e7 nodes, estimate/exact ratio 0.55-10.3. Extrapolation gives 3-5e8 nodes at V."}
- {"name": "Route and abort assessment, LaTeX note, RESULT.md", "reached": true, "detail": "tex/s6_scout.tex and .pdf compile clean. RESULT.md is written and MANIFEST.json has 100 files hashed."}

## claims
- {"claim": "SIX-TILT(alpha,5;4+1/sqrt2) (at most 5 tilts > alpha forces L >= 4+1/sqrt2) is false for every alpha >= alpha0 = (1/2)arccos(62932/100000) = 25.50001 deg. The witness packs 17 unit squares in a square of side Lc = 4.705946862691 < 4+1/sqrt2 with exactly 5 unsigned tilts > alpha0.", "status": "VERIFIZIERT-EXAKT", "evidence": "Rational centres, u=tan(theta/2) rational, tilt test (cos^2-sin^2)^2 < c0^2. Two independent exact checkers (Python Fraction with (c,s) axes; node BigInt with edge-vector axes): 136/136 pairs separated, 0 containment violations, 5 large tilts, (Lc-4)^2<1/2, exit 0. Four tampered certificates (c0 lowered -> 6 large tilts; L=4.7072; container scaled by 0.9995; 1e-3 shift -> overlap) are rejected by both checkers for the stated reason.", "files": ["data/witness_six_tilt_25p5.json", "code/make_witness_cert2.py", "code/check_witness2.mjs", "data/neg25_c0_lower_alpha.json", "data/neg25_Lcross.json", "data/neg25_smallL.json", "data/neg25_shift1e-3.json", "runs/alpha_cont2.jsonl"]}
- {"claim": "Same refutation at alpha0 = 30 deg with an E1-derived witness, Lc = 4.704148166497 (subsumed by the 25.50001 deg certificate).", "status": "VERIFIZIERT-EXAKT", "evidence": "make_witness_cert.py (Fraction) and check_witness.mjs (node BigInt) both exit 0; 5 tampered certificates rejected by both.", "files": ["data/witness_six_tilt_30.json", "code/make_witness_cert.py", "code/check_witness.mjs", "data/neg_smallL.json", "data/neg_overlap.json", "data/neg_sixtilts.json", "data/neg_Lcross.json", "data/neg_shift1e-3.json"]}
- {"claim": "The weak form SIX-TILT(alpha,5;V) (L<=V) is false for alpha >= 39.8049589798 deg: E1 has k_alpha=0 and L=U<V.", "status": "VERIFIZIERT-EXAKT", "evidence": "Inherited exact E1 data (phase1/shared/e1_exact.json): unsigned tilts 39.8049589798 (x6) and 36.6237863834 deg.", "files": ["tex/s6_scout.tex"]}
- {"claim": "For every alpha >= 1/64 rad, SIX-TILT(alpha,5;V) implies that no packing with L<=V has exactly 3, 4 or 5 tilts > 1/64 rad. These are the repository's open classes: only parts of k=3 (C14-SI20-FULL, C14-O20-POINT) and of k=4 (C13-T135) are closed, and k=5 is untouched.", "status": "BEWIESEN", "evidence": "Monotonicity: k_{1/64} >= k_alpha. The repo status was read from control/claims.json on 26.09.", "files": ["tex/s6_scout.tex"]}
- {"claim": "The repository lattice machinery (at most 4 near-axis cores per row) breaks at tilt 4.127 deg: five axis cores of side 1/omega(tau) fit in a row of length V iff omega(tau) >= 5/V. It cannot be extended to 20 deg.", "status": "BEWIESEN", "evidence": "Arithmetic: omega(tau)=cos tau+sin tau >= 5/V = 1.06938 iff tau >= 4.1274 deg.", "files": ["tex/s6_scout.tex"]}
- {"claim": "The principal SIX-TILT(alpha,5;4+1/sqrt2) holds for alpha <= 25 deg with class infimum 4+1/sqrt2 (cross family). Threshold alpha* ~ 25.19 deg.", "status": "VERMUTUNG", "evidence": "FLOAT only. 325 class-search chains, no end point below the cross for alpha<=25. The nearest non-cross branch (Burns with one clamped square) is 4.707867 at 25 deg (7.6e-4 above the cross) and 4.730268 at 20 deg. A clamp scan over 33 further basins found nothing below the cross for alpha<=28. All witnesses pass check_s6.py.", "files": ["runs/t1_class.jsonl", "runs/t1_class_extra.jsonl", "runs/alpha_cont2.jsonl", "runs/basin_clamp.jsonl", "runs/alpha_summary.json", "tex/alpha_table.tex"]}
- {"claim": "The weak form SIX-TILT(alpha,5;V) holds for alpha <= 37 deg. FLOAT margins over V: 0.0315 (alpha<=25), 0.0282 (26), 0.0203 (28), 0.0138 (30), 0.0097 (32), 0.0080 (35), 0.0026 (37).", "status": "VERMUTUNG", "evidence": "FLOAT: monotone envelope of all in-class witnesses (upper bounds only; incomplete searches).", "files": ["runs/alpha_summary.json", "tex/alpha_table.tex", "runs/alpha_witnesses.jsonl"]}
- {"claim": "The weak form already fails for alpha >= 39 deg: an in-class witness at L = 4.675590 < V comes from E1 with one block square clamped. The envelope crosses V at alpha_V ~ 38.89 deg.", "status": "FLOAT", "evidence": "code/e1_clamp.py continuation; witness re-checked by check_s6.py (exit 0).", "files": ["runs/e1_clamp.jsonl", "runs/alpha_witnesses.jsonl"]}
- {"claim": "The FULL-RING class minimum is 4+1/sqrt2. The equality set is flexible and contains configurations with protrusions up to g/2 = 0.353553.", "status": "FLOAT", "evidence": "50/50 chains end within 1e-9 of 4+1/sqrt2; 28 of them protrude. Independent 50-digit clipping check passes 50/50 and rejects 10/10 tampered configurations.", "files": ["runs/t2_ring.jsonl", "code/run_t2.py", "code/check_s6.py"]}
- {"claim": "Slot lemma: a free square with depth d>0 into a wall strip is tilted, and its cap lies in one slot inside the windows (1,1+g),(2,2+g),(3,3+g). d <= (|slot|/2) sin 2phi <= g/2, and there is a per-wall chord budget <= g.", "status": "BEWIESEN", "evidence": "Human proof in tex, Lemma slot.", "files": ["tex/s6_scout.tex"]}
- {"claim": "The single-square slot bound is insufficient: relaxation R0 is feasible at L = 3+sqrt2 < U (quincunx of five 45 deg squares). FULL-RING has exact equality configurations with protrusion depth g/2 (corner protrusion).", "status": "BEWIESEN", "evidence": "Human proofs in tex; sympy exact check (code/exact_examples.py, exit 0, tampered copy rejected).", "files": ["code/exact_examples.py", "tex/s6_scout.tex"]}
- {"claim": "Strict Goebel lemma with margin: every closed unit square in [0,6689/2500]^2 contains one of four moved points (eta=1/100) in its interior.", "status": "VERIFIZIERT-EXAKT", "evidence": "Two certificates: arb bisection (10999 nodes, 0 unresolved) and mpmath.iv octree (13129 nodes). Negative controls are rejected: s=68/25, eta=3/100, dropping P4.", "files": ["code/goebel_cert.py", "code/goebel_cert_iv.py", "runs/goebel_cert_main.txt", "runs/goebel_iv_main.txt"]}
- {"claim": "In every FULL-RING packing with L<=V at least one free square protrudes into a slot.", "status": "BEWIESEN", "evidence": "Follows from the strict Goebel lemma plus disjointness (Corollary prot).", "files": ["tex/s6_scout.tex"]}
- {"claim": "The exact S2 far-field cross pattern (16 x 0 deg + 1 x 45 deg) is infeasible at L<=V.", "status": "BEWIESEN", "evidence": "Follows from the repository-accepted F15 (at least 3 tilts > 1/64 rad at L<=V).", "files": ["tex/s6_scout.tex"]}
- {"claim": "A FULL-RING-V interval B&B needs >= 80 CPU-h even optimistically. The easiest pattern alone needs 3-5e8 nodes at V (2-3 CPU-h).", "status": "FLOAT", "evidence": "Knuth estimates 1e8.2..1e13.1 per pattern. For P0123:B the estimator was validated on complete trees: 1.04e5/1.86e5/1.23e6/4.86e6/1.48e7 nodes at L=4.40..4.58, ratio 0.55-10.3, about 5e4 nodes per CPU-s.", "files": ["runs/knuth_strong.txt", "runs/knuth_validation.jsonl", "code/validate_knuth.py", "code/bb_ring_dfs3.py"]}
- {"claim": "No S6 target (SIX-TILT, FULL-RING, weak forms) has a route with viable margin within about 15 CPU-h.", "status": "VERMUTUNG", "evidence": "Assessment. SIX-TILT contains the open repo k<=5 programme and no human route was found. FULL-RING-V cost is >= 80 CPU-h, and it removes only a measure-zero set.", "files": ["tex/s6_scout.tex", "RESULT.md"]}
- {"claim": "The (25 deg,5) end point 4.707658 of the interim table is not a local optimum: an SLSQP re-polish in the class drops it to 4+1/sqrt2.", "status": "FLOAT", "evidence": "Family C25-noncross in runs/alpha_cont.jsonl.", "files": ["runs/alpha_cont.jsonl"]}

## open_issues
- All class-minimum statements are FLOAT upper bounds. Seed chains reached only E1/Burns variants. The clamp scans keep the five largest tilts free and follow one SLSQP path per choice.
- alpha* lies between 25.19 deg (FLOAT) and 25.50001 deg (exact). At 25 deg the principal form has only 7.6e-4 margin, so it is fragile.
- FULL-RING-V: the protrusion-pattern count (50-100) has not been enumerated, LP-grade node bounds have not been measured, and the Knuth estimator is validated only for P0123:B up to L=4.58.
- The robust (epsilon-flush) FULL-RING version that S2 variant (b) would need is neither formulated nor costed. The class 'all tilts <= alpha' (CM9 direction) was not searched systematically.
- Rule slip: one throwaway shell redirect wrote /tmp/dummy_ignore (checker stdout) at about 15:58. It was deleted immediately; nothing else went to /tmp.

## cpu_hours_used
```
1.4
```

## summary
Restarted attempt 3 of p2-s6-scout. Attempt 1 ran 13:00-13:52 and was killed by the orchestrator; attempt 2 was stopped after 2 minutes. I resumed from STATE.md without redoing finished work. The orphaned T1 campaign had completed and was evaluated.

SIX-TILT (T1). Class searches for {at most 5 tilts > alpha} used 325 chains. I then continued the constrained optima: E1 with one block square clamped, Burns with one tilted square clamped, and minimal clamps from 33 further catalogued basins. That gave 548 in-class witnesses, all re-checked by an independent 50-digit polygon-clipping checker.

- For alpha <= 25 deg nothing below the cross 4+1/sqrt2 = 4.707107 was found, which is a margin of 0.0315 over V. The nearest non-cross branch (Burns with one clamped square) is only 7.6e-4 above the cross at 25 deg and 0.023 above at 20 deg.
- Above about 25.2 deg the principal form fails. An exact rational certificate gives 17 unit squares in a square of side 4.705947 < 4+1/sqrt2 with exactly five tilts > 25.50001 deg. It was checked by two independent exact programs (Python Fraction and node BigInt): 136/136 pairs separated, and four tampered certificates were rejected.
- So the PLAN headline (20 deg) is FLOAT-plausible, but the threshold is fragile: 15 and 20 deg are fine, 25 deg is a knife edge, 30 deg is exactly false.
- The weak form (L <= V) keeps FLOAT margins of 0.0315 for alpha <= 25, 0.0138 at 30 and 0.0026 at 37 deg. It fails from about 38.9 deg (E1 with one clamped square), and exactly from 39.805 deg (E1 itself).

Structural finding: for any alpha >= 1/64 rad, SIX-TILT(alpha,5;V) implies that exactly 3, 4 or 5 tilts > 1/64 rad are impossible. That is the repository's open tilt-count programme: only parts of k=3 and k=4 are closed, k=5 is untouched, and about 1e7 leaves have been spent. The repo lattice machinery cannot pass 4.127 deg. The FC1, FC1-RANK and CM9 arguments either treat only the class with no large tilts or are far too weak. No route.

FULL-RING (T2). The FLOAT minimum is 4+1/sqrt2 in 50/50 chains, with a flexible equality set that includes protrusions up to g/2. Proven pieces:
- slot lemma (BEWIESEN);
- strict Goebel lemma with margin (two exact checkers);
- corollary that at least one free square protrudes;
- the single-square slot bound is not enough;
- exact equality configurations.

What remains is a 15-dimensional B&B per protrusion pattern. I costed it with a Knuth estimator validated on complete trees (1.0e5 to 1.5e7 nodes at L = 4.40..4.58, estimate/exact ratio 0.55-10.3). The easiest pattern needs 3-5e8 nodes at V (2-3 CPU-h); all 50-100 patterns need at least 80 CPU-h even optimistically. FULL-RING also removes only a measure-zero set, and the exact S2 cross pattern is already excluded at L <= V by the accepted F15.

Verdict: no S6 statement has a route with viable margins within about 15 CPU-h. Wave 1 should write the FLOAT/VERMUTUNG note keeping the exact pieces, and the S6 budget can be released. An optional FULL-RING-V go/no-go (LP node bounds, <= 1 CPU-h) is specified in RESULT.md and tex/s6_scout.tex. CPU used is about 1.4 of 3 CPU-h. No ALERT: the smallest witness is 4.675530435 > U.

## key_numbers
- U=4.675530093604551, V=11689/2500=4.6756, 4+1/sqrt2=4.707106781; cross-V=0.031507, cross-U=0.031577
- Exact refutation of the principal form: alpha0=(1/2)arccos(62932/100000)=25.50001 deg, Lc=4.705946862691 (margin 1.16e-3), exactly 5 tilts > alpha0
- FLOAT thresholds: alpha*~25.19 deg (principal form, Burns-clamp branch), alpha_V~38.89 deg (weak form); weak form exactly false for alpha>=39.8049589798 deg (E1)
- Burns-clamp branch: 15 deg 4.759304, 20 deg 4.730268, 25 deg 4.707867, 25.5 deg 4.705836, 28 deg 4.695910, 30 deg 4.689442, 32 deg 4.685278
- Weak-form FLOAT margins over V: 0.0315 (alpha<=25), 0.0282 (26), 0.0203 (28), 0.0138 (30), 0.0097 (32), 0.0080 (35), 0.0026 (37); first float witness below V at 39 deg (4.675590)
- Clamp scan over 33 further basins (4.6786<=L<=4.6904): best at 20 deg 4.737225, at 25 deg 4.721760, at 28 deg 4.711352
- T1 searches: (15/20/25,5) best = cross; (27.5,5) 4.697849; (28.5,5) 4.693996; (30,5) campaign 4.704037 (superseded by 4.689442)
- FULL-RING: 50/50 chains at 4+1/sqrt2; 28 with protrusions; max depth 0.353553 = g/2
- Strict Goebel certificate: s=6689/2500, eta=1/100; arb 10999 nodes, mpmath.iv 13129 nodes, 0 unresolved
- Knuth validation P0123:B: complete trees 1.04e5/1.86e5/1.23e6/4.86e6/1.48e7 nodes at L=4.40/4.45/4.50/4.55/4.58; estimate/exact 0.55-10.3; ~5e4 nodes per CPU-s; extrapolated 3-5e8 nodes at V
- Lattice pigeonhole threshold: tau >= 4.127 deg
- CPU used ~1.4 of 3 CPU-h

## corrections_to_prior_work
- PLAN v2 / task T1 ('class minimum conjecturally 4+1/sqrt2', thresholds 15/20/25 deg): this holds (FLOAT) only up to alpha*~25.19 deg. It is exactly false from 25.50001 deg on (Burns block with one clamped square). 25 deg is a knife edge (7.6e-4) and 30 deg is false.
- My own interim values in STATE.md (15:23 and 15:37) were wrong: alpha*~29.15 deg (from the E1-derived branch) and the (30 deg,5) minimum 4.704037. The Burns-clamp branch gives 4.689442 at 30 deg and alpha*~25.19 deg. Constrained searches whose optima sit on the tilt bound are unreliable, and the seed chains only ever reached E1 and Burns variants.
- Attempt-1 interim table: the (25 deg,5) 'next level' 4.707658 was a penalty-engine stall; re-polishing gives 4+1/sqrt2.
- PLAN v2 S2 pattern list: the exact cross pattern (16x0 deg + 1x45 deg) needs no covering at L<=V, because the accepted F15 already excludes it.
- The attempt-1 FULL-RING-V cost verdict rested on unvalidated Knuth estimates. The estimator is now validated on complete trees up to L=4.58 (unbiased but heavy-tailed); the conclusion is unchanged and now quantified.

## next_steps
- Wave 1: write the FLOAT/VERMUTUNG note (<=1 CPU-h) keeping the exact pieces (Theorem at 25.50001 deg, Goebel certificate, slot lemma, R0 proposition, equality configurations, containment of the repo k<=5 classes), and release the remaining S6 budget to S1/S2.
- S2: replace the exact cross pattern with a perturbed cross pattern (ring windows of a few degrees), or cite F15 for it; keep S007 as the far-field test.
- If a root split 'at least 6 tilts > alpha' is ever used, take alpha<=25 deg (margin 0.0315 over V); above 25 deg the margin collapses.
- Optional FULL-RING-V go/no-go (<=1 CPU-h): LP-grade node bound on pattern P0123:B at L=V as a complete tree; go only if the extrapolated total is <=5e7 LP nodes.
- Optional for S1/S4: the Burns-clamp and E1-clamp branches measure how soft the Burns and E1 blocks are when one block square is rotated (FLOAT data).
