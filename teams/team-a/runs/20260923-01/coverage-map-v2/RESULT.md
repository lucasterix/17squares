<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_ada48bba-bae). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — coverage-map-v2

## Summary

I updated the exact coverage map (v2) with this run's results, taking all inputs from commit 7bac6d4. My checker passes: 7866 exact checks, 0 failures.

Every profile-level result is modelled as a down-closed set of sorted tilt profiles. That turns "every packing with k tilted squares and tau_1 <= T is excluded" into a check on one maximal profile, done in exact Fraction arithmetic. Each survival claim is backed by an explicit profile that escapes every rule.

Main findings:
- **Fifteen-core closure:** it removes regime R-A at level A1 (Team-A-audited, not master-accepted). Route I-R carries this level; it uses SC1 but not STRUCT. Routes II and III are independent support whose pinned replays are still pending. Route I-X needs STRUCT but not SC1, so it only matters if SC1 fails.
- **F1, the main structural finding:** every exclusion from RP3, RP4, MP6/MP7, O1 and C13-NURP (238 orthants, counting FF1, M1 and FC1-uniform) already lies inside the A1 union. The uniform area budget or FC1 covers each one. The smallest margin is MP7b's: 0.9707001 against 16h^2 = 0.9655028. So the profile-level map no longer depends on any master theorem. MP6/MP7 are only a fallback if the area budget fails.
- **Sharp thresholds at A1:** for exactly k tilts above 1/64 rad, tau_1 must exceed T*(k), each sharp to 1e-4 deg. T*(k) is 11.18 for k=3 and 4, 9 for k=5, 8.5 for k=6, 8.25 for k=7, 7.75 for k=8, 7.5 for k=9 and 7.4516 for k>=10; k<=2 is impossible.
- **Row check:** all 45 T16 and 47 T15 rows of the fourteen-core map re-certify exactly; the adversaries had replayed only the quoted rows.
- **E1:** it is excluded at no level and sits in regime R-E'. An early encoding bug was caught by this E1 control and is fixed.
- **FCUB:** placed as an upper witness only.
- **Pending, not used:** HP-CLASS and PAT (GAP), EXT-XA (no adversary yet), VBC14 (audit pending), and the running c14-struct-decide.

G is unresolved and the recorded lower bound stays 4.5625.

## Report

REPORT -- coverage-map-v2 (Team A, run 20260923-01, wave 5)
(The harness refused a REPORT.md write, so this is the report; the same text is in REPORT.txt. REPORT.md in the directory is an early IN-PROGRESS stub, superseded by REPORT.txt.)

# Claim or experiment
- Claim ID / approach family: TEAM-A-R02-COVMAP2 (claim.json). This is a coverage synthesis. It proves no new packing theorem.
- Producer and inputs: worker coverage-map-v2. All inputs were read at 7bac6d4. The checker proves byte equality of every data file with its blob at 7bac6d4, and of Team B's E1 file with its blob at 49d4f23.
- Not used: the untracked, still-running c14-struct-decide, and all wave-5 outputs.
- Status: candidate. check_coverage2.py: 7866 checks passed, 0 failed, "COVERAGE2 CHECK: ALL PASS". A non-author adversary is pending.
- Domain: sorted unsigned folded tilt profiles of admissible 17-square packings in [0,L]^2, L <= V = 11689/2500. Interiors are disjoint and boundary contact is allowed. Every excluded set is a closed orthant or a budget set, as in the sources.
- The map is profile-level. SC1 (at A0), Team B's FRAME/HALFVOID/VOIDBUDGET/DTLCOMMON and the hole-geometry results are non-profile and not represented. So the complement given here is an over-approximation.
- Levels:
  - A0: inherited-audited results.
  - A1: A0 plus Team-A candidates with a SOUND non-author adversary and no dependence on RP/MP/STRUCT/RP4O1: FIFTEEN, M1+, the T16 and T15 rows, T15NU, NUFF1, and the uniform and edge-weight band-area budgets (C13-AREA = BGA, with the certified curves of C13 and BGA).
  - A2noMP: A1 plus RP3/RP4, NURP and Team B's results.
  - A2: A2noMP plus MP6/MP7.
  - A3: A2 plus O1.

# Results
R1. Fifteen-core closure. R-A disappears at A1 (Team-A-audited, not master-accepted).
- Route I-R carries the level. It uses TKPG, TA1, family C's R, T1 and SC1, but not STRUCT. Its certificates are pinned by 108 SHA-256 values and replayed by two non-author kernels.
- Route II (no T1, no STRUCT; pin-route2 pending) and Route III (no R, no T1, no STRUCT; uses AH1 and CF1; r=0 pinned replay pending) give independent support.
- Route I-X uses STRUCT but not SC1. It is CONDITIONAL on STRUCT (A3) and matters only if SC1 fails.
- Result: n(1/64 rad) >= 3 at L <= V.
- Single points of failure: TKPG, the TA1 steps, gamma+d < sqrt2, and s <= ell(1/64).
- Without FIFTEEN, k = 2 would still need tau_1 > 13.81 (T15 row at 0.9 deg).

R2 (F1, RIGOROUS). Every orthant of RP3 C1-C12, RP4 F1-F13, MP6a/b, MP7a/b, O1 C1-C12 and C13-NURP lies inside the A1 union.
- 238 orthants are subsumed in total. 172 are covered by the uniform-area envelope and 66 by FC1-bsum. The 66 are 64 pure-FC1 NURP rows, which reproduces the adversary's note N3, plus M1 and FC1-uniform.
- FF1 and its two certified instances are also covered, by the uniform-area envelope.
- The smallest margin is MP7b's: 6*262929/5000000 + 11*595623/10000000 = 0.9707001 > 16h^2 = 0.9655028.
- Consequence: A1 = A2 = A3 as profile sets.
- Ablation: without the uniform budget, MP6/MP7 give the k = 5, 6 thresholds 8.17 and 7.82 (the fallback).

R3 (F2: PROVED by down-closure, with RIGOROUS exact evaluation). Every packing at L <= V with exactly k tilts > 1/64 rad has tau_1 > T*(k):

| k | T*(k) (deg) | rule |
|---|---|---|
| <= 2 | impossible | FIFTEEN, M1 |
| 3, 4 | 11.18 | edge-weight budget |
| 5 | 9 | uniform budget |
| 6 | 8.5 | uniform budget |
| 7 | 8.25 | uniform budget |
| 8 | 7.75 | uniform budget |
| 9 | 7.5 | uniform budget |
| >= 10 | 7.4516 | FC1 |

- Each threshold is sharp for the rule set to 1e-4 deg: a witness profile at T*+1e-4 escapes every true rule.
- v1-L1 had 8.28, 8.28, 8.17, 7.82 and 7.45.
- If tau_1 <= 8.28, then k >= 7.
- If tau_1 <= 8: n(5) >= 8, n(5.25) >= 7, n(6) >= 4.

R4 (F3). The requirement table, the tau_2 staircases and the tau_3 tables are in coverage2.json. Example for k = 3: tau_1 <= 12 forces tau_2 > 10.25 and tau_3 > 8.5.

R5. Residual regimes. Each is nonempty as a profile set, shown by explicit checked profiles.
- R-B': k = 3, tau_1 > 11.18.
- R-C': k = 4, tau_1 > 11.18.
- R-D': 7.4516 < tau_1 <= 8.28 and k >= 7.
- R-E': k >= 5 and tau_1 > 8.28. This regime contains E1.

R6. E1 (RIGOROUS): no rule at any level excludes E1, in either the legacy data or the exact packing at V. An early encoding bug made FC1-uniform exclude everything; this E1 control caught it, and it is fixed.

R7. All 45 T16 rows and 47 T15 rows re-certify exactly from Theorems 5.2 and 5.4. Negative control: every T15 row fails at +0.5 deg.

R8. FCUB is placed as an upper witness only. Conditionally on FIFTEEN, the fifteen-core class threshold lies in (V, 4+1/sqrt2].

# Proof
- Each rule excludes a down-closed set. For the budgets I use the monotone envelope Mbar <= lb, whose excluded set is a subset of the true budget set.
- A union of down-closed sets is down-closed, so every excluded slice reduces to the maximal profile Pmax(k,T).
- Budget identity: a near-axis square contains a side-s axis core, which meets J_per^2 in exactly h^2. The squares' interiors are disjoint, and J^2 ∩ [0,V]^2 has area 16h^2.
- The C13 and BGA curves are lower bounds of the same function m(t). Each piece equals the adversary's re-certified value: 177/177, 99/99 and 94/94.

# Reproduction
Run from teams/team-a/runs/20260923-01/coverage-map-v2:
- PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 cm2_kernel.py
- PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 build_coverage2.py
  (coverage2.json sha256 b22a77c2...ccd0864)
- PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 check_coverage2.py
  (expected: COVERAGE2 CHECK: ALL PASS)

# Adversarial checks
- E1 was checked at every level.
- FCUB best_forced is flagged by FIFTEEN, which is correct because it has L > V.
- T15 negative control and envelope-survival at +1e-4.
- 6000 random profiles (COMPUTED).
- No producer or auditor code was imported.
- Vulnerable steps for my adversary: the envelope direction and closed piece endpoints; that both curves bound the same m(t); that near-axis squares get lb = 1 in both budgets.

# Remaining gap
- Every A1 input except FC1/M1/FF1 is a candidate, not master-accepted.
- The budget identity and the two certified curves are load-bearing for k = 3..9.
- Frontier ranking: R-B', R-C', R-D', then R-E'. R-E' contains E1, so it needs a sharp L >= U argument.
- G is unresolved. The recorded lower bound stays 73/16. Lean is untouched.

### Regime: R-B' (k = 3 tilts > 1/64 rad; tau_1 > 11.18 deg; staircase tau_1<=T1 => tau_2 > x(T1): 12:10.25, 15:8.25, 20:5.75, 30:2, 45:1.28; tau_3 tables; uniform deficit >= 1; FC1)

Nearest method: Edge-weight area budget (C13-AREA Thm 3.6), exhausted at 11.18 (11.22 pending); HOME/LINE/PAT (pending GAP repair) would give t_max > 28 for 17 of 21 constant-hole orbits

Obstruction: 19 exact level-A+L relaxation witnesses (e.g. HOME 0033: 44.96/18.92/18.92) escape every profile rule and fail only the R14 windows/LP; the 4 same-column orbits and the moving-hole patterns have neither a witness nor an exclusion

Priority: 1

### Regime: R-C' (k = 4; tau_1 > 11.18; staircase 12:9.0, 15:7.25, 20:5.5, 30:2; tau_1<=12 => tau_3 > 7)

Nearest method: Edge-weight budget (C13-AREA-RC), T15NU/NUFF1 rows; c13-residual (wave 5) with three-hole patterns, per-box BGA and line packing

Obstruction: Weaker 13-core token structure (exact refutations W13-DIAG, W13-SWEEP, W13-XK); the 1-D demand budget is vacuous (Prop 4.3)

Priority: 2

### Regime: R-D' (7.4516 < tau_1 <= 8.28 and k >= 7; k=7 only in (8.25,8.28], k=8 > 7.75, k=9 > 7.5; tau_1<=8 => n(5)>=8, n(5.25)>=7, n(6)>=4)

Nearest method: Uniform area budget (deficit >= 1 needed) and FC1; RP/MP are now subsumed and add nothing; rd-area (wave 5)

Obstruction: The budget is fractional (SOLUTION ceiling); the FC1 20-box relaxation witness; ten squares at 7.46 deg already escape every profile rule

Priority: 3

### Regime: R-E' (k >= 5, tau_1 > 8.28; k=5 needs > 9, k=6 > 8.5; budgets are void above 27.25 deg)

Nearest method: Budgets up to 27.25 deg, FRAME/VOIDBUDGET (non-profile, A2), FC1

Obstruction: E1 itself (actual packing at U < V, k = 7, excluded by nothing at any level); W*/W' R_perp witnesses; LPSUPPORT

Priority: 4 (G is decided here; needs a sharp L >= U argument)

## fifteen_core_closure_effect

Regime R-A (k = 2, F <= D) disappears at level A1 (Team-A-audited, not master-accepted): every packing at L <= V has at least three tilts > 1/64 rad.

Which route gives which status:
- Route I-R carries the level. It uses TKPG, TA1, family C's R, T1 and SC1, but not STRUCT. Its certificates are fully pinned and replayed by two non-author kernels.
- Route II is independent support. It needs SC1 and R but not T1 or STRUCT; its pinned replay (pin-route2) is pending.
- Route III is independent support. It needs SC1, AH1 and CF1 but not R, T1 or STRUCT; its r=0 pinned replay (pin-route3) is pending.
- Route I-X needs STRUCT but not SC1. It is CONDITIONAL on STRUCT (level A3) and carries the result only if SC1 fails.

Single points of failure are TKPG, the TA1 steps and the two constants gamma+d < sqrt2 and s <= ell(1/64).

Without the closure, k = 2 would still need tau_1 > 13.81 (T15 row at 0.9 deg).

The FCUB upper witness shows the fifteen-core class is nonempty at 4+1/sqrt2. So, conditionally on the closure, the class threshold lies in (V, 4+1/sqrt2].

The closure removes one count slice only. E1 has k = 7, so G is not affected.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map-v2/COVERAGE_A2.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map-v2/coverage2.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map-v2/claim.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map-v2/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map-v2/REPORT.md
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map-v2/cm2_kernel.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map-v2/cmap2.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map-v2/build_coverage2.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map-v2/check_coverage2.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map-v2/build.out
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/coverage-map-v2/check_coverage2.out
