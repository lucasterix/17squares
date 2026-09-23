<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_6460ae73-908). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — fourteen-core

## Summary

FULL REPORT (identical to teams/team-a/runs/20260923-01/fourteen-core/REPORT.txt; the harness refused REPORT.md, so the proofs are in FOURTEEN.tex, checked structurally only because no TeX engine is available).

# fourteen-core: family A-14 report

- Candidates: TEAM-A-R02-C14-TOK, -C14-FOOT, -C14-M1PLUS, -C14-RED15 (claim_c14_*.json). Worker fourteen-core, Team A run 20260923-01 wave 2, worktree codex/team-a, input 8a8f82d. Team B inputs read at 49d4f23. None of these candidates has been audited yet. Nothing here proves G, changes 73/16, or excludes the whole class C14.
- Domain: C14 is the set of 17-packings in [0,L]^2 with L <= V = 11689/2500, exactly three tilts > 1/64 rad (t_max >= t_mid >= t_min) and t_max > 8.03 deg. The other fourteen squares (the A squares) have tilt <= 1/64. Constants: s = 3937/4000, d = 3693/5000, gamma = 1689/2500, h = 4913/20000, D = 34457/20000, iota = 63/8000. Interiors are disjoint, boundary contact is allowed, chords are open, and generic phases avoid core endpoints.
- Dependencies: FC1 (inherited-audited) is used only for the chain lemma. Everything else is re-derived in FOURTEEN.tex, following TOKEN_STRUCTURE (TKPG) and TA1 at a general scale s'. RP3/RP4 + O1R and MP6 appear only in the coverage map, marked CONDITIONAL.

## 1. Token structure for 14 cores (TOK)
- (a) PROVED: n_k <= 4 and the counts sum to 14. The sorted missing indices kappa1 <= kappa2 and lambda1 <= lambda2 are nondecreasing, and sum_i k_i = 24 - kappa1 - kappa2.
- (b) PROVED: a token in a row that is full at some b has a constant column index.
- (c) COMPUTED_RIGOROUS (tok14_enum.py): no token changes both indices. The enumeration is exhaustive over two phases in each direction, with 3932 patterns in the unordered model and 1560 in the ordered one.
- (d) PROVED: a column-sliding token has a constant row l* that is never full. All other tokens are fixed in [ks,ks+d] x [ls,ls+d].
- (e) PROVED: exact criterion for a sliding core.
- (f) EXACT NEGATIVE WITNESS (tok14_witness.py): 14 axis-parallel unit squares with K = {0,3} -> {1,3} and Lambda = {0,2} -> {0,3}. TKPG's "one missing index is constant" fails for fourteen cores.
- (g) PROVED: if K and Lambda are constant, every token is fixed.
- (h) COMPUTED_RIGOROUS: when both multisets change between two phase pairs, the old and new multisets share an element.

## 2. Footprints (FOOT, PROVED)
- Budgets and windows [j, j+V-n] on probe lines.
- Band types W, L, R and S.
- WALL LEMMA: sup A_i >= 1 and inf A_i <= V-1.
- Label consistency.
- Demand budget: sum min(h, f_i-d) <= 2h. If the three footprints lie on distinct single bands, some pair has f_i + f_j <= D.
- Same-cell TA1 analogue.
- Hole certificates.
- Chain lemma: at least 2 T squares sit in the interior of every five-chain (margin 9.68e-4). If all tilts <= 11.7 deg, every five-chain has type A T T T A.
- WALL-CHAIN INSETS: gap hiding next to a never-missing wall row or column fails by more than iota, instead of eps = 1.36e-5.
- Exact label-level witness: TA1's dichotomy has no analogue at the demand level.

## 3. Exact exclusions
- Thm 5.1 (PROVED): if 16 squares have ell >= s', the 17th has f <= V - 4s'.
- Thm 5.2 (PROVED, insets): if 16 tilts are <= tau, then f(w17) <= g.
- Corollary M1+ (COMPUTED_RIGOROUS): at L <= V, at most 15 squares have tilt <= 1.28 deg. This sharpens M1.
- Thm 5.4 (PROVED): TA1 at scale s'.
- C14 exclusions (c14_map.py): t_mid <= 1.28 is excluded. So is t_mid <= tau with t_max <= T16(tau), e.g. 1.5: 37.25, 2: 30.37, 3: 20.69, 3.1: 19.80. So is t_min <= tau with t_max <= T15(tau), e.g. 0.9: 13.81, 1.5: 11.95, 2: 10.46, 2.8: 8.16.
- OPEN: whether the missing cells must be adjacent.

## 4. R14 relaxation
- r14_check.py is the exact checker. r14_selftest.py validates it on positive and negative instances.
- Float discovery (HEURISTIC) over 7 constant and 3 moving hole structures found NO zero-penalty configuration. Best residuals were 0.011 to 0.05. Every near-miss uses eps gap hiding by a ~44 deg square and/or pushes a T square towards tilt 0. The wall insets remove the G_3 hiding places, but the central G_2 place for corner-diagonal holes remains.
- No exact R14 configuration is known, and no proof that R14 is infeasible.

## 5. Coverage map
- Unconditional: the regions of section 3.
- CONDITIONAL: t_max <= 8.28 on RP3/RP4 + O1R, and t_max <= 8.17 on MP6.
- Team B's FRAME, HALFVOID, VOIDBUDGET and DTLCOMMON exclude nothing of C14. The first three fail for area reasons, and three tilted squares give at most 12 clean triangles.
- Remaining: C14 with t_mid > 1.28 outside both tables. This is the genuine two-hole regime.
- E1 and Team B's E1 at V have 10 near-axis squares, so they are not in C14, and they satisfy M1+.

## Status: partial

### C14-TOK (a,b,d,e,g) — PROVED

Fourteen near-axis cores of side s: sorted missing indices kappa1<=kappa2, lambda1<=lambda2 are nondecreasing; tokens in a row full at some generic b have constant columns (symmetric); a column-sliding token has constant row l* with l* in Lambda(b) for all b, all others are fixed (p in [ks,ks+d], q in [ls,ls+d]); constant K and Lambda imply all tokens fixed.

Domain: Any 14 squares of tilt <= 1/64 rad with disjoint interiors in [0,V]^2, V=11689/2500; generic phases.

Evidence: teams/team-a/runs/20260923-01/fourteen-core/FOURTEEN.tex

### C14-TOK (c,h) — COMPUTED_RIGOROUS

No token changes both its column and its row index; if K and Lambda both change between two phase pairs, K(a1)∩K(a2) and Lambda(b1)∩Lambda(b2) are nonempty.

Domain: Two-phase token patterns (monotone indices, distinct cells), exhaustive; both unordered and ordered models.

Replay: `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/fourteen-core/tok14_enum.py  (TOK14_ENUM PASS)`

Evidence: teams/team-a/runs/20260923-01/fourteen-core/tok14_enum.py, teams/team-a/runs/20260923-01/fourteen-core/tok14_enum.json

### C14-TOK (f) negative — COMPUTED_RIGOROUS

Exact configuration of 14 axis-parallel unit squares in [0,4]^2 whose cores give K={0,3}->{1,3} (a=6463/8000) and Lambda={0,2}->{0,3} (b=1343/1600): TKPG's one-constant-missing-index step fails for 14 cores.

Domain: Fourteen squares only (not a 17-packing).

Replay: `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/fourteen-core/tok14_witness.py  (TOK14_WITNESS PASS)`

Evidence: teams/team-a/runs/20260923-01/fourteen-core/tok14_witness.py, teams/team-a/runs/20260923-01/fourteen-core/tok14_witness.json

### C14-FOOT — PROVED

In C14: T chords on a probe line with n cores lie in windows [j,j+V-n], sum <= V-n; A_i meets one or two consecutive bands; wall lemma sup A_i >= 1, inf A_i <= V-1; demanded labels lie in K(a); disjoint demands give sum min(h,f_i-d) <= 2h; distinct single bands give some f_i+f_j <= D; same-cell pairs satisfy f_i+f_j+2p_ij <= 2D; probe points inside a T square are empty cells (<=2 per generic (a,b)); wall-chain insets: if rows l..3 are always full, A'_i misses (ls+d-iota-(3-l)delta0, ls+d].

Domain: C14 at L <= V; open chords, generic phases.

Evidence: teams/team-a/runs/20260923-01/fourteen-core/FOURTEEN.tex

### C14-CHAIN — CONDITIONAL

Packings at L<=V with at most three tilts >1/64: every FC1 five-chain has >= 2 non-near-axis squares among its interior members (margin > 9.68e-4); if all tilts <= 11.7 deg every five-chain is A T T T A (margin > 1.16e-3).

Domain: All packings at L <= V with at most three tilts > 1/64 rad.

Replay: `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/fourteen-core/controls14.py  (CONTROLS14 PASS)`

Evidence: teams/team-a/runs/20260923-01/fourteen-core/FOURTEEN.tex, teams/team-a/runs/20260923-01/fourteen-core/controls14.py

### C14-M1PLUS (Thm 5.1, 5.2) — PROVED

If sixteen squares have ell(t) >= s' (V/5<s'<=s) the seventeenth has f(w) <= V-4s'; with sixteen tilts <= tau and (H1)-(H3), f(w17) <= g = max(V-s'-iota'-3sigma', V-2s'-2iota'-2sigma').

Domain: All admissible 17-packings at L <= V.

Evidence: teams/team-a/runs/20260923-01/fourteen-core/FOURTEEN.tex

### M1+ — COMPUTED_RIGOROUS

Every admissible packing at L <= V = 11689/2500 has at most fifteen squares with unsigned tilt <= 1.28 deg (tau=32/25 deg, s'=977423/1000000, g < 0.7382202 < sqrt2-gamma).

Domain: All admissible 17-packings at L <= V.

Replay: `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/fourteen-core/sixteen_inset_cert.py  (SIXTEEN_INSET_CERT PASS)`

Evidence: teams/team-a/runs/20260923-01/fourteen-core/sixteen_inset_cert.py, teams/team-a/runs/20260923-01/fourteen-core/sixteen_inset_cert.json

### C14-RED15 (Thm 5.4) — PROVED

No packing at L <= V has fifteen squares with ell(t) >= s' (V/5<s'<=s) and the other two of width <= W where f(W) > V-4s', 2f(W) > V-3s', f(W)+1/W > V-3s'.

Domain: All admissible 17-packings at L <= V.

Evidence: teams/team-a/runs/20260923-01/fourteen-core/FOURTEEN.tex

### C14-MAP — COMPUTED_RIGOROUS

No C14 packing has t_mid <= 1.28 deg; none has t_mid <= tau and t_max <= T16(tau) (1.30:43.13, 1.50:37.25, 2.00:30.37, 2.50:25.27, 3.00:20.69, 3.10:19.80); none has t_min <= tau and t_max <= T15(tau) (0.90:13.81, 1.00:13.50, 1.50:11.95, 2.00:10.46, 2.50:9.01, 2.80:8.16).

Domain: C14 at L <= V; tilt thresholds in degrees on a 0.05/0.01 grid, each row checked exactly.

Replay: `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-01/fourteen-core/c14_map.py  (C14_MAP PASS)`

Evidence: teams/team-a/runs/20260923-01/fourteen-core/c14_map.py, teams/team-a/runs/20260923-01/fourteen-core/c14_map.json, teams/team-a/runs/20260923-01/fourteen-core/reductions_cert.py

### C14-LABELWIT — PROVED

Exact demand-level witness (K={1,2}, types L,S,R with e_i-d=3h/5): all demand-level necessary conditions hold and no pair has e_i+e_j <= D, so TA1's dichotomy has no demand-level analogue with two missing cells.

Domain: Label/demand relaxation only (not geometric).

Evidence: teams/team-a/runs/20260923-01/fourteen-core/FOURTEEN.tex

### R14-DISCOVERY — HEURISTIC

Float discovery found no zero-penalty configuration of the relaxation R14 for 7 constant and 3 moving hole structures; all near-misses use eps-level gap hiding and/or a T square tending to tilt 0.

Domain: Floating-point search only; no infeasibility claimed.

Evidence: teams/team-a/runs/20260923-01/fourteen-core/flt_r14_search.py, teams/team-a/runs/20260923-01/fourteen-core/flt_r14_nm.py, teams/team-a/runs/20260923-01/fourteen-core/flt_r14_moving.py, teams/team-a/runs/20260923-01/fourteen-core/r14_check.py

### Witness tok14_witness

Exact 14 axis-parallel squares whose cores have both missing multisets non-constant (K={0,3}->{1,3}, Lambda={0,2}->{0,3}); refutes TKPG's constancy step for fourteen cores.

### Witness label-level witness (Prop. prop:labelwit)

Demand-level conditions (labels, exclusivity, wall lemma) are satisfiable with no pair e_i+e_j <= D; TA1's dichotomy has no demand-level analogue with two missing cells.

### Witness E1 controls

E1 (L=U) and Team B's exact E1 at L=V have 10 tilts <= 1/64 and 7 larger ones: not in C14, consistent with M1+, and the hypotheses of both reductions fail on them.

## Remaining gap

The genuine two-hole regime is still open: C14 packings with t_mid > 1.28 deg that fall outside both certified tables (T16 and T15). For them only necessary conditions are proved: token structure, footprints, wall lemma, wall-chain insets, hole certificates and the chain lemma. None of these excludes anything above 8.03 deg on its own. It is open whether the missing cells must be adjacent, in one row, or at a wall: there is neither a proof nor an exact counter-configuration. Relaxation R14 has no known exact configuration and no infeasibility proof. T14-TOK (c) and (h) rest on a finite enumeration; no hand proof exists. Next target: R14 combined with the full-square insets (constant K and Lambda make every token fixed), then an exact tiled certificate as in A-JX. The central G_2 hiding place for corner-diagonal holes is the hard branch, because the insets do not reach it.

## adversary_should_attack

(1) The model behind the T14-TOK (c)/(h) enumeration in tok14_enum.py: is it exhaustive for two phases, and does restricting to two phases really cover a token that changes both indices? (2) Theorem 5.2 (sixteen-core insets): the separation step for both normal families under hypothesis H1 (|Delta c_x| <= s'+d' for consecutive cores), the W1 wall bound, the chaining, and the gap-component lengths g_wall and g_int. It is load-bearing for M1+ (1.28 deg). (3) Theorem 5.4: the TA1 re-derivation at scale s'. Check the transposition argument, the single-band step (it needs f > d', not sqrt2-gamma > d) and the min(h', f-d') length bound. (4) The Taylor and pi enclosure directions in c14common.py; the claim that ell decreasing gives ell(tau) >= s'; and the fact that the bisection-found T values are rechecked at their endpoints only (monotonicity of f and w). (5) The wall lemma (w+f >= 2) and the wall-chain inset lemma's claim that rows l..3 keep constant token sets. (6) The direction of R14 (extension from generic probes to all band lines; R3 on open sets) and r14_check.py's window-cover logic. (7) The coverage-map claims that Team B's FRAME, HALFVOID and VOIDBUDGET miss C14 (area argument; at most 4 triangles per owner).

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/FOURTEEN.tex
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/c14common.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/tok14_witness.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/tok14_witness.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/tok14_enum.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/tok14_enum.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/sixteen_inset_cert.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/sixteen_inset_cert.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/reductions_cert.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/reductions_cert.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/c14_map.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/c14_map.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/controls14.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/controls14.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/r14_check.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/r14_selftest.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/flt_r14_search.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/flt_r14_driver.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/flt_r14_nm.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/flt_r14_local.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/flt_r14_moving.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/claim_c14_tok.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/claim_c14_foot.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/claim_c14_m1plus.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/fourteen-core/claim_c14_red15.json
