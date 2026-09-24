# AUDIT — q4-sw-audit: non-author software audit of the FREE-SQUARE-Q4 prototype (B-20260924-010 rev 2)

- **Object:** `research/master/free-square-q4-20260924/`. It was introduced in `c73df17` and is unchanged at `origin/main` `10e8a54`. The auditor did not author it.
  - Committed sha256: solver.py `81d4ea3d`, rational_poly.py `67f6bb1e`, controls.py `a6d46e1e`, check_positive.py `7c19c3b4`, GATE.md `7d7892f9`, CENTRE_BOX.md `3a92fe02`, REPORT.md `0513c95a`, CONTROL_SUMMARY.json `2f131a43`, POSITIVE_CHECKS.json `52a3d60d`, DENOMINATOR_GUARD_CHECK.json `2c2ae907`, MANIFEST.json `1b03c257`.
  - All 32 files were copied into `inputs/` with `git show`. Their bytes are identical to git (`INPUTS.json`), and 31 of them match the master MANIFEST.
  - E1V comes from `spatial-structure-20260924/inputs/e1v.json` (`80517f41`), copied to `aux_inputs/`.
- **Theorem:** ROTATION_ARCS.tex Thm 8 at `a0ae5580`, with the CENTRE_BOX corollary.
- **Scope:** software against theorem, for fixed rational obstacles, a rational container and an optional rational centre box.
  - The analytic verdict of `../rotarc-audit` is inherited, not repeated.
  - No global cover, no solver enlargement, no FSX-P1 solver, no git mutation, no external source.
- **Evidence level:** Team B non-author code reading, independent oracles and code, and bounded runs. This is not master acceptance.

## Verdicts

| # | Item | Verdict |
|---|---|---|
| 1 | Sector completeness: support signs, parallel boundaries, chart ends, quarter turn | SOUND |
| 2 | Extreme-point pair completeness (walls, box sides, 0/1-dimensional sets) | SOUND |
| 3 | Full 8-axis disjunction per obstacle at every candidate; no pruning | SOUND |
| 4 | Degeneracies (all nine listed) | SOUND |
| 5 | Exactness; INCONCLUSIVE-on-cap | SOUND for the solver. SOUND-WITH-REPAIR for the runner: controls.py does not stop after a cap (R1) |
| 6 | Seven controls derived by own oracles and own code | SOUND: all seven expected statuses are correct |
| 7 | Supplied controls, one process, hard 60 s each | SOUND: 7/7 reproduce status, witness and stats exactly |
| 8 | ≤5 targeted degeneracy instances | SOUND: 5/5 agree with own analytic answers. The one extra negative target is **X4** |

**No load-bearing objection** to the solver or kernel. There is one runner-policy repair (R1) and six notes that bear no load (N1–N6).

## Checks performed (all own code: stdlib, Fractions, explicit raises, no `-O`, LF)

- **`own_exact.py`** is the auditor's independent kernel. It does not import solver.py or rational_poly.py. It provides:
  - Q(√d) arithmetic with an exact sign;
  - vertex-projection SAT (weak separation on the 4 axes, contact allowed), containment and box tests;
  - its own root extraction for witness polynomials that split into linear and quadratic factors.
- **`oracle.py` → `ORACLE.json`** (sha256 `bda41bae…`) was preregistered before any solver run. `run_cases.py` refuses to run if the hash changes.
- **`run_cases.py` → `RUNS.json`, `run/`**
  - One solver process at a time on byte copies of solver.py and rational_poly.py, with `subprocess.run(..., timeout=60)`.
  - A cap is recorded as INCONCLUSIVE and never rerun, and no larger case follows it. **No cap occurred.**
  - Every emitted witness is re-verified by `own_exact`. Wall seconds are display only.
  - My first invocation crashed in my own runner (a path-format bug) after `empty_container` had completed in under 1 s. That was not a cap. It was fixed and rerun.
- **`row_probe.py` → `ROW_PROBE.json` (PASS).** A differential test of `solver.make_rows` rows against own SAT at exact rational (q, centre).
  - 120 random instances: 1–3 obstacles, frames in all four quadrants, unequal sides, a ∈ {1/2, 3/4, 1, 5/4, 3/2}, random boxes including segments and points.
  - 41,162 samples: 21,932 at sector endpoints, evaluated with the rows of both adjacent sectors; 5,725 admissible; 92,013 per-obstacle OR checks.
  - Exact contacts along all 8 directed axes: 7,329 obstacle decisions rested only on zero-slack rows.
  - **0 disagreements.**
  - The breakpoint sets from own root analysis equal the solver's quarter-turn formula on all 120 instances.
  - Power check: rows taken from a wrong sector disagree in 12,115 of 59,198 samples.
- **`kernel_probes.py` → `KERNEL_PROBES.json` (PASS).** Probes of rational_poly with expected values from own code:
  - K1–K2: multiplicities, and endpoints that are roots.
  - K3: `count` at a root endpoint raises.
  - K4: coincident roots from different polynomials, and a non-dyadic rational held as a Root.
  - K5: a shared factor outside the isolating interval.
  - K6: zero and constant polynomials.
  - K7: roots 10⁻¹⁵ apart, and `between`.
  - K8: E1V-height quadratics.
  - K9: gcd.
  - K10–K12: 352 random polynomials with repeated rational roots and quadratic-irrational roots; roots, Sturm counts and sign_at are all exact.

## Items 1–5

**1 Sectors.** `make_rows` fixes the sign of each |n·u(θ)|, |n·v(θ)| term by its value at the sector midpoint (`abs_poly`).
- The only zeros in [0,1] of D·(n·u(θ)) = n_x(1−q²) + 2n_y·q, for an obstacle axis n, are q = (n_y ± 1)/n_x, or q = 0 when n_x = 0. For the other axis these are the same θ ≡ β mod π/2. So the only interior zero is s/(1+c) after quarter-turn reduction, and that is exactly the breakpoint.
- The wall width (a/2)(C+S)/D is exact on the whole chart. Box rows are constant.
- At an endpoint the midpoint sign may be wrong, but the term vanishes there or keeps its sign. So both adjacent sectors' rows give the same values. The row probe confirms this.
- The chart [0,1] with q = 0 ≡ 1 covers every square orientation. There is no q = −1 wrap to handle.
- Parallel boundaries:
  - det(FF) = const·D²;
  - det(RR) ∈ {0, ±D²};
  - det(FR) = ±D²·det(n,u(θ)), which is zero only at θ ≡ β_j or θ ∈ {0, π/2}, i.e. at sector endpoints.
  - `assert not roots(det, lo, hi)` enforces this. It never fired in 12 runs.

**2 Pairs.** All C(r,2) row pairs are enumerated (walls, box sides and 8 rows per obstacle). Only identically parallel pairs are skipped.
- Interior sectors: the candidates are every event root of every row's reduced numerator plus one rational point per open cell. The predicate is constant on cells, because den | det has no zero in the open sector. It is exact at roots.
- Endpoints: all pairs with dd ≠ 0 are tested at the rational endpoint.
- This is the theorem's extreme-point argument. At an isolated feasible angle, some row that has slack 0 at the extreme point must change sign nearby, so that angle is an event.
- Exercised by: X1 (0-dimensional in θ, 1-dimensional in centre, at a breakpoint); X2 (unique pose; only FR pairs pass through it; the solver used box_left × O1 row U); X3 (unique pose at the chart end); isolated_quadratic/X5 (irrational isolated points).

**3 OR conditions.** At every candidate all rows are evaluated. Walls and box are ANDed; each obstacle is the OR of its 4 fixed-owned and 4 moving-owned rows (`geometry_predicate`). There is no pruning at all. The row probe checks each per-obstacle OR against the SAT.

**4 Degeneracies.**
- *Multiplicities.* `roots` takes the squarefree part and divides out endpoint roots before Sturm (K1, K2).
- *Coincident representations.* `cmp` uses gcd plus a Sturm count on the overlap, and `ev == 0` for rational versus Root. Dedup follows an exact sort (K4, isolated_quadratic).
- *Tangential double roots.* Kept through the squarefree part. X2 is an FR double root at the non-dyadic q = 1/3, which stays a Root; `sign_at` returns 0 via the gcd (K4).
- *Sturm at root endpoints.* Isolating intervals never have root endpoints. `count` asserts this (K3).
- *Identically zero or constant rows.* `roots(0) = []`, `sign_at(0) = 0`, so the equality is satisfied (K6, row probe).
- *FF/RR/FR cancellation.* The reduced numerator is D·e(q) with deg e ≤ 4. `max_reduced_degree` = 4 on every run, and the degree assertion never fired. The generic identity was proved by rotarc-audit Part C.
- *Determinant-zero endpoints.* X1: the FR det vanishes at q = 1/2, and the witness came from the endpoint test (wall × face). X2: the witness denominator −2q(1+q²) vanishes at q = 0 only.
- *Denominator guard.* It is **sufficient, and in fact implied**: den divides det, det has no root in the open sector (the preceding assertion), and every candidate is interior. The endpoint test skips dd = 0. A violation could only crash, never decide.
- *gcd.* Monic Euclid over Q (K9).
- *Degenerate boxes.* Point: isolated_quadratic, X5. Segment: X2. Random points and segments: row probe.

**5 Exactness.** There is no float in any decision. `time.monotonic` is used only for reporting. The solver has no internal cap. controls.py maps TimeoutExpired to `inconclusive`, and a nonzero exit to `implementation_failure` plus `break`. A cap therefore never returns infeasible.
- **R1 (runner, not the solver).** In controls.py the `except subprocess.TimeoutExpired:` branch neither breaks nor skips larger cases. After a cap on `orientation_lens` (2 obstacles) it would still run `E1V_missing15` (16 obstacles), against GATE.md.
  - Exact repair: in that branch, after writing the result, add `summary['controls'][name]={'status':'inconclusive','complete':False};break`. Alternatively, skip every later case with more obstacles.
  - No cap occurred, so no result is affected.

## Item 6 — own oracles for the seven controls (my derivations; statuses agree with the master's list)

- **O1 empty_container (FEASIBLE).** The axis square at (1/2, 1/2), q = 0, is admissible.
- **O2 too_small (INFEASIBLE).** A square of side a has x-extent a(|c|+|s|) ≥ a, since (|c|+|s|)² = 1 + 2|cs|. Here a = 1 > 9/10 = L.
- **O3 four_square_block (INFEASIBLE)**, inscribed-disk argument, different from the master's branch analysis.
  - The open disk B(x, 1/2) lies in int P. So it misses int[0,4]², and hence misses [0,4]² itself, because an open set disjoint from a set is disjoint from its closure.
  - Containment gives x ∈ [1/2, L−1/2]².
  - So dist(x, [0,4]²) ≤ √2·δ with δ = L − 1/2 − 4 = 439/2500, and 2δ² = 192721/3125000 < 1/4. Contradiction.
- **O4 rotated_only (FEASIBLE).**
  - Own rational witness: q = 2/5, u = (21, 20)/29, centre (2, 2). Checked exactly.
  - Side fact: at q = 0 every centre in the box fails, because separation along x needs x + 1/2 ≤ 2.4 < 2.49, and y is the same.
- **O5 isolated_quadratic (FEASIBLE; exactly cos θ + sin θ = 4/3).** Centre (2,2), t = c + s. Every separating axis of either square gives a projection offset ≥ (1+t)/2.
  - Obstacle 1 (offset (7/6, 0)): its x-face works iff t ≤ 4/3. For t > 4/3 no axis has |n₁|·7/6 ≥ (1+t)/2 > 7/6. Its y-faces are impossible.
  - Obstacle 2 (offset (−7/8, −7/8)): faces need 7/8 ≥ (1+t)/2 ≥ 1, impossible. Moving axis −u gives 7t/8 ≥ (1+t)/2 ⇔ t ≥ 4/3. Axes ±Ju need 3s − 11c ≥ 4 or 3c − 11s ≥ 4, impossible.
  - So t = 4/3 ⇔ 7q² − 6q + 1 = 0. Own witnesses q = (3 ∓ √2)/7 are checked in Q(√2); sanity rejections at six rational q.
- **O6 orientation_lens (INFEASIBLE)**, via an angle-window lemma, independent of ORIENTATION_PATH.
  - *Lemma.* Unit squares with frame angles θ and β and centre offset d can be compatible only if (1+t)/2 ≤ |d|, where t = |cos(θ−β)| + |sin(θ−β)|.
    - *Proof:* the separating axis n is an axis of one square. That square's support is 1/2, and the other's is t/2 (SAT).
    - Since t² = 1 + |sin 2(θ−β)|, this reads |sin 2(θ−β)| ≤ (2|d|−1)² − 1.
  - Both obstacle centres lie at distance exactly 1001/1000 from (2,2). Every box point is within √2/20 of (2,2). Since (1076/1000 − 1001/1000)² ≥ 2/400, we get |d| ≤ 1076/1000, so |sin 2(θ−β)| ≤ s₀ = 5111/15625 for both obstacles.
  - With β_A = 0 and cos 2β_B = −7/25, sin 2β_B = −24/25: |sin(2θ − 2β_B)| ≥ (24/25)·√(1−s₀²) − (7/25)·s₀ > s₀. The last inequality holds because (24/25)²(1−s₀²) > (32/25)²·s₀², checked exactly. Contradiction.
- **O7 E1V_missing15 (FEASIBLE).** The input equals E1V without square 15, in order. Square 15's own pose (axis frame, q = 0) is admissible against the 16 obstacles and [0,V]², checked exactly.

## Item 7 — supplied controls (one process, 60 s cap)

| Control | Oracle | Solver | Sectors / pairs / roots / evals / deg | Own witness check | vs committed |
|---|---|---|---|---|---|
| empty_container | F | feasible | 1/0/0/1/0 | admissible (q=0) | identical |
| too_small_container | I | infeasible | 1/6/0/12/2 | – | identical |
| four_square_block | I | infeasible | 1/66/36/196/4 | – | identical |
| rotated_only | F | feasible | 1/56/130/409/4 | admissible, q = (41−√862)/91, box corner | identical |
| isolated_quadratic | F | feasible | 1/88/284/878/4 | admissible, q = (3−√2)/7 | identical |
| orientation_lens | I | infeasible | 2/552/1124/3512/4 | – | identical |
| E1V_missing15 | F | feasible | 3/0/0/19/0 | admissible (q=0, x=1/2) | identical |

- "Identical" means the same status, witness and stats as the committed `*_result.json`. So the committed, guarded solver reproduces all seven controls; DENOMINATOR_GUARD_CHECK matches isolated_quadratic.
- The largest time was 12.3 s (display only). The master's check_positive shares its kernel; my own_exact verification of the four positive witnesses does not.

## Item 8 — targeted degeneracy instances (FSX-P1 answers checked first; FSX-P1 solver not built)

**FSX-P1 expected answers, checked:**
- C1+ (FEASIBLE only at q = 1/2, centre on a segment): correct.
- C1− (INFEASIBLE): correct.
- C2: its projection [q₋, q₊] is correct. Here s = (10−√79)/21 is tan(φ₀/2) with sin 2φ₀ = 21/100, i.e. 21s² − 20s + 1 = 0.
- C3 (unique pose (5/2, 5/2), q = 0) and C3− (INFEASIBLE): correct, by the hole argument under X3.

**Not run:**
- C2: the solver returns one witness, not a projection.
- C3/C3−: they need 196 rows, and C3− is a second negative. The scaled X3 replaces C3.

| Id | Instance | Own analytic answer | Solver | Degeneracy exercised |
|---|---|---|---|---|
| X1 | C1+ with a = 3/4; side-20 squares at (2,2) ± (83/8)(3/5, 4/5); frames given as (−4/5, 3/5) (quadrant 2) | FEASIBLE only at q = 1/2; centres (2,2) + τ(−4/5, 3/5), abs(τ) ≤ 59/32 | feasible at q=1/2, centre τ = 59/32 (wall × face, endpoint test), 0.17 s | sector endpoint; FR det = 0 there; a ≠ k ≠ 1; quarter-turn reduction |
| X2 | L = 4, box x = 2, y ∈ [3/2, 5/2]; unit axis squares at (29/10, 14/5) and (11/10, 6/5) | FEASIBLE, unique pose (2,2), q = 1/3 | feasible, q = Root(3q−1), pair box_left × O1-U (FR), 1.5 s | FR-only witness; tangential double root at a non-dyadic q; segment box |
| X3 | L = 2, a = 2/3; eight side-2/3 tiles of the 3×3 grid minus centre | FEASIBLE, unique pose (1,1), q ≡ 0 | feasible, q = 0, (1,1), 0.22 s | 0-dimensional set at the chart endpoint; many coincident lines |
| **X4** | **C1−: side-20 squares at (2,2) ± (20999/2000)(3/5, 4/5); frames (−3/5, −4/5) (quadrant 3)** | **INFEASIBLE** | **infeasible, 380 pairs, 4.7 s** | **the one extra negative target**; strip narrower than a |
| X5 | isolated_quadratic with a = 3/4; unit square at (3,2); side-1/2 square at (47/32, 47/32); point box (2,2) | FEASIBLE exactly at 7q²−6q+1 = 0 | feasible, q = (3−√2)/7, 1.9 s | irrational isolated root with a ≠ k ≠ 1 |

**Proofs.**
- **X1/X4 (strip).** The container lies within ρ = 2√2 of c = (2,2), and ρ² = 8 < (K/2)² = 100. So inside the container, int B± = {±u_β·(z−c) > r − 10}. A compatible P ⊂ [0,4]² therefore satisfies abs(u_β·(z−c)) ≤ r − 10 on P, so its width a·t along u_β is at most 2(r−10).
  - X4: 2(r−10) = 999/1000 < 1 ≤ t. INFEASIBLE.
  - X1: 2(r−10) = 3/4 = a, so t = 1, so θ ≡ β, i.e. q = 1/2, and the centre is on the midline. Containment gives abs(τ) ≤ 59/32. Checked exactly at both ends, and rejected just beyond them.
- **X2.** Take y ∈ [3/2, 5/2] and θ ∈ [0, π/2].
  - Of O1's eight branches:
    - five are impossible (both x-faces, the top face, −u, −Ju);
    - the bottom face and +Ju give y ≤ 1.8;
    - +u gives 0.4c + s(2.3 − y) ≥ 1/2.
  - If y ≥ 2, the +u condition implies 0.4c + 0.3s ≥ 1/2, i.e. (4/5)c + (3/5)s ≥ 1. By Cauchy–Schwarz this forces (c,s) = (4/5, 3/5) and then y = 2. So O1 forces y ≤ 2, with equality only at q = 1/3.
  - The point reflection through (2,2) swaps O1 and O2 and fixes the box, so O2 forces y ≥ 2.
  - The unique pose is admissible. Its only independent line pairs are box × rotating rows (FR).
- **X3.** int P is open, lies in (0,2)² and misses every open tile. So it misses their closure, and P ⊂ [2/3, 4/3]². Equal sides force t = 1 and P equal to the hole.
- **X5.** t = c + s, centre (2,2).
  - O1: its x-face works iff t ≤ 4/3. Otherwise every axis needs abs(n₁) ≥ 3/8 + t/2 > 1.
  - O2: its faces need 17/32 ≥ 1/4 + 3t/8 ≥ 5/8, impossible. −u gives 17t/32 ≥ 3/8 + t/4 ⇔ t ≥ 4/3. ±Ju need 9s − 25c ≥ 12 or 9c − 25s ≥ 12, impossible.
  - So t = 4/3.

## Notes (none bear load)

- **N1.** `q_algebraic` does not imply that q is irrational. The polynomial is squarefree but not necessarily minimal: in X2 it is 3q − 1. The coordinate denominator is the unreduced det, which may vanish at a sector endpoint (X2: at q = 0). Consumers must use the isolated root.
- **N2.** The guards are `assert`s. Under `python -O`, `parse_square` would accept non-unit frames or sides ≤ 0 and could decide wrongly. The other asserts are theorem consequences. Explicit raises are recommended; never run with -O. controls.py does not use -O.
- **N3.** `F(obj['x'])` accepts JSON numbers as binary floats, exactly. Rejecting non-string numerals would be safer. All inputs here are strings.
- **N4.** Committed `*_result.json`, `*.stdout.txt` and CONTROL_SUMMARY.json contain CRLF. MANIFEST hashes are of those bytes. My `run/*_result.json` were normalised to LF.
- **N5.** Suite coverage:
  - No positive instance forces an irreducible cubic or quartic witness. The FR/RR degree-4 algebra is exercised exhaustively only in negatives (four_square_block, orientation_lens, X4) and by rotarc-audit's generic identity.
  - This is a gap in coverage, not a defect.
- **N6.** Cost, a projection that was not measured:
  - An infeasible 16-obstacle E1V-type decision needs about 132 rows, 8,646 pairs × 3 sectors and about 3.4·10⁶ root isolations, which is about 260× orientation_lens.
  - Exhaustive negatives at m = 16 are far outside a 60 s cap. A consumer needs a proved localisation (for example FSX-P1's L-CELL, still unaudited) and its own gate.

## Result review (control/RESULT_REVIEW.md)

- **Validity stage.** Independently audited candidate: a Team B non-author software audit with no load-bearing objection and one runner repair (R1). It is not master-accepted; admission of the software is the master's decision.
- **Category (conditional).** verification of an implementation of a proof_ingredient. "Kandidat für auditierte Werkzeugreife von FREE-SQUARE-Q4; Prüfung durch Master offen."
- **Gain versus accepted scopes.** None claimed. Bounds are unchanged (461300/99853 < s₁₇ ≤ U), and no domain was excluded. The E1V run is a feasible control only. k=7 is untouched.
- **Remaining gap.**
  - There is no uniform enclosure of moving obstacle domains.
  - There is no OPT-relevant 16-family at L < U.
  - No irreducible-quartic positive control exists (N5).
  - There is the R1 runner repair.
  - The cost at m = 16 is unmeasured (N6).
- **Proposed decision.**
  - Admit solver.py and rational_poly.py (sha256 `81d4ea3d` / `67f6bb1e`) as an audited exact one-body extension decider for fixed rational obstacles, after applying R1 to controls.py (N2/N3 optional).
  - Any research consumer needs its own relevance decision and a proved localisation.
  - No automatic scaling, and no rerun of capped cases (none capped).

## Replay (from this directory; Python 3.12, stdlib)

`python oracle.py` → `ORACLE DONE sha256 bda41bae…`; `python run_cases.py` → `RUNS DONE` (delete RUNS.json to rerun; 12 cases, ≈25 s); `python kernel_probes.py` → `KERNEL PROBES PASS`; `python row_probe.py` → `ROW PROBE PASS` (≈2 min).
