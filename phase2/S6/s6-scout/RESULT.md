# RESULT p2-s6-scout (S6 far-field theory scouting, wave 0; attempt 3 after two restarts)

Directory: `/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S6/s6-scout` (MANIFEST.json holds the SHA-256 of every file).
LaTeX note: `tex/s6_scout.tex` / `tex/s6_scout.pdf` (English; statements, float evidence, exact pieces, route assessment).
No ALERT: no configuration below U was found (smallest in-class witness 4.675530435 > U, the E1 limit at alpha = 39.8 deg).

## Gate report

S6 target = FULL-RING-V as the most provable statement (SIX-TILT(alpha,5;V) for any alpha >= 1/64 rad contains the repository's open k = 3,4,5 tilt-count classes); class min FLOAT = 4.707106781 = 4 + 1/sqrt2 (SIX-TILT for alpha <= 25 deg, and FULL-RING; cross family); margin = 0.0315 over V (0.0316 over U); principal SIX-TILT is FALSE for alpha >= 25.50001 deg (VERIFIZIERT-EXAKT witness, L = 4.705947 < 4 + 1/sqrt2: Burns block with one tilted square clamped); route = none for SIX-TILT, hybrid (lemmas done, 15-dim B&B per protrusion pattern) for FULL-RING-V; wave1 feasible = no; cost = FULL-RING-V >= 80 CPU-h even optimistically (easiest pattern 3-5e8 nodes at L = V; estimator validated on complete trees for L <= 4.58), >= 1e3 CPU-h with the measured Knuth means; SIX-TILT at least the unfinished repository k <= 5 programme.

## 1. Statements and what they buy

- SIX-TILT(alpha,m;L*): every packing with L < L* has k_alpha >= m+1 (k_alpha = number of unsigned tilts > alpha). Principal form SIX-TILT(alpha,5;4+1/sqrt2); weak form SIX-TILT(alpha,5;V+) (L <= V), which is all a global proof needs.
- Monotone in (alpha, m, L*) (BEWIESEN). The cross (16 axis squares + one at 45 deg, k = 1) lies in every class with m >= 1, so the principal form is the strongest possible form.
- The weak form removes every angle cell with >= 12 windows inside [-alpha, alpha] mod 90 deg: all near-axis grids with <= 5 exceptional squares, the cross family and its perturbations. It does not touch E1 (k_20 = 7), Burns (6), S007 (8); the word endgame is unaffected. In S2 it would remove the far-field pattern "cross", not S007.
- The exact S2 cross pattern (16 x 0 deg, 1 x 45 deg) is ALREADY excluded at L <= V by the repository's F15 (k_{1/64} >= 3): no covering and no new theorem is needed for it (BEWIESEN given F15). A meaningful far-field test for S2 is a perturbed cross pattern (ring windows of a few degrees) or S007.
- FULL-RING: 12 axis-parallel squares flush with the walls (the 4x4 ring) implies L >= 4 + 1/sqrt2; FULL-RING-V: implies L > V. Removes only a closed measure-zero set; to act as S2 word closure (variant (b)) it needs a robust epsilon-version. Low value for the global proof.

## 2. FLOAT evidence

T1 class searches (runs/t1_class.jsonl 265 chains 2020 CPU-s; runs/t1_class_extra.jsonl 60 chains 493 CPU-s; tex/t1_table.tex). Seed chains used only E1 and Burns variants (plus blind chains); other basins are covered by the clamp scan below.

| alpha | m | chains | best found | attained by |
|---|---|---|---|---|
| 15 | 5 | 36 | 4.707106781 | cross |
| 20 | 3 / 4 / 5 / 6 | 1 / 12 / 67 / 37 | 4.707106781 | cross (next level found 4.780206 at m=5) |
| 25 | 5 | 79 | 4.707106781 | cross (the 4.707658 end point was an engine stall) |
| 27.5 | 5 | 30 | 4.697848987 | Burns block, one square clamped at alpha |
| 28.5 | 5 | 30 | 4.693996251 | Burns block, one square clamped at alpha |
| 30 | 5 | 26 | 4.704037045 | E1-derived (5 at 41.60, 2 clamped at 30); superseded: Burns-clamp gives 4.689442 at 30 |

Threshold map (monotone envelope of all in-class witnesses; continuations code/alpha_cont.py, e1_clamp.py, alpha_cont2.py, burns_clamp.py, basin_clamp.py; all witnesses re-checked by check_s6.py, exit 0; runs/alpha_summary.json, tex/alpha_table.tex):

| alpha | best L | L - (4+1/sqrt2) | L - V | attained by |
|---|---|---|---|---|
| <= 25 | 4.707107 | 0 | +0.031507 | cross family |
| 25.5 | 4.705836 | -0.001271 | +0.030236 | Burns-clamp (exact certificate at 25.50001) |
| 26 | 4.703825 | -0.003282 | +0.028225 | Burns-clamp |
| 28 | 4.695910 | -0.011196 | +0.020310 | Burns-clamp |
| 30 | 4.689442 | -0.017665 | +0.013842 | Burns-clamp |
| 32 | 4.685278 | -0.021829 | +0.009678 | Burns-clamp |
| 35 | 4.683614 | -0.023493 | +0.008014 | E1, one block square clamped |
| 37 | 4.678208 | -0.028899 | +0.002608 | E1, one block square clamped |
| 38.5 | 4.675633 | -0.031474 | +0.000033 | E1, one block square clamped |
| 39 | 4.675590 | -0.031516 | -0.000010 | E1, one block square clamped |

- principal form: alpha* ~ 25.19 deg (Burns-clamp branch: 25.0 -> 4.707867, 7.6e-4 above the cross; 20 -> 4.730268, 0.023 above).
- weak form: alpha_V ~ 38.89 deg; exactly false for alpha >= 39.8049589798 deg (E1).
- clamp scans: 33 further basins (4.6786 <= L <= 4.6904, incl. L3, M2, Cantrell, S007; runs/basin_clamp.jsonl, 445 in-class witnesses, 933 CPU-s): nothing below the cross for alpha <= 28 deg (best 4.7372 at 20, 4.7218 at 25, 4.7114 at 28) and nothing below the Burns-clamp branch up to 32 deg; one Burns variant with each tilted square clamped (runs/burns_clamp.jsonl, 58 witnesses): only higher branches. All witnesses pass check_s6.py (exit 0). Limitation: five largest tilts kept free, one SLSQP path per choice; the envelope is an upper bound, not a class minimum.

T2 FULL-RING (runs/t2_ring.jsonl, 50 chains, 301 CPU-s; check_s6.py 50/50 pass, tampered 10/10 rejected): all chains end at 4+1/sqrt2 within 1e-9; 28/50 end configurations have protruding squares (depth up to g/2 = 0.353553), up to five tilted free squares: the equality set is flexible and includes protrusions.

## 3. Proof routes

SIX-TILT:
- Contains the repository's open programme: SIX-TILT(alpha,5;V+) for alpha >= 1/64 rad implies that k_{1/64} in {3,4,5} is impossible at L <= V. The repository closed only parts of k = 3 (C14-SI20-FULL, C14-O20-POINT) and of k = 4 (C13-T135, tilts <= 13.5 deg); k = 5 is untouched; about 1e7 leaves spent (BERICHT 25.9).
- Human routes: FC1 gives 2 + 3/omega(alpha) = 4.449/4.341/4.257 at 15/20/25 deg and only for m = 0; FC1-RANK gives <= 2 + 3/sqrt2 once three free squares are at 45 deg; CM9 (four-line chord mass + pinned five-chain) treats only m = 0 (all widths <= 2289/2000), a class that does not contain the cross, whereas the SIX-TILT class contains the cross family at margin 0.0315 over V (a mass/counting argument would have to be sharp to 0.7% there). Counting certificates only exclude concentrated profiles. None found.
- Repository lattice machinery (TKPG/ATC/C13/C14) needs <= 4 near-axis cores per row; five cores of side 1/omega(tau) fit in a row of length V once tau >= 4.127 deg (BEWIESEN, arithmetic), so it cannot be pushed to 20 deg; C13-T135's 13.5 deg concerns the four exceptional squares, the other 13 stay <= 1/64 rad.
- Computational: a covering of {k_alpha <= 5} containing the flexible cross equality set (margin 0.0315 over V) and the Burns-clamp branch (7.6e-4 above the cross at 25 deg). No reason to expect it cheaper than the S2 far-field stage.

FULL-RING-V (most provable):
- Done: slot lemma (BEWIESEN), strict Goebel lemma with margin (VERIFIZIERT-EXAKT, arb + mpmath.iv, negative controls), at least one protruding square (BEWIESEN given Goebel), single-square slot bound insufficient (R0 quincunx at 3+sqrt2, BEWIESEN + sympy), exact equality configurations with protrusions (BEWIESEN + sympy).
- Remaining: case split by protrusion pattern (about 50-100 cases mod D4), 15-dim B&B per pattern.
- Cost (FLOAT): Knuth estimates for the interval prototype at L = V: 1e8.2 (one protrusion) to 1e13.1 (five). Validated on complete trees for pattern P0123:B: 1.04e5, 1.86e5, 1.23e6, 4.86e6, 1.48e7 nodes at L = 4.40/4.45/4.50/4.55/4.58, Knuth/exact 0.55-10.3 (unbiased, heavy-tailed); growth about x3 per 0.03 in L near 4.58 gives 3-5e8 nodes at V (Knuth 1e8.2); 5e4 nodes per CPU-s, so the easiest pattern alone is 2-3 CPU-h and all 50-100 patterns >= 80 CPU-h even optimistically (80-280 CPU-h if all were as easy).

Plan if wave 1 nevertheless tries FULL-RING-V (<= 15 CPU-h): (0) go/no-go (<= 1 CPU-h): LP-grade node bound (HiGHS, fixed angle boxes, linearised separations) on P0123:B at L = V, complete tree; go only if the extrapolated total is <= 5e7 LP nodes; (1) human: bad-square localisation lemma via a 3-dim exact certificate (arb + mpmath.iv), pattern enumeration mod D4 with explicit count; (2) exact per-pattern B&B, interval leaves in arb, LP leaves by rational Farkas certificates, replay by an independent checker in a second language; (3) controls at L = 4+1/sqrt2+1e-3 (cross, middle and corner protrusion must survive), tampered leaves and a dropped pattern must be rejected.

## 4. Abort assessment

No S6 target has a route with viable margins within about 15 CPU-h. SIX-TILT (any alpha >= 1/64 rad) contains the repository's open k <= 5 programme; FULL-RING-V is a genuine five-square problem with margin 0.0315 but costs >= 80 CPU-h even optimistically with interval bounds and removes only a measure-zero set. Recommendation: wave 1 writes the FLOAT/VERMUTUNG note (this note plus a clean statement list, <= 1 CPU-h) keeping the exact pieces, and the remaining S6 budget is released.

## Exact pieces (keep)

- Theorem (VERIFIZIERT-EXAKT): with alpha0 = (1/2) arccos(62932/100000) = 25.50001 deg there is a packing of 17 unit squares in [0, Lc]^2, Lc = 4.705946862691 (rational) < 4 + 1/sqrt2, with exactly 5 unsigned tilts > alpha0: SIX-TILT(alpha,5;4+1/sqrt2) is false for all alpha >= alpha0. Certificate data/witness_six_tilt_25p5.json; checkers code/make_witness_cert2.py (Python Fraction) and code/check_witness2.mjs (node BigInt; different axes), both exit 0, 136/136 pairs separated, 0 containment violations; 4 tampered certificates (data/neg25_*.json) rejected by both for the stated reason. An earlier 30-deg certificate (data/witness_six_tilt_30.json, E1-derived, Lc = 4.704148; code/make_witness_cert.py, code/check_witness.mjs; 5 negative controls) is subsumed.
- Weak form false for alpha >= 39.8049589798 deg: E1 (inherited exact data) has k_alpha = 0 and L = U < V.
- Slot lemma, R0 proposition, equality configurations, strict Goebel lemma, protrusion corollary (see tex).

## CPU

About 1.4 CPU-h of 3 (hard cap): attempt 1 about 2450 s (T1 campaign 2032 s, T2 301 s, probes/tests/certificates about 120 s); attempt 3 about 2540 s (continuations 111 + 257 + 84 s, Burns clamp about 165 s, basin clamp scan 934 s, extra searches 495 s, Knuth validation about 465 s, exact certificates and float re-checks about 30 s). One heavy process at a time, threads capped at 2.

## Files (all hashed in MANIFEST.json)

- tex/s6_scout.tex, tex/s6_scout.pdf (note), tex/t1_table.tex, tex/alpha_table.tex; tex/s6_scout_v1_attempt1.tex (attempt-1 draft, superseded)
- exact: data/witness_six_tilt_25p5.json (+ data/neg25_*.json), data/witness_six_tilt_30.json (+ data/neg_*.json); code/make_witness_cert2.py, code/check_witness2.mjs, code/make_witness_cert.py, code/check_witness.mjs; code/goebel_cert.py, code/goebel_cert_iv.py (+ runs/goebel_*.txt); code/exact_examples.py
- float: runs/t1_class.jsonl, runs/t1_class_extra.jsonl, runs/t1_summary.json, runs/t2_ring.jsonl, runs/alpha_cont.jsonl, runs/alpha_cont2.jsonl, runs/e1_clamp.jsonl, runs/burns_clamp.jsonl, runs/basin_clamp.jsonl, runs/alpha_witnesses.jsonl, runs/alpha_summary.json, runs/knuth_strong.txt, runs/knuth_validation.jsonl; checker code/check_s6.py
- engines: code/core_s6.py, code/engine_s6.py, code/polish_s6.py, code/run_t1.py, code/run_t2.py, code/alpha_cont.py, code/alpha_cont2.py, code/e1_clamp.py, code/burns_clamp.py, code/basin_clamp.py, code/summarize_alpha.py, code/make_t1_table.py, code/bb_ring_*.py, code/bb_ring_dfs3.py, code/validate_knuth.py

## Claims (labels)

1. VERIFIZIERT-EXAKT: SIX-TILT(alpha,5;4+1/sqrt2) is false for every alpha >= alpha0 = (1/2) arccos(62932/100000) = 25.50001 deg (witness Lc = 4.705946862691, exactly 5 tilts > alpha0; two exact checkers; 4 negative controls).
2. VERIFIZIERT-EXAKT (subsumed): the same at 30 deg with an E1-derived witness, Lc = 4.704148166497 (5 negative controls).
3. VERIFIZIERT-EXAKT (inherited E1 data): SIX-TILT(alpha,5;V+) is false for alpha >= 39.8049589798 deg.
4. BEWIESEN (monotonicity): for alpha >= 1/64 rad, SIX-TILT(alpha,5;V+) implies that k_{1/64} in {3,4,5} is impossible at L <= V (the repository's open classes).
5. BEWIESEN (arithmetic): five axis cores of side 1/omega(tau) fit in a row of length V iff tau >= 4.127 deg.
6. VERMUTUNG (FLOAT evidence): SIX-TILT(alpha,5;4+1/sqrt2) holds for alpha <= 25 deg with infimum 4+1/sqrt2 (cross family); alpha* ~ 25.19 deg.
7. VERMUTUNG (FLOAT evidence): SIX-TILT(alpha,5;V+) holds for alpha <= 37 deg with margins 0.0315 / 0.0282 / 0.0203 / 0.0138 / 0.0097 / 0.0080 / 0.0026 at alpha <= 25 / 26 / 28 / 30 / 32 / 35 / 37 deg.
8. FLOAT: the weak form fails for alpha >= 39 deg (witness 4.675590 < V; E1 with one clamped block square); alpha_V ~ 38.89 deg.
9. FLOAT: FULL-RING minimum 4+1/sqrt2 (50/50 chains), equality set with protrusions up to g/2.
10. BEWIESEN: slot lemma; R0 relaxation feasible at 3+sqrt2 (also sympy-exact); equality configurations with protrusion (sympy-exact).
11. VERIFIZIERT-EXAKT: strict Goebel lemma with margin (s = 6689/2500, eta = 1/100; arb 10999 nodes, mpmath.iv 13129 nodes; negative controls rejected).
12. BEWIESEN (given 11): every FULL-RING packing with L <= V has a protruding free square.
13. BEWIESEN (given F15): the exact S2 cross pattern is infeasible at L <= V.
14. FLOAT: FULL-RING-V interval B&B >= 80 CPU-h even optimistically (validated estimator).
15. VERMUTUNG (assessment): no S6 route with viable margin within about 15 CPU-h.

## Corrections to prior work

- PLAN v2 / task T1 ("class minimum conjecturally 4+1/sqrt2", thresholds 15/20/25 deg): true (FLOAT) only up to alpha* ~ 25.19 deg; exactly false from 25.50001 deg on (Burns block with one clamped square); 25 deg is a knife-edge (7.6e-4), 30 deg is false.
- My own interim values in STATE.md (15:23, 15:37): alpha* ~ 29.15 deg and the (30,5) minimum 4.704037 were wrong; the Burns-clamp branch gives 4.689442 at 30 deg. Constrained searches with optima on the tilt bound are unreliable, and the seed chains reached only E1/Burns variants.
- Attempt-1 interim table: the (25,5) "next level" 4.707658 was a penalty-engine stall.
- PLAN v2 S2 pattern list: the exact cross pattern needs no covering at L <= V (F15).
- Attempt-1 FULL-RING-V cost verdict rested on unvalidated Knuth estimates; now validated on complete trees up to L = 4.58 (unbiased, heavy-tailed); conclusion unchanged and quantified.

## Open issues

- All class-minimum statements are FLOAT upper bounds; clamp scans keep the five largest tilts free and follow one SLSQP path per choice.
- alpha* lies between 25.19 deg (FLOAT) and 25.50001 deg (exact); the principal form at 25 deg is fragile.
- FULL-RING-V: pattern count not enumerated; LP-grade bounds unmeasured; estimator validated only for P0123:B up to L = 4.58.
- The robust (epsilon-flush) FULL-RING version needed for S2 variant (b) is not formulated or costed; the class "all tilts <= alpha" (CM9 direction) was not searched systematically.
- Rule slip: one throwaway redirect wrote /tmp/dummy_ignore (checker stdout) at about 15:58; deleted immediately.

## Next steps

- Wave 1: FLOAT/VERMUTUNG note (<= 1 CPU-h) keeping the exact pieces; release the S6 budget to S1/S2.
- S2: replace the exact cross pattern by a perturbed cross pattern (ring windows of a few degrees) or cite F15; keep S007.
- A root split "at least 6 tilts > alpha" (if ever proved) should use alpha <= 25 deg (margin 0.0315 over V); above 25 deg the margin collapses.
- Optional FULL-RING-V go/no-go (LP node bounds on P0123:B at L = V, <= 1 CPU-h; go only if <= 5e7 LP nodes in total).
- Optional for S1/S4: the Burns-clamp and E1-clamp branches quantify how soft the Burns and E1 blocks are against rotating one block square (FLOAT data).
