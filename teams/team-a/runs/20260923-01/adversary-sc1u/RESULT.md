<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_04ce973d-921). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — adversary-sc1u

## Summary

ADVERSARY REPORT: adversary-sc1u (non-author adversary of TEAM-A-R02-SC1U; producer sc1-audit @ f505750). The harness refused the REPORT.md overwrite, so the full report is in REPORT.txt; REPORT.md holds the progress log and PROOFS.md the proofs. This text is the report.

HEADER
- Status after audit: SC1U is independently re-certified (COMPUTED_RIGOROUS, 16120/16120 leaves, own verifier). It needs four bookkeeping or wording repairs; none is mathematical.
- New candidate: TEAM-A-R02-SC1UB (claim.json). It needs its own non-author adversary.
- Domain: fifteen-near-axis class, L <= V = 11689/2500, s = 3937/4000, delta = 1/64. The inequality concerns the relaxation sets R_j(theta_j) at these fixed constants.
- Conventions: removed rectangles, octagons and quadrants are open; boxes and leaves are closed; the regime {F > D} is open.
- Dependencies:
  - The relaxation inequality depends on nothing.
  - The packing corollary ("the regime F>D is empty") depends on TKPG, the TA1 steps and SAME_CELL Lemmas 1-2. These are inherited-audited. Fresh Team-A audits (chain-audit-tkpg-ta1, sc1-audit) found them SOUND at f505750; that is not master acceptance.
  - No dependence on RP3/RP4, MP6/MP7, STRUCT or RP4O1.

TASK 1, definition: SOUND
- Lemma P (own proof): with c = 1/2 + W(theta1 - theta2)/2, the slack s = min over 8 branches of (c - sigma n.dz) satisfies:
  - s <= 0 if and only if the interiors are disjoint;
  - if s > 0, s equals the SAT penetration depth (minimum separating translation).
- Why: the facet normals of Q1+Q2 are among the edge normals, and int A + int B = int(A+B).
- The claim's "equivalently ..." is correct. The bound is uniform over all admissible centres and orientations, not only leaf centres.
- W1 (wording): "exact minimum 0.0047427 attained on leaf ..." is the minimum of sc1-audit's per-leaf LOWER BOUNDS, not of the overlap depth. My bound on that leaf is 0.01028.
- W2 (wording): "samples >= 0.0106, so 47/10000 is not sharp" is an invalid inference. It is also misleading: an exact admissible pair has depth 0.0105822569 < 0.0106. Non-sharpness does hold, by my certified bound.

TASK 2, own verifier: SOUND, COMPUTED_RIGOROUS
- adv_verify.py is written from SAME_CELL.tex only, uses exact Fractions, and imports nothing from the producer or sc1-audit.
- Enclosures (proved in PROOFS.md):
  - E0: exact wmin/wmax.
  - E1: kernel K = c_K(Q_a cap Q_b) with c_K = (1 + cos Delta)/2; kernel lemma K ⊂ Q_theta; quadrants written with wmin.
  - E2: exact support via a candidate-vertex lemma plus exact membership.
  - E3: normals via an exact (cos phi, sin phi) box, with no Lipschitz term.
  - E4: exact Wmin.
  - E5: F<=D filter.
- Coverage of the run: 16120/16120 leaves = 13336 with margin >= 47/10000 + 2784 F<=D. None empty, none below the threshold, no label mismatches; hashes equal SHA256SUMS.
- Minima of my bound by cell type (floored to 12 digits):
  - boundary cells: 0.009403595408 (global minimum; exact fraction in out/cell_k0r1.json);
  - corner cells: 0.011054336790;
  - interior cells: 0.164398074742.
- Minimal leaf: cell (0,1), u1 in [-39461/100000, -313727/800000], u2 in [0, 1/256].
- Validation (all 16 cells): true sets computed by a different algorithm, 11556 exact orientation pairs, 495471 true vertices, 0 failures. Smallest true-minus-bound gap 3.6e-5.
- Mutation controls: with the rectangles or Lemma 2 turned off, many leaves fail (for example 590 of 1264 in cell (0,1)).

TASK 3, coverage: SOUND
- Method: recursive query-box refinement, a fourth method distinct from the earlier ones.
- 16/16 cells covered; U >= tan(pi/8) exactly; all F<=D labels re-certified; exact tiling.
- Closed leaves and the open regime mean {F>D} lies inside the certified leaves.

TASK 4, scope: SOUND
- No exclusion beyond F>D is claimed.
- E1 and Team B's packing at V each have 10 near-axis and 7 tilted squares, so they are outside the class.
- PAIR-WITNESS, N1, s' and NCORE_r1 all have F <= D.
- B1: set producer_commit to f505750.
- B2: record chain-audit as SOUND instead of pending.
- S1: the margin does not extend SC1 to L > V, delta > 1/64 or another s (the thin margins 1.36e-5 and 2.3e-6 remain).

EXTRA RESULT: bracket on the sharp constant
- Exact witness in cell (0,1): u1 = -789/2000, u2 = 0, z2 = (1/2, 5937/4000), z1 exact rational.
- Both centres were re-verified directly from the definitions; the pair has F > D.
- Exact penetration depth: 0.0105822569.
- Hence 0.009403595408 <= m* <= 0.010582256923.
- The retracted 0.0115 (Correction 5) is false as a uniform bound. This is a relaxation pair, not a packing.

REPLAY (run from the repository root; P = teams/team-a/runs/20260923-01/adversary-sc1u)
- adv_verify.py k r $P/out for all 16 cells, about 70 s CPU.
- aggregate_adv.py: PASS.
- coverage_adv.py: PASS.
- validate.py k r 40 20: PASS.
- controls_adv.py: PASS.
- witness.py 0 1 -399/1000 -39/100 -1/250 1/250 24.

Disclosure: I read sc1-audit's claim.json, RESULT.md and output JSONs, the path lines of controls_e1_witnesses.py, and chain-audit RESULT.json. I ran no producer or sc1-audit code.

## Overall

TEAM-A-R02-SC1U is SOUND. An independent verifier, coverage check and definition re-derivation certify the uniform SAT penetration depth >= 47/10000, in fact >= 0.0094035954, on the whole regime F > D over all 16120 leaves.

- The relaxation inequality is unconditional.
- The corollary that the regime is empty for packings is conditional on TKPG, the TA1 steps and SAME_CELL Lemmas 1-2.
- Only wording and bookkeeping repairs are needed (W1, W2, B1, B2, S1); no objection is open.
- New candidate TEAM-A-R02-SC1UB: the sharp constant lies in [0.009403595408, 0.010582256923], and the retracted 0.0115 figure is false as a uniform bound.
- F <= D, the other classes, G and Lean remain open.

### Task 1: definition of the margin; is c_n - sigma n.dz >= 47/10000 a uniform SAT penetration depth over the individual-condition sets? — SOUND

Lemma P (own proof): the minimum over the 8 branches of c - sigma n.dz is exactly the SAT penetration depth, and s <= 0 iff the interiors are disjoint. The claim quantifies over all centres and orientations; the bound (confirmed by my verifier) holds on whole closed leaves and all admissible centres, so it is uniform, not sampled.

Repair / gap: Wording only. W1: '0.0047427 exact minimum attained on leaf' is the minimum of sc1-audit's per-leaf lower bounds, not of the depth. W2: 'samples >= 0.0106 so not sharp' is an invalid inference, and an exact pair with depth 0.010582 < 0.0106 exists; non-sharpness holds by the certified bound of 0.0094.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/PROOFS.md, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-B/SAME_CELL.tex

### Task 2: own full-leaf verifier, all 16120 leaves, exact minimum and leaf — SOUND

COMPUTED_RIGOROUS. adv_verify.py (independent enclosures E0-E5) certifies 13336 leaves with margin >= 47/10000 and 2784 F<=D; 0 below, 0 empty, 0 label mismatches, hashes match. Exact minimum 0.0094035954087 (floored to 587724713/62500000000) at cell (0,1), u1 [-39461/100000, -313727/800000], u2 [0, 1/256]. Validation against true sets: 11556 exact pairs, 495471 vertices, 0 failures. Mutation controls fail as expected.

Repair / gap: None. Residual: validate.py shares the clip primitive with the verifier, whose only use of clip is the kernel, where an error could only err in the safe direction.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/adv_verify.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/out/aggregate_adv.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/validate.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/mutations.py

### Task 3: coverage of {F > D} by OK leaves in every cell, with boundaries — SOUND

Own recursive query-box refinement (no disjointness assumed): 16/16 cells covered, all leaves proper boxes in [-U,U]^2, U >= tan(pi/8) exactly, all 2784 F<=D labels re-certified, exact tiling (0 overlaps, for information). Closed leaves and an open regime mean {F>D} lies inside the certified leaves. The pi/2-periodicity reduction and the transposition are covered.

Repair / gap: None.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/coverage_adv.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/out/coverage_adv.json

### Task 4: scope, conditionality, no exclusion beyond F > D, E1 and witnesses unaffected — SOUND

The relaxation inequality is unconditional. The packing corollary is conditional on TKPG, the TA1 steps and SAME_CELL Lemmas 1-2, as stated. No exclusion beyond F>D. E1 at U and Team B's packing at V each have 10 near-axis and 7 tilted squares, so both are outside the class. PAIR-WITNESS, N1, s' and NCORE_r1 all have F <= D (exact).

Repair / gap: Bookkeeping. B1: producer_commit should be f505750. B2: TKPG/TA1 re-audit is now SOUND (chain-audit-tkpg-ta1 @ f505750; Team-A internal, not master acceptance). S1: add that the margin does not extend SC1 to L > V, delta > 1/64 or another s (thin margins of 1.36e-5 and 2.3e-6).

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/controls_adv.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/out/controls_adv.json

### Adversarial extra: bracket on the sharp SC1U constant; status of the retracted 0.0115 — SOUND

Exact admissible relaxation pair in cell (0,1): u1 = -789/2000, u2 = 0, F > D, z2 = (1/2, 5937/4000), z1 exact. Both centres re-verified from the definitions. Exact penetration depth 0.0105822569. Hence 0.009403595408 <= m* <= 0.010582256923, and 0.0115 is false as a uniform bound. New candidate TEAM-A-R02-SC1UB.

Repair / gap: This is my own candidate and needs a non-author adversary. The exact sharp constant is not determined.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/witness.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/out/witness_k0r1.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/claim.json

## excluded_domains_if_sound

None new. SC1U and SC1UB only sharpen the relaxation margin inside SC1's already-excluded branch: F = f1 + f2 > D in the fifteen-near-axis class at L <= V, s = 3937/4000, delta = 1/64. Every pair there satisfying the individual conditions overlaps with SAT penetration depth >= 0.0094035954. Not excluded: F <= D, classes with fewer than 15 near-axis tilts (E1 has 10), and L > V.

## adversary_should_attack

For the new candidate TEAM-A-R02-SC1UB, attack both bounds and the proofs behind them.

Lower bound (adv_verify.py):
- (a) The kernel lemma (alpha + beta <= 1/cos(Delta/2), c_K <= cos(Delta/2)) and the exact intersection of Q_a and Q_b.
- (b) The candidate-vertex lemma in E2, including degenerate X and collinear edges.
- (c) The E3 decoupling of the normal angle from the region angle, and the (cos, sin) box corners.
- (d) The E4 multiple-of-pi/2 detection.
- (e) The wmax peak test at u = ±(sqrt2 - 1).
- (f) The hull assertion.

Upper bound (witness): re-check admissibility of z1 and z2 and the exact depth, with your own code.

Also try to push the upper bound below 0.010582 elsewhere, especially near sc1-audit's minimal leaf and the F = D boundary.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/PROOFS.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/claim.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/adv_verify.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/aggregate_adv.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/coverage_adv.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/validate.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/mutations.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/controls_adv.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/witness.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/adversary-sc1u/out/ (cell_k*r*.json x16, aggregate_adv.json, coverage_adv.json, controls_adv.json, validate_k*r*.json/.log x16, mutations_k0r0/k0r1/k1r1.json, witness_k0r1.json, witness_k0r1_coarse.json, run_all.log)
