<!-- Materialized by the Team A spawner from the worker's structured final output (wf_8aad1c6b-831). -->

# Result: c13-t14

Status: **partial**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** independently audited candidate. `xaudit-c13-t14` is SOUND on all four statements. Its own independent certifier (xc_cert.py, bytes pinned to 642e0dc) closed all 8 roots of [9/10,27/2]^4 with 0 leaves in 1,466,316 nodes, including the three reused base roots. Its own ledger passes, with negative controls. Minor objections X1-X3 are repaired or resolved.
- **Exact gain against the ACCEPTED scopes:** candidate only. **T(27/2)-RC:** no admissible packing at L <= V has exactly four unsigned tilts > 1/64 rad with all four <= 13.5 deg, for every hole pattern.
  - The new coverage over the earlier candidate T12-RC is {k = 4, 12 < tau_1 <= 13.5 deg}. It rests on the core lemma only.
  - It is not accepted. In GM-v2 terms it lies in K_4 and is compared with the candidate RDZB_4 generators. The accepted rank predicates do not cover it.
- **Target not reached:** 14 deg (roots 3, 5, 6 of [9/10,14]^4 are open; estimated 9-12 CPU-h).
- **Beyond 14 deg:** growth is about x4.5 per degree (about 1e9 nodes at 17 deg), so a new mechanism is needed. PIN' fails beyond 17.45 deg.
- **Coordination:** Team B's TLS targets C13 above 14 deg. The seam between the two is now [13.5, 14] deg (Team A's T14 roots are open there).
- **Proposed contribution category (conditional):** a partial theorem (Teilbeweis) on a restricted class (k = 4, max tilt <= 13.5 deg). Candidate; master review pending.
- **Proposed decision:** hand it to the master. Do NOT automatically resume to 14 deg, because the gate has no new mathematical information. Reopen only with a stronger exact test, or with master-assigned coordination with TLS for the seam [13.5, 14].

## Report

c13-t14 -- extension of T12-RC: exactly four tilts > 1/64 rad, max tilt in (12, theta*]
(The harness refused REPORT.md, so REPORT.txt takes its place. The proofs are in T14RC.txt. Plain text only: no TeX engine or Lean was available, so nothing was compiled.)

RESULT IN BRIEF
- **Theorem T(27/2)-RC** [COMPUTED_RIGOROUS; candidate TEAM-A-R05-C13-T14RC; theta* = 27/2 = 13.5 deg]: no admissible packing at L <= V = 11689/2500 has exactly four unsigned tilts > 1/64 rad with all four <= 13.5 deg. This holds for every hole pattern.
  - New coverage over T12-RC: {R-C, 12 < t1 <= 13.5}.
  - The target of 14 deg was NOT reached.
- **Certificate:** the symmetric box [9/10,27/2]^4. All 8 roots are closed with 0 leaves, and `t14_ledger.py ledger_T135_min.json` prints LEDGER PASS.
  - Roots 3, 5, 6 are my own shards: 3,642,964 nodes.
  - Roots 4, 7 are reused from my own closed roots 4, 7 of [9/10,14]^4: 669,667 nodes.
  - Roots 0, 1, 2 are reused from the committed base roots of [9/10,14]^4: 1,841,746 nodes.
  - Total: 6,154,377 nodes in 256 shard files.
- **First step, kept as a second decomposition:** T13-RC via the rank-labelled slab [12,13] x [9/10,13]^3. It has 48 roots: 34 are my own shards (4,984,229 nodes) and 14 are reused. `ledger_T13_reuse.json` prints LEDGER PASS.
- **Task 1 answer (measured): the ranked region is NOT cheaper.**
  - The rank-order test cannot act near the diagonal t1 = t2 = t3 = t4, where the search is hardest.
  - So each of the 6 ranked roots of a sign pattern re-explores that region. For pattern (-,-,+) this cost 359k-480k nodes per ranked root on [12,13].
  - The symmetric box is cheaper. My initial volume heuristic was wrong; the correction is recorded in T14RC.txt Section 1.

HEADER
- **Claim ID / family:** TEAM-A-R05-C13-T14RC (candidate, `claim_c13_t14rc.json`); family A-13, regime R-C.
- **Producer and base:** Team A worker c13-t14, run 20260924-06 (queue revision 10, task A-20260923-007 rev 4). No commit by this worker. Base, read only:
  - `teams/team-a/runs/20260923-03/c13-residual-2` at 642e0dc (T12-RC);
  - its non-author audit `teams/team-a/runs/20260923-04/xaudit-c13-residual-2` (all SOUND).
- **Domain:**
  - Admissible packings of seventeen closed unit squares in [0,L]^2 with L <= V.
  - Interiors disjoint; boundary contact allowed.
  - R-C: exactly four unsigned tilts > 1/64 rad (the T squares). The other thirteen have tilt <= 1/64 rad and carry open cores of side s = 3937/4000.
  - Chords are open. Generic phases avoid the finitely many core endpoints.
- **Dependencies:**
  - The core lemma only (inherited-audited), through the base lemmas R2M-SOUND, P3, FREE, PIN' (to 17 deg), container, SIDE, FOLD-SUM, HM and SYMMETRY (base Sections 1-5, audited SOUND).
  - New lemmas here: RANK-NORM and ROOT-REUSE.
  - Reused data: the committed base shards of the symmetric roots 0, 1, 2 of [9/10,14]^4.
- **Not used:** the T12-RC certificate (only re-checked), CM9, WP147, F15, RC1, H16-R3, RP3/RP4, MP6/MP7, C13-TOK, C13-AREA-RC, C14-*, RD-EXT, ZB, SI20, EXT461, S1/S2/W+, and any rank-cut adapter.

PROOF (T14RC.txt)
- **RANK-NORM.** Take an R-C packing with all tilts <= theta <= 17.
  - Every T tilt exceeds 9/10 deg, because a nonempty free set forces s w(t) >= 1.
  - After one of the 8 symmetries of [0,V]^2, a chosen square sits at corner (d,d) with sign +1. The chosen square is rank 1 for a ranked box, or the square whose free set contains (d,d) for a symmetric box. The swap fixes (d,d) and reverses all signs.
  - The packing then lies in some root of the box, with initial e-boxes R = r_max w_max taken from the upper end of each interval.
- **ROOT-REUSE.** Let r be a closed symmetric root of [a,b]^4.
  - A ranked root of a box inside [a,b]^4 whose corner-sign pattern equals that of r is covered by r.
  - Root r of any symmetric sub-box [a',b']^4 is also covered by r.
  - Both hold because the tilt intervals and the e-boxes are contained.
- **Certifier.** The base code is unchanged (sha256 matches pf/FROZEN_SHA256_T12/T14 and `git show 642e0dc`). Run: p3fold_ck.py with minexp 9, tmin 1/16000, adaptive splitting, and 900 s checkpoints.
  - Every refutation is exact: option invalid, rank order, P3, FOLD-HM with site tuples, container, and distinct sites.
  - Validity above 12.4 deg:
    - sites -1..3 are filtered by the container;
    - the LB-REACH margin is sqrt2(h+R+r) <= 0.7116 < s at 17 deg (t14_facts.py);
    - canonical indices lie in {0,1}, so xaudit objection O1 stays unreachable;
    - the code asserts that every tilt is <= 17 deg.

REPRODUCTION (from `teams/team-a/runs/20260924-06/c13-t14`, with /opt/homebrew/bin/python3)
- **`t14_ledger.py ledger_T135_min.json`** prints LEDGER PASS. It checks:
  - the code pins;
  - the T12 component, re-checked;
  - the closure recursion of every shard file (box, root, path, parameters, hashes, 0 leaves);
  - the reuse conditions;
  - an exact cover of S(27/2).
- **`t14_ledger.py ledger_T13_reuse.json`** prints LEDGER PASS. Without reuse it FAILS on exactly the 14 reused roots (`ledger_T13_noreuse.out`), as expected.
- **Other checks, each printing PASS:** controls_t14.py, t14_facts.py, cert/core_check.py, cert/pin_check.py, and `cert/selftest_pf.py 31 40`.
- **determinism_check.py:** 6 base and 3 own PASS shards re-run with identical results (DETERMINISM PASS). This is a spot check, not a recomputation.
- **Full re-run:** the commands are in `claim_c13_t14rc.json` (about 5 h CPU for theta* = 27/2). Checkpoint splits depend on timing; the ledger verifies whatever closed tree results.
- **Ledger negative tests** (`controls/out/ledger_negative_tests.log`), each correctly FAILS:
  - theta = 14 with the 27/2 box fails the cover check;
  - one tampered shard fails;
  - removing the reuse key fails.
- **Orphans:** `cert/pf/orphans/` holds 14 root-6 shards orphaned by overlapping drivers (see NOTE.txt). They are outside the certificate tree and not needed.

ADVERSARIAL CHECKS
- **E1 and Team B's exact packing at V:** each has 7 tilts > 1/64 rad (all 7 also > 17 deg). Neither is R-C, and neither is excluded (controls_t14.py, exact).
- **Non-vacuity** (a mutant with budget 3 raised to 4, never used in a certificate):
  - [12.9,13]^4 root 6: the original closes in 13,649 nodes; the mutant is still OPEN at the 60,000-node cap.
  - [13.4,13.5]^4 root 6: the original closes in 19,613 nodes; the mutant is still OPEN at the cap.
- The non-author adversary is a separate worker.

COVERAGE GAINED AND EXACT REMAINING GAP
- **Gained (candidate):** R-C with 12 < t1 <= 13.5 deg is empty at L <= V, for every hole pattern.
- **Remaining for 14 deg:**
  - Roots 3, 5, 6 of [9/10,14]^4 are open; roots 0, 1, 2, 4, 7 are closed.
  - Measured growth: from T12 to 13.5 deg, x8.7 to x10.1; from T12 to 14 deg, x19 to x25.
  - Estimate (HEURISTIC): 7.7M-9.1M nodes, 9-12 h CPU.
  - Resume with `cert/pf/manifest_T14s_rest.json`.
- **Beyond 14 deg:** growth is about x4.5-4.7 per degree, about 1e9 nodes at 17 deg. That needs a stronger exact test or a new mechanism. The code is capped at 17 deg, and PIN' fails beyond 17.45 deg.
- **Also open:** the HOME class, other count regimes, G and Lean.

ADVERSARY SHOULD ATTACK (T14RC.txt Section 6)
1. RANK-NORM: the normalisation, t4 > 9/10, and the initial e-boxes.
2. ROOT-REUSE: the containments, and the corner-sign pattern map in t14_ledger.py checked against p3fold_ck.roots.
3. The ledger: the recursion, the hash and parameter checks, the reuse conditions, the coverage, and the orphans.
4. The certifier above 12.4 deg.
5. The reused base roots 0, 1, 2: here they were only spot re-run.

## Exact statements

- **T(27/2)-RC** [COMPUTED_RIGOROUS] (R-C (exactly four tilts > 1/64 rad; the other thirteen <= 1/64 rad) at L <= V; all four T tilts <= 13.5 deg; open chords; generic phases defined in base Section 1): No admissible packing of seventeen closed unit squares in [0,L]^2 with L <= V = 11689/2500 (interiors pairwise disjoint, boundary contact allowed) has exactly four unsigned tilts > 1/64 rad with all four of these tilts <= 27/2 = 13.5 deg. No hole pattern is assumed. New over T12-RC: {R-C, 12 < t1 <= 13.5}.
  Replay: cd teams/team-a/runs/20260924-06/c13-t14 && /opt/homebrew/bin/python3 t14_ledger.py ledger_T135_min.json   # LEDGER PASS
- **T13-RC (second decomposition)** [COMPUTED_RIGOROUS] (R-C at L <= V, all four T tilts <= 13 deg): Same statement with 13 deg in place of 13.5; the band 12 <= t1 <= 13 is certified by the rank-labelled slab [12,13] x [9/10,13]^3 (48 roots: 34 own shards with 4,984,229 nodes and 0 leaves, 14 covered by ROOT-REUSE); t1 <= 12 by the re-checked T12 box.
  Replay: cd teams/team-a/runs/20260924-06/c13-t14 && /opt/homebrew/bin/python3 t14_ledger.py ledger_T13_reuse.json   # LEDGER PASS
- **RANK-NORM** [PROVED] (R-C, tilts <= 17 deg): For theta <= 17, every R-C packing at L <= V with all T tilts <= theta has t4 > 9/10 deg and, after a symmetry of [0,V]^2, lies in one of the 48 roots of any rank-labelled box, or one of the 8 roots of any symmetric box, containing its tilt tuple. The initial e-boxes are R = r_max w_max, taken from the upper end of each interval.
  Replay: -
- **ROOT-REUSE** [PROVED] (p3fold_ck certificates; 9/10 <= a < b <= 17): A closed symmetric root r of [a,b]^4 closes (i) every ranked root with the same corner-sign pattern of any rank-labelled box inside [a,b]^4, and (ii) root r of any symmetric box [a',b']^4 inside [a,b]^4.
  Replay: -
- **Task-1 cost comparison** [COMPUTED] (measurement on the certificates above): The ranked slab is not cheaper than the symmetric box. On [12,13], each ranked root of sign pattern 6 cost 359k-480k nodes, and the uncovered patterns 3-7 cost 4.8M nodes in total. The symmetric [9/10,27/2]^4 roots 3, 5, 6 cost 3.64M nodes in total. Rank pruning cannot act near the diagonal.
  Replay: -
- **T14-remaining-cost** [HEURISTIC] (extrapolation from measured T12, 13.5 and 14 root costs): theta = 14 needs roots 3,5,6 of [9/10,14]^4 (roots 0,1,2,4,7 closed): estimated 7.7-9.1M nodes (9-12 h CPU); beyond 14 the cost grows about x4.5-4.7 per degree (about 1e9 nodes at 17 deg).
  Replay: -

## Remaining gap

- **theta = 14 not reached:** roots 3, 5, 6 of [9/10,14]^4 are open (estimated 7.7-9.1M nodes, 9-12 h CPU; resume with `cert/pf/manifest_T14s_rest.json`).
- **Cost beyond 14 deg:**
  - 14 < t1 <= 17 needs about x4.5 more work per degree (about 1e9 nodes at 17 deg), so it needs a stronger exact test or a new mechanism.
  - The code is capped at 17 deg, and PIN' fails beyond 17.45 deg.
- **Reused base shards:** roots 0, 1, 2 of [9/10,14]^4 were checked by ledger recursion, hashes and 6 spot re-runs, not recomputed.
- **Also open:** the HOME class, other count regimes, G, and Lean.
- **Audit:** the candidate awaits its non-author audit.
