<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_2667ff48-83f). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — wp147-analytic

## Summary

wp147-analytic: cross-team ANALYTIC audit of WP147 (s_17 >= 147/32)
Note: the harness refused the REPORT.md write. The full report is in REPORT.txt and in this summary. The REPORT.md on disk is an interim checkpoint-1 file; this text supersedes it.

HEADER
- Claim: WP147 (Team B, weighted unavoidable points). Queue A-20260923-005 rev 1.
- Scope: AUDIT_PROMPT items 1-5 and 7, plus brief item 6 (the article). Audit item 6 (the independent checker and replay) belongs to wp147-kernel/shards/merge.
- Own candidate: TEAM-A-R02-WP147A (claim.json).
- Producer: Team B WIP 58f2fd1b8b5d8e044d74ae3ad415a4964d6f5e4c (wpoint), frozen at master 04b96a7 under research/master/wp-review-20260923/. Auditor: Team A, non-author.
- Status:
  - Items 1-4 are SOUND. Item 3 needs a presentation repair.
  - Item 5: the mathematics is SOUND. The frozen implementation is REPAIRABLE: the unconditional proposition is false, a restricted proposition is PROVED, and the recorded default run is not affected.
  - The actual certificate is UNVERIFIED here and waits for the replay pipeline.
  - Resolving WP-1 against a pinned repaired commit is BLOCKED until Team B's handoff (B-20260923-003). It is not fabricated here.
- Domain: every admissible 17-square packing in [0,L]^2. Rotations are unrestricted, boundary contact is allowed, interiors are disjoint. The weight argument uses closed squares. L' = 147/32.
- Pinned sha256. Each equals PROVENANCE.json and the 58f2fd1 blob:
  - wp_verify.py: 30cd14c96c2ead20792467c635f6ed8ef86f6ecc28cc791c9f848c432b3f6836
  - WP_THEOREM.tex: 2c37e05aa953d35b7e230845887c24069e986cb7999d19e071e9abf738a860b0
  - WP_L1176_256.txt: b91dc884d03bf37afb95693596fb163094d0dccad32d2d43f41054e9125d588f
- Dependencies: none. FC1, RP3/RP4, MP6/MP7, CM9, R01-STRUCT, RP4O1 and the fifteen-core closure are not used. The only conditional premise is the master's execution record default_replay.json. It is named wherever it is used.

VERDICTS
- Mathematical implication (items 1, 2): SOUND.
- Continuum algorithm (items 3, 4, traversal): SOUND. The written proof is REPAIRABLE; the repair is supplied.
- Frozen implementation (item 5, WP-1): REPAIRABLE. It has 9 exact false or meaningless acceptances. A restricted correctness proposition is PROVED. The recorded run is unaffected.
- Actual 147/32 certificate: UNVERIFIED here. Its integer layer was checked independently. The theorem is CONDITIONAL on the execution record.
- WP-1 against a pinned repaired commit: BLOCKED (B-20260923-003).
- Article: incomplete (gaps listed below).

PROOFS (full text in WP147_ANALYTIC_AUDIT.tex)

Item 1: weight implication. PROVED.
- If s_17 < L', the infimum gives a packing at some L < L'.
- Dilate by lambda = L'/L > 1. Because dilation is a homeomorphism, the dilated squares have disjoint interiors.
- Q lies inside int(lambda Q). So the concentric closed unit squares lie in pairwise disjoint open sets. They are therefore disjoint and contained in [0,L']^2.
- No point is counted twice, so the total weight is at least 17*W0. This contradicts (b).
- The conclusion is s_17 >= L', not that no packing exists at L'. The argument needs W0 >= 1 and n >= 1.

Item 2: D4 reduction. PROVED.
- G = <x -> L'-x, swap> has order 8.
- For g = Ax + b in G: g S(c,theta) = S(g(c), det(A) theta). This follows from AQ = Q and A R A^-1 = R(det A theta). All 8 cases are proved exactly.
- Invariance under the two generators implies invariance under all of G.
- The centre is reflected into [0,L'/2]^2. theta is reduced modulo pi/2 into [-pi/4,pi/4]. If theta < 0, a swap is applied. The result has tau in [0, sqrt2-1].
- No symmetry of the packing is assumed.
- TM = 1697/4096 satisfies (TM+1)^2 - 2 = 4417/16777216 > 0 and TM < 1.

Item 4: corners and quadratics. PROVED; the test is exact.
- The gradient signs of F1..F4 in the centre c do not depend on t on [0,1). The maximising corners are (x0,y0), (x1,y1), (x1,y0) and (x0,y1).
- The corner quadratics match the frozen coefficient lines character for character. This was checked by text comparison, not by importing the code.
- The maximum on [t0,t1] is at most 0 exactly when both endpoint values are at most 0 and not all of the following hold: A < 0, B^2 > 4AC, vertex strictly inside the interval. Equality is accepted, as closed squares require.
- The integer scales S = 48 and T = 46 are exact.
- Disc shortcuts: the inscribed-disc test is a valid "surely in" test. Dropping a point farther than sqrt2/2 from the box is sound.

Item 3: containment clip. PROVED. Presentation REPAIRABLE.
- r(tau) = (1-t^2+2t)/(2(1+t^2)) and r' = (1-2t-t^2)/(1+t^2)^2, so r increases on [0, sqrt2-1].
- The floor of 2^S r(t0) is at most 2^S r(t0). The rounding direction is safe.
- Straddling and discarded boxes are handled correctly for required placements. A box with t0 > sqrt2-1 contains no required placement.
- Presentation objection (the master's, re-derived with an exact example):
  - Box [0,L'/2]^2 x [13575/32768, 1697/4096], placement c = (r(TM), r(TM)) with tau = TM.
  - The placement is contained, yet it is clipped away, since r(t0) - r(TM) ~ 4.9e-9 > 2^-48.
  - This refutes the literal wording "every admissible placement ... stays" in WP_THEOREM (B), and the tracked interval [0,TM] in the proof of its Proposition.
  - Repair: track only tau <= sqrt2-1. Coverage of required placements is unaffected.

Item 5: traversal. PROVED (Lemma trav).
- Each split's children cover the parent's clipped box.
- Certified points are removed from every descendant's candidate list, and the root points are distinct. So no sure weight is counted twice.
- For g, tg >= 1 the top grid tiles the full continuum [0,L'/2]^2 x [0,TM].
- Every failure, give-up and split-refusal path appends to fails.

WP-1 ON THE FROZEN PRODUCER

Restricted correctness (PROVED).
- Assumptions: CPython semantics (imap_unordered yields one result per task, re-raises a worker error, or blocks), and the script file is unchanged during the run.
- Statement: if grid, tgrid, maxfail and nsq are all at least 1, then exit 0 with VERIFIED implies conditions (a) and (b) with n = nsq.
- Proof basis:
  - Every break in solve_task (lines 176, 180, 186, 192) follows an append to fails.
  - main breaks out of the result loop only when len(fails) >= maxfail (line 290).
- Running with python -O removes only the trailing-token assert. That loses certificate identity, not soundness.

Sharpness (exact; reproduced for information on a hash-checked copy).
- 9 nonconforming acceptances:
  - grid 0, grid -1, tgrid 0, maxfail 0 (master's four cases);
  - tgrid -1 and maxfail -1;
  - maxfail 0 on a non-empty false certificate;
  - NEW: --nsq -1 with W0 = -1, and --nsq -1 with W0 = -100 plus one point.
- The NEW case prints the meaningless claim "s_-1 >= 5". It is not a false bound on s_17. It needs a non-default nsq, and a W0 >= 1 check removes it.
- Counterexample for WP-1: the certificate "1 10 1 0" is accepted with the claim s_17 >= 5. This is false: [0,1]^2 carries weight 0, and E1 is a packing at U < 5.
- All other malformed calls exit nonzero and print no VERIFIED.

Recorded default run.
- Options in force: grid 16, tgrid 8, maxfail 1, nsq 17. The hypotheses hold, so none of the 9 acceptances can occur.
- Code paths executed:
  - read_cert and exact_checks both pass.
  - The result loop is never broken.
  - Only three branches run: empty (909), closed (374,871) and split (373,732).
  - The give-up and split-refusal branches never run.
- Independent of the break logic, for each consumed task: nodes_i = 2(C_i+E_i+F_i) + Rem_i - 1.
- Summing gives R - Rem = 2(374871+909) - 749512 = 2048. So all 2048 tasks were consumed and every stack emptied.
- The same identity gives R - Rem = 1 for the maxfail 0 run, so it would have exposed that run.
- Premise: the execution record. This is not an independent verification.

Guard list for a repaired program.
- G1 (load-bearing): reject grid < 1 and tgrid < 1.
- G2 (load-bearing): acceptance must not depend on maxfail. Reject maxfail < 1, and never stop the result loop while the failure list is empty.
- G3 (load-bearing): require W0 >= 1 and nsq = 17.
- G4 (load-bearing): every result carries its task index and a COMPLETE flag. Accept only if the indices are exactly {0..N-1}, each appearing once, all COMPLETE, with zero failures. Also report the counter identity.
- G5: explicit checks for the tiling, TM > sqrt2-1 and TM < 1.
- G6: procs >= 1; minw finite and positive.
- G7: strict certificate grammar, enforced without assert.
- G8: print VERIFIED only as the final step, together with the hashes, options and completed-task count.
- G9: regression controls. All 9 nonconforming rows must reject, tiny_true must still accept, and skip-task and truncated-stack mutations must reject.
- Harness: wp1_cli_matrix.py --verifier <repaired file>.

ARTICLE GAPS (WP_THEOREM.tex)
1. Three \input files are missing (wp_results_lower, ceiling and structural). They are absent both at 58f2fd1 and in the snapshot. As a result, the 147/32 theorem is never stated.
2. Certificate identity is missing and should be added:
   - sha256;
   - header K = 14, Lint = 75264, W0 = 10^9, n = 1848;
   - total weight 16,973,646,912 (slack 26,353,088);
   - D4 orbits: 227 of size 8 and 8 of size 4;
   - verifier hash, command, options, counters and interpreter version.
3. The Proposition needs hypotheses G1-G4. Its proof should track only tau <= sqrt2-1 and state the distinct-points argument.
4. The proofs are self-contained, so the SOLUTION.tex labels are provenance only. The ceiling and structural material is not a dependency of 147/32 and should be separated. No method ceiling is required.
5. Minor: the check 2*Lint >= 3*2^K is not needed. Splits follow a weighted width, not the widest direction.

REPRODUCTION (from the worktree root; at most 2 processes per run)
- /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/wp147-analytic/derive_exact.py
  Expected: ALL DERIVATION CHECKS PASSED; R-Rem = 2048 (default run) and 1 (maxfail 0 run).
- /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/wp147-analytic/frozen_diff_test.py
  Expected: 9289 cases, 0 soundness violations, 0 exactness deviations.
- /opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/wp147-analytic/wp1_cli_matrix.py
  Expected: nonconforming: 9.
- The grid-lemma identities are proofs. The other tests are sanity samples.
- The .tex file was checked structurally only; no TeX engine is available.

DISCLOSURES
- The producer code was executed only as the object under attack, on the sha-checked copy frozen/wp_verify.py.
- It was never rerun on the 147/32 certificate.
- The certificate's integer layer (tokens, side, distinct points, inside, positive weights, D4 invariance, total) was checked by my own code.
- Negative control: 147/32 < U < V, so E1 and Team B's packings at V are not excluded.

GAP
- This audit adds no new coverage.
- WP147 would raise the lower bound from 73/16 to 147/32 once four things close: the independent replay, the pinned WP-1 repair, the completed article and master review.
- G and the Lean objective remain unresolved.

## Overall

The mathematics of WP147 is SOUND: the weight implication, the D4 reduction, exact membership and the traversal. The only fix to the proof text is a presentation repair that tracks tau <= sqrt2-1. The frozen verifier is REPAIRABLE. Its unconditional claim is false (9 exact false or meaningless acceptances, including a new nsq/W0 case). A restricted correctness proposition is PROVED, and the recorded default run is provably unaffected (R - Rem = 2048), given the execution record. The actual 147/32 certificate is UNVERIFIED pending the independent replay. The pinned-repair resolution of WP-1 is BLOCKED on Team B handoff B-20260923-003. The global bound stays at 73/16 until those close.

### Item 1: weight implication (closed squares, dilation and concentric shrinking, infimum, boundary contact) — SOUND

Own proof. The dilated squares have disjoint interiors. Q lies inside int(lambda Q), so the concentric closed unit squares lie in pairwise disjoint open sets. Therefore no weighted point is counted twice. The conclusion is s_17 >= L' (not nonexistence of a packing at L'). The argument needs W0 >= 1 and n >= 1.

Repair / gap: None

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/WP147_ANALYTIC_AUDIT.tex

### Item 2: D4 reduction for a single square (signs, half-angle interval) — SOUND

g S(c,theta) = S(g(c), det A theta), with the 8 conjugation identities proved exactly by the grid lemma. Invariance under the generators implies invariance under G. The reduction sends every contained square to c in [0,L'/2]^2 and tau in [0, sqrt2-1] (a subset of [0,TM]). Only the weighted set is assumed symmetric, never the packing. The 3000-placement reduction test is a sanity check.

Repair / gap: None

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/derive_exact.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/derive_exact_out.json

### Item 3: containment clip (TM overshoot, dyadic floor, straddling boxes, discarded boxes) — REPAIRABLE

The substance is SOUND. r is increasing on [0, sqrt2-1] and the floor rounds in the safe direction, so every required placement survives the clip, and discarded boxes hold no required placement. However, the literal claim that every admissible placement survives is false for tau > sqrt2-1. Exact example: box [0,L'/2]^2 x [13575/32768, 1697/4096] with placement c = (r(TM), r(TM)), tau = TM. This affects the presentation only.

Repair / gap: Track only required placements (tau <= sqrt2-1) in (B) and in the Proposition proof. The replacement text is in WP147_ANALYTIC_AUDIT.tex, Lemma clip and the remark after it.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/WP147_ANALYTIC_AUDIT.tex, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/derive_exact_out.json

### Item 4: four centre-corner choices, exact quadratic maximum tests, integer scales, disc shortcuts, equality at support lines — SOUND

Gradient signs, corners and corner quadratics are proved by the grid lemma, and they match the frozen code text. The exact maximum rule (endpoints plus concave vertex) is proved. Equality is accepted, as closed squares require. Scales S = 48 and T = 46 are exact. Differential test on the frozen process_box (information only): 9289 cases, 0 soundness violations, 0 exactness deviations.

Repair / gap: None

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/derive_exact.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/frozen_diff_test.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/frozen_diff_out.json

### Item 5a: traversal mathematics (coverage, no duplicated sure weight, failure, give-up, empty tasks) — SOUND

Lemma trav holds. Split children cover the parent's clipped box. Certified points are removed from descendant candidate lists and root points are distinct. The top grid tiles the continuum when g and tg are both at least 1. Every failure and give-up path appends to fails.

Repair / gap: State the distinct-points and candidate-removal argument explicitly in the article.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/WP147_ANALYTIC_AUDIT.tex

### Item 5b: frozen implementation and WP-1 — REPAIRABLE

The unconditional proposition is false: 9 exact acceptances. They are master's four WP-1 cases, tgrid -1, maxfail -1, maxfail 0 on a false non-empty certificate, and a NEW case (nsq -1 with W0 <= -1), which prints the meaningless claim s_-1 >= 5. The restricted proposition is PROVED: grid, tgrid, maxfail and nsq all >= 1 imply that VERIFIED is sound. The recorded run used grid 16, tgrid 8, maxfail 1 and nsq 17. Its counters give R - Rem = 2048, so every task was consumed and every stack emptied, and WP-1 did not affect it.

Repair / gap: Apply guards G1-G9 (in the report). Resolution against a pinned repaired commit is BLOCKED on Team B handoff B-20260923-003; re-run wp1_cli_matrix.py --verifier on it.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/wp1_cli_matrix.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/wp1_cli_matrix_out.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/derive_exact_out.json

### Actual 147/32 certificate — UNVERIFIED

Integer layer checked independently: sha256, side 147/32, 1848 distinct points inside the square, full D4 invariance, total 16,973,646,912 < 17e9. The theorem s_17 >= 147/32 is proved CONDITIONAL on the master's execution record only.

Repair / gap: Pending the independent exact continuum replay (wp147-kernel/shards/merge).

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/derive_exact_out.json

### Item 7 and brief item 6: pins, complete English proof, article — REPAIRABLE

Inputs are pinned and match 58f2fd1. A complete conditional English proof is supplied. WP_THEOREM.tex lacks three \input result files and so never states 147/32. It also lacks the certificate identity and the repaired Proposition hypotheses, and it should separate the ceiling material.

Repair / gap: Team B must complete the article. No method ceiling may be required.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/WP147_ANALYTIC_AUDIT.tex, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/REPORT.txt

## excluded_domains_if_sound

If WP147 is accepted after the replay and master review, it excludes all admissible packings with L < 147/32 = 4.59375. That raises the unrestricted lower bound from 73/16 by 1/32. It does not reach U ≈ 4.67553, so E1 and the packings at V are not excluded.

## adversary_should_attack

- The counter identity nodes_i = 2(C_i+E_i+F_i) + Rem_i - 1, and whether the printed counters are faithful.
- The CPython/multiprocessing semantics assumption (F4).
- Whether the independent replay covers the whole continuum tau in [0, sqrt2-1] and all 2048 tasks.
- Whether Team B's repaired producer satisfies G1-G9. The completion-accounting guard G4 needs particular scrutiny.
- The clip at boxes straddling sqrt2-1.
- The nsq/W0 variant, and any further option or grammar vectors that print VERIFIED.


## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/WP147_ANALYTIC_AUDIT.tex
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/claim.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/derive_exact.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/derive_exact_out.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/frozen_diff_test.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/frozen_diff_out.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/wp1_cli_matrix.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/wp1_cli_matrix_out.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/frozen/wp_verify.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/wp147-analytic/controls/
