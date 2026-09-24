# COVERAGE_A3 — sorted-tilt coverage ledger, version 3 (Team A, run 20260923-04)

Worker `coverage-map-v3`. This is a synthesis. It proves no new theorem about packings. It
re-bases the v2 ledger (`teams/team-a/runs/20260923-01/coverage-map-v2/`, commit `061367e`)
on master's canonical state at `be99299`: `control/STATUS.md`, `control/claims.json`, and
`research/master/state-review-20260923/REPORT.md` at `4c58761`.

Machine-readable form: `coverage3.json`, written deterministically by `build_coverage3.py`.
Checker: `check_coverage3.py`, which replays every recorded entry without search and includes an
independent second kernel for the accepted level. Negative controls: `mutate_check.py`.

## 0. Setting and conventions

- **Packings.** Seventeen closed unit squares with pairwise disjoint interiors in `[0,L]^2`.
  Boundary contact is allowed.
- **Constants.** `V = 11689/2500 > U ≈ 4.67553009360455`.
- **Tilts.** Unsigned folded tilt `tau = dist(theta, (pi/2)Z)`, in degrees, lying in `[0,45]`.
  Sorted as `tau_1 >= ... >= tau_17`.
- **Width.** `w(t) = cos t + sin t`, which is increasing on `[0,45]`; `b = 1/w`.
- **Counts.** `n(delta) = #{i : tau_i > delta}` (strict). `k = n(1/64 rad)`, where
  1/64 rad lies in `(0.8952, 0.8953)` deg.
- **Domain of the ledger.** `147/32 <= L <= V`. The lower end is WP147, which is accepted. Every
  profile rule below is a statement at every `L <= V`. For G, only `L < U` matters.
- **Rules.** Every profile rule excludes a down-closed set of sorted profiles, or (for the
  budgets) contains a down-closed envelope. So excluding the maximal profile
  `Pmax(k,T) = (T^k, (1/64 rad)^(17-k))` excludes every profile with exactly `k` tilts
  `> 1/64 rad` and `tau_1 <= T`. This is PROVED in v2 §1; the v2 model is reused unchanged.
- **Survival.** Every "survives" entry is an explicit profile that escapes the TRUE rules.

Two new exact rules are added in v3, both closed and down-closed:

| Rule | Excluded set | Threshold | Source status |
|---|---|---|---|
| CM9 | `w(tau_1) <= 2289/2000` | `t_CM9 ∈ (9.0260069, 9.0260070)` deg | **ACCEPTED** |
| H16 | `w(tau_2) <= 5479/5000` | `t_H16 ∈ (5.7912184, 5.7912185)` deg | candidate, master review pending |

Both enclosures are certified by two kernels: the reused v2 kernel and the checker's own
Machin/Taylor kernel. The H16 value agrees with the cross-audit's `(5.7912, 5.7913)`. The
statement "some tilt > 9 deg" is the rounded-down form of CM9. This ledger uses the exact width
form, so `9.0260` is its sharp grid value.

## 1. Status levels (cumulative)

| Level | Content |
|---|---|
| **BASE** | CM9 + F15 only. This is the reference for "new". |
| **L0 (ACCEPTED)** | CM9 and F15, which are master-accepted, plus WP147 on `L`. RC1 gives no coverage. Also the inherited-audited FC1 (the uniform form, and the 3-term corollary FC1-bsum), M1 and FF1 with its two certified instances. |
| **L0H** | L0 plus **H16-R3**, which is CONDITIONAL. Team B's internal audit and Team A's cross-audit (`20260923-03/xaudit-b-h16`) are SOUND; master's proof and code review is pending. |
| **L1 (Team-A-audited)** | L0 plus Team A candidates that have a SOUND non-author adversary but are **not master-accepted**: AREA-U and AREA-W (the C13-AREA = BGA budgets with their certified curves), M1+, T16, T15, T15NU, NUFF1(+RB), and RD-EXT. |
| **L1H** | L1 plus H16. |
| **L2 (conditional, profile rules)** | L1H plus RP3, RP4, MP6 and MP7 (independent audits delivered, master review pending), C13-NURP (conditional on RP4 thm:four) and O1 (conditional). |
| **WIPX** | HYPOTHETICAL. L1H plus the WIP statements of the interrupted `rd-zone-2`. This is **not evidence and not a union**; it is shown only to rank the frontier. |

**FC1-bsum** excludes `b(tau_1)+b(tau_2)+b(tau_3) > V-2`. It is a direct corollary of FC1's
`thm:main`, which is inherited-audited
(`archive/.../family-D/FIVE_CHAIN.tex`). Derivation: for any ordered 5-chain,
`cost = Σb + μ(first) + μ(last)` and `b + μ = (w + 1/w)/2 >= 1`. So
`cost >= 2 + (b-sum of the three middle squares) >= 2 + b(tau_1)+b(tau_2)+b(tau_3)`, since `b`
is decreasing. Hence `b(tau_1)+b(tau_2)+b(tau_3) > L-2` excludes the packing.

The canonical claim text states only the uniform form, and that form lies inside CM9. If master
restricts FC1 to that text, then L0 = BASE and item N0 of Section 4 moves to "inherited, not yet
canonically stated". Nothing else changes.

## 2. Unions: per-`k` thresholds (sharp to 1e-4 deg for each rule set)

`T*(k)`: every packing at `L <= V` with exactly `k` tilts `> 1/64 rad` has `tau_1 > T*(k)`.
The profile at `T*(k)+1e-4` escapes every true rule of the level.

| k | BASE = L0 = L0H | L1 = L1H = L2 | carrying rule (L1) | WIPX (not evidence) |
|---|---|---|---|---|
| 0-2 | none survive (F15) | none survive | F15 | none survive |
| 3 | 9.0260 | **11.18** | AREA-W | 17.46 |
| 4 | 9.0260 | **11.18** | AREA-W | 12.5 |
| 5 | 9.0260 | 9.0260 | CM9 | 11.18 |
| 6 | 9.0260 | 9.0260 | CM9 | 10.4 |
| 7 | 9.0260 | 9.0260 | CM9 | 10.0 |
| 8 | 9.0260 | 9.0260 | CM9 | 9.75 |
| 9-17 | 9.0260 | 9.0260 | CM9 | 9.5 |

Change from v2 (level A1):
- `k >= 5`: all v2 thresholds (9.00, 8.50, 8.25, 7.75, 7.50, 7.4516) are **superseded by the
  accepted CM9**.
- `k <= 2` is now ACCEPTED (F15), no longer Team-A-audited only.
- `k = 3, 4` at 11.18 still rests on the unaccepted AREA-W.

## 3. The exact complement (profile level)

- **L0 (ACCEPTED), exact.** Survivors are exactly the profiles with all three of:
  - `w(tau_1) > 2289/2000`, i.e. `tau_1 > t_CM9`;
  - `tau_3 > 1/64 rad`, i.e. `k >= 3`;
  - `b(tau_1)+b(tau_2)+b(tau_3) <= V-2`.

  The other inherited rules (FC1-uniform, M1, FF1 and its two instances) lie inside CM9 + F15.
  This is checked exactly (A1) and makes the three-condition description exact.
- **L0H.** Add `w(tau_2) > 5479/5000`, i.e. `tau_2 > t_H16 ≈ 5.7912`.
- **L1 / L1H.** Add:
  - `Σ_i lb_U(tau_i) <= 16` and `Σ_i lb_W(tau_i) <= 16` (the two budgets);
  - no orthant of M1+, T16, T15, T15NU or NUFF1(+RB) contains the profile.

  `coverage3.json` records the rule inventory with every generator.
- **L2** = L1H on profiles. All 233 RP3/RP4/MP6/MP7/NURP/O1 generators (12+13+4+192+12) lie in L1 (check A1).

The `(tau_1, tau_2)` projection of each complement is described by staircases. For
`tau_1 <= T1`, exactly `k` tilted squares force `tau_2 > x(T1)`. "E" means the slice is empty.
Each `x` is excluded at the tabulated value and survives at `+0.01`.

| T1 | 9.05 | 9.5 | 10 | 11 | 11.18 | 11.5 | 12 | 13 | 14 | 16 | 18 | 20 | 25 | 30 | 40 | 45 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L0, every k (FC1-bsum) | 6.69 | 6.50 | 6.28 | 5.88 | 5.81 | 5.69 | 5.51 | 5.16 | 4.83 | 4.23 | 3.71 | 3.25 | 2.33 | 1.68 | 1.00 | 0.92 |
| L0H, every k | 6.69 | 6.50 | 6.28 | 5.88 | 5.81 | 5.79 | 5.79 | 5.79 | 5.79 | 5.79 | 5.79 | 5.79 | 5.79 | 5.79 | 5.79 | 5.79 |
| L1H k=3 | E | E | E | E | E | 10.75 | 10.25 | 9.75 | 9.0 | 7.75 | 6.5 | 5.79 | 5.79 | 5.79 | 5.79 | 5.79 |
| L1H k=4 | E | E | E | E | E | 9.25 | 9.0 | 8.5 | 7.75 | 6.75 | 6.0 | 5.79 | 5.79 | 5.79 | 5.79 | 5.79 |
| L1H k=5 | 9.0 | 9.0 | 9.0 | 8.5 | 8.5 | 8.25 | 8.25 | 7.75 | 7.25 | 6.25 | 5.79 | 5.79 | 5.79 | 5.79 | 5.79 | 5.79 |
| L1H k=7 | 8.0 | 8.0 | 7.75 | 7.5 | 7.5 | 7.5 | 7.25 | 7.0 | 6.5 | 6.0 | 5.79 | 5.79 | 5.79 | 5.79 | 5.79 | 5.79 |
| L1H k=8 | 7.5 | 7.5 | 7.5 | 7.25 | 7.25 | 7.0 | 7.0 | 6.75 | 6.25 | 5.79 | 5.79 | 5.79 | 5.79 | 5.79 | 5.79 | 5.79 |

Rows for `k = 6` and for L1 without H16 are in `coverage3.json`. Without H16, L1 falls back to
AREA-U/T16/M1+, down to 1.28 at `T1 = 45`.

**Requirement table.** `n(delta) >= c` is forced for every survivor with `tau_1 <= T`. The first
number is L0H and the second is L1H. L0 differs from L0H only in the 5.79 column.

| T | n(1/64 rad) | n(1.28) | n(3) | n(5) | n(5.79) | n(6) | n(7) |
|---|---|---|---|---|---|---|---|
| 9.05 | 3 / 5 | 3 / 5 | 3 / 5 | 2 / 5 | 2 / 3 | 2 / 3 | 1 / 1 |
| 9.5 | 3 / 5 | 3 / 5 | 3 / 5 | 2 / 5 | 2 / 2 | 2 / 2 | 1 / 1 |
| 10 | 3 / 5 | 3 / 4 | 3 / 4 | 2 / 4 | 2 / 2 | 2 / 2 | 1 / 1 |
| 11.18 | 3 / 5 | 3 / 3 | 2 / 3 | 2 / 3 | 2 / 2 | 1 / 2 | 1 / 1 |
| 12 | 3 / 3 | 2 / 3 | 2 / 3 | 2 / 3 | 2 / 2 | 1 / 1 | 1 / 1 |
| 13 - 20 | 3 / 3 | 2 / 2 | 2 / 2 | 2 / 2 | 2 / 2 | 1 / 1 | 1 / 1 |
| 25 - 45 | 3 / 3 | 2 / 2 | 2 / 2 | 2 / 2 | 2 / 2 | 1 / 1 | 1 / 1 |

At L0 the 5.79 column is 2 up to `T = 11.18` (from FC1-bsum) and 1 beyond that.

**Non-profile cuts (CONDITIONAL; not in the profile unions).** Details are in
`coverage3.json → nonprofile_ledger`.

- **C14, the `k = 3` slice.** Conditional on C14-TOK and C14X, which are candidates audited
  SOUND but not master-accepted.
  - The two-kernel common closure excludes 19/21 constant and 175/190 moving hole orbits.
  - Still open: si 12, si 20, and moving orbits 4, 8, 30, 111, 112, 120, 123, 136, 138, 155,
    166, 168, 182, 185, 186.
  - Round 2, producer kernel only: 166, 168 and 182 are closed decoupled and await the
    non-author kernel. 185 is closed only with coupled rows and awaits the coupled kernel.
  - si 20: Lemma S1 kills all 10 witnesses. The adversary found one GAP, on LOST. The tiling is
    partial: pp 0.41, pm 0.21, mm not started.
- **C13, the `k = 4` slice.** Conditional on C13-AREA-RC and BGA/HOME/LINE. T12-C: there is no
  constant hole pattern with `tau_1 <= 12`. XY patterns and `tau_1 > 12` stay open.
- **Team B.** FRAME, HALFVOID, VOIDBUDGET and DTLCOMMON are not represented.

The profile complement is therefore an **over-approximation** of the true complement.

## 4. What is NEW relative to CM9 + F15

Each item is nonempty and shown by an explicit exact witness (check A5). The profiles below
list the head only; the remaining squares have tilt 0.

- **N0 (L0, inherited FC1 thm:main).**
  - Region: `{tau_1 > t_CM9, k >= 3, b(tau_1)+b(tau_2)+b(tau_3) > V-2}`.
  - Witness: `(10, 6, 1)`.
  - Extent: the L0 staircase, from `tau_2 > 6.69` at `tau_1 <= 9.05` down to `> 0.92` at 45.
  - This is the only accepted-level region beyond CM9 + F15.
- **N1 (H16, CONDITIONAL).**
  - Region: `{w(tau_2) <= 5479/5000}` minus L0. Witness: `(30, 3, 3)`.
  - It dominates FC1-bsum for `tau_1 >= 11.5` and lifts every staircase to 5.79.
  - It subsumes M1+ and all 45 T16 rows (0 of 46 outside L0H).
- **N2 (L1, Team-A-audited, not master-accepted).**
  - AREA-W removes `k = 3, 4` with `tau_1 ∈ (9.026, 11.18]`. Witness: `(11.18, 11.18, 11.18)`.
  - AREA-U acts in the moderate band. Witness: `(9.05, 9, 9, 9, 9)`. It supplies the whole
    L1H staircase and requirement increments, e.g. `tau_1 <= 11.18` forces `k >= 5`, and
    `tau_1 <= 9.5` forces `n(5) >= 5`.
  - Orthant rows outside L0H: NUFF1 290/499, NUFF1_RB 68/94, T15 19/47, T15NU 9/53.
    Witness T15: `(13.8, 13.8, 0.9 x 15)`.
- **Not new** (each generator lies inside CM9 + F15, check A1):
  - RP3 (12), RP4 (13), MP6a/b, MP7a/b, O1 (12);
  - FF1 and its two instances, M1, FC1-uniform;
  - RD-EXT and RD-EMPTY (`<= 9`, `<= 8.28`).

  They are dead weight for coverage. Their audits need not be rerun, as master also states.
  Only C13-NURP has rows outside L0H (106/192), and all of them lie inside L1.

## 5. E1

| Object | Profile (exact enclosures, deg) | Placement |
|---|---|---|
| E1V, Team B exact at `L = V` (blob `49d4f23`) | six at `[39.8049589, 39.8049590]`, one at `[36.6237863, 36.6237864]`, ten at 0; `k = 7` | Excluded by no rule at any level, including WIPX (A6). |
| E1 legacy at U | same enclosures | same |

Margins:
- `w(tau_1) = 1.4084 > 1.1445`, so CM9 does not apply.
- `k = 7 >= 3`, so F15 does not apply.
- The FC1 b-sum is `2.1301 <= V-2 = 2.6756`.
- Two widths are `> 5479/5000`, so H16 does not apply.
- Both budget sums are `10 <= 16`, since tilts above 27.25 deg carry no certified area.

Independent exact check (B6): squared widths are computed from the raw rational `(cos, sin)`:
seven tilts `> 1/64 rad`, at least two widths `> 5479/5000`, every b `< 0.72`, and
`147/32 <= L <= V`.

E1 lies in the large-angle regime R-L below. **E1 must never be excluded.** No statement here
assumes E1 is optimal.

## 6. Residual regimes at L1H and frontier ranking

| Rank | Regime (profile, L1H) | Status of the nearest removal | Gates |
|---|---|---|---|
| 1 | **R3**: `k = 3`, `tau_1 > 11.18`, with the staircase (`tau_2 > 10.75` at 11.5, ... `> 5.79` from 20). At L0 it starts at 9.026. | C14 (CONDITIONAL): 2 constant orbits and 15 moving orbits are open. Round 2 has 4 more pending verification. WIP K3 would give 17.46. | Master acceptance of C14-TOK/C14X; the non-author coupled kernel; the si 12 tiling; the si 20 tiling (S1, LOST GAP); an accessible certificate package. |
| 2 | **R5**: `k >= 5`, `tau_1 ∈ (9.026, ~12.5]`, the moderate mixed band. | WIP rd-zone-2 (unreviewed): Z95 would remove `tau_1 <= 9.5` for all `k`, and K5..K8 would give 11.18/10.4/10/9.75. Its exact obstruction is a covering witness at 10.25 for the refined zone count without disjointness. | Finish, then a non-author audit. A new mechanism is needed past 10.25 (use disjointness of the zone squares). |
| 3 | **R4**: `k = 4`, `tau_1 > 11.18` (staircase `tau_2 > 9.25` at 11.5). | C13 (CONDITIONAL): constant patterns only up to 12. WIP K4: 12.5. | c13-residual-2 (interrupted); master acceptance of C13-TOK and the area lemmas. |
| 4 | **R-L**: `k >= 5` with large or mixed angles, **including E1 (k=7, ~37-40 deg)**. | Nothing near E1 at `L <= V` can close it. Only FC1-bsum/H16 and budgets below 27.25 act. | A sharp `L >= U` argument, tight at E1, or a certified packing below U. This decides G/OPT. |

Ranks 1-3 are ordered by proximity to a complete removal. Rank 4 carries the problem: it is the
main global gap, as master's review states.

## 7. What a complete C14 closure would and would not change

**It would (conditionally on C14-TOK/C14X and the final certificates):**
- Empty the `k = 3` slice at every level, so `n(1/64 rad) >= 4` at `L <= V`.
- Raise column 1 of the requirement table from 3 to 4 wherever it was 3.
- Remove regime R3 with its staircase.
- Make WIP K3 redundant.

**It would not:**
- Change any `k >= 4` threshold, staircase or requirement. The `k = 4` threshold stays 9.026 at
  L0 and 11.18 at L1.
- Touch E1 (`k = 7`) or any configuration with four or more tilted squares.
- Change the lower bound 147/32 (C14 is a statement at `L <= V`, not a bound on `L`).
- Decide G or OPT. It is not a percentage of the problem.

## 8. Reproduction

From this directory:

```
PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 build_coverage3.py   # writes coverage3.json (~2 min)
PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 check_coverage3.py   # last line: COVERAGE3 CHECK: ALL PASS (~3 min)
PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 mutate_check.py      # MUTATION CONTROLS: ALL DETECTED (~20 min)
```

Reuse is disclosed:
- `cm2_kernel.py` and `cmap2.py` of Team A's coverage-map-v2 are imported read-only. Their
  sha256 is pinned; they equal the blobs at `061367e` and HEAD.
- The v2 data inputs are pinned through `coverage2.json → input_pins`.
- No producer or auditor checker of any claim is imported or run.
