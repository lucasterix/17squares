<!-- Materialized by the Team A spawner from the worker's structured final output (wf_e6a4e3cf-27d). -->

# Result: consumer-design-check (non-author)

Overall: **SOUND, with two statement-level repairs (the reach 63/1000 in V5, and the gate fields in V10) and one UNVERIFIED heuristic diagnosis (V4). There is no load-bearing defect and no wrong refutation of an actual packing. DEFER is endorsed.**

## Verdicts

- **V1 Consumer's stated proved domain vs sources (si12 (0102,0102;-,-), ATCBOX77 box I_7xI_7, stop at I_7xI_8, premises)**: SOUND. This matches atc-pilot RESULT.md and PROOF.txt.
- ATCBOX77 is the closed box I_7 x I_7 for all centres. It is an unregistered candidate, and its box method still needs admission. ATC itself is accepted at 5b7ff74.
- The 25 grid points of I_7 x I_8 and the point (M0,M0) are measure-zero statements.
- The stop (1412 CPU-s, depth 18) and the uncovered strip match the sources.
- Fix holds for constant holes: MASTER_LEMMAS gives c=0 chains, hence no sliders and p in [ks,ks+d].
- The missing premises agree with TEAM_A_NEXT: token width d, no forced branches, no T2 row.
- **V2 Hypotheses FREE-SQUARE-Q4/ROTATION-ARC need; missing hypotheses MH1-MH5**: SOUND. The Q4 hypotheses and the six-probe Lemma inner (side 1-9rho, rho=1e-8) are quoted correctly from ROTATION_ARCS.tex.
- MH4 is correct: w^2-1 = sin 2theta, so the typing row is not of the form (2). Replacing it with f_lb half-planes is sound.
- The XR squares are rational and fixed over the class.
- T0's erosion over Z(I) is empty.
- **V3 Relaxation direction and soundness of the inner-obstacle extension test, with counterexample attempt**: SOUND. The direction is correct: a packing implies the test is feasible when Inn(O) lies in O for every pose on the box.
- Dropping obstacles, relaxing the free body to z+K(I), using the container [0,V] and using f_lb all preserve that direction.
- Exact counterexample attempt (K3) on the nine actual si20 packings, each verified as an admissible packing with tokens in Fix.
- With either T square free, the test used three kinds of obstacle:
  - the token OCT inner bodies;
  - the XR rectangles;
  - the other T square's inner body over a tilt box of width 1/128 and a centre box of half-width 1/200.
- It kept 18 of 18 actual poses, so there is no wrong refutation.
- All 126 token inner bodies lie inside the actual tokens.
- The containment check has teeth: in mutation M1, rectangles grown by 1/20 escape in 43 cases.
- **V4 Diagnosis 3.5 (F* table, one-body window)**: UNVERIFIED. HEURISTIC float discovery, correctly labelled. One run reproduced (F*=-0.001169). Not load-bearing.
- **V5 Lemma XR (TEAM-A-R16-XR)**: SOUND. The author's proof is correct.
- Independent proof: the greedy ATC chord stacking gives top(J_j) >= E_j and bottom(J_j) <= S_{j-1}. So each rectangle lies inside its own token square, and every other square misses its interior.
- Confirmed on the actual packings: 252 of 252 rectangles lie inside their tokens.
- The converse holds, and the cover by two squares holds (aspect ratio 1.32058 < 2).
- Descriptive error only: the report says the rectangles reach at most 0.0315 beyond their anchors, but the exact maximum is 63/1000. Repair: Correct the report text to 'up to 63/1000 = 4-4s beyond the anchors' (for example (2,3)v = [V-1,4]).
- **V6 INNERWIT78 method obstruction and corollary**: SOUND. Exactly re-verified:
- the tilts lie in I_7 and I_8;
- the typing slacks are 0.1818 and 0.0545;
- both squares lie in [0,V]^2, and the T-T gap is 0.018;
- the gap to the H* boxes is 0.0079;
- both squares overlap XR rectangles.
The tilt-0 extreme poses that define H* are admissible, so H* bounds every Fix inner body. The container is [0,V]. The witness survives for all L in [4675/1000, V], which contains U.
- **V7 Exact inner-square side bounds**: SOUND. All values recomputed exactly:
- H* widths 1307/5000 and 10771/40000;
- anchor side 4913/20000;
- excess beyond the anchors 63/8000 and 63/4000;
- IB3: the erosions are empty;
- side^2 = 1/(1+sin Delta) exactly, with loss 3.3805e-3 and OCT loss 1.1544e-5;
- (d+gamma)^2 < 2.
I proved that the stated inner square is the largest by central symmetrisation.
- **V8 Lemma TE and TE1/TE2/TE4 point checks**: SOUND. The proof is correct for obstacles with nonempty interior. TE1 was replicated with independent code: the window is empty at both endpoints of I_8, TE2 is non-empty, and the M2 mutation opens the window. These are point statements. Repair: Add the hypothesis int(O_j) nonempty. Step 1 fails for degenerate obstacles, but the code uses only rectangles.
- **V9 Relation to ATC / ATC-CROSS / SHARED-ANGLE**: SOUND. XR is ATC(a) applied on the continuum of band lines. It adds no corner or sign information. ATC-CROSS is correctly cited as audit-pending.
- **V10 Gate fields and DEFER decision**: REPAIRABLE. All eight template fields are present, with deterministic stops. DEFER is correct: PLAN forbids an si12 run or a pilot restart, and XR adds nothing beyond ATC(a). So P1 (a master amendment) is required. This check meets P2. Repair: Three repairs:
(a) Add Lemma TY and the anchored induction (SL) to the Target dependencies.
(b) State that no same-model si12 feasible control exists.
(c) Name the success outcomes: either a conditional exclusion of I_7 x I_8 or an XR+PR-feasible pair reported as an obstruction.
- **V11 Nothing depends on unaudited FREE-SQUARE-Q4 without being labelled conditional**: SOUND. XR depends on ATC and C14-FOUND. TE is proved independently. INNERWIT78 depends on C14-FOUND. claim.json lists no Q4 dependency. The optional exact-rotation variant at I_14 is labelled conditional on B-010 and master admission.

## Report

REPORT: consumer-design-check. Team A run 20260924-16, non-author check of consumer-design (A-20260924-015 rev 3), queue revision 20 at origin/main 5b7ff74. The harness refused REPORT.md, so the report is REPORT.txt.

PROVENANCE
- Object: consumer-design/. All 31 entries in its SHA256SUMS verify. The directory is uncommitted, so these hashes are the pin.
- Master inputs, read with git show 5b7ff74:
  - ROTATION_ARCS.tex, TEAM_A_NEXT.md;
  - claims.json, EXPERIMENT_GATE.md, RESULT_REVIEW.md;
  - MASTER_LEMMAS.tex, ATC_ADMISSION.md.
- Consumer sources: atc-pilot RESULT.md and PROOF.txt, unchanged since c240329.
- The later worktree HEAD (264def41) was not used for any status.
- Checker: my own cdc_geom.py and cdc_check.py (Fraction arithmetic, no producer imports). The nine actual si20 16-square packings were read as data.
- For information only, I also ran the author's replay.sh (5 PASS lines) and one discovery run (F* = -0.001169, as reported).
  - That replay left a __pycache__ directory in the author's directory. I removed it, and the author's hashes still verify.

DEPENDENCY STATUS (claims.json at 5b7ff74)
- C14-FOUND, ATC, SHARED-ANGLE: accepted-master-audited.
- ATC-CROSS, ROTATION-ARC, SPATIAL-ELIM, FREE-SQUARE-Q4: master-proof-audit-pending.
- ATCBOX77 and the pilot lemmas OCT/TY/CH/SL/PR: not registered.
- The author's citations match all of these.

BOUNDS: unchanged, 461300/99853 < s_17 <= U. E1 is an actual packing (k = 7, outside C14) and is never excluded.

KEY FINDINGS
1. The literal inner-obstacle test is sound. I tried to make it wrongly refute a box around an actual packing and found no counterexample. The test used the 14 token inner bodies, the 28 XR rectangles, and the other T square's inner body over a box of tilt width 1/128 and centre half-width 1/200. It kept 18 of 18 actual free T poses (K3).
2. XR has a shorter independent proof: each XR rectangle lies inside its own token square in every packing of the class. This held for 252 of 252 rectangles on the actual packings.
3. Statement-level error: the report says the XR rectangles reach at most 0.0315 beyond their anchors. The exact maximum is 63/1000 = 4 - 4s. The code uses the correct rectangles, so no check is affected.
4. INNERWIT78 re-verified exactly. The witness stays feasible for every L in [4675/1000, V], an interval that contains U.
5. The exact inner-square bounds are confirmed. I also proved that the stated inner square is the largest possible.
6. I replicated TE1 and TE2, and the TE4 mutation, with independent code. These remain point statements.
7. Nothing load-bearing depends on FREE-SQUARE-Q4.

REPLAY: zsh replay.sh prints CDC CHECK PASS (54 PASS, 2 INFO, 0 FAIL, about 1 CPU-s).

RELEVANCE
- Validity stage: XR, TE and INNERWIT78 are now candidates with an internal non-author audit. They are not master-accepted.
- Exact gain against accepted scopes: none.
- Remaining gap:
  - si12 outside I_7^2, si138, C13, k >= 4;
  - no information on token centres, token corners or signs;
  - the B-010 audit of FREE-SQUARE-Q4.
- Proposed decision:
  - Accept the author's DEFER.
  - Register the three candidates after the repairs in V5 and V10.
  - Launch XR1B-78 only if master amends the pilot's reopening condition.
  - Do not apply Q4 to si12 before B-010 and master admission.
