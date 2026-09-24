<!-- Materialized by the Team A spawner from the worker's structured final output (wf_8aad1c6b-831). -->

# Result: area-scope

Status: **exact-witness**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** independently audited (xaudit-area-scope). AS-MAP, M1-GAP, UG-LIMIT and M3-MARGINS are SOUND. The by-product lemma TEAM-A-R06-UG had a GAP in corollary (ii) (the proof failed for small L), which was REPAIRED by resolve/xaudit-area-scope-f0 (proof-gap severity; the repaired range of s' is proved).
- **Exact gain against the ACCEPTED scopes:** none. This is a scoping decision (P5).
  - Named uncovered target U1 = (45 ; 9^16), with test profiles TP0 (k = 3) and TP1 (k = 5), all exactly outside every accepted and candidate exclusion.
  - Three mechanisms for giving a 45-degree square positive weight were examined:
    - M1, a second band family at the same period: refuted exactly.
    - M2, a unit-type probe period (UG lemma): proved, but obstructed at L <= V for every tilt >= ~0.45 deg.
    - M3, coupling with line budgets: no robust margin.
- **Proposed contribution category (conditional):** method obstruction for the band-weight/area route at large single tilts, plus a small reusable lemma (UG, repaired) with no coverage.
- **Remaining gap:** U1/TP0/TP1 and the entire large-tilt complement. Integral (pointwise) or joint (disjointness) certificates would be needed; no method exists yet.
- **Proposed decision:** STOP the area/zone route now (no further area round). Reopening condition: an exact certification method for the pointwise covering problem (PW), or a proved zone-disjointness constraint that gives a 45-degree square positive contribution.

## Report

DECISION (b): NO FURTHER AREA-ZONE ROUND IS JUSTIFIED NOW. The full report is below and in REPORT.txt (the harness refused REPORT.md).

# area-scope: is a further area/zone round justified? (Team A run 20260924-06, A-20260924-012 rev 1, part 2)

- **Claim / family:** scoping decision for the area/zone route (ZB band weights). By-product candidate TEAM-A-R06-UG (`claim_ug.json`), with no coverage gain. No theorem promotion.
- **Base:** worktree HEAD d52f4619 (codex/team-a); master inputs at 8425ba2. ZB data: `20260923-03/rd-zone-2/r04/spec_ZB.json` (producer 1822393e). Coverage ledger: `20260923-04/coverage-map-v3/`.
- **Conventions:** 17 closed unit squares with disjoint interiors, boundary contact allowed, in [0,L]^2 with L <= V = 11689/2500. Tilts are unsigned, in [0,45] deg; w(t) = cos t + sin t. Profiles are sorted, and (y ; x^m ; (1/64 rad)^r) denotes the down-closed orthant. Chords are open. Probe points count only in open interiors. Floats appear only in `disc/` and are labelled HEURISTIC.

## 0. Decision

**Named uncovered target:** U1 = (45 ; 9^16), "every tilt but one is at most 9 deg".
- Test profiles: TP0 = (45, 6, 6 ; (1/64 rad)^14) (k=3) and TP1 = (45 ; 6^4 ; (1/64 rad)^12) (k=5).
- All three lie outside CM9, F15, H16-R3, FC1, ZB60, H16W and T12-RC (exact).

Three candidate mechanisms were tested for giving a 45-degree square a positive contribution:
- **M1, a second weight family on gap phases at the same period s: refuted exactly.** Capacity grows by 9 per unit of gap weight, and the 45-degree square gains at most 1.
- **M2, a unit-type probe period s' with gap d' < 1/sqrt2 (UG): new exact lemma, but obstructed.**
  - Every square of every tilt now meets a corner-phase probe. This recovers the FCUB threshold 4 + 1/sqrt2 exactly.
  - At L <= V, however, every admissible s' gives holes to all squares of tilt >= ~0.4535 deg.
  - Exact placements show the corner count cannot exclude U1, TP0, TP1, or even F15's domain.
  - A float game over general weights at 6 deg is far negative (HEURISTIC).
- **M3, coupling with line budgets: no robust margin (exact).** The idealised margin is 1.36e-5. A 6-degree band-row square has chord 0.864 on the critical line.

The only unrefuted idea is an integral (pointwise) unit-type count that uses the double-cover arms. No method exists to certify it: rd-zone-2 §9 could not certify (PW) at any T > 9.5.

## 1. Task 1: exact map (as_map.py -> as_map.out; COMPUTED_RIGOROUS)

The rules, evaluated with my own exact enclosures:

| Rule | Excludes |
|---|---|
| CM9 | w(tau_1) <= 2289/2000 |
| F15 | k <= 2 |
| H16-R3 | w(tau_2) <= 5479/5000 |
| FC1 b-sum | sum of the three largest 1/w(tau) > V-2 |
| ZB60 | the 60 orthants |
| H16W | w(tau_3) <= 21/20 |
| T12-RC | k = 4 and tau_1 <= 12 |

First uncovered tau_1 (grid 1/4 deg, all rules):

| family | x=6 | 7 | 8 | 9 | 9.5 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|
| A (y;x^16) | 10.75 | 10.75 | 10.75 | 10.75 | 10.0 | 10 | 11 | 12 |
| B (y,y;x^15) | 10.0 | 10.0 | 10.0 | 10.0 | 9.75 | 10 | 11 | 12 |
| k=3 | 21.25 | 21.25 | 21.25 | 21.25 | 20.25 | 18.25 | 16.25 | 12.75 |
| k=4 | 19.25 | 19.25 | 19.25 | 19.25 | 18.25 | 16.25 | 12.25 | 12.25 |
| k=5 | 17.25 | 17.25 | 17.25 | 17.25 | 16.25 | 12.25 | 11 | 12 |
| k=7 | 14.25 | 14.25 | 14.25 | 14.25 | 12.25 | 10 | 11 | 12 |
| k=9 | 10.75 | 10.75 | 10.75 | 10.75 | 10.0 | 10 | 11 | 12 |

- Above this staircase, every tau_1 up to 45 is uncovered.
- There were no undecided cases, and the E1 control passes: E1 is excluded by no rule and lies outside U1.

## 2. Mechanisms

A **separable certificate** has the form sum_i L(t_i) > E_nu(capacity), with per-square infima; WB, KW, ZB and ZC are all of this form. It is refuted by one placement per square, overlaps allowed.

### M1 (as_m1_gap.py, PASS)

Exact facts:
- (G1) The gap-centre phase p* = (d/2,d/2) has 25 points; every non-band phase has at least 20.
- (G2) Three placements inside [0,V]^2:
  - A0 (tilt 0) and X6 (tilt 2atan(13/250), width in (5479/5000, w(6 deg))), both centred at (3/5,3/5). Each contains the closed band cell B_00 and misses the other 15, so N_p = 1 for every p in Pi. Each covers exactly 1 gap-centre point.
  - E45 at g_11 misses all band cells and covers 1 gap-centre point.

Consequences (PROVED):
- For nu = (1-lam)W + lam·delta_{p*}, the per-square sum is 16 + lam <= 16 + 9 lam.
- For a general non-band measure: averaging over the window J gives kappa = (1+(1-s)/(s+d-1))^2 = 1.044052 < 9/8. E45 covers at most 2 points of any coset, so (45;0^16) stays unexcluded for every lam.

### M2 / UG (as_ug.py, PASS; claim_ug.json)

**Hypotheses.** 0 < d' = L-4s', 2d'^2 < 1, h' = s'-d' > 0, 2h'^2 < 1, 5s' > L. There are four corner phases {d',s'}^2, each with 16 probes.
- **UG1 (PROVED):** every unit square of any tilt contains a probe of some corner phase. The union of the corner lattices is X x X with gaps <= d', and the inscribed disc of radius 1/2 meets it.
- **UG2 (PROVED):** if w < 1/s', then N_p >= 1 at every phase.
- **Theorem UG (PROVED):** at most 15 squares have w < 1/s', since 64 >= 17 + 3a.
- **Corollaries:** at L <= V, at least two widths are >= 100000/99213 (about 0.4535 deg). For every L < 4 + 1/sqrt2, no packing has 16 axis-parallel squares, which is sharp at FCUB.

**Exact limitation at L <= V:**
- (L-a) w(1/64 rad)(V-1/sqrt2) > 4, so every admissible s' exceeds 1/w(1/64 rad).
- (L-b) Squares with corner count 3 exist: tilt 2atan(1/128) at (2.1954, 2.1906), and tilt 2atan(13/250) at (1.4895, 1.4895).
- (L-c) E45 at the gap-cell centre has count 4; shifted by (1/20,0) it has count 2.
- (L-d) So the corner count is at most 50 <= 64 on U1, TP0, TP1 and (45;(1/64 rad)^16).

**HEURISTIC float game at 6 deg:** best values are -0.75 (plain) and -0.42 (zone) at s' = 0.993, and -0.88 / -0.48 at s' = 1. A +0.07 at 1 deg is a discretisation artefact.

### M3 (as_m3_margins.py, PASS)

- The idealised margin is 4 + sqrt2 + 4s - 2V, which lies in [1.350e-5, 1.360e-5].
- A 6-degree square centred at (o, 2s - 46/100) contains B_01 and misses the other band cells, yet its chord on y = 2s is 0.864317.
- The H16-R3 grid condition 4 + 5w - 4w^2 > V holds at w0 with margin 1809/6250000, but is negative (< -2.26e-4) for every width >= w(5.8 deg).

## 3. Deliverable (b)

**Obstruction package:**
1. R45.
2. Proposition M1.
3. UG (L-a) to (L-d).
4. The M3 margins.

**Structural reason** (exact for the exhibited placements, HEURISTIC in general): capacity 16 per phase against 17 squares leaves slack 1. The exceptional square's minimum is at most the deficit of about two holes.

**Reopening criteria:**
- (R1) An exact infeasibility certificate for the pointwise unit-type count on TP0 or TP1, using the arms.
  - Cheap first step: a float witness search, about 1 worker-hour.
  - No full round is costed, because no certification method exists.
- (R2) A zone/E disjointness lemma with an exact certificate.

A ZB-style weight round, at about 2.5 CPU hours per weight, would only chase thresholds.

## Reproduction

Run `./final_checks.sh` in the area-scope directory. All checks pass, about 20 s.

## Controls

as_controls.py C1 to C6 all pass. E1 is never excluded. UG is consistent with E1 and FCUB.

## Coverage

None gained. U1, TP0 and TP1 stay open. G is unresolved, and E1 is not assumed optimal.

## Exact statements

- **AS-MAP** [COMPUTED_RIGOROUS] (sorted unsigned tilt profiles; rules at L<=V=11689/2500; tail 1/64 rad exact; no undecided cases): On the 1/4-degree grid, the profiles U1=(45;9^16), U1b=(45;6^16), TP0=(45,6,6;(1/64rad)^14) and TP1=(45;6^4;(1/64rad)^12) are excluded by none of CM9, F15, H16-R3, FC1 b-sum, ZB60, H16W or T12-RC. The first uncovered tau_1 for the mixed families is tabulated. E1 is excluded by no rule.
  Replay: cd teams/team-a/runs/20260924-06/area-scope && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 as_map.py
- **M1-GAP** [PROVED] (period s=3937/4000 probe counts, all mixtures; relaxation (overlaps allowed), not packings): Let W be any probability measure on the band phases Pi, let lam be in [0,1], and let nu=(1-lam)W+lam*delta_(d/2,d/2). The explicit placements A0 (tilt 0), X6 (tilt 2atan(13/250)) and E45 (at g_11) give a per-square sum of 16+lam, which is at most the capacity 16+9lam. Hence no separable count excludes U1, TP0 or TP1. For every phase measure of period s (band plus non-band), the separable count cannot exclude (45;0^16), since kappa=(1+(1-s)/(s+d-1))^2<9/8.
  Replay: cd teams/team-a/runs/20260924-06/area-scope && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 as_m1_gap.py
- **TEAM-A-R06-UG** [PROVED] (all admissible packings in [0,L]^2; closed squares, disjoint interiors, boundary contact allowed): Suppose 0<d'=L-4s', 2d'^2<1, h'=s'-d'>0, 2h'^2<1 and 5s'>L. Then every unit square of any orientation in [0,L]^2 contains, in its interior, a probe of one of the four corner phases {d',s'}^2, each of which has 16 probes. In every admissible 17-packing at most 15 squares have w(t)<1/s'. Corollaries: at L<=V at least two widths are >=100000/99213; for every L<4+1/sqrt2 no packing has 16 axis-parallel squares.
  Replay: cd teams/team-a/runs/20260924-06/area-scope && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 as_ug.py
- **UG-LIMIT** [COMPUTED_RIGOROUS] (unit-type period, corner-phase measure; relaxation placements, not packings): At L=V: w(1/64 rad)(V-1/sqrt2)>4, so every admissible s' exceeds 1/w(1/64 rad). At s'=993/1000, a square of tilt 2atan(1/128) centred at (21954/10000,21906/10000) and a square of tilt 2atan(13/250) at (3s'/2,3s'/2) each have total corner count 3. E45 at the gap-cell centre shifted by (1/20,0) has count 2. So the corner-atom separable count is at most 50<=64 on U1, TP0, TP1 and (45;(1/64rad)^16).
  Replay: cd teams/team-a/runs/20260924-06/area-scope && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 as_ug.py
- **UG-GAME** [HEURISTIC] (float discovery, 6x6 cells, 16x16 centres): For general cell weights at s' in {0.993,1} and t=6 deg, the best separable value is far negative: -0.75 plain and -0.42 zone at s'=0.993.
  Replay: cd teams/team-a/runs/20260924-06/area-scope && /opt/homebrew/bin/python3 disc/flt_ug_game.py 0.993 6 6 16
- **M3-MARGINS** [COMPUTED_RIGOROUS] (exact arithmetic facts about the line-coupling mechanism): 4+sqrt2+4s-2V lies in [1.350e-5,1.360e-5]. A square of tilt 2atan(13/250) centred at (o,2s-46/100) contains B_01, misses the other band cells, lies in [0,V]^2, and has open chord 0.864317 on y=2s. The quantity 4+5w-4w^2-V equals 1809/6250000 at w=5479/5000 and is <-2.26e-4 for every w>=w(5.8 deg).
  Replay: cd teams/team-a/runs/20260924-06/area-scope && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 as_m3_margins.py

## Remaining gap

U1=(45;9^16), TP0 and TP1 remain open. The accepted frontier for one exceptional square is H16-R3 (tau_2>5.7912), and the candidate ZB staircase stops at tau_1<=10.5 over 9^16. The area/zone route needs an integral (pointwise) or joint (disjointness) certificate method (R1/R2) before a round is justified. The general-weight separable UG question is settled only heuristically. G is unresolved.
