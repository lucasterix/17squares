<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_b9dfe0c3-85a). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — adversary-struct

## Summary

Non-author adversarial audit of TEAM-A-R01-STRUCT at producer commit 70ac1e4 (the worktree copy is identical). I re-derived every statement myself: Lemma W1-W5, Theorem X (1)-(5), Corollary K and Proposition G. The only inputs used are the inherited-audited TKPG results (thm:tokens, chord profile, cor:packing, lem:gaps with E subset [0,L]). No use of TA1, SC1, R, RP3, RP4, MP6 or MP7.

All checking code is my own exact Fraction code, and witness data come from their primary files. I read parts of struct_lemma.py and struct_tests.json for comparison only; I did not import or run them.

Findings:
- Every statement is SOUND as a necessary condition in the fifteen-core class, except one textual gap in Theorem X(5). There, strict containment of the classical full set in X_4 was not justified; I repaired it by an explicit proof.
- Two strengthenings, both PROVED:
  - Proposition G holds for every nondecreasing kappa, so Corollary K is not needed for it.
  - At the official scale, |A_j ∩ missing set| > iota, including the wall-gap case.
- All producer numbers were reproduced exactly: thm:negative, PAIR-WITNESS, N1 and the s' witness. Each violation of Theorem X holds for every Corollary-K-admissible grid kappa.
- NCORE_r1 (run-01 R_core eps near miss, new control) violates X by at least 1.209e-2 for every kappa.
- Counterexample attempts found nothing: 80,000 exact W2 pairs, extremal exact full rows, a skipped kappa, and gap hiding. W2's sigma0 is sharp to 1.21e-4 and W1 is exactly tight.
- E1 control: Team B's rational E1 at V is re-verified admissible and lies outside the class (10 near-axis squares). W1 and W2 hold on it.
- Theorem X excludes nothing by itself.

## Overall

SOUND as exact necessary conditions, with one textual gap in Theorem X(5) that is repaired here by proof, plus wording and scope notes (N1 is a near miss; the margin > iota is official-scale only). No load-bearing objection remains unresolved. The candidate still needs master review. Dependents (A-JX) stay CONDITIONAL on TEAM-A-R01-STRUCT. It excludes no part of the fifteen-core class by itself. G is unresolved and the bound stays 4.5625.

## Verdicts

### 1. W2 separation (SAT bookkeeping, inset 1/2, owner of the normal, rounding) — SOUND

Own Minkowski-difference proof: |n·Delta| >= 1 for an edge normal of either square. Case (a) is contradictory since 64(1-d) = 16.73 > V - 1 (the centre inset 1/2 is correct because w >= 1). Case (b) gives |Dx| >= (1 - d sin t)/cos t >= 1 - d/64. The rounding is safe, with the exact bound at 1/64 exceeding sigma0 by >= 1.207e-4. An exact touching pair shows sharpness to 1.214e-4. 80,000 exact pairs with |Dy|<=d and |Dx|<sigma0 (plus transposes): none disjoint.

Evidence: teams/team-a/runs/20260923-01/adversary-struct/AUDIT.md, teams/team-a/runs/20260923-01/adversary-struct/check_W.py, teams/team-a/runs/20260923-01/adversary-struct/check_W.json

### 2. W1 wall insets — SOUND

The core is centred (cor:packing), the projection half-width is w/2 and w >= 1, so p >= (w-s)/2 >= iota. The bound is exactly tight for an axis-parallel square touching the wall.

Evidence: teams/team-a/runs/20260923-01/adversary-struct/AUDIT.md, teams/team-a/runs/20260923-01/adversary-struct/check_W.json

### 3. W3 full-row ranges and W5 vertical analogue — SOUND

Ordering comes from p_k in [ks, ks+d] with d < s, and |Dq| <= d from bottoms in [ls, ls+d]. The chain formulas are exact, G_k is nonempty, and C_k lies strictly inside G_k on both sides. W5 restarts the chain at row r and uses a wall only when that wall row is full. This is checked exactly for all r. Y_4 extra length is 7821/160000 for r in {0,3} and 5127/160000 for r in {1,2}. Exact extremal full rows respect P^-_k.

Evidence: teams/team-a/runs/20260923-01/adversary-struct/AUDIT.md, teams/team-a/runs/20260923-01/adversary-struct/check_W.json

### 4. W4 (i) probe order = spatial order, (ii) closure, (iii), L_i/U_i recursion — SOUND

(i): cores are separated by sigma0 > s, so x_i < p^(i)+s < p^(i+1) < x_{i+1}; the index set is the complement of kappa by counting (3 <= count <= 4, total 15); indices are nonincreasing. (ii): the inf/sup inequality is immediate, with no limit needed; kappa is locally constant at generic phases, so m_i and M_i equal piecewise inf/sup. The recursion follows by induction.

Evidence: teams/team-a/runs/20260923-01/adversary-struct/AUDIT.md, teams/team-a/runs/20260923-01/adversary-struct/check_W4_K_G.json

### 5. Theorem X (1)-(5) — REPAIRABLE

(1)-(4) are SOUND. The four distinct near-axis squares have chords >= 1 through open cores (chord profile re-derived); the remaining chords are open and disjoint from them; lem:gaps applies; the total length is <= V. (5) has a textual gap: the written chain gives only U_i <= x <= L_i + s. Repair: generic a lies in an open piece of kappa, so m_i < x < M_i. Containment is verified on grids. The gap does not affect (1)-(4).

Repair / gap: Replace 'm_i <= x <= M_i' with 'm_i < x < M_i since a lies in an open piece (a_j, a_{j+1}) of kappa, where m_i <= k_i s + a_j < x < k_i s + a_{j+1} <= M_i'. The repair is proved in AUDIT.md section 5.

Evidence: teams/team-a/runs/20260923-01/adversary-struct/AUDIT.md, teams/team-a/runs/20260923-01/adversary-struct/check_W4_K_G.json

### 6. Corollary K (pinning, all jump patterns) — SOUND

Core i switches index i -> i-1 exactly where kappa crosses i, which pins p^(i) = (i-1)s + b. Any jump of 2 or more pins two consecutive cores at spacing s < sigma0; this covers 0->2, 1->3 and 0->3. Consecutive unit jumps give a** - a* >= delta0. On 19,558 grid kappa, W4 infeasibility occurs exactly when K is violated, reproducing the producer's 63/165. K is sharp: a skip is realizable by abstract disjoint s-cores but not by actual squares.

Evidence: teams/team-a/runs/20260923-01/adversary-struct/AUDIT.md, teams/team-a/runs/20260923-01/adversary-struct/check_W4_K_G.py, teams/team-a/runs/20260923-01/adversary-struct/check_W4_K_G.json

### 7. Proposition G (case list, margin, wall gaps) — SOUND

Own three-regime table per core (lo/hi/sw), independent of the code's recursion. It proves G for EVERY nondecreasing kappa. The worst free gap component is exactly d - iota. The margin f_j - (d - iota) > 98607/12500000 > iota holds at the official scale only; at s' it is iota' + eps' in (0, iota'). The wall-gap remark is correct: sup A_j >= 1 > s. Proved consequence: |A_j ∩ M| > iota.

Evidence: teams/team-a/runs/20260923-01/adversary-struct/AUDIT.md, teams/team-a/runs/20260923-01/adversary-struct/check_W4_K_G.json

### 8. Exact replay of thm:negative, PAIR-WITNESS, N1, s' witness — SOUND

All exact values were reproduced: 395871/134560000; 47563/6728000 with certificate 47563/6720000; 306160099/38809000000; 5179048971/659181620000. Every certificate x is a genuine contradiction: four guaranteed chords >= 1 plus a chord > gamma. Each violation holds for every Cor-K-admissible grid kappa, with analytic robustness for PAIR-WITNESS. N1 is a near miss whose declared kappa is inconsistent with its own forced phases. PAIR-WITNESS Q1 also violates Y_4 (9.1e-4).

Evidence: teams/team-a/runs/20260923-01/adversary-struct/replay_witnesses.py, teams/team-a/runs/20260923-01/adversary-struct/replay_witnesses.json

### 9. Counterexample attempts — SOUND

No counterexample to W2, W3, K or G. W2 is sharp to 1.2e-4 and W1 is tight. A skipped kappa is realizable only by abstract cores, not by actual squares. Gap-hiding near misses (N1, s', NCORE_r1) violate X by 7.9e-3 to 1.2e-2. Note for core-plus-x: the run-01 PAIRW_p cores at p = (0, 7/4, 92/25) violate W1.

Evidence: teams/team-a/runs/20260923-01/adversary-struct/AUDIT.md, teams/team-a/runs/20260923-01/adversary-struct/check_W.json, teams/team-a/runs/20260923-01/adversary-struct/replay_witnesses.json

### 10. E1 control — SOUND

Team B's rational E1 at V (49d4f23) was re-verified admissible (containment, 136 SAT pairs). It has 10 near-axis squares, so it is outside the class and is not excluded. W1 holds (min slack 7.48e-6). W2 holds on 19 pairs (min separation 1.00001495). The E1 decimals give the same result.

Evidence: teams/team-a/runs/20260923-01/adversary-struct/e1_control_audit.py, teams/team-a/runs/20260923-01/adversary-struct/e1_control_audit.json

### 11. What Theorem X adds beyond TA1 + SC1 + R — SOUND

It adds: budgets on X_4 minus the classical full set (length >= 3 iota), the 1+gamma budget on X_3 which reaches into the gaps, horizontal budgets on Y_4, Corollary K, |A_j ∩ M| > iota, and tightened centre boxes. It excludes no part of the class. R ∧ X is strictly stronger than R only at s' (exact example). At the official scale this is undemonstrated. Wording note: claim.json calls N1 a witness, but it is a near miss.

Evidence: teams/team-a/runs/20260923-01/adversary-struct/AUDIT.md

## excluded_domains_if_sound

None of the fifteen-core class, and no tilt domain. As parts of a class packing, the following are excluded: kappa patterns that skip a value or have consecutive jumps closer than delta0, and the known relaxation configurations PAIR-WITNESS, N1, the s' witness (at s'), the thm:negative square in class (0,0), and NCORE_r1.

## adversary_should_attack

Attack targets:
- Inherited inputs: the cor:packing count, where 'at most four cores per probe' needs chords >= 1 and V < 5, and the transposition to constant lambda.
- My repaired X(5) proof, and my strengthened Prop G for all kappa together with its |A_j ∩ M| > iota corollary (AUDIT.md section 7, especially the wall-gap case).
- Any downstream use of X in joint-x-decide: X_4 depends on kappa's breakpoints (a 3-parameter continuum), so a tiling must branch over them with the proof directions intact.

## Files written

- teams/team-a/runs/20260923-01/adversary-struct/REPORT.md
- teams/team-a/runs/20260923-01/adversary-struct/AUDIT.md
- teams/team-a/runs/20260923-01/adversary-struct/kernel.py
- teams/team-a/runs/20260923-01/adversary-struct/check_W.py
- teams/team-a/runs/20260923-01/adversary-struct/check_W.json
- teams/team-a/runs/20260923-01/adversary-struct/check_W4_K_G.py
- teams/team-a/runs/20260923-01/adversary-struct/check_W4_K_G.json
- teams/team-a/runs/20260923-01/adversary-struct/replay_witnesses.py
- teams/team-a/runs/20260923-01/adversary-struct/replay_witnesses.json
- teams/team-a/runs/20260923-01/adversary-struct/e1_control_audit.py
- teams/team-a/runs/20260923-01/adversary-struct/e1_control_audit.json
