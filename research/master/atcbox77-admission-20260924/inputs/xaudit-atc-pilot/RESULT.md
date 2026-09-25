<!-- Materialized by the Team A spawner from the worker's structured final output (wf_ef53309e-a3a). -->

# Result: xaudit-atc-pilot (non-author)

## Verdicts

- **TEAM-A-R13-ATCBOX77**: SOUND. COMPUTED_RIGOROUS, CONDITIONAL on TEAM-A-R08-ATC (not in claims.json at 708739c; Team A candidate, audit SOUND). C14-FOUND is accepted-master-audited.

What I re-derived:
- Lemmas OCT, TY, CH, SL, PR, the typing box and the sign convention (theta = -t = C14X sigma = -1).

What my own Fraction checker verified:
- W14/X4 components: J_x = [0, 172481/64000], J_y = [7937/8000, 147339/40000].
- Z(I_7) exact.
- The octagon has 8 facets.
- 4756 leaves tile Z.
- All 2668 refuted leaves re-decided with my slots and my chords.
- The pair condition on all 8 facet normals, with minimum unit slack 6.599e-4.

Independent algorithm:
- A different algorithm (exact partner pruning, my own covers) excludes I_7 x I_7 at depth 12 in 14 CPU-s.

Counterexample hunt with actual squares:
- 42688 corner tests and 10672 random tests on refuted leaves: every one violates ATC(a) on the named line.
- About 9300 exactly feasible single-square grid points: none lies in a refuted leaf.
- All extreme feasible pairs overlap. The best sampled margin is -0.13 (discovery).

Controls:
- Cross-pair control and E1 control pass.
- The witness centres lie in refuted leaves.

Non-load-bearing notes:
- N1: the degree display [42.1047, 42.4942] is not rounded inward.
- N2: 'Equivalently' should be 'via'.
- N3: the replay rewrites the evidence gzip, so its mtime changes.
- N4: disclosed per-box cap overshoot. Note: No counterexample. Wording repairs:
- N1: display t in [42.1048, 42.4941] deg (inward rounding), or t = 2 atan m with m in I_7. The exact endpoints are 42.104756 and 42.494107 deg.
- N2: replace 'Equivalently' with 'proved via: the T-only ATC model is empty on I_7 x I_7'.
- N3: regenerate the certificate into a scratch path and compare the canonical content hash f14abee5..., or write gzip with mtime=0.
- **LEMMA-OCT**: SOUND. PROVED; re-derived.

The argument:
- e(theta) and [sin(th1-theta) e0 + sin(theta-th0) e1]/sin Delta both solve y'' = -y and agree at th0 and th1, so they are equal.
- Hence alpha, beta >= 0 and alpha + beta = cos(theta - mid)/cos(Delta/2) <= 1/cos(Delta/2).
- The pilot's kappa = cos^2(Delta/2) <= cos(Delta/2) suffices.
- cos Delta is rational for rational m.

Exact exercises (xa_lemmas.py):
- At 1000 rational tilts every octagon vertex lies in R_theta Q (worst margin 2.886e-6).
- The identity holds exactly at 200 tilts.
- The kappa=1 mutation is caught: a vertex exits by 2.886e-6. Note: None needed. kappa = cos(Delta/2) would also be valid; cos^2 costs 1.15e-5.
- **FEAS-7-8-GRID**: SOUND. COMPUTED_RIGOROUS; these are measure-zero point statements.

- My independent algorithm (xa_indep.py grid: point mode with the actual squares, exact partner-pruning fixpoint, my own lines and slots) excludes all 25 tilt pairs of the 5x5 grid of I_7 x I_8.
- Discovery sampling of the whole box (7,8) found no T-only-ATC-feasible pair. All 144 extreme pairs overlap, with best margin -0.1214.
- This supports the reading that the STOP was a cost failure, but it is not evidence.
- (7,8) remains uncovered. Note: None. No obstruction found.
- **WITNESS: cross-pair positive control and si12 witness**: SOUND. Nine si20 packings:
- I re-verified each as an exact actual 16-square packing: containment, pairwise exact SAT, 14 near-axis A squares on the non-hole cells with Fix.
- I used three families of 1/256 tilt intervals containing each T tilt.
- Centres lie in Z(I).
- None of the 1197 dyadic boxes containing them at depths 0-18 is refuted on any of the 328 lines.
- The pair test never certifies overlap.

si12 coupled witness (a relaxation point, not a packing):
- T0 lies in refuted leaf (depth 7, line 81) and T1 in refuted leaf (depth 8, line 286).

E1 at V has k = 7, so it lies outside the domain. Note: None.
- **RULE-COMPLIANCE (author weakest step 7)**: SOUND. Findings:
- No escalation, and no certification after the STOP.
- Total use stayed under 2 CPU-h, with at most 2 processes.
- Depth 18 was predeclared after labelled discovery and hash-pinned before the lane.

Post-STOP runs:
- make_cert.py: deterministic regeneration of the in-lane (7,7) result.
- feas_search.py: predeclared.
- disc/margin.py: a disclosed float diagnostic at depth <= 14.

Disclosed deviation:
- The 1200 CPU-s per-box cap was enforced only between rounds, and the process was killed at 1412 CPU-s. This had no effect on any result. Note: Future pilots: enforce CPU caps with an external alarm (perl alarm).
- **JOB-IMPLICATION (producer REPORT section 4)**: SOUND. The implication holds as stated, conditional on ATC: no si12 packing has two sign -1 T squares in cell 0102 with both m in I_7.

Candidate round-2 data (pairs_summary.json, not master-admitted), job pairs_12_0102-0102_mm:
- I_7^2 lies inside one open box [1162941/3200000, 20711/50000]^2.
- It is 0.070% of the open area in [r3,M]^2 (2.188e-2).
- The whole strip is 14.7% of that area.

No job, multiset or class is closed. Note: None.

## Report

xaudit-atc-pilot: non-author adversarial audit of worker atc-pilot (Team A run 20260924-13)
(REPORT.md was refused by the harness, so REPORT.txt in the audit directory is the report. This is its full text.)

Auditor: Team A non-author adversary of atc-pilot (queue revision 17 at origin/main 708739c; A-20260924-014 P2). The mathematics is in plain text. No TeX engine and no Lean were run. Bounds are unchanged: 461300/99853 < s_17 <= U. OPT and G are unresolved. E1 (k = 7) is an actual packing at U < V, and nothing below excludes it (checked in section 5).

Inputs: atc-pilot/ as frozen by its SHA256SUMS.txt. All 31 listed hashes verify unchanged at the start and at the end of this audit (out/INPUT_SHA256_start.txt = out/INPUT_SHA256_end.txt). The certificate's canonical content sha256 is f14abee56905cd552e6eb8a244b651cd25b4b733e07c997c53c60c6b04501ba7, as reported. I read the producer's code but never imported or ran it. Every verdict rests on my own Fraction code (xa_*.py, standard library only). Git was used read-only (show, ls-tree). At most two processes ran at any time. My CPU use was about 9 CPU-minutes.

Dependency status, read from control/claims.json at 708739c (not from older reports):
- C14-FOUND: accepted-master-audited (Fix token ranges, W14 bounds, X4/Y4 components, typing lemma, C14X B2/B3).
- H16W105: accepted-master-audited. Only its domain cut m in [r3, M] is used, and it is inactive on I_7.
- C14-SI20-FULL, C14-O20-POINT, S2, EXT461: accepted-master-audited. Used for scope comparison only.
- TEAM-A-R08-ATC (Lemma ATC, corollary ATC(a)): NOT in claims.json at 708739c. It is a Team A candidate; its non-author audit xaudit-interaction (run 20260924-08) found it SOUND. It is the only non-accepted dependency.
- TEAM-A-R13-ATCBOX77: not registered (the candidate under audit).

VERDICTS
- TEAM-A-R13-ATCBOX77: SOUND (COMPUTED_RIGOROUS; CONDITIONAL on TEAM-A-R08-ATC).
  - Every lemma was re-derived.
  - My own checker replays the certificate exactly.
  - My own different algorithm (pairwise partner pruning) refutes the box without using the producer's tree.
  - The controls pass, and the counterexample hunt found nothing.
  - Notes N1-N4 are wording and infrastructure repairs; none is load-bearing.
- LEMMA-OCT: SOUND (PROVED). Re-derived and checked exactly at sample tilts. A kappa = 1 mutation is caught, so the shrink factor is needed.
- FEAS-7-8-GRID: SOUND (COMPUTED_RIGOROUS; measure-zero points). My independent algorithm excludes all 25 points.
- Witness "cross-pair positive control": SOUND. Re-run with my own machinery on three interval families.
- Witness "si12 coupled witness": SOUND as a consistency check. Both centres lie in refuted leaves.
- Witness "mutations M1-M7": not re-run, because it is producer code. My own checker rejects all 8 corrupting mutations and accepts both the unmutated copy and a semantically neutral rewrite.
- Rule compliance (author's step 7): there was no escalation and no certification after the STOP. One procedural deviation was disclosed: the per-box cap was overshot (1412 > 1200 CPU-s). It affected no result (note N4).
- Job implication (producer REPORT section 4): SOUND as stated. It is quantified against candidate job data in section 7.

No objection is load-bearing. My searches found no exact counterexample.

1. RE-DERIVATION OF THE BOX EXTENSION (author's weakest steps 1-6)

Conventions:
- m = tan(t/2), c = (1-m^2)/(1+m^2), a = 2m/(1+m^2).
- Sign -1 means orientation theta = -t, with frame u = (c,-a), v = (a,c). This is exactly the C14X frame u_i = (c_i, sigma_i a_i) with sigma = -1. So "sign -1" in the claim is the "m" of the job name cpairs_12_0102-0102_mm and of the witness (signs [-1,-1]).
- Squares are closed with disjoint interiors, and contact is allowed. Chords are open.

(1) Lemma OCT.
- Let theta be in [th0, th1] with Delta = th1 - th0 < pi. Both e(theta) and [sin(th1-theta) e_0 + sin(theta-th0) e_1]/sin Delta solve y'' = -y and agree at th0 and th1. So they are equal.
- Hence e = alpha e_0 + beta e_1 with alpha, beta >= 0 and alpha + beta = cos(theta - mid)/cos(Delta/2) <= 1/cos(Delta/2).
- Therefore <p,e> <= (alpha+beta) kappa/2 <= 1/2 whenever kappa <= cos(Delta/2).
- The pilot's kappa = cos^2(Delta/2) satisfies kappa <= cos(Delta/2). For sign -1 the angle interval is [-t_hi, -t_lo]. CORRECT.
- Exact checks at 1000 rational tilts: every vertex satisfies |n.v| <= 1/2 (worst 1/2 - 2.886e-6). The decomposition identity holds exactly.
- Mutation kappa = 1 is caught: a vertex leaves R_theta Q by 2.886e-6.

(2) Lemma TY.
- w'(m) has the sign of 1 - 2m - m^2, and (m_hi+1)^2 < 2.
- f'(w) = 1 - 2 gamma w < 0 for w >= 1.
- So f_lb = f(w(m_hi)) = 0.739844181, and Z(I_7) is correct. CORRECT.

(3) Lemma CH.
- No normal has a zero component, so lo is a maximum of affine functions (convex) and hi a minimum (concave).
- If the chord is non-empty at both offset ends, it is non-empty on the whole offset interval.
- Then a <= a_max and b >= b_min for every centre of the closed box and every tilt of I_7. CORRECT.
- Exact convexity checks, chord-inclusion checks and a two-construction chord comparison all pass.

(4) Lemma SL, by my own derivation.
- Fix tokens meet band lines through their open cores, and their closed chords contain the anchors.
- The token chords are ordered, and those below the T chord form an initial segment.
- By induction, sup J_i >= E_i with E_r = max(E_{r-1}+1, h_r), and inf J_{i+1} <= S_i with S_{r-1} = min(S_r - 1, g_r).
- So the refutation test "every split has a_max < E_i or b_min > S_i" is sound. The producer's slot test and its checker's greedy decision are the same necessary condition. CORRECT.

(5) Lemma PR.
- int(z0+K0) meets int(z1+K1) iff z1 - z0 is in int(K0 - K1).
- The facet normals of K0 - K1 are among those of K0 and K1.
- The aggregate extreme condition is sufficient for every pair of kept centres.
- I use the exactly clipped polygon and h_K computed from its vertices.
- Closed leaves are handled correctly. CORRECT.

(6) Typing box.
- I recomputed the W14 bounds and X4 components myself. The only live components are J_x = [0, 172481/64000] (bands C_0, C_1) and J_y = [7937/8000, 147339/40000] (bands C_1, C_2).
- The B3 labels give x - f/2 >= s and y - f/2 >= 2s.
- Z(I_7) equals the certificate root exactly.
- This is an instance of the accepted C14-FOUND.

All steps are uniform over the closed tilt box.

2. INDEPENDENT EXACT REPLAY (xa_boxcheck.py)
- K1-K3: the components, the 15-interval grid, sign -1, and Z(I_7) = [1.354172, 2.325094] x [2.338422, 3.313553] all match exactly.
- K4: the octagon has 8 facets, with kappa = 1 - 1.154e-5.
- K5: 4756 leaves (2668 refuted, 2088 kept), max depth 12, tiling Z exactly.
- K6: all 2668 refuted leaves are re-decided exactly with my slots and my chords.
- K7: the aggregate pair condition holds on all 8 facet normals. The minimum unit slack is 6.599e-4, along ±(0.73735, -0.67551): kept width 0.999329 against 2h_K = 0.999988.
- Result: XA BOXCHECK PASS.
- Mutations of my checker: 8 of 8 corrupting mutations are rejected. The unmutated copy and a neutral merge of kept siblings are accepted.

3. DIFFERENT ALGORITHM (xa_indep.py: exact partner-pruning fixpoint; does not use the producer's tree)
- Box I_7 x I_7 is EXCLUDED at depth 12 in 14 CPU-s.
- All 25 FEAS grid points of I_7 x I_8 are EXCLUDED, using the actual squares (kappa = 1).
- I deliberately did NOT run this algorithm on (7,8) or on any other box. The gate stopped the pilot, and processing further boxes is an escalation decision for the spawner or master.

4. COUNTEREXAMPLE HUNT WITH ACTUAL SQUARES (exact decisions)
- Part A: every refuted leaf at 4 corners and 4 tilts. The actual chord violates ATC(a) on the named line in all 42688 tests.
- Part C: 10672 random interior points and tilts in refuted leaves. All pass.
- Part B (grid 200): 3115, 3102 and 3081 exactly feasible single-square points at m_lo, m_mid and m_hi. None lies in a refuted leaf. All 72 extreme pairs overlap under exact SAT.
- Part D: 4769 feasible samples near the kept extremes. The largest separation margin found is -0.1296 (DISCOVERY).
- The certificate's small slack comes from enclosure and partition loss at the tip of the kept union (xa_probe_tip.py, discovery). It does not mean a feasible pair is close.
- No T-only-ATC-feasible point was found.

5. CONTROLS
- Nine actual si20 cross-pair packings: I re-verified each as an exact 16-square packing.
- For each T square I used every 1/256 interval of three families containing its m.
  - Its centre lies in Z(I).
  - None of the 1197 dyadic boxes containing it at depths 0-18 is refuted on any of the 328 lines.
  - The pair test never certifies overlap.
  - Result: XA CONTROL PASS.
- si12 witness: T0 lies in refuted leaf (depth 7, line 81) and T1 in refuted leaf (depth 8, line 286). This is a consistency check.
- E1 at V (49d4f23): an exact packing with 7 tilts > 1/64. It lies outside C14, so it is outside the domain. XA E1 PASS.

6. BOX (7,8) (DISCOVERY only)
- Sampling found about 1500 exactly feasible points per tilt.
- All 144 extreme pairs overlap. The largest margin found is -0.1214.
- No obstruction was found. The box remains uncovered.

7. JOB IMPLICATION
- Implied, conditional on ATC: no packing in C14^c(si12) has two sign -1 T squares in cell 0102 with both m in I_7.
- Candidate round-2 data (not master-admitted), job pairs_12_0102-0102_mm:
  - I_7 x I_7 lies in one open box [1162941/3200000, 20711/50000]^2.
  - The job's open area in [r3,M]^2 is 2.188e-2.
  - I_7^2 is 0.070% of that area, and the whole strip is 14.7%.
- No job, multiset, orbit or class is closed.

8. NOTES (none load-bearing)
- N1: the displayed degree range [42.1047, 42.4942] contains the certified range [42.104756, 42.494107]. It must be rounded inward to [42.1048, 42.4941] (cf. STATUS corrections 8 and 11). The m-statement governs.
- N2: "Equivalently" should read "via". The model's emptiness implies the packing statement, but not conversely.
- N3: make_cert.py rewrites the evidence gzip in place with a new mtime, so the file-level sha256 in SHA256SUMS.txt changes on every replay. Only the canonical content hash is stable. Fix: regenerate into a scratch path, or use gzip with mtime = 0.
- N4: the per-box cap was enforced only between rounds, and the process was killed at 1412 CPU-s. Nothing was certified after the cap or after the STOP. make_cert.py regenerated the in-lane (7,7) result deterministically. feas_search.py was predeclared. disc/margin.py was a disclosed float diagnostic at depth <= 14. Recommendation: enforce caps with an external alarm.

9. REPLAY
zsh replay_all.sh runs, in order:
- xa_boxcheck
- xa_lemmas
- xa_mutations
- xa_control
- xa_e1
- xa_indep box
- xa_indep grid
- xa_counter 200
- xa_extreme
- xa_disc78 (discovery)
- xa_probe_tip (discovery)
Expected lines are in REPORT.txt, and hashes in SHA256SUMS.txt.

RELEVANCE
- Validity stage: an independently audited candidate (this audit: SOUND, with an own-code exact replay and a second exact algorithm). It is not master-reviewed. It is conditional on TEAM-A-R08-ATC, which is unregistered at 708739c (its audit was SOUND). C14-FOUND is accepted-master-audited.
- Exact gain against ACCEPTED scopes: one closed tilt box I_7 x I_7 (area 1/65536; t in [42.1048, 42.4941] deg, rounded inward) of the si12 pair type (0102,0102;-,-), for all centres. No accepted scope covers it. It turns the TP point exclusion into a box that has the witness point as a corner. No bound, job or class changes.
- Remaining gap:
  - 119 of 120 strip boxes.
  - About 85% of the candidate open area lies outside the strip.
  - The other sign classes and the other five same-cell types.
  - si4, si138, C13 and k >= 4.
- Proposed decision:
  - Keep the pilot STOPPED; the stop was triggered correctly.
  - Forward ATCBOX77 to master as "Kandidat fuer einen Fortschritt in Aufgabe P2 (proof_ingredient, winzig); Pruefung offen", together with method_obstruction of THIS pilot configuration (a cost failure, not a model counterexample).
  - Apply repairs N1-N3.
  - Reopen only by explicit spawner or master decision. A cheaper refinement is not new information beyond ATC(a). Any scale-up must be costed on the whole F-domain, not on the strip.
