<!-- Materialized by the Team A spawner from the worker's structured final output. -->

# Result — coverage-map-v3

## Summary

I built coverage ledger v3 (TEAM-A-R04-COVMAP3, candidate) on the master state at be99299. It proves no new theorem about packings.

**Checks.** The checker passes 7329 exact checks with 0 failures; all 6 mutation controls were caught. E1 has 7 tilted squares and is excluded by no rule at any level, including the hypothetical WIP one.

**Accepted level.**
- At the accepted level (CM9, F15, WP147, plus FC1, M1 and FF1 carried over from earlier audits), the surviving profiles are exactly those with w(tau_1) > 2289/2000 (tau_1 > 9.0260 deg), tau_3 > 1/64 rad, and b(tau_1)+b(tau_2)+b(tau_3) <= V-2.
- The only region this level adds beyond CM9 + F15 is FC1's 3-term form. I derive it from FC1's main theorem; master's claim text states only the uniform form.
- RP3, RP4, MP6, MP7, O1, FF1, M1 and RD-EXT exclude nothing outside CM9 + F15. All NURP rows lie inside the Team-A-audited level L1.

**Tilt thresholds by k** (tau_1 must exceed the value when exactly k tilts exceed 1/64 rad):
- Accepted level: 9.0260 for every k >= 3; k <= 2 is impossible.
- Team-A-audited level (not master-accepted): 11.18 for k = 3, 4 (AREA-W), 9.0260 for k >= 5. CM9 now supersedes every v2 threshold for k >= 5.
- H16-R3 is conditional. It adds tau_2 > 5.79 and removes M1+ and the T16 rows.

**C14.** A complete closure would empty the k = 3 slice, forcing four tilted squares. It would change nothing for k >= 4, E1, the 147/32 bound, or G/OPT.

**Frontier ranking.**
1. k = 3: the open C14 cases and dependency acceptance.
2. The moderate band, k >= 5 and tau_1 up to about 12.5: rd-zone-2 is work in progress, and its own covering witness blocks it at 10.25.
3. k = 4: the C13 results.
4. Large and mixed angles including E1: the main gap, where G is decided.

## Report

REPORT -- coverage-map-v3 (Team A, run 20260923-04)
The harness refused the full REPORT.md write, so this report is REPORT.txt; REPORT.md is only a pointer. The full ledger is COVERAGE_A3.md.

CLAIM
- TEAM-A-R04-COVMAP3 (claim.json), a coverage synthesis. It proves no new theorem about packings.
- Status: candidate. A non-author audit is pending.

INPUTS
- Master canonical state be99299 (control/STATUS.md, control/claims.json) and the state review 4c58761.
- Team A coverage-map-v2 code (cm2_kernel.py, cmap2.py), reused read-only. Its sha256 is pinned and equals the blobs at 061367e and at HEAD 26a6f15. The v2 data inputs are pinned through coverage2.json input_pins.
- Team reports read at HEAD 26a6f15: c14-merge, c14r2-shards mov-b/mov-c, c14-orbit20, xaudit-b-h16, rd-area, xaudit-rd-area, c13-residual, xaudit-c13-residual.
- rd-zone-2 and c13-residual-2 were interrupted. I read them as work in progress only, never as evidence.
- No producer or auditor checker was imported or run.

DOMAIN
- Sorted unsigned folded tilt profiles tau_1 >= ... >= tau_17 of admissible packings of 17 closed unit squares in [0,L]^2, with 147/32 <= L <= V = 11689/2500.
- Interiors are disjoint and boundary contact is allowed. Excluded sets are closed.
- k = #{tau_i > 1/64 rad}.
- Profile level only. The C14/C13 hole-pattern cuts and Team B's non-profile results are listed but not represented, so each complement is an over-approximation.

LEVELS (cumulative)
- BASE: CM9 + F15.
- L0 (ACCEPTED): CM9, F15, and WP147 on L; RC1 gives no coverage. Also the inherited FC1 (uniform form and its 3-term corollary of thm:main), M1, and FF1.
- L0H: L0 plus H16-R3 (CONDITIONAL; master review pending).
- L1 (Team-A-audited, not master-accepted): L0 plus AREA-U and AREA-W (the C13-AREA = BGA budgets), M1+, T16, T15, T15NU, NUFF1(+RB), RD-EXT.
- L1H: L1 plus H16.
- L2: L1H plus RP3, RP4, MP6, MP7, NURP, O1.
- WIPX: hypothetical. L1H plus the rd-zone-2 work-in-progress statements. Not evidence, not a union.

RESULTS (COMPUTED_RIGOROUS; exact Fraction arithmetic, outward-rounded enclosures)

R1. Accepted complement, exact.
- The surviving profiles at L0 are exactly those with w(tau_1) > 2289/2000, tau_3 > 1/64 rad, and b(tau_1)+b(tau_2)+b(tau_3) <= V-2.
- L0H adds w(tau_2) > 5479/5000.
- Threshold enclosures, from two kernels: t_CM9 in (9.0260069, 9.0260070) deg; t_H16 in (5.7912184, 5.7912185) deg.
- FC1-bsum proof: for any ordered 5-chain, cost = sum b + mu(first) + mu(last). Since b + mu = (w + 1/w)/2 >= 1, cost >= 2 + b(tau_1)+b(tau_2)+b(tau_3). So a b-sum above V-2 >= L-2 excludes the packing.

R2. Per-k thresholds. With exactly k tilts > 1/64 rad, tau_1 > T*(k), sharp to 1e-4 deg for each rule set.
- L0 = L0H: k <= 2 is empty; T* = 9.0260 for every k >= 3.
- L1 = L1H = L2: T* = 11.18 for k = 3, 4 (AREA-W) and 9.0260 for k >= 5 (CM9).
- The accepted CM9 supersedes every v2 threshold for k >= 5 (9.00 down to 7.4516).
- WIPX, not evidence: 17.46, 12.5, 11.18, 10.4, 10, 9.75 for k = 3..8, and 9.5 for k >= 9.

R3. Subsumption.
- Every generator of RP3 (12), RP4 (13), MP6a/b, MP7a/b, O1 (12), FF1 and its two instances, M1, FC1-uniform and RD-EXT lies inside CM9 + F15.
- All 192 NURP rows lie inside L1, so L2 = L1H on profiles.

R4. What is new relative to CM9 + F15. Each item has an exact witness profile; unlisted tilts are 0.
- L0: only the FC1-bsum region. Witness (10, 6, 1). Its staircase forces tau_2 > 6.69 when tau_1 <= 9.05, falling to tau_2 > 0.92 at tau_1 = 45.
- H16: the region w(tau_2) <= 5479/5000. Witness (30, 3, 3). It dominates FC1-bsum from tau_1 >= 11.5 and subsumes M1+ and all T16 rows.
- L1, AREA-W: removes k = 3, 4 with tau_1 in (9.026, 11.18].
- L1, AREA-U (witness (9.05, 9, 9, 9, 9)): tau_1 <= 11.18 forces k >= 5; tau_1 <= 9.5 forces n(5) >= 5.
- L1, orthant rows outside L0H: NUFF1 290/499, NUFF1_RB 68/94, T15 19/47, T15NU 9/53.

R5. E1.
- E1V (exact at V) and E1 at U: k = 7, six tilts at 39.80496 deg and one at 36.62379 deg.
- Excluded by no rule at any level, including WIPX.
- Margins: width 1.4084 against 1.1445; b-sum 2.1301 against 2.6756; both budget sums 10 against 16.

R6. Tables. The tau_2 staircases (k = 3..8) and requirement tables at L0, L0H, L1, L1H and WIPX are in coverage3.json and summarised in COVERAGE_A3.md section 3.

R7. A complete C14 closure (CONDITIONAL) would empty k = 3, giving n(1/64) >= 4. It would change nothing for k >= 4, for E1, for the bound 147/32, or for G/OPT.

NON-PROFILE LEDGER (CONDITIONAL; copied from the reports, not recomputed)
- C14, two-kernel common closure: 19/21 constant and 175/190 moving hole orbits excluded.
- C14, open: si 12, si 20, and moving orbits 4, 8, 30, 111, 112, 120, 123, 136, 138, 155, 166, 168, 182, 185, 186.
- C14 round 2, checked by the producer kernel only: 166, 168 and 182 closed decoupled; 185 closed only with coupled rows.
- si 20: Lemma S1 kills all 10 relaxation witnesses. The adversary found one gap (LOST). The certified tiling is partial: pp 0.41, pm 0.21, mm not started.
- C13: T12-C holds, i.e. no constant hole pattern with tau_1 <= 12.

FRONTIER RANKING
1. k = 3: the C14 gates (master acceptance of C14-TOK/C14X, the coupled-row kernel, si 12, the si 20 tiling, the open moving orbits).
2. The moderate band, k >= 5 and tau_1 in (9.026, about 12.5]: rd-zone-2 is work in progress, and its own covering witness blocks it at 10.25.
3. k = 4: C13.
4. Large and mixed angles including E1: the main gap, where G is decided.

REPLAY (from teams/team-a/runs/20260923-04/coverage-map-v3/; never -O)
  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 build_coverage3.py
  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 check_coverage3.py
  PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 mutate_check.py

Recorded results:
- coverage3.json sha256 af63b9b60c106b74cd76e68513b217bac7d999ab923ffeab519526f64b8e17ae.
- check_coverage3.out: 7329 checks passed, 0 failed, "COVERAGE3 CHECK: ALL PASS", exit 0.
- mutate_check.out: 6 of 6 mutations detected.

The checker's layer B is an independent kernel (its own Machin pi and Taylor sin/cos). It re-checks the whole L0/L0H complement, and checks E1 by exact squared widths computed from the raw rotation data.

VULNERABLE STEPS
- The ledger relies on the v2 rule model; its budgets are not master-accepted.
- The non-profile statuses are transcribed, not recomputed.
- The FC1 3-term corollary is not verbatim in the canonical claim text. If master restricts FC1 to that text, L0 = BASE and nothing else changes.

REMAINING GAP
No packing is newly excluded. G and OPT are unresolved, and the interval 147/32 <= s_17 <= U is unchanged.
