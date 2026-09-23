# COVERAGE_A2 — exact coverage map at L <= V, version 2 (Team A, run 20260923-01, wave 5)

Worker `coverage-map-v2`. This is a synthesis. It proves no new theorem about packings.
It combines the literal statements of audited results. The combination steps are labelled
facts (Section 7), checked exactly by `check_coverage2.py`. The machine-readable form is
`coverage2.json`, written deterministically by `build_coverage2.py`.

Inputs are read-only at the immutable commit `7bac6d4`. `check_coverage2.py` pins every data
file by sha256 and proves byte equality with its blob at `7bac6d4`. Team B's exact E1 file is
also pinned against its blob at `49d4f23`. Every other document was read at `7bac6d4`.
Not used: the untracked, still-running `c14-struct-decide/` files, and all wave-5 outputs.
No producer or auditor code was imported or run. The certified curve tables were read as data.
Each is used only where it equals, entry by entry, the adversary's independently re-certified
table.

## 1. Coordinates and the combination principle

The setting is closed unit squares with disjoint interiors in `[0,L]^2`, `L <= V = 11689/2500`.
Boundary contact is allowed. The tilt of a square is its unsigned folded tilt
`tau = dist(theta, (pi/2)Z)`, in degrees. For a packing, sort the tilts as
`tau_1 >= ... >= tau_17`. Write `n(delta) = #{i : tau_i > delta}` (strict inequality) and
`k = n(1/64 rad)`, where 1/64 rad is about 0.895247 deg. A square is *near-axis* when its
tilt is `<= 1/64 rad`; the other squares are *tilted*.

Every profile-level result used here excludes a **down-closed** set of sorted profiles:

- **orthant rule** with generator `c`: it excludes `{tau_i <= c_i for all i}`. The sets are
  closed, as in all sources. A count rule `(m, delta, beta)` has the generator
  `(beta x m, delta x (17-m))`.
- **FC1 rule** (`FC1-bsum`): it excludes `b(tau_1)+b(tau_2)+b(tau_3) > V-2`, where
  `b = 1/(cos+sin)`. This is the weaker three-term form of FC1 thm:main, as in v1.
  The function `b` is decreasing.
- **budget rule** (`AREA-U` for uniform weight, `AREA-W` for edge weight): it excludes
  `sum_{i=1..17} lb(tau_i) > 16`. Here `lb = 1` for `tau <= 1/64 rad`; otherwise `lb` is the
  best certified lower bound of `min_centre |Q_tau ∩ J^2| / h^2` (weighted for `AREA-W`).
  - `J` is the union of the bands `C_k = (ks+d, (k+1)s)`, `k = 0..3`, with `s = 3937/4000`,
    `d = V-4s` and `h = s-d`.
  - Source: C13-AREA Thm 3.2 / 3.6, which is the same identity as BGA. A side-`s` axis core
    meets `J_per^2` in exactly `h^2`, and `J^2 ∩ [0,V]^2` has area `16 h^2`.
  - The true budget set need not be down-closed. Its monotone envelope, with `lb` replaced
    by `Mbar(t) = inf_{0<u<=t} lb(u)`, is down-closed and contained in it.

**Principle (PROVED).** A union of down-closed sets is down-closed. Fix `k` and `T`. Every
profile with exactly `k` tilts `> 1/64 rad` and `tau_1 <= T` lies below the single maximal
profile `Pmax(k,T) = (T x k, (1/64 rad) x (17-k))`. So if the envelope rules exclude
`Pmax(k,T)`, they exclude every such profile. More generally, "`tau_1 <= T1` and
`tau_2 <= x` forces exclusion" reduces to the one profile `(T1, x x (k-1), 1/64 rad x (17-k))`.

Every exclusion statement below is proved this way, in exact `Fraction` arithmetic. Every
"survives" statement is an explicit profile, checked against the TRUE rules (not only their
envelopes).

Results that are not profile rules keep their own coordinates:
- SC1: the footprint sum `F`, for `k = 2`.
- FRAME and HALFVOID: the geometry of the frame squares.
- VOIDBUDGET: walls and triangles.
- DTLCOMMON: the signed spread.
- C14-FOOT, HP-CLASS, PAT and LP: hole geometry.

So the profile-level complement is an **over-approximation** of the true complement.

## 2. Status levels (cumulative)

| Level | Content |
|---|---|
| **A0** | Inherited-audited (`claims.json`): FC1 (the 3-term form, and the uniform bound 7.45); M1; FF1 `(3, 1/64 rad, 8.03)`, plus its certified instances `(3, 0.5, 8.14)` and `(3, 0, 8.28)` (freshly audited SOUND, ff1-manuscript-audit T1); TKPG+TA1+SC1 (non-profile). |
| **A1** | A0, plus the Team-A candidates of this run that have a SOUND non-author adversary and do **not** depend on RP3/RP4/MP6/MP7/STRUCT/RP4O1. None is master-accepted. They are listed in Section 3. |
| **A2noMP** | A1, plus RP3 C1-C12 and RP4 F1-F13 (Team-A-audited SOUND, not master-accepted), C13-NURP (conditional on the RP4 thm:four argument), and Team B's FRAME/HALFVOID/VOIDBUDGET/DTLCOMMON (non-profile, cross-audited SOUND). |
| **A2** | A2noMP, plus MP6a/b and MP7a/b. Two Team-A wave-1 audits found these SOUND, but WORKER_RULES lists MP6/MP7 as unaudited. Not master-accepted. |
| **A3** | A2, plus TEAM-A-R01-RP4O1 rows O1-C1..C12 (candidate, SOUND, CONDITIONAL on lem:chain/lem:chord and the RP3/RP4 proof steps). Route I-X of the closure (CONDITIONAL on STRUCT) adds nothing beyond A1. |

Mapping to v1: v1-L0 = A0. v1-L1 = A0 + (A2 \ A1). v1-L2 = v1-L1 + O1.

## 3. The results added in this run and their status

| Result (producer; adversary) | Excluded set (at every `L <= V`) | Status and dependencies | Level |
|---|---|---|---|
| **TEAM-A-R02-FIFTEEN** (closure-writeup; xaudit-closure-writeup SOUND; audit-shared-deps SOUND) | `k <= 2`, i.e. rule `(2, 1/64 rad, 45)`. At `L <= V` at least three tilts exceed 1/64 rad. | Candidate, COMPUTED_RIGOROUS relative to its inputs, not master-accepted. See the route table below. | **A1** (via I-R, II, III) |
| **M1+** (fourteen-core; xaudit-fourteen-core SOUND) | At most 15 tilts `<= 1.28 deg`, i.e. rule `(1, 1.28, 45)`. | Candidate. Uses the TKPG core lemma and C14-M1PLUS Thm 5.2. | A1 |
| **C14-M1PLUS / C14-MAP T16 rows** | `(1, tau, T16(tau))`, 45 rows for `tau` in [0.9, 3.1], e.g. 1.30: 43.13, 2.00: 30.37, 3.10: 19.80. | Thm 5.2 is SOUND. The adversaries replayed 14 quoted rows (xaudit-fourteen-core) and 8 C13 rows (xaudit-thirteen-core). **All 45 rows were re-certified here** from the Thm 5.2 hypotheses (H1)-(H3). | A1 |
| **C14-RED15 / C14-MAP T15 rows** | `(2, tau, T15(tau))`, 47 rows, e.g. 0.90: 13.81, 1.50: 11.95, 2.00: 10.46, 2.80: 8.16. | Thm 5.4 is SOUND. **All 47 rows were re-certified here.** Negative control: +0.5 deg fails on every row. | A1 |
| **BGA** (c14-hole-placement; xaudit-c14-hole-placement SOUND) | Area identity `sum_T area(T ∩ G) <= (16-N) h^2`. | PROVED. Uses the core lemma only. | A1 (inside `AREA-U`) |
| **BGA-CURVE** | 94 certified bins up to 27.25 deg. | COMPUTED_RIGOROUS, with two kernels (565,602 and 662,657 leaves). | A1 (inside `AREA-U`) |
| **BGA-COUNT**, **BGA-C14** | With exactly `n` tilted squares, all tilts `<= tau_n` is impossible: 12.75, 11.05, 9.75, 9, 8.5, 8.25, 7.75, 7.5 for `n = 2..9`. C14 needs `t_max > 11.05`. | PROVED from BGA + CURVE. Here both are implied by the `AREA-U` envelope (Section 7, F6). | A1 |
| **C13-AREA** Thm 3.2/3.6 and certificates (thirteen-core; xaudit-thirteen-core SOUND) | Uniform budget, 177 certified intervals up to 20 deg. Edge-weight budget, `mu_W >= 7501/10000` on 99 intervals up to 11.18 deg. | PROVED + COMPUTED_RIGOROUS, with an independent adversary kernel. | A1 (`AREA-U`, `AREA-W`) |
| **C13-AREA-RC**, by-products | `k = 4`: `t1 > 11.18`. 460 orthant rows. R-B: `t_max > 11.18`. "All tilts `<= 8.28` (8.17, 7.82) force `k >= 7` (7, 8)". | All are implied by `AREA-U`/`AREA-W` (F6). The by-products were "not claimed" by the producer but audited SOUND. | A1 |
| **C13-T15NU** | 53 orthants `(T1, T2, tau x 15)`. | Thm 2.2 SOUND. Rows re-certified by the adversary. | A1 |
| **C13-NUFF1** (+ NUFF1_RB) | 499 + 94 orthants `(b1, b2, b3, delta x 14)`. | Thm 2.3 SOUND. Uses the FC1 five-chain lemma. | A1 |
| **C13-NURP** | 192 orthants `(t1..t4, 1/64 rad x 13)`. | SOUND as a CONDITIONAL statement: it depends on the RP4 thm:four argument. 64 rows are pure FC1 (adversary note N3, reproduced here). | A2 (redundant, F1) |
| **C13-FOOT, C13-TOK, C14-TOK, C14-FOOT** | Nothing directly (structure). | SOUND. The C14-FOOT proof gap was repaired by resolve/xaudit-fourteen-core-f0. LABELWIT was repaired (f1). | — |
| **TEAM-A-R02-FCUB** (fifteen-core-sanity; xaudit SOUND) | Nothing. It is an **upper witness**: an actual packing at `4 + 1/sqrt2` with 16 tilts 0 and one at 45 deg. The subclass with exactly two tilted squares has the exact witness `best_forced` at `L = 449394205122733/95471118200000`. | PROVED. No dependencies. | upper bound for the fifteen-core class only |
| **Pending, not in any union** | HP-CLASS and PAT (GAP; resolvers `fw5f1`/`fw5f2` running); C13-AREA-EXT-XA (edge weight to 11.22; no adversary yet); TEAM-A-R02-VBC14 (VOIDBUDGET covers nothing of C14; audit pending); SC1U/SC1UB (no change to exclusions); `c14-struct-decide` (uncommitted, running); CERT-PROVENANCE replays `closeout/pin-route2`, `pin-route3` (running). | — | — |

### The fifteen-core closure: route by route

| Route | Proof and certificate | Uses | Does NOT use | Status |
|---|---|---|---|---|
| **I-R** (JX-R) | Tiling of family C's R: 60,358 leaf pairs, 920 of them covered by SC1. | TKPG, TA1 steps, R, T1, SC1 | STRUCT | SOUND. Certificates pinned by 108 SHA-256 values and replayed by two non-author kernels (ax_verify, xc_jx_verify). **This route carries level A1.** |
| **I-X** (JX) | Tiling of R ∧ X, with no F filter. | TKPG, TA1 steps, R, T1, **STRUCT** | **SC1** | SOUND, but CONDITIONAL on candidate STRUCT (X(5) repaired and verified). Level A3; redundant. |
| **II** (JOINT) | Theorem J: R has no configuration with `F <= D`. 3.09 M Farkas leaves. | TKPG, TA1 via SC1, R, SC1 | STRUCT, T1, AH1, CF1 | SOUND. CERT-PROVENANCE GAP: 5 of 6 certificate files carry no adversary pin; `pin-route2` is pending. |
| **III** (CORE) | Proposition 1', Theorem A, and exact branch-and-bound for `r = 1` and `r = 0`. | TKPG, TA1 via SC1, SC1, AH1, CF1 | **R**, STRUCT, T1 | SOUND. The `r = 0` pinned non-author replay is pending (`pin-route3`). |

Single points of failure for the A1 removal of `k = 2`:
- TKPG, and the constants `gamma + d < sqrt2` and `s <= ell(1/64)`, are shared by every route.
- The TA1 steps are shared.
- If SC1 fails, only I-X survives, so the removal drops to A3, CONDITIONAL on STRUCT.
- If R fails, only III survives (xaudit-closure-writeup repair T2).
- TKPG, TA1 and SC1 are inherited-audited and were freshly audited SOUND in this run. None is master-accepted.

The TeX needs text repairs T1-T4, and none of them is load-bearing.

## 4. The union: per-`k` thresholds (the complement in the `(theta_max, k)` plane)

`T*(k)` means: every profile with exactly `k` tilts `> 1/64 rad` and `tau_1 <= T*(k)` is
excluded (PROVED, exact). The profile with `k` tilts at `T*(k) + 1e-4` deg and the rest at
1/64 rad escapes **every true rule** of the level (RIGOROUS witness). So each threshold is
sharp to `1e-4` deg for the current rule set.

| `k` | A0 | **A1** (= A2noMP = A2 = A3 on profiles) | rule at `T*` (A1) | v1-L1 (count rules only, used RP/MP) |
|---|---|---|---|---|
| 0, 1 | all | all | M1 / FC1 | all |
| 2 | 11.7602 (FC1); SC1 adds `F <= D` | **all** | FIFTEEN | 8.28 (SC1: `> 18.19`) |
| 3 | 8.03 (FF1) | **11.18** | AREA-W | 8.28 |
| 4 | 7.4516 (FC1) | **11.18** | AREA-W | 8.28 |
| 5 | 7.4516 | **9.00** | AREA-U | 8.17 |
| 6 | 7.4516 | **8.50** | AREA-U | 7.82 |
| 7 | 7.4516 | **8.25** | AREA-U | 7.45 |
| 8 | 7.4516 | **7.75** | AREA-U | 7.45 |
| 9 | 7.4516 | **7.50** | AREA-U | 7.45 |
| 10-17 | 7.4516 | 7.4516 (`18629/2500`) | FC1-bsum | 7.45 |

Values are rounded down to the `1e-4` grid; the FC1 value is `beta_FC1` in
`(7.451628, 7.451629)`. Above each threshold, on a 0.05 deg grid up to 45 deg, every maximal
profile `Pmax(k,T)` escapes every true A1 rule: 11,042 of 11,042 (COMPUTED).

**Requirement table at A1** (PROVED; `n(delta) >= c` is forced for every survivor with
`tau_1 <= T`):

| `T` | `n(1/64 rad)` | `n(1.28)` | `n(5)` | `n(5.25)` | `n(6)` | `n(7)` |
|---|---|---|---|---|---|---|
| 7.5 | 10 | 10 | 10 | 9 | 6 | 3 |
| 7.75 | 9 | 9 | 9 | 8 | 5 | 2 |
| 7.82 / 8.0 | 8 | 8 | 8 | 7 | 4 | 2 |
| 8.17 / 8.25 | 8 | 7 | 7 | 7 | 4 | 2 |
| 8.28 | 7 | 7 | 7 | 6 | 3 | 2 |
| 8.5 | 7 | 7 | 7 | 6 | 3 | 1 |
| 9 | 6 | 6 | 6 | 5 | 3 | 1 |
| 9.75 | 5 | 5 | 5 | 4 | 2 | 1 |
| 10 | 5 | 4 | 4 | 4 | 2 | 1 |
| 11 / 11.18 | 5 | 3 | 3 | 3 | 2 | 1 |
| 11.5 | 3 | 3 | 3 | 3 | 2 | 1 |
| 12 | 3 | 3 | 3 | 2 | 1 | 1 |
| 13 - 22 | 3 | 2 | 2 | 2 (1 from 18) | 1 | 1 |
| 25 - 45 | 3 | 2 | 1 | 1 | 1 | 1 |

In the moderate band every survivor now has **at least eight squares above 5 deg** when
`tau_1 <= 8`. The v1-L1 table asked for at most `n(5.25) >= 7` (MP7b), and only below 7.82.

## 5. The complement: residual regimes (profile level; outside the non-profile results)

Every survivor at level A1 lies in exactly one of these regimes. The regime descriptions do
not change at A2 or A3 (Section 7, F1). All four regimes contain explicit surviving
profiles, checked against the true A3 rules.

- **R-A (fifteen-core).** EMPTY at A1 (FIFTEEN). At A0 it is as in v1: `k = 2`, `F <= D`,
  `tau_1 > 18.19`. It also stays EMPTY at A3 if SC1 fails, via I-X, CONDITIONAL on STRUCT.
- **R-B' (fourteen-core, `k = 3`).** Conditions:
  - `tau_1 > 11.18` (AREA-W). The edge weight is exhausted there: EXT-XA reaches 11.22 and
    is pending.
  - `tau_1 <= T1` forces `tau_2 > x(T1)`:

    | T1 | 11.5 | 12 | 12.5 | 13 | 14 | 15 | 16 | 18 | 20 | 22 | 25 | 30 | 35 | 40 | 45 |
    |---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
    | x(T1) | 10.75 | 10.25 | 10.1 | 9.75 | 9.0 | 8.25 | 7.75 | 6.5 | 5.75 | 5.25 | 5.0 | 2.0 | 1.6 | 1.35 | 1.28 |

  - `tau_3` bounds (`tau3_tables_A1`): with `tau_1 <= 12`, `tau_3 > 8.5`. With `tau_1 <= 13`
    and `tau_2 <= 12`, `tau_3 > 6.5`. With `tau_1 <= 20` and `tau_2 <= 6`, `tau_3 > 5.75`. With `tau_1 <= 30`
    and `tau_2 <= 2`, the whole slice is excluded.
  - The uniform budget holds: `sum_{i<=3} lb(tau_i) <= 2`, i.e. the three tilted squares
    carry a total deficit `>= 1`. FC1 holds.
  - Example survivor: `(12, 12, 12)`. The HOME relaxation witness (44.96, 18.92, 18.92) also
    lies here.
- **R-C' (thirteen-core, `k = 4`).** Conditions:
  - `tau_1 > 11.18`.
  - `tau_1 <= T1` forces `tau_2 > x(T1)`: 11.5: 9.25, 12: 9.0, 12.5: 8.75, 13: 8.5,
    14: 7.75, 15: 7.25, 16: 6.75, 18: 6.0, 20: 5.5, 22: 5.0, 25: 5.0, 30: 2.0, 45: 1.28.
  - `tau_3`: with `tau_1 <= 12`, `tau_3 > 7`. With `tau_1 <= 12` and `tau_2 <= 10`,
    `tau_3 > 8.5`.
  - The budget deficit is `>= 1` over four squares. FC1 holds.
  - Example survivor: `(12, 12, 12, 12)`.
- **R-D' (moderate band).** Conditions:
  - `beta_FC1 < tau_1 <= 8.28` and **`k >= 7`**. `k = 7` is possible only for
    `tau_1 in (8.25, 8.28]`, `k = 8` needs `tau_1 > 7.75`, `k = 9` needs `tau_1 > 7.5`, and
    `k >= 10` needs `tau_1 > 7.4516`.
  - The requirement table of Section 4 applies, and the deficit
    `sum_i (1 - lb(tau_i)) >= 1` must hold.
  - Example survivors: ten squares at 7.46 deg, and seven squares at 8.26 deg.
  - The DTLCOMMON tube (A2) lies inside. The FC1 20-box relaxation witness (12 boxes at
    7.5 deg) is consistent with the budget: its deficit is 12 x 0.103 > 1.
- **R-E' (large angle, `k >= 5`).** Conditions:
  - `tau_1 > 8.28`, with `k = 5` only for `tau_1 > 9`, `k = 6` only for `tau_1 > 8.5`, and
    the requirement table for `T >= 8.5`.
  - The budgets bite only while `tau_1 < 27.25`. Above that, a tilted square's certified
    area share is 0.
  - FRAME, HALFVOID and VOIDBUDGET (A2, non-profile) act here.
  - **E1 is here** (`k = 7`).

All regimes sit at `L in [4.5625, V]`. For G the relevant part is `L < U`.

## 6. E1 and the witnesses (placement is exact)

| Object | Kind | Profile (exact degree enclosures) | Placement |
|---|---|---|---|
| E1 at U (legacy 60-digit decimals) | actual packing, `L = U < V` | `k = 7`: 6 tilts in [39.804958, 39.804959], one in [36.623786, 36.623787]; 10 at 0 | **R-E'**. Excluded by no rule at any level (RIGOROUS for the decimal data). |
| E1V (Team B, exact at V) | actual packing, `L = V` | same tilt multiset; axis squares at about 2e-7 rad | R-E'. Excluded by no rule at any level (RIGOROUS). Its uniform budget sum is 10 (<= 16). |
| FCUB `P_h` (`4 + 1/sqrt2`) and `best_forced` (`L = 4.7071220`) | actual packings, `L > V` | `k = 1` (45 deg), resp. `k = 2` (44.87, 44.89) | Outside the domain `L <= V`. Their profiles lie in the M1 and FIFTEEN sets, which is consistent, because those sets are excluded only at `L <= V`. They show that the hypothesis `L <= V` is essential. Conditional on FIFTEEN (and by compactness, xaudit O3), the fifteen-core class threshold lies in `(V, 4 + 1/sqrt2]`. |
| HOME witness 0033 and the 19 constant-hole witnesses | level A+L relaxations with 3 T squares, not packings | (44.96, 18.92, 18.92), ... | R-B'. They escape every profile rule, and all of them fail the R14 windows and LP. |
| PAIR-WITNESS, NCORE_r1, N1, s' | fifteen-core relaxations | `k = 2` | They are in R-A, which is now excluded at A1. That is consistent: the closure uses information (joint budgets, X-lines, cores) that these relaxations lack. The s' witness shows that the R-based routes need the official scale. |
| RP4 m=5 pattern, MP controls N6/N7/NA | parameter no-gos of the RP/MP methods | — | Their regions lie inside the A1 union now (F1). They constrain the methods, not the map. |

## 7. Facts added by this worker (replayed by `check_coverage2.py`)

- **F1 (RIGOROUS, exact).** Every orthant of RP3 (C1-C12), RP4 (F1-F13), MP6a/b, MP7a/b,
  O1 (C1-C12) and C13-NURP (192 rows) lies inside the A1 union. The arguments:
  - 172 of the generators are excluded by the `AREA-U` envelope and 66 by `FC1-bsum`. The
    66 are 64 NURP rows, M1 and FC1-uniform; this reproduces the adversary's N3 count of 64.
  - The A0 rules FF1, FF1-i05 and FF1-i0 are implied by `AREA-U`.
  - **Consequence:** at the level of tilt profiles, the map no longer depends on RP3/RP4
    (not master-accepted), on MP6/MP7 (unaudited per WORKER_RULES), on O1, or on NURP.
    A1 = A2noMP = A2 = A3 as unions of profile sets.
  - The smallest envelope margin is MP7b's. Its generator `(7.82 x 6, 5.25 x 11)` has
    envelope sum `6 x 0.871435 + 11 x 0.987047 = 16.0861 > 16`. In area units:
    `6 x 262929/5000000 + 11 x 595623/10000000 = 0.9707001 > 16 h^2 = 0.9655028`.
  - The bins used are BGA-CURVE `[31/4, 8]` and `[5, 21/4]`. Every bin up to 7.82 has
    theta `>= 262929/5000000`, so these two values are the minima.
- **F2 (PROVED + RIGOROUS).** The per-`k` thresholds of Section 4, with sharpness witnesses.
- **F3 (PROVED + RIGOROUS).** The requirement table, the `tau_2` staircases and the `tau_3`
  tables. Each entry is excluded at its value and survives the envelopes at +1e-4.
- **F4 (RIGOROUS).** 45 T16 rows and 47 T15 rows of `c14_map.json` re-certified from the
  audited Theorems 5.2 and 5.4, with a negative control.
- **F5 (RIGOROUS).** The certified pieces used equal the adversary tables:
  - C13 uniform: 177 of 177, `(lo, hi, value)`.
  - C13 edge: 99 of 99.
  - BGA: 94 of 94 `(a, b, theta)`.
- **F6 (RIGOROUS).** The published consequences follow from the budgets:
  - BGA-COUNT `tau_n` for every `n = 2..17`;
  - BGA-C14, both parts;
  - C13-AREA-RC, `t1 > 11.18`;
  - all 460 AB orthant rows;
  - the by-products R-A `> 12.6`, R-B `> 11.18`, and `k >= 7 / 7 / 8`.

  25 of 25 hold.
- **F7 (RIGOROUS).** E1 (legacy at U, and Team B's exact file at V) is excluded by no rule
  at any level. Replay: `box_not_excluded`, using the lower corner of the tilt box for
  down-closed rules and the sup of `lb` for budgets.
- **F8 (COMPUTED).** Checks that support F2 and F3:
  - Monotonicity of exclusion in `k` and `T` on a grid.
  - 6000 random profiles below the thresholds: all are excluded by the true rules.
- **F9 (RIGOROUS).** Ablation: the A2 thresholds with one A1 group removed. See Section 8.
- **Self-caught modelling error, now fixed.** An early build encoded FC1-uniform `(m = 0)`
  as the generator `45 x 17`, which excludes everything. The E1 negative control flagged it
  at once, because E1 was "excluded by FC1-uniform". It is now the generator `7.45 x 17`, and
  the checker asserts that E1 is excluded by nothing.

## 8. Dependency robustness (ablation, PROVED as F2)

The table gives the per-`k` thresholds at A2, which includes RP/MP/NURP, with one A1 group
removed. It shows which A1 result carries which slice.

| Removed group | k=2 | k=3 | k=4 | k=5 | k=6 | k=7 | k=8 | k=9 | k>=10 |
|---|---|---|---|---|---|---|---|---|---|
| none (A2 = A1) | all | 11.18 | 11.18 | 9.00 | 8.50 | 8.25 | 7.75 | 7.50 | 7.4516 |
| FIFTEEN | **13.81** (T15 row at 0.9 deg) | 11.18 | 11.18 | 9.00 | 8.50 | 8.25 | 7.75 | 7.50 | 7.4516 |
| AREA-U | all | 11.18 | 11.18 | **8.17** (MP6a) | **7.82** (MP7a) | **7.4516** | 7.4516 | 7.4516 | 7.4516 |
| AREA-W | all | **11.05** (AREA-U, = BGA-C14) | **9.80** (AREA-U) | 9.00 | 8.50 | 8.25 | 7.75 | 7.50 | 7.4516 |
| M1+, T16, T15, T15NU, NUFF1, NUFF1_RB (each alone) | unchanged | unchanged | unchanged | unchanged | unchanged | unchanged | unchanged | unchanged | unchanged |

Reading:
- The `(theta_max, k)` projection rests on three results: FIFTEEN (for `k = 2`), the
  edge-weight budget (for `k = 3, 4` in (9.8, 11.18]) and the uniform budget (for
  `k = 5..9`).
- The row tables M1+, T16, T15, T15NU and NUFF1 shape the interior of R-B' and R-C'
  (staircases, `tau_3` tables). They do not move the thresholds.
- If the uniform budget failed, the master theorems MP6/MP7 would still carry `k = 5, 6`
  to 8.17 and 7.82, as in v1. So MP6/MP7 are a fallback, not dead weight.

## 9. Frontier and ranking

| Rank | Regime | Nearest method (hypothesis that fails by the least) | Exact obstruction | Plausible next removal |
|---|---|---|---|---|
| 1 | **R-B'** (`k = 3`, `tau_1 > 11.18`) | AREA-W, exhausted at 11.18-11.22. HOME/LINE/PAT (pending GAP repair) would give `t_max > 28` for 17 of 21 constant-hole orbits, and LINE-near `<= 12.5`, LINE-far `<= 15`. The T15/T15NU rows and M1+. | 19 exact level-A+L relaxation witnesses (17 of 21 orbits, `t_max > 28`). All fail the R14 windows and LP, so R14/LP information is necessary. No R14 witness is known, and the 4 same-column orbits have none. | PAT after repair, plus R14 windows/LP per orbit (`c14-struct-decide`, running). This could remove the constant-hole part. The moving-hole patterns need their own argument. |
| 2 | **R-C'** (`k = 4`, `tau_1 > 11.18`) | AREA-W, same edge exhaustion. T15NU/NUFF1 rows. | 13-core token structure is weaker: W13-DIAG, W13-SWEEP and W13-XK are exact refutations. The 1-D demand budget is vacuous (Prop 4.3 assignment). | Three-hole patterns, BGA per box, line packing (`c13-residual`, running). |
| 3 | **R-D'** (`tau_1 <= 8.28`, `k >= 7`) | AREA-U: survivors need a deficit `>= 1` from `>= 7` squares near `tau_1`. FC1 at 7.4516. | FC1 20-box relaxation witness. The budget is fractional (SOLUTION ceiling). RP/MP are now subsumed (F1) and add nothing. | Area plus chord budgets (`rd-area`, running). A sharper `m(t)` on [7.45, 8.3] alone cannot close it: at 7.5 deg, ten squares already carry a deficit of 1.03. |
| 4 | **R-E'** (`k >= 5`, `tau_1 > 8.28`) | Budgets up to 27.25 deg, FRAME (frame squares `>= 37.7 deg`), VOIDBUDGET, FC1 (E1's cost is 4.130 < U). | **E1 itself**, an actual packing at `U < V`. W* and W' (R_perp feasible at 93/20). LPSUPPORT. | Nothing near E1 at `L <= V`. Closing R-E' needs a sharp `L >= U` argument, tight at E1. This is where G is decided. |

Why R-B' now ranks first:
- It has the most structure: 14 cores, and HP-CLASS if its repair holds.
- Its residual has a proven lower edge at 11.18.
- A pending item (PAT) already addresses most constant-hole orbits.

R-D' is thin in `theta_max` (0.83 deg) but has no structural handle beyond budgets.

## 10. What changed from v1, and what did not

- **Removed:**
  - R-A, at A1.
  - `k = 3, 4` below 11.18 deg; v1 had 8.28, and only at L1 with RP/MP.
  - `k = 5` below 9 and `k = 6` below 8.5.
  - In the moderate band, every survivor now needs `k >= 7`.
- **Dependency change:** no profile-level exclusion now needs RP3/RP4/MP6/MP7/O1/NURP (F1).
  The new root dependencies are the band-area budget identity and the two certified curves.
  - Each curve was certified by two independent exact kernels.
  - The identity uses only the TKPG core lemma.
  - The budgets are candidates with SOUND adversaries, **not master-accepted**.
- **Unchanged:**
  - E1's placement, and its role as the reason no exclusion at V can finish R-E'.
  - The recorded lower bound, 73/16 = 4.5625.
  - G is unresolved.
  - The Lean objective is untouched.
  - R-B', R-C', R-D' and R-E' are nonempty as profile sets. Whether actual packings with
    `L < U` exist in R-B', R-C' or R-D' is open.

## 11. Reproduction

From the worktree root:

    cd teams/team-a/runs/20260923-01/coverage-map-v2
    PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 cm2_kernel.py         # CM2_KERNEL SELFTEST PASS
    PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 build_coverage2.py    # writes coverage2.json (deterministic)
    PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 check_coverage2.py    # last line: COVERAGE2 CHECK: ALL PASS

The recorded outputs are in `build.out` and `check_coverage2.out`; the check reports 7866
checks passed and 0 failed. `coverage2.json` has sha256 `b22a77c2…ccd0864`. The run takes
about 10 min for the build and 15 min for the check on a loaded machine.

Enclosures are documented in `cm2_kernel.py`:
- pi from Machin's formula, with alternating brackets;
- Taylor brackets for sin and cos on `[0,1]`;
- outward rounding on a `1e-40` grid;
- `w` capped by a certified upper bound of `sqrt2`.

The only degree/radian comparisons involve 1/64 rad, which lies in `(0.8952, 0.8953)` deg.
