<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_6460ae73-908). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — coverage-map

## Summary

I built the coverage map: a set of coordinates that expresses every audited or candidate result exactly, one exact union per status level, and a partition of what survives into five regimes. E1 lies outside every excluded set at every level. The checker passes 96/96 (last line "COVERAGE CHECK: ALL PASS"). No new exclusion of packings is claimed.

**Coordinates.** Sort the unsigned tilts as tau_1 >= ... >= tau_17 and let n(delta) = #{tau_i > delta}, k = n(1/64 rad). Every tilt-count theorem (FC1, M1, FF1, RP3, RP4, MP6, MP7, O1) then excludes a set of the form {tau_1 <= beta and tau_{m+1} <= delta}. Their union at each level is an exact band table in theta_max. For FC1 I used its literal five-tuple form, which also contains M1 and the count-restricted corollary.

**Unions.** At L1, theta_max <= 7.45 is excluded. Survivors must satisfy:
- theta_max in (7.45, 7.82]: n(5.25 deg) >= 7.
- theta_max in (7.82, 8.17]: n(4.8 deg) >= 6.
- theta_max in (8.17, 8.28]: the RP staircase, ending with k >= 5 on (8.27, 8.28].
- theta_max > 8.28: only k >= 2.
O1 (L2) changes only the bands (8.17, 8.21].

**FC1 companion table (exact).** Every survivor with theta_max <= 8.28 has tau_2 > 7.049 and tau_3 > 5.890. Every survivor has tau_2 > 0.924.

**Surviving regimes:**
- R-A: fifteen-core class, F <= D.
- R-B: k = 3, theta_max > 8.28 (8.03 at L0).
- R-C: k = 4, theta_max > 8.28.
- R-D: k >= 5, theta_max in (7.4516, 8.28], with the band requirements.
- R-E: k >= 5, theta_max > 8.28, outside FRAME and VOIDBUDGET.

**E1.** Its tilts are 10 at 0, 1 at 36.62 and 6 at 39.81 deg, so k = 7. The brief's "seven near 39.8" is wrong. E1, E1R and E1V lie in R-E; so do the R_perp witnesses W* and W'. PAIR-WITNESS and NCORE_r1 lie in R-A (F computed exactly). The FC1 20-box witness lies in R-D.

**Ranking of what a plausible next result would remove:** R-A, then R-B, R-C, R-D, R-E.

**Fifteen-core closure.** It removes exactly R-A and raises M1 to k >= 3. R-B through R-E remain, with L < U. E1 sits in R-E at U, so the obligation there is the sharp bound L >= U, not an exclusion at V.

**Small facts added:**
- FC1's exact threshold lies in (7.451628, 7.451629) deg.
- Lemma A: FC1 removes nothing from R-A (bound 1.66726 < 1.6756).
- FRAME lies inside R-E (area bound: at least 6 frame squares tilted > 37.7 deg).
- HALFVOID lies inside FRAME.
- SC1's thresholds hold (tau_1 > 18.19, tau_2 > 2.41).

**Disclosures.**
- No producer code was imported.
- E1's clean-triangle count (<= 8) is taken from xaudit-b-struct, not recomputed; I recomputed only k_w = 0.
- MP6/MP7 are placed at L1 on the strength of two wave-1 Team-A SOUND audits that the spawner has not yet ledgered.
- FF1's evidence-file instances (0.5, 8.14) and (0, 8.28) are flagged as not in claims.json.

G remains unresolved and the lower bound stays 4.5625.

## Report

# coverage-map — Team A run 20260923-01, wave 2

The harness refused REPORT.md, so REPORT.txt carries the report. The full map is in COVERAGE_A.md and coverage.json.

- **Claim ID:** none. This worker does synthesis (the coverage map) and files no claim.
- **Producer and inputs:** Team A worker coverage-map. Inputs are Team A 8a8f82d, Team B 49d4f23, RP tex c91f22d4 (sha256 0bb38b66...266c02) and MP tex 4973931 (sha256 764eca27...d60b6).
- **Status:** delivered. Every assertion added here is labelled PROVED, RIGOROUS or COMPUTED, and none is a new exclusion of packings.
- **Domain:** admissible 17-packings with L <= V = 11689/2500. Squares are closed with disjoint interiors, and boundary contact is allowed.
- **Coordinates:**
  - sorted unsigned folded tilts tau_1 >= ... >= tau_17;
  - n(delta) = #{tau_i > delta};
  - k = n(1/64 rad).
  - A count rule (m, delta, beta) removes {tau_1 <= beta, tau_{m+1} <= delta}.

## Results (tasks 1-5)

1. **Every result is encoded in these coordinates** (coverage.json, count_rules and other_predicates), with its source, status level and dependencies.
   - Levels:
     - L0 is inherited-audited.
     - L1 is audited SOUND by a non-author team audit but not master-accepted: RP3, RP4, MP6, MP7, FRAME, HALFVOID, VOIDBUDGET, DTLCOMMON.
     - L2 is a candidate with a SOUND audit that is conditional: O1 (TEAM-A-R01-RP4O1), conditional on the RP3/RP4 lemmas.
     - H15 is the hypothetical fifteen-core closure.
   - FC1 is used in its literal five-tuple form: b(tau_1)+b(tau_2)+b(tau_3)+e(tau_16)+e(tau_17) > V. That form contains FC1 uniform, cor:count and M1.

2. **Unions:** one exact band table per level.
   - L0: theta_max <= 7.45 is excluded. Survivors must satisfy:
     - (7.45, 8.03]: n(1/64 rad) >= 4.
     - (8.03, 8.14]: n(1/64 rad) >= 2 and n(0.5) >= 4.
     - (8.14, 8.28]: n(1/64 rad) >= 2 and n(0) >= 4.
     - above 8.28: n(1/64 rad) >= 2.
   - L1: theta_max <= 7.45 is excluded. Survivors must satisfy:
     - (7.45, 7.82]: n(5.25) >= 7.
     - (7.82, 8.17]: n(4.8) >= 6.
     - (8.17, 8.20]: n(4.4) >= 4 and n(4) >= 5.
     - (8.20, 8.21]: n(4) >= 4 and n(3.5) >= 5.
     - (8.21, 8.23]: n(3.5) >= 5.
     - (8.23, 8.24]: n(3) >= 5.
     - (8.24, 8.27]: n(2) >= 5.
     - (8.27, 8.28]: n(1/64 rad) >= 5.
     - above 8.28: n(1/64 rad) >= 2.
   - L2 differs from L1 only in two bands: (8.17, 8.20] needs n(4.4) >= 5, and (8.20, 8.21] needs n(4) >= 5. This is all that O1 adds.
   - Minimal surviving theta_max by k:
     - L1: k = 2, 3, 4 need 8.28 (SC1 additionally forces > 18.19 for k = 2); k = 5 needs 8.17; k = 6 needs 7.82; k >= 7 needs 7.45.
     - L0: k = 2 or 3 needs 8.03; otherwise 7.45.
   - FC1 companion table (RIGOROUS): a survivor with theta_max <= 8.28 has tau_2 > 7.049 and tau_3 > 5.890. With theta_max <= 7.82 it has tau_2 > 7.269 and tau_3 > 6.734. Every survivor has tau_2 > 0.924.
   - The complement is partitioned into five regimes, each outside VOIDBUDGET:
     - **R-A:** k = 2, F <= D (this forces tau_1 > 18.19 and tau_2 > 2.41).
     - **R-B:** k = 3, theta_max > 8.28 (L0: 8.03).
     - **R-C:** k = 4, theta_max > 8.28 (L0: 7.4516).
     - **R-D:** k >= 5, theta_max in (7.4516, 8.28], with the band requirements, outside DTLCOMMON.
     - **R-E:** k >= 5, theta_max > 8.28, outside FRAME (and therefore HALFVOID).
     - All five also satisfy the FC1 condition.

3. **E1, E1R and E1V** (tilts: 10 at 0, 1 at 36.624, 6 at 39.805; k = 7) lie in no excluded set at any level, H15 included, and fall in R-E (RIGOROUS).
   - E1's FC1 five-tuple cost is about 4.130 < U.
   - FRAME fails on E1's axis-parallel wall squares.
   - k_w = 0.
   - W* and W' (R_perp relaxations at 93/20) have tilt vectors in R-E.
   - PAIR-WITNESS and NCORE_r1 fall in R-A, with F computed exactly.
   - The FC1 20-box witness (12 at 7.5 deg) falls in R-D.

4. **Frontier, ranked:**
   1. **R-A.** Nearest method: SC1/TA1 and family C's relaxation R. Obstruction: the eps = 1.36e-5 barrier (PAIR-WITNESS, NCORE_r1, N1, s'). Next result: A-JX.
   2. **R-B.** Nearest method: RP3 C1 and FF1. Obstruction: the templates certify only up to 8.2856 and 8.0317; there is no 14-core structure. Next result: A-14.
   3. **R-C.** Nearest method: RP4 F1 and O1 C1. Obstruction: the same 8.2856 limit.
   4. **R-D.** Nearest methods: MP6b, MP7b and the RP rows, whose count hypothesis fails by one square. Obstructions: the MP limits 8.178860 and 7.828044; the RP4 m=5 capacity pattern; the FC1 box witness.
   5. **R-E.** Nearest methods: FRAME, VOIDBUDGET and FC1. Obstructions: E1 itself; W* and W' (repaired P4); LPSUPPORT.

5. **Fifteen-core closure.**
   - It removes exactly R-A and upgrades M1 to k >= 3.
   - Combined with L1, k = 3 then needs tau_1 > 8.28.
   - R-B, R-C, R-D and R-E remain, intersected with L in [4.5625, U).
   - R-E contains E1, so the obligation there is the sharp bound L >= U, not an exclusion at V.
   - Dependencies: STRUCT (X(5) repair pending verify-x5-repair), TKPG (fresh audit pending), TA1/SC1 only if the F filter is used, and family C's relaxation R.

## Facts added here

All are replayed by check_coverage.py (96 checks):
- The transcription of all 41 table rows from the hash-pinned tex files.
- The logical equivalence of each band table with its rules, plus a random cross-check on 24,000 profiles (COMPUTED).
- beta_FC1 lies in (7.451628, 7.451629) deg.
- FC1-5tuple contains M1.
- SC1's thresholds are re-checked (tau_1 > 18.19, tau_2 > 2.41).
- **Lemma A:** FC1 removes nothing from R-A. The certified bound is max(1/w1 + 1/w2) on F <= D <= 1.66726 < V-3.
- FRAME lies in {n(37.7) >= 6}, which is inside R-E: (V - 49/40)^2 < 12, so at least 6 squares meet the frame.
- HALFVOID lies in FRAME (h0 > 49/80).
- The FC1 companion table.
- E1, E1R and E1V are not excluded.
- The placement of every witness.

## Reproduction

    cd teams/team-a/runs/20260923-01/coverage-map
    PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 build_coverage.py
    PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 check_coverage.py   # 96 checks; last line: COVERAGE CHECK: ALL PASS

The recorded output is in check_coverage.out. The coverage.json sha256 is 282a3eec...ad9b09.

## Disclosures

- No producer or auditor code was imported or run.
- Inputs are sha256-pinned: E1R, E1V, W* and W' were copied via git show; E1 is candidate_data.json.
- One count was imported rather than recomputed: E1's clean-triangle count of at most 8, from xaudit-b-struct. It is used only for VOIDBUDGET non-membership.
- MP6/MP7 are placed at L1 on the strength of two wave-1 Team-A SOUND audits that the spawner has not yet ledgered.
- FF1's evidence instances (0.5, 8.14) and (0, 8.28) are flagged as not in claims.json. They affect only L0 bands above 8.03.
- Brief correction: E1 has six tilts near 39.8 deg and one near 36.6 deg.
- Live, uncommitted candidates (TEAM-A-R02-JX, TEAM-A-R02-JOINT-TILE, TEAM-A-R02-CORE-CORNER) were noted but not used in any union.

## Remaining gap

No new exclusion. G requires emptying R-A to R-E within L < U. R-E contains E1, and R_perp-type methods are blocked there above 93/20. The recorded lower bound stays 4.5625, and G is unresolved.

### Regime: R-A: k=n(1/64 rad)=2 (fifteen-core), F<=D (forces tau_1>18.19, tau_2>2.41); identical at L0/L1/L2; FC1 cuts nothing (Lemma A)

Nearest method: SC1/TA1 (F>D) and family C relaxation R; A-JX (R and X, Prop G margin > iota)

Obstruction: eps=1.36e-5 barrier: PAIR-WITNESS (exact R_core^0 witness), NCORE_r1 eps near miss, N1, s' witness

Priority: 1

### Regime: R-B: k=3, theta_max>8.28 at L1/L2 (L0: >8.03, with tau_4>0.5 if <=8.14), plus the FC1 condition

Nearest method: RP3 row C1 (L1) / FF1 (L0)

Obstruction: template limits 8.2856 (thm:four at 1/64 rad) and 8.0317 (FF1); FC1 box witness from 7.46; no 14-core token structure yet (A-14 running)

Priority: 2

### Regime: R-C: k=4, theta_max>8.28 at L1/L2 (L0: >7.4516), plus the FC1 condition

Nearest method: RP4 row F1 / O1 row C1

Obstruction: same 8.2856 template limit; no 13-core structure

Priority: 3

### Regime: R-D: k>=5, theta_max in (7.4516, 8.28], band requirements (L1: <=7.82 needs n(5.25)>=7; <=8.17 needs n(4.8)>=6; RP staircase above), FC1 companion (tau_2>7.049, tau_3>5.890), outside the DTLCOMMON tube

Nearest method: MP6b/MP7b/RP4 rows (count hypothesis fails by one square)

Obstruction: MP template limits 8.178860/7.828044 with controls N6/N7/NA; RP4 m=5 saturated capacity pattern; FC1 20-box witness (12 at 7.5 deg) lies here

Priority: 4

### Regime: R-E: k>=5, theta_max>8.28, outside FRAME/HALFVOID/VOIDBUDGET; contains E1, E1R, E1V (k=7)

Nearest method: FRAME (needs all frame squares >=37.8 deg), VOIDBUDGET, FC1-5tuple (E1 cost 4.130 < U)

Obstruction: E1 is an actual packing at U<V, so no exclusion at V is possible near it (target is L>=U, sharp); W*/W' R_perp witnesses at 93/20 (repaired P4); LPSUPPORT no certificate on E1 boxes

Priority: 5

## fifteen_core_closure_effect

Suppose the fifteen-core class is closed, meaning every packing with L <= V has k = n(1/64 rad) >= 3. This is conditional on TEAM-A-R01-STRUCT through A-JX. It also depends on TKPG, on family C's relaxation R, and on TA1/SC1 only if the F filter is used. Under that closure:

- Exactly regime R-A (k = 2, F <= D) disappears, and M1 is upgraded to n(1/64 rad) >= 3.
- In the band tables, the requirement for theta_max above 8.28 becomes n(1/64 rad) >= 3. Combined with L1, k = 3 then needs theta_max > 8.28 (RP3 C1) and k = 4 needs theta_max > 8.28 (RP4 F1). Nothing else changes.
- R-B, R-C, R-D and R-E remain between the closure and G, all within L in [4.5625, U).
- R-E contains E1 (k = 7) at U < V, so it cannot be emptied at V. The obligation there is the sharp bound L >= U, and R_perp-type methods are blocked above 93/20.
- The bound 4.5625, E1's placement and the status of G (unresolved) are unchanged.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map/COVERAGE_A.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map/coverage.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map/build_coverage.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map/check_coverage.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map/check_coverage.out
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map/cm_kernel.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map/inputs/e1_rational_at_V.49d4f23.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map/inputs/e1v_certificate.49d4f23.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map/inputs/witness_E1class_L465.8a8f82d.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map/inputs/robust_witness_E1tilts_L465.8a8f82d.json
