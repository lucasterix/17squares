<!-- Materialized by the Team A spawner from the worker's structured final output (wf_9e034189-c40). -->

# Result: global-map-v2

Status: **partial**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** audited by a non-author (global-map-v2-check). 7 of 8 items are SOUND. One non-load-bearing bracket is mis-stated (F1; see ERRATA.md). The checker replay is byte-identical.
- **Exact gain against the ACCEPTED scopes:** FC1-RANK itself is master-accepted. GM-v2 proves exactly that for every k = 3..17 and every L in (L0, V], it removes a nonempty profile set R_k(L), beyond RANK and all other accepted profile predicates. It does NOT close any class. It does not reject U1, TP0 or TP1 as whole orthants (their thresholds lie below L0). It does not reject E1 or E1V (2 + S ~ 4.1301 < L0).
- **Against candidates:** beyond RDZB + T12-RC over the whole L range only for k >= 7 (this includes the E1 class, but not E1 itself). For k = 3..6 the gain holds only below L*_k < U.
- **Proposed contribution category (conditional):** verification/bookkeeping plus a cheap sound consumer (a P0/P2 proof ingredient). No bound change.
- **Remaining gap:** K_7 below U (minus R_7(L)); U1, TP0 and TP1 are trimmed but not closed; all classes remain open.
- **Proposed decision:** reuse the sorted-upper-width consumer as a precheck in existing P2 candidates. No further map work.

## Report

FULL REPORT (REPORT.txt; the harness refused a REPORT.md write).

# GM-v2: FC1-RANK added to the global map (worker global-map-v2, run 20260924-11)

## Claim details
- Claim ID and family: TEAM-A-R11-GMV2. This is map bookkeeping plus an exact scope comparison, for the P0 map and the P2 precheck.
- Producer and base: worker global-map-v2, worktree codex/team-a.
- Pinned inputs:
  - fc5bfa7: master package research/master/watchdog-review-20260924-03/
  - 833d690: registry and RESULT_REVIEW.md
  - d17ef22: RDZB zb-spec
  - 49d4f23: E1V
  - GM-v1 files: sha256 re-verified, unchanged.
- Status: candidate. The comparisons are COMPUTED_RIGOROUS and come with short proofs. Only the author's checker exists; there is no non-author audit.
- Domain: A = {(L,P) : L0 = 461300/99853 < L <= V = 11689/2500, P admissible}. Admissible means closed unit squares with disjoint interiors; boundary contact is allowed.
  - Unsigned tilts lie in [0,45] deg, eps = 1/64 rad, and k = #{tau_i > eps}. A tilt equal to eps counts as near-axis.
  - Profiles are sorted tilt vectors. The orthants D_k(e) are closed (tau_(i) <= e_i).
- Dependencies:
  - Used: FC1-RANK (master accepted). CM9, H16-R3, H16W105, F15, EXT461 and C14-SI20-FULL (all accepted) are used only as scope predicates.
  - Compared but never used: RDZB, T12-RC.
  - Not used: RP3/RP4, MP6/MP7, WP147, RC1, the admission prototype, TEAM-A-R01-STRUCT, RP4O1, the fifteen-core closure.

## Deliverables
- GLOBAL_MAP_V2.md (79 lines)
- gm_check_v2.py (new file; gm_check.py is untouched)
- gm_v2.json (deterministic)
- gm_check_v2.out
- claim.json
- REPORT.txt

## Statements
1. [PROVED from FC1-RANK] Take any k = 3..17 and any L in (L0, V]. Let S = 1/w_(1)+1/w_(2)+1/w_(3), sorted over ALL squares, and R_k(L) = K_k n RANK n {S > L-2}. Then R_k(L) is a nonempty set of profiles. FC1-RANK removes it, and none of the accepted profile predicates (CM9, H16-R3, H16W105, F15, EXT461) does.
   - Proof: over RANK, the supremum of S is 2000/2289 + 5000/5479 + 20/21 and it is not attained. So R_k(L) is nonempty exactly when L < L_RANK = 59430082/12541431 (about 4.7387), which is > V.
   - Exact witness: the master control, with half-angles 7/80, 13/250, 27/1000, then k-3 tails of 1/100 and zeros. Its value is 2558551085245749/541630288317671 > V.
   - C14-SI20-FULL is a hole-orbit predicate on K_3. FC1-RANK does not depend on the orbit.
   - For k = 0, 1, 2 nothing is new; those classes are already empty.
   - Shape of R_k(V): tau_(1) < 15.73, tau_(2) < 10.16 and tau_(3) < 6.71 deg. These are certified 1/100-degree brackets of the suprema. As L goes down to L0 they grow to 24.52, 13.02 and 9.10.
2. [COMPUTED_RIGOROUS] Comparison with candidate RDZB (60 orthants). FC1-RANK removes profiles outside RDZB_k exactly when L < L*_k = 2 + 1/w(e_k deg) + 5000/5479 + 20/21.

   | k | e_k (deg) | L*_k (about) | gain outside RDZB_k |
   |---|---|---|---|
   | 3 | 21 | 4.638981 | only for L < L*_k |
   | 4 | 19 | 4.651685 | only for L < L*_k |
   | 5 | 17 | 4.665804 | only for L < L*_k |
   | 6 | 16 | 4.673430 | only for L < L*_k |
   | 7 | 14 | 4.689891 | all of (L0, V] |
   | 8 | 47/4 | 4.710488 | all of (L0, V] |
   | 9..17 | 21/2 | 4.722964 | all of (L0, V] |

   - For k = 3..6: L0 < L*_k < 4.6755 < U. For k >= 7: L*_k > V.
   - T12-RC alone (k = 4): L* is about 4.708084 > V. RDZB_4 together with T12-RC gives the same value as L*_4.
   - Round-2 merge, ER6 and MOM are not profile predicates, so subsumption is UNKNOWN.
3. [COMPUTED_RIGOROUS] The hard profiles U1 = (45; 9^16), TP0 = (45,6,6; eps^14) and TP1 = (45; 6^4; eps^12).
   - FC1-RANK rejects a whole orthant exactly when L < 2 + 1/sqrt2 + 2/w(e):

     | profile | e | threshold (about) |
     |---|---|---|
     | U1 | 9 deg | 4.455171 |
     | TP0 | 6 deg | 4.526860 |
     | TP1 | 6 deg | 4.526860 |

   - All three thresholds are below L0, so no whole orthant is rejected at any L in (L0, V]. This CONFIRMS the master's expectation.
   - Each orthant still loses a nonempty part at every such L. The master control point lies in U1 and TP0 (k = 3) and in TP1 (k = 5).

## Proof of Statement 2
- **Projection.** Every generator entry is >= 9 deg. Ranks 4..k are free up to tau_(3) and coverage is monotone. So a triple (t1,t2,t3) extends to an uncovered class-k profile exactly when it is uncovered by g = (e_1, e_2, min(e_3..e_k)).
- **Corners.** Take an uncovered sorted t in RANK. For each g, pick an index i(g) with t_i(g) > g_i(g).
  - The corner is the componentwise maximum of the RANK floors and the chosen g-values, then sorted.
  - The corner is <= t componentwise, with a strict third entry, so S(t) < S(corner).
  - Points corner + delta are uncovered, sorted and in RANK, and their S tends to S(corner). So the supremum is the maximum over a finite corner set.
  - Removal is strict (S > L-2), so there is a gain exactly when L < L*_k.
- **Checker.** It enumerates all corners. It decides every width comparison with separated rigorous enclosures (Machin pi, alternating Taylor series, w increasing on [0,45] deg). It aborts on any undecided comparison.
- **Witnesses.** Exact rational witnesses reach every L*_k to within 10^-6. They lie in K_k and RANK and outside RDZB_k.

## Reproduction
- Command, from the worktree root: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-11/global-map-v2/gm_check_v2.py
- Output: "checks passed: 310", then "GM-CHECK-V2 PASS". The run takes about 10 s.
- It rewrites gm_v2.json with identical bytes (sha256 231196154b5600b5...).
- Floats are used only to guess grid points, which are then verified exactly, and in lines tagged as display.

## Adversarial checks
- **E1 and E1V:** E1 at U and E1V at V both pass; their FC1-RANK value is about 4.1301 < L0.
- **Master control:** rejected for every k = 3..17. A box of half-width 10^-6 in half-angle around it is rejected as a whole, using the sorted upper width bounds.
- **Label trap:** three labelled squares of width 106/100 plus one square of width 13/10.
  - Selecting by label gives 2 + 300/106 > V, a wrong rejection.
  - The global sort gives a bound below V, a correct pass.
- **Order-statistic lemma:** it is proved in FC1_RANK.tex. Here there is only a labelled 2000-sample sanity test of the implementation.
- **Labelled ranks:** in K_3 the three exceptional squares are provably ranks 1..3. For k >= 4 the consumer never assumes labelled ranks.
- **Vulnerable points:** the RDZB class reduction (re-derived; it matches GM-v1 for every k), the closed-orthant convention, and the lack of an independent kernel.

## Coverage and gap
- The new accepted remainder in class k at L is K_k n RANK n {S <= L-2}. For k = 3, the C14[const si20] configurations are also removed.
- Still open:
  - K_7 below U, excluding R_7(L). E1 is never excluded.
  - U1, TP0 and TP1: trimmed, not closed.
  - For k = 3..6, the profiles outside RDZB that FC1-RANK does not remove.
- No class is closed, and the bounds do not change: 461300/99853 < s_17 <= U.

## Relevance
- **Validity stage:** FC1-RANK is master accepted. This GM-v2 layer is a reported candidate checked only by its author.
- **Gain vs accepted results:** a nonempty set of profiles in every class k = 3..17 at every L in (L0, V]. This is a proof ingredient for P0/P2, not a new bound on s_17.
- **Gain vs candidates:** beyond RDZB together with T12-RC on the whole L range only for k >= 7, which includes the E1 class. For k = 3..6 the gain is only for L < L*_k, all below U.
- **Remaining gap:** as in the previous section. G is unresolved, and E1 is not assumed optimal.
- **Proposed decision:**
  - Admit the layer after a non-author replay of the checker.
  - Use the sorted-upper-width consumer as a cheap precheck in existing P2 candidates, mainly for k >= 7.
  - No new tiling campaign on this basis.
