# COVERAGE_A — exact coverage map at L <= V (Team A, run 20260923-01, wave 2)

Worker `coverage-map`. This is a synthesis. It proves no new theorem about
packings and claims no coverage beyond the literal statements it cites. The
few small facts it adds (Section 7) are labelled and checked exactly by
`check_coverage.py`. Machine-readable form: `coverage.json`, written by
`build_coverage.py`.

Inputs (read-only):

- `control/STATUS.md` and `control/claims.json` (worktree, identical to the run baseline).
- The master theorem files: `CHORD_CORE_THEOREM.tex` (sha256 `0bb38b66…266c02`, the audited blob of `c91f22d4`) and `ADJACENT_CHORD_THEOREM.tex` (sha256 `764eca27…d60b6`, the blob of `4973931`).
- Team A results at `8a8f82d`: `RP4_AUDIT_VERDICT.md`, plus `mp-audit-analytic`, `mp-audit-replay`, `adversary-struct`, `adversary-rp4o1`, `xaudit-b-{struct,lp,dtl}` and the `resolve/*` RESOLUTION files.
- Team B material at `49d4f23`: `HANDOFF.md`, `COVERAGE.md`, the offered claims, and the exact E1 packings at V.
- Archive: `FIVE_CHAIN.tex` (FC1), `F1_THEOREM.md` (FF1) and their audit reports.

No producer or auditor code was imported or run. The data files copied into `inputs/` were taken with `git show` and are hash-pinned in the checker.

## 1. Coordinates

Everything is taken at `L <= V = 11689/2500`, with closed unit squares, disjoint interiors and boundary contact allowed.

For a packing, sort its unsigned folded tilts (`fold t = dist(t, (pi/2)Z)`, in degrees) as

    tau_1 >= tau_2 >= ... >= tau_17,   theta_max = tau_1,
    n(delta) = #{i : tau_i > delta}  (strict),   so  n(delta) <= m  <=>  tau_{m+1} <= delta,
    k = n(1/64 rad)   (1/64 rad = 0.8952466 deg).

Every tilt-count theorem in the project has the literal form "no packing with `L <= V` has all tilts `<= beta` and at most `m` tilts `> delta`". Such a **count rule** `(m, delta, beta)` removes the orthant

    E(m, delta, beta) = { tau_1 <= beta  and  tau_{m+1} <= delta },

with both inequalities non-strict, exactly as in the sources. The union of the count rules at one status level is therefore described exactly by a **band table**. The table splits `theta_max` into bands `(lo, hi]` at the rule values `beta`. In each band a packing escapes every rule if and only if it satisfies the listed requirements `n(delta) >= c`, after redundant requirements are removed. The checker proves that each table is logically equivalent to its rules.

The results that are not count rules keep their own coordinates:

- L1: `L`.
- SC1 (fifteen-core class): the footprint sum `F = f(w(tau_1)) + f(w(tau_2))`.
- FRAME and HALFVOID: the tilts of the frame squares.
- VOIDBUDGET: the number of all-apex walls and of clean triangles.
- DTLCOMMON: the spread of the signed angles around a common tilt.

## 2. Results and their exact excluded sets

Status levels (cumulative):

- **L0**: inherited-audited (`claims.json`).
- **L1**: L0, plus results audited SOUND by a non-author team audit but not master-accepted.
- **L2**: L1, plus candidates with a SOUND non-author audit that are conditional.
- **H15**: the hypothetical fifteen-core closure. This is a scenario, not a result.

| Result | Excluded set (at L <= V) | Level / status | Dependencies |
|---|---|---|---|
| L1 | `L < 73/16` | L0 inherited-certified | — |
| FC1 uniform | `tau_1 <= 7.45` | L0 | — |
| FC1 thm:main, literal five-tuple form (`FC1-5tuple`) | `b(tau_1)+b(tau_2)+b(tau_3)+e(tau_16)+e(tau_17) > V`, with `b = 1/w`, `e = (w+1/w)/2`, `w = cos+sin` (the minimum five-tuple cost). The union uses the weaker form `b(tau_1)+b(tau_2)+b(tau_3) > V-2`. It contains FC1 uniform (the exact threshold is `beta_FC1` in `(7.451628, 7.451629)` deg), cor:count for every `m`, and M1. | L0 (FC1 audit T1/T2) | — |
| M1 | `tau_2 <= 1/64 rad` | L0 | — |
| FF1 | `(m=3, 1/64 rad, 8.03)` | L0 | FC1 |
| FF1 evidence instances | `(3, 0.5 deg, 8.14)` and `(3, 0, 8.28)`, from the certified thresholds 8.141671 and 8.289282, rounded down. `claims.json` lists only 8.03. | L0 (evidence file), flagged | FC1 |
| TKPG + TA1 + SC1 | `k <= 2` and `F > D`, where `f(w) = w - gamma(w^2-1)`, `gamma = 1689/2500` and `D = 34457/20000` | L0 | TKPG, TA1 |
| RP3 rows C1-C12 | `(3, delta_C, beta_C)`: (1/64 rad, 8.28), (0.5, 8.28), (2, 8.27), (3, 8.24), (4, 8.21), (4.4, 8.20), (4.5, 8.14), (4.6, 7.99), (4.7, 7.85), (4.8, 7.73), (4.9, 7.60), (5, 7.46) | L1: Team-A SOUND (run 01), not master-accepted | FC1 |
| RP4 rows F1-F13 | `(4, delta_F, beta_F)`: (1/64 rad, 8.28), (0.5, 8.28), (2, 8.27), (3, 8.24), (3.5, 8.23), (4, 8.2), (4.1, 8.16), (4.2, 8.12), (4.3, 8.08), (4.4, 8.04), (4.5, 8.01), (4.6, 7.97), (4.7, 7.76) | L1 | FC1, RP3 |
| MP6a/b, MP7a/b | `(5, 1/64 rad, 8.17)`, `(5, 4.8, 8.17)`, `(6, 1/64 rad, 7.82)`, `(6, 5.25, 7.82)`. The `a` rows are implied by the `b` rows. | L1: two Team-A wave-1 audits SOUND at `8a8f82d`, not yet in the spawner ledger (WORKER_RULES still says "unaudited"), not master-accepted | FC1 mechanism only |
| FRAME (Team B) | every square not inside `[49/80, L-49/80]^2` has `sin(fold) >= 49/80`; the interior is unrestricted | L1: Team-B candidate, internal SOUND, Team-A cross-audit SOUND | — |
| HALFVOID (Team B) | a subset of FRAME's set (Section 7) | L1 | — |
| VOIDBUDGET (Team B) | `k_w` all-apex walls at `h*` and `m1+m2` clean triangles with `k_w psi* + m1 v0 + m2 v_e > V^2-17`; thresholds `(k_w, m1) >= (4,0), (3,12), (2,23), (1,35), (0,46)`. The set is defined by wall and triangle data, not by tilt counts, so no containment in a single regime is claimed. | L1 | — |
| DTLCOMMON (Team B) | all 17 signed angles within `eps` of a common `theta0`, with `F(fold theta0) < 5 lambda(eps,1)` and `V < 5 cos(fold theta0)`. The part outside FC1 has `fold theta0 < 7.856` (xaudit-b-dtl). It is a thin tube inside R-D: `k = 17`, `tau_1 < 7.99`, spread at most `0.275` deg. | L1 | — |
| O1 (TEAM-A-R01-RP4O1) | `(4, delta_C, beta_C)` on rows C1-C12 | L2: SOUND by adversary-rp4o1, statement repaired by the resolver; CONDITIONAL on lem:chain/lem:chord and on the proof steps of the RP3/RP4 file | RP3/RP4 (L1) |
| O1R (Lemma R), STRUCT, MINRED, LPSUPPORT, DTLC, PAIR-WITNESS, DTL no-go | exclude nothing | — | — |
| H15 (scenario) | `k <= 2` | not a result; CONDITIONAL on STRUCT via A-JX | STRUCT, TKPG, family C's R |

## 3. Unions per level: the band tables (exact, verified)

**L0.** `(0, 7.45]` is excluded (FC1). Survivors must satisfy:

| `theta_max` band | Requirement |
|---|---|
| (7.45, 8.03] | `n(1/64 rad) >= 4` |
| (8.03, 8.14] | `n(1/64 rad) >= 2` and `n(0.5) >= 4` |
| (8.14, 8.28] | `n(1/64 rad) >= 2` and `n(0) >= 4` |
| (8.28, 45] | `n(1/64 rad) >= 2` |

In addition, at every level, survivors satisfy the FC1 condition, lie outside SC1 (when `k = 2`, `F <= D`) and have `L >= 4.5625`.

**L1.** `(0, 7.45]` is excluded. Survivors must satisfy:

| `theta_max` band | Requirement |
|---|---|
| (7.45, 7.82] | `n(5.25) >= 7` (MP7b) |
| (7.82, 8.17] | `n(4.8) >= 6` (MP6b) |
| (8.17, 8.20] | `n(4.4) >= 4` and `n(4) >= 5` |
| (8.20, 8.21] | `n(4) >= 4` and `n(3.5) >= 5` |
| (8.21, 8.23] | `n(3.5) >= 5` |
| (8.23, 8.24] | `n(3) >= 5` |
| (8.24, 8.27] | `n(2) >= 5` |
| (8.27, 8.28] | `n(1/64 rad) >= 5` |
| (8.28, 45] | `n(1/64 rad) >= 2` |

FRAME, VOIDBUDGET and DTLCOMMON act in addition. MP6b also removes counts 3 and 4 at `theta_max <= 8.17`, where the RP rows stop at smaller `beta`. Together, MP6b and MP7b absorb every RP row with `beta <= 8.17`.

**L2** is L1 with two changes, both from O1:

| `theta_max` band | Requirement |
|---|---|
| (8.17, 8.20] | `n(4.4) >= 5` |
| (8.20, 8.21] | `n(4) >= 5` |

This is O1's entire contribution to the map.

**Minimal surviving `theta_max` for each `k = n(1/64 rad)`** (count rules only; each value is an open lower bound):

| Level | k = 2 | k = 3 | k = 4 | k = 5 | k = 6 | k >= 7 |
|---|---|---|---|---|---|---|
| L0 | 8.03, and SC1 forces `> 18.19` | 8.03 | 7.45 | 7.45 | 7.45 | 7.45 |
| L1 / L2 | 8.28 (SC1: `> 18.19`) | 8.28 | 8.28 | 8.17 | 7.82 | 7.45 |

**The FC1 companion (RIGOROUS; it holds for every survivor at every level).** From `b(tau_1)+b(tau_2)+b(tau_3) <= V-2`: if `tau_1 <= T`, then `tau_2 > t2(T)` and `tau_3 > t3(T)`.

| T (deg) | 7.46 | 7.5 | 7.6 | 7.82 | 8 | 8.17 | 8.28 | 9 | 10 | 12 | 15 | 20 | 30 | 45 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| t2 | 7.447 | 7.427 | 7.377 | 7.269 | 7.182 | 7.101 | 7.049 | 6.719 | 6.288 | 5.511 | 4.525 | 3.256 | 1.689 | 0.924 |
| t3 | 7.434 | 7.355 | 7.158 | 6.734 | 6.397 | 6.087 | 5.890 | 4.671 | 3.157 | 0.620 | 0 | 0 | 0 | 0 |

The bounds are rounded down on a 1e-4 deg grid. So in the whole moderate band every survivor has three tilts above 5.89 deg, and at every angle two tilts exceed 0.924 deg. The second fact is stronger than M1.

## 4. The complement: surviving regimes (exact descriptions)

Every survivor of level L lies in exactly one of the following regimes. The checker verifies this partition on 24,000 structured random profiles (COMPUTED). It also verifies the per-`k` thresholds exactly with canonical extremal profiles.

- **R-A (fifteen-core, F <= D).** `k = 2`, `F <= D`, and the packing lies outside VOIDBUDGET. Every regime is taken outside VOIDBUDGET. This forces `tau_1 > 18.19` and `tau_2 > 2.41` (re-checked). No count rule and no FC1 condition removes any of it (Lemma A). The regime is identical at L0, L1 and L2, and absent under H15.
- **R-B (fourteen-core).** `k = 3`, the FC1 condition holds, and `tau_1 > 8.28` at L1/L2. At L0 the condition is `tau_1 > 8.03`, with `tau_4 > 0.5` when `tau_1 <= 8.14` and `tau_4 > 0` when `tau_1 <= 8.28`.
- **R-C (thirteen-core).** `k = 4`, the FC1 condition holds, and `tau_1 > 8.28` at L1/L2. At L0 the condition is `tau_1 > beta_FC1`.
- **R-D (moderate band, many moderate tilts).** `k >= 5`, `beta_FC1 < tau_1 <= 8.28`, the band requirements of the level and the FC1 condition hold, and the packing lies outside the DTLCOMMON tube. At L1, for example, `tau_1 <= 7.82` needs `n(5.25) >= 7`, `tau_2 > 7.269` and `tau_3 > 6.734`.
- **R-E (large angle, at least five tilted squares).** `k >= 5`, `tau_1 > 8.28`, the FC1 condition holds, and the packing lies outside FRAME and VOIDBUDGET. FRAME and HALFVOID lie entirely inside R-E (Section 7).

All regimes sit at `L` in `[4.5625, V]`. For G the relevant part is `L < U`.

The map is uniform in `L <= V`: a set counts as excluded only if it is excluded for every `L <= V`. Refinements that depend on `L`, for example FC1 at a packing's own `L < V`, act on top of the map and do not shrink any regime as defined here.

## 5. E1 and the known witnesses

| Object | Kind | Coordinates | Placement |
|---|---|---|---|
| E1 (`candidate_data.json`) | actual packing at `L = U < V` | tilts: 10 at 0, 1 at ~36.624, 6 at ~39.805. This is not "7 at 39.8", as the brief states. `k = 7`. | **R-E**: in no excluded set at any level, H15 included (RIGOROUS). Its FC1 five-tuple cost is about 4.130 < U; FRAME fails on its axis-parallel wall squares; `k_w = 0`. |
| E1R, E1V (Team B, exact at V) | actual packings at V | same tilt multiset (E1V's axis squares have tilt about 2e-7 rad) | R-E, in no excluded set (RIGOROUS) |
| W* (DTLC, L = 93/20), W' (resolver xaudit-b-dtl-f1) | R_perp relaxations, not packings | E1-class tilts, `k = 7` | R-E. They block every argument whose inferences hold on R_perp, above 93/20, on domains meeting the E1 fold neighbourhood (repaired P4). |
| FC1 20-box witness (7.5 deg) | typed box relaxation | 12 at 7.5 deg, 8 at 0 | R-D. It passes every L2 count rule and FC1, so single-frame box information cannot remove R-D. |
| PAIR-WITNESS | pinned+phase relaxation | two exceptional squares at `atan(20/21)` (43.6 deg); `F = 2f(41/29) < D` | R-A |
| NCORE_r1 | eps-level near miss of R_core | exceptional tilts about 44.99 and 2.79 deg; F equals the recorded value `< D` | R-A |
| N1, the s' witness, the thm:negative square | fifteen-core relaxations | — | R-A (s' at its own scale) |
| RP4 m=5 capacity pattern; MP controls N6/N7/NA | abstract / parameter no-gos | — | R-D and R-E with `k = 5` (RP), R-D (MP) |

E1 lies in the complement at every level. VOIDBUDGET's clean-triangle count for E1 (at most 8) is imported from the Team-A cross-audit `xaudit-b-struct` and was not recomputed here. Only `k_w = 0` was recomputed.

## 6. Frontier and ranking

| Rank | Regime | Nearest method (the hypothesis that fails by the least) | Exact obstruction | What a plausible next result removes |
|---|---|---|---|---|
| 1 | R-A | SC1/TA1 (`F > D`) and family C's R. F <= D is exactly SC1's complement. R and R_core stop at the anisotropic margin `eps = 1.36e-5`. | PAIR-WITNESS (an exact R_core^0 witness, so "kill by cores" fails); NCORE_r1 (eps-level near miss); N1; s' | A-JX (R ∧ X, where Prop G lifts the margin to `> iota = 63/8000`) removes the whole `k = 2` slice. Three live, uncommitted candidates claim this (Section 9). |
| 2 | R-B | RP3 row C1 (L1) and FF1 (L0). `theta_max > 8.28` (resp. 8.03), while the criterion templates certify only up to 8.2856 (thm:four at 1/64 rad) and 8.0317 (FF1). | template limits from the auditors' exact threshold scans; FC1 box witness from 7.46 deg; no token structure for 14 cores | family A-14 (`fourteen-core`, running) would remove the `k = 3` slice for all `theta_max`. With R-A gone this gives `n(1/64 rad) >= 4`. |
| 3 | R-C | RP4 row F1 and O1 row C1; the same 8.2856 limit | the same as R-B; no 13-core structure | a 13-core extension of A-14, or a coupled-frame argument (removes `k = 4`) |
| 4 | R-D | MP6b, MP7b and the RP rows. The count hypothesis fails by one square (`n(4.8) = 6`, or `n(5.25) = 7`). | MP limits: 8.178860 (six-T) and 7.828044 (seven-T), controls N6/N7/NA; the RP4 `m = 5` saturated capacity pattern; the FC1 20-box witness inside R-D; DTLCOMMON removes only a tube | master's saturation-transfer lemma or Team B's m5-flow would push the staircase. The band is thin in `theta_max` (at most 0.83 deg) but covers every `k >= 5`. |
| 5 | R-E | FRAME (needs every frame square tilted >= 37.8 deg), VOIDBUDGET, and FC1 (E1's cost is 4.130 < U) | E1 itself (an actual packing at `U < V`); W* and W' (R_perp feasible at 93/20 near E1's tilts); LPSUPPORT (no pair-supported certificate on boxes containing E1) | nothing plausible at `L <= V` near E1. Closing R-E means proving `L >= U` with an argument that is tight at E1 and uses information outside R_perp. This is where G is decided. |

The ranking combines plausibility with the size of the regime removed. R-A is the most plausible and removes a whole count slice. R-B and R-C are whole slices without a method in place yet. R-D is thin. R-E is the largest regime but has no method at V, and cannot have one near E1.

## 7. Facts added by this worker (labels; replayed by `check_coverage.py`)

1. **Transcription** (RIGOROUS): all 25 RP rows, 12 O1 rows and 4 MP rows are parsed from the hash-pinned tex files and match `coverage.json`.
2. **Band tables** (RIGOROUS logic): each reduced table is equivalent to its full rule set. A random cross-check on 24,000 profiles also passes (COMPUTED).
3. **`beta_FC1` lies in `(7.451628, 7.451629)` deg** (RIGOROUS): `2+3/w > V` at the left end and `< V` at the right end.
4. **FC1-5tuple contains M1** (RIGOROUS): at most one tilt above 0.9245 deg is already impossible, and 0.9245 deg > 1/64 rad.
5. **SC1 corollary re-checked** (RIGOROUS): `F <= D` forces `tau_1 > 18.19` and `tau_2 > 2.41`.
6. **Lemma A** (RIGOROUS): on `F <= D`, `1/w_1 + 1/w_2 < V-3`. For `k = 2`, `b(tau_3)+e(tau_16)+e(tau_17) <= w+2/w <= 3` (with `w = w(tau_3)` in `[1, 2]`). So FC1-5tuple removes nothing from R-A. Certified bound: `max(1/w_1 + 1/w_2) <= 1.66726 < 1.6756`, over a 4000-cell partition in `w_2`.
7. **FRAME lies in R-E** (PROVED + RIGOROUS arithmetic): `(V - 49/40)^2 < 12`, so at most 11 unit squares lie inside `[49/80, L-49/80]^2` (area) and at least 6 meet the frame. Each of these has `sin(fold) >= 49/80 > sin(37.7 deg)`. So FRAME lies in `{n(37.7) >= 6}`, which is contained in `{k >= 6, tau_1 > 8.28}`.
8. **HALFVOID lies in FRAME** (PROVED): `h0 = V(V^2-17)/34 > 49/80`, and the open 49/80-frame lies inside the open h-frame.
9. **FC1 companion table** (RIGOROUS, Section 3).
10. **E1, E1R and E1V lie in no excluded set, and in R-E** (RIGOROUS). W* and W' are placed in R-E. PAIR-WITNESS and NCORE_r1 are placed in R-A, with exact F. The FC1 box witness is placed in R-D.

## 8. Effect of a fifteen-core closure (task 5)

Scenario H15: at `L <= V` every packing has `k = n(1/64 rad) >= 3`.

- **Dependencies.**
  - TEAM-A-R01-STRUCT: candidate; adversary SOUND with an X(5) repair; `verify-x5-repair` pending.
  - TKPG: inherited; fresh audit pending.
  - TA1/SC1: needed only if the closure uses the F filter. The live JX claim says it does not.
  - Family C's R and the direction of that implication.
  - A-JX's own non-author adversary.
- **What disappears:** exactly regime R-A. M1 is upgraded from `n(1/64 rad) >= 2` to `>= 3`. In the band tables the requirement in `(8.28, 45]` becomes `n(1/64 rad) >= 3`.
- **Combined effect:** at L1, `k = 3` then needs `tau_1 > 8.28` (RP3 C1) and `k = 4` needs `tau_1 > 8.28` (RP4 F1). No other band changes.
- **What stays between the closure and G:** R-B, R-C, R-D and R-E, intersected with `L` in `[4.5625, U)`. R-E contains E1 at U, so no exclusion at V can finish it. The final obligation there is the sharp bound `L >= U`.
- **What does not change:** the recorded bound 4.5625, E1's placement, and the status of G (unresolved). The closure is one count slice. E1 has `k = 7`.

## 9. Live work seen but NOT used (not at the immutable commit)

The worktree holds uncommitted, in-progress candidates:

- `joint-x-decide`, TEAM-A-R02-JX: "no packing with >= 15 tilts <= 1/64 rad", CONDITIONAL on STRUCT.
- `joint-lp-decide`, TEAM-A-R02-JOINT-TILE: family C's R is infeasible with `F <= D`.
- `core-plus-x`, TEAM-A-R02-CORE-CORNER: excludes missing rows `r` in {1,2}.

None of them is used in any union here. If audited, they would realise H15.

## 10. Reproduction

From the worktree root:

    cd teams/team-a/runs/20260923-01/coverage-map
    PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 build_coverage.py    # rewrites coverage.json (deterministic)
    PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 check_coverage.py    # 96 checks; last line: COVERAGE CHECK: ALL PASS

The recorded output is in `check_coverage.out`. It runs in about 2.5 min wall time on a loaded machine (about 20 s CPU). `coverage.json` sha256 is `282a3eec…ad9b09`.

Enclosure directions are documented in `cm_kernel.py`:

- pi comes from Machin's formula with alternating brackets.
- sin and cos come from alternating Taylor brackets for `x <= 1`.
- Degree conversion uses outward rounding on a 1e-36 grid.
- `w` is upper-bounded by `sqrt 2` whenever the right end might exceed `pi/4`.
