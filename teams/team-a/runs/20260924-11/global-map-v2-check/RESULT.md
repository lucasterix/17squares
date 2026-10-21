<!-- Materialized by the Team A spawner from the worker's structured final output (wf_9e034189-c40). -->

# Result: global-map-v2-check (non-author)

Overall: **REPAIRABLE. Seven of the eight items are SOUND. The one defect (F1) is a mis-stated tau_(3) supremum bracket at L0: the correct bracket is (9.06, 9.07) deg, not (9.09, 9.10). It is not load-bearing and has an explicit repair. All load-bearing statements of GM-v2 are confirmed exactly: FC1-RANK gains beyond RANK in every class, the L*_k values, the consumer soundness, the controls, and U1/TP0/TP1 not being rejected whole.**

## Verdicts

- **V1 Statement 1 core: FC1-RANK removes the nonempty set R_k(L) beyond RANK and beyond all accepted/inherited predicates, for k=3..17 and L in (L0,V]**: SOUND. Recomputed exactly: L_RANK = 59430082/12541431 > V, and the supremum is not attained. The master control is rechecked for each k, with its class certified via sin tau > 1/64. The union check covers all 13 master-accepted IDs, plus the inherited results FC1, FF1, M1, SC1, TA1, TKPG and L1.
- **V2 Statement 1 shape brackets of R_k(L)**: REPAIRABLE. F1: at L0 the author gives the supremum of tau_(3) as the bracket (9.09, 9.10), using 2/(c-1/A1). That formula exceeds A1 when L < 3526/763, which is about 4.621232. The correct supremum there is 3/c, giving (9.06, 9.07) deg. The V brackets and the L0 brackets for tau_(1) and tau_(2) are reproduced exactly. Nothing downstream uses this bracket. Repair: Use sup w3 = min{2/(c-1/A1), max(A1, 3/c)}. Change the displayed L0 bracket to (9.06, 9.07) in GLOBAL_MAP_V2.md, gm_v2.json and REPORT.txt. Add the admissibility guard W3 <= A1.
- **V3 RDZB (60 orthants) / T12-RC comparison, L*_k values and gain ranges**: SOUND. Computed with an independent method: projection to (e1, e2, min(e3..ek)), then all 3^n escape corners with separated enclosures. All L*_k values match to 9 digits, as do the corners (e_k, t2, t3). k=3..6 lie in (L0, 4.6755), below U. k>=7 exceed V. T12 alone gives 4.708084410; RDZB_4 with T12 equals RDZB_4. Labelling round-2, ER6 and MOM as UNKNOWN is correct.
- **V4 Checker v2 consumer: sorts certified upper widths over all squares, rejects only on strict excess**: SOUND. Adversarial boxes B1-B3 make the naive label, sort-by-lower and lower-width consumers wrongly reject at V. The author's consumer (extracted by AST) never rejects in (L0, V] and matches my bound. Equality, multiplicity and permutation tests pass, and a box around the control is rejected whole.
- **V5 Controls: E1 at U, E1V at V, master profile control**: SOUND. E1 and E1V are class 7 with 2+S about 4.130070 < L0, so neither is rejected. The control is rejected for k=3..17.
- **V6 U1/TP0/TP1 exact evaluation**: SOUND. The whole-orthant thresholds are 2+1/sqrt2+2/w(9 deg) = 4.455170879 and 2+1/sqrt2+2/w(6 deg) = 4.526859611, both below L0. The corners lie in RANK, so no orthant is rejected whole; this confirms the master's expectation. The control lies inside each orthant, so each is trimmed.
- **V7 Accepted vs candidate layers separate**: SOUND. Section 1 contains no candidate terms. Section 2 is labelled as not accepted. claim.json lists no candidate dependencies. The MD is under 80 lines with no percentages, and GM-v1 is unchanged.
- **V8 Author checker replay (copy, information only)**: SOUND. PASS with 310 checks. gm_v2.json and stdout are byte-identical to the author's.

## Report

FULL REPORT. The harness refused both the REPORT.md and the REPORT.txt write for a subagent. REPORT.md in the directory is only a short pointer, so the spawner has to materialize the text below.

# Non-author check of GM-v2 (TEAM-A-R11-GMV2): worker global-map-v2-check, run 20260924-11

## Claim details
- **Object:** candidate TEAM-A-R11-GMV2 (author: worker global-map-v2).
- **Audited file hashes (sha256, first 8 hex):**
  - GLOBAL_MAP_V2.md 75d351b4
  - gm_check_v2.py 5e975474
  - gm_v2.json 23119615
  - REPORT.txt db7b6586
  - claim.json f0eeccc0
- **Pinned inputs:**
  - fc5bfa7: FC1_RANK.tex, check_rank.py, master REPORT.md
  - 833d690: registry and RESULT_REVIEW
  - d17ef22: zb-spec, which is byte-identical to the fc5bfa7 copy spec_ZB.json
  - 49d4f23: E1V
  - E1: archive candidate_data.json
  - GM-v1: its hashes equal the master-pinned copies
- **Status:** independently audited candidate. One defect was found (F1). It is REPAIRABLE and not load-bearing.
- **Domain:**
  - Closed unit squares with disjoint interiors; boundary contact is allowed.
  - L lies in (L0, V], with L0 = 461300/99853 and V = 11689/2500.
  - Tilts lie in [0, 45] deg. eps = 1/64 rad. k = #{tau > eps}; a tilt equal to eps counts as near-axis.
  - The orthants D_k(e) are closed.
  - RANK = {w_(1) > 2289/2000, w_(2) > 5479/5000, w_(3) > 21/20}, all strict. These are CM9, H16-R3 and H16W105; I checked this against the registry text.
- **Dependencies:**
  - FC1-RANK (accepted).
  - Accepted scope predicates only: CM9, H16-R3, H16W105, F15, EXT461, C14-SI20-FULL.
  - Compared only, never used: RDZB, T12-RC.
  - Not used: RP3/RP4, MP6/MP7, WP147, RC1, the admission prototype, STRUCT, RP4O1, the fifteen-core closure.

## Verdicts
| Item | Verdict |
|---|---|
| V1. Statement 1 core | SOUND |
| V2. Statement 1 shape brackets | REPAIRABLE (F1) |
| V3. RDZB / T12-RC comparison | SOUND |
| V4. Checker v2 consumer | SOUND |
| V5. E1 / E1V / profile controls | SOUND |
| V6. U1 / TP0 / TP1 evaluation | SOUND |
| V7. Accepted vs candidate layers kept separate | SOUND |
| V8. Author replay | SOUND |

## Derivations (own exact code)
**V1.**
- On RANK the supremum of S is 1/A1 + 1/A2 + 1/A3 and it is not attained. L_RANK = 59430082/12541431 > V.
- So R_k(L) is nonempty exactly when L < L_RANK, for every k = 3..17. The witness is the master control (half-angles 7/80, 13/250, 27/1000, then k-3 tails of 1/100).
  - Its class is certified by tau >= sin tau > 1/64.
  - Its top three widths are the global top three.
  - 2 + S = 2558551085245749/541630288317671 > V.
- Union comparison: I went through all 13 master-accepted IDs at 833d690. The only profile predicates are CM9, H16-R3, H16W105 and F15.
- The inherited-audited results do not remove the control either:
  - FC1 is implied by FC1-RANK, and for the control 2 + 3/w_(1) < V.
  - FF1 needs every tilt <= 8.03 deg, and the control's largest tilt exceeds 8.03 deg.
  - M1 needs only k >= 2. SC1, TA1 and TKPG concern k <= 2. L1 is below L0.
- k = 0, 1, 2 are empty.

**V2 (F1).** The upper-end brackets are reproduced:

| Tilt | At V | At L0 |
|---|---|---|
| tau_(1) | (15.72, 15.73) | (24.51, 24.52) |
| tau_(2) | (10.15, 10.16) | (13.01, 13.02) |
| tau_(3) | (6.70, 6.71) | author (9.09, 9.10); correct (9.06, 9.07) |

- For tau_(3) the author uses sup w3 = 2/(c - 1/A1) with c = L - 2. That formula is admissible only when it is <= A1, i.e. only for L >= 2 + 3/A1 = 3526/763 (about 4.621232).
- For L in (L0, 3526/763), the constraint w1 >= w2 >= w3 > A1 gives S <= 3/w3, so sup w3 = 3/c.
- Where the error appears: GLOBAL_MAP_V2.md section 1 ("9.10"), gm_v2.json reach_box.L0.t3, and REPORT.txt. 9.10 is still a valid upper bound, but it is not the certified bracket it is labelled as.
- Repair: sup w3 = min{2/(c - 1/A1), max(A1, 3/c)}. Also add the guard W3 <= A1 next to the author's existing checks.

**V3.** My method is independent of the author's.
- Restrict the 60 orthants to class k:
  - a 1/64 rad tail with n entries meets exactly k <= n;
  - degree tails are extended;
  - all generator entries are >= 1 deg.
- Project each generator to (e1, e2, min(e3..ek)). This is exact for escape: set tau_(4..k) = tau_(3).
- Keep the maximal generators, enumerate all 3^n escape corners, and check that the enclosures separate.
- L* values:
  - k = 3..6: 4.638980975, 4.651684617, 4.665804203, 4.673429655. All lie in (L0, 4.6755), below U.
  - k = 7: 4.689890626. k = 8: 4.710488330. k = 9..17: 4.722964141. All exceed V.
- The corners are (e_k, t_{5479/5000}, t_{21/20}) with e_k = 21, 19, 17, 16, 14, 47/4, 21/2.
- T12-RC alone gives 4.708084410. RDZB_4 together with T12 gives the same value as RDZB_4.
- My maximal-generator counts are smaller than the author's, because I prune after projecting. The L* values are identical.
- Round-2 merge, ER6 and MOM: UNKNOWN is correct.

**V4.** The author's fc1_rank_bound, extracted by AST, sorts the UPPER widths of all squares with multiplicity and rejects only on strict excess. Adversarial degree boxes:

| Box | Correct bound (author = mine) | Naive label / sort-by-lower / lower-width bounds |
|---|---|---|
| B1 | 4.6059 | 4.8108 / 4.8108 / 4.8545 |
| B2 | 4.4703 | 4.7296 / 4.7296 / 4.7335 |
| B3 | 4.6031 | 4.7106 / 4.7106 / 4.7296 |

- In B1–B3 all three naive consumers wrongly reject at V. The author's consumer never rejects anywhere in (L0, V].
- Equality: an exact 2 + S = V passes, and V - 10^-30 is rejected.
- Multiplicity is counted, and the bound is invariant under permutation.
- A 1/1000-deg box around the control is rejected whole.
- I re-derived the order-statistic lemma.

**V5.** E1 and E1V are class 7 with 2 + S about 4.130070, below L0, so neither is rejected. The control is rejected for k = 3..17.

**V6.** The minimum of 2 + S over each orthant is at the corner (45, e, e), and that corner lies in RANK.
- U1: 4.455170879.
- TP0 and TP1: 4.526859611.
- All are below L0, so none is rejected whole at any L in (L0, V]. The master's expectation is CONFIRMED.
- The master control lies inside U1 (k = 3), TP0 (k = 3) and TP1 (k = 5), so a part of each is removed.

**V7.** Section 1 has no candidate text. Section 2 is labelled as not accepted. claim.json has no candidate dependencies. The MD has 79 lines and no percentages. GM-v1 is unchanged.

**V8.** The author's checker was run on a copy with a one-line output-path diff. Result: PASS, 310 checks, with gm_v2.json and stdout byte-identical. This is information only.

## Reproduction
- Command: `/opt/homebrew/bin/python3 teams/team-a/runs/20260924-11/global-map-v2-check/gmv2_audit.py` (about 80 s).
- Expected output: 23924 checks, the F1 line, and `GMV2-AUDIT DONE`.
- Arithmetic:
  - pi from Euler's formula 4(atan(1/2) + atan(1/3)).
  - Taylor series with Lagrange remainder, rounded outward.
  - An undecided comparison aborts the run.

## Remaining gap
- For every k >= 3: K_k ∩ RANK ∩ {S <= L-2}. For k = 3, also minus const si20.
- K_7 below U. E1 is never excluded.
- U1, TP0 and TP1 are trimmed but not closed.
- Bounds: 461300/99853 < s_17 <= U. G and OPT are unresolved.

## Relevance
- **Validity:** independently audited candidate, with one REPAIRABLE display error. It is not master accepted.
- **Gain versus accepted scopes:** confirmed in every class k = 3..17 at every L. Category: verification (Absicherung) of the P0 map.
- **Gain versus candidates:** on the whole range for k >= 7; for k = 3..6 only below L*_k < U.
- **Decision:** fix F1, then admit the layer as bookkeeping and use the consumer as the P2 precheck. No new campaign.
