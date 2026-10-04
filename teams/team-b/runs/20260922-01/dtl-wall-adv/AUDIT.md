# AUDIT — TEAM-B-R01-DTLWALL (container-aware line rules), internal adversary

- Adversary: Team B worker `dtl-wall-adv`, round 20260922-01. I did not author the candidate.
- Object: `teams/team-b/runs/20260922-01/dtl-wall/` at producer commit `905cb53`. The files are
  unchanged at HEAD `8740f56` (`git diff --stat 905cb53 -- .../dtl-wall` is empty). Files reviewed:
  WALL.tex, REPORT.md, claim.json, wall_core.py, check_wall.py, selftest_wall.py, controls_wall.py,
  wall_table.py, violations_tight_L467085.json.
- Background used: dtl-offset witnesses (`dtl-offset/witness_*.json`), `dtl-offset-adv/AUDIT.md` (the
  square-5 rule), packings `lp-branch/e1_rational_at_V.json` and `struct-extremal/e1v_certificate.json`.
- Method: I wrote my own exact checkers (stdlib, `fractions.Fraction`). None of them import producer code.
  The only file that runs producer code is `dump_producer.py`. It runs as a separate process and dumps the
  producer's pieces to JSON, which are then compared against my independent test.
- Status: the audit is complete. The work was interrupted once by a usage limit. After resuming, every
  earlier replay was re-run, and the outputs are identical apart from timing.

## Independent certification test (adv_core.py)

This test is a different derivation from the producer's dual enumeration with Fourier–Motzkin
elimination.

For a non-parallel pair {u,v}, the minimal hypothesis sets relative to c are z0 + P0 with z0 ∈ P0. Here
P0 is the symmetric plateau parallelogram. A relative point m is certified iff some z0 has
K(z0) = (z0 + P0) ∩ Box ⊆ m + int Q, where Box = Cont − c.

The complement of m + int Q is a union of four closed half-planes H_n. So K(z0) fails iff z0 lies in
M_n = (Box ∩ H_n) + P0 for some n. Therefore m is certified iff F(m) = P0 \ ∪_n M_n is non-empty. F(m) is
relatively open in P0, so it is non-empty iff it has positive area. That area is computed by exact
convex-polygon subtraction.

For parallel pairs, m is certified iff both endpoints of Λ_u(0) ∩ Box lie in m + int Q.

Separately, `rule_valid_and_certifies` checks a concrete rule from the definition:
1. clip the hypothesis polygon from Cont;
2. check that every vertex lies in p + int Q;
3. compute the certified square's chords directly from its vertices.

`verify_window_lemma` checks the chord trapezoid exactly at every tilt used.

## Verdicts per item

### 1. Theorem 3 (characterisation by minimal windows): SOUND-WITH-REPAIR (minor, editorial)

- **Direction ⇒ (nothing beyond (A)/(B) is certified).** The proof is correct.
  - Distinct directions: each slab has half-width ≥ p_u, so it contains a closed plateau window around
    ξ_u(c). Hence c ∈ P^{uv}_τ ⊆ H, and validity passes to P ∩ Cont.
  - One line, or two lines in the same direction: H ⊇ Λ_u(c).
  - u ∈ {x,y} in case (B): Λ_u(c) ∩ Cont has length L − w ≥ √2 when L ≥ 2√2, so it cannot lie in an open
    square of diameter √2.
  - Thresholds h > h\* give an empty hypothesis set.
  - Strict thresholds give open windows of half-width > p_u, which still contain a closed plateau window.
  - Open/closed conventions follow Correction 9: the windows are closed exactly because X < q_u, so
    supporting positions give chord 0.
  - Exact test (`adv_thm3.py --n 3000 --seed 11`): 3000 random general rules. These used 1 or 2 lines,
    repeated directions, arbitrary thresholds X ∈ [p_u, q_u), arbitrary offsets, and both closed and strict
    hypotheses. 1315 of them are valid with a non-empty hypothesis set. They yield 11623 valid points,
    including 5048 strict-boundary points where the supremum is not attained. Every one of these points
    lies in the (A)/(B) set. No rule certified more than claimed.
- **Direction ⇐ (explicit rules).** Correct for the non-strict class of Definition 2.
  - Exact test (`adv_extra.py` X1): the independent test certified 3544 random (tilt, container, point,
    type) instances. Each was turned into an explicit rule (plateau windows at the witness z0; for parallel
    pairs the lines ξ_u(c) ∓ p_u). Every rule was re-verified from the definition: PASS.
- **Repair needed.** The theorem also asserts the characterisation for strict hypotheses χ > h. The proof
  argues only the ⇒ direction there. Its ⇐ rules use χ ≥ h\*, and χ > h\* has an empty hypothesis set.
  - The missing step is true by compactness. Take X = p_u + ε. The sets (P_ε ∩ Cont) are compact and
    decrease to P ∩ Cont ⊆ p + int Q, which is open. So some ε > 0 works. The square satisfies the strict
    hypothesis because |ξ_u(c) − t| ≤ p_u < X.
  - I verified this from the definition for all 3544 instances. An ε = p_u/2^j was found each time, with
    j ≤ 16.
  - Suggested fix: add this one-line argument. R_wall is unaffected, because Definition 2 uses χ ≥ h and
    the strict class certifies the same set.
- **Folds 0 and π/4.** The claim Cert = int Q is correct container-free. For an axis square, the chord on
  x-lines is 1 on the open window |r| < 1/2 and 0 on supporting lines. The cross rule through p therefore
  has hypothesis set p + int Q, and certification is exactly p ∈ int Q'.
- **Soundness of R_wall as a relaxation.** This does not depend on any of the above. Every certified point
  is interior to its own square, because validity applies at c' = c. The implementation also keeps every
  piece inside its closed square: I checked this exactly for 139 + 459 producer pieces of the two packings,
  and for all pieces in the comparison cases.

### 2. Corollary 4, Theorem 5, Theorem 6: SOUND

- **Cor 4(i)–(ii).** Correct. The sets P ∩ (Cont − c) shrink as gaps grow.
  - Monotonicity was also tested at 314 random pairs of gap vectors: PASS.
- **Cor 4(iii) thresholds.** I recomputed 2h_{P0}(n_e) by hand for every pair type:

  | Pair type | Left/right walls | Bottom/top walls |
  |---|---|---|
  | {x,y} | c − s | c − s |
  | {σ,δ} | 2s | 2s |
  | {x,σ}, {x,δ} | c − s | w |

  - Exact test at gaps exactly equal to these thresholds (3720 tests). Each type gives its container-free
    set: int Z (ρ = w/2 − (c−s)cs), int D (unnormalised radius c − s(c² − s²)), or nothing for oblique
    pairs.
  - Parallel criterion min(g_R,g_B) + min(g_L,g_T) < 1/w: certified at 1/w − 10⁻⁶; not certified at 1/w or
    at 1/w + 10⁻⁶. PASS.
- **Theorem 5 (axis pair).**
  - I re-derived the minimal-extent argument and the support-function computation of W'_R = T_g + S
    (ρ and ρ − g), and they are correct.
  - The closed form ∪ W_e ∪ C_ef matches the independent test at 1800 random exact points (0 mismatches;
    one wall and corners).
  - Targeted check: 2080 interior points of closed-form pieces are certified, and 1756 interior points of
    Q minus the union are not certified.
  - Exact polygon identities: area(cl W_R(g) \ Z) = 0 for g ∈ {c−s, (c−s) + 10⁻⁹, 1.5(c−s), 2(c−s)}, and
    area(cl C_RT \ cl W_T) = 0 for g_R ≥ c − s.
  - The threshold is sharp: at g = 0.999(c−s), W_R adds positive area beyond Z at all 48 tilt
    representations tested.
- **Theorem 6 (diagonal pair).**
  - (a) The explicit rules for all four walls and for two corners were verified from the definition at
    4096 interior points, including points 10⁻⁶ from the vertices. In every case the hypothesis polygon
    inside Cont is exactly {c}.
  - (a) In the independent test, every sampled interior point is certified at gap 0 (2400 points,
    including corners).
  - (b) 640 points (the centroid and near-vertex points of int Q ∩ (int Q + g(1,1)) ∩ (int Q + g(1,−1)))
    are certified.
  - (c) Covered by the 2s threshold test above.
- **Proposition 10 (proof re-derived).**
  - Checked by hand: edge directions (s,c) and (−c,s), vertical chord 1/c > 2s, the top-vertex identity,
    and the exit distance along (−1,1) of min(1/w, 1/(c−s)) = 1/w > c − s.
  - Exact: V_b + (0,ε) is certified by {x,σ}/{x,δ} for g ∈ {0, d/100, d/2, 0.99d} with d = c − s, and
    ε ∈ {10⁻⁴, 10⁻⁷, 10⁻¹⁰}, at all wall-side sign representations: PASS.
- **Proposition 8.** Independent numbers agree with the paper: the container-free tip areas are 0.0156436
  and 0.0376328, and the facing tip lies in ⟨v,n_e⟩ ≥ 0.641226 and 0.600930 respectively.
  - All exact at sampled points (not a region proof):
    - 2176 points of the facing tip are certified at 23/20 (θ_B) and 21/20 (θ_C), for all 8 sign/swap
      representations × 4 walls.
    - 3864 points of the three non-facing tips are not certified at gaps 7/10, 4/5, 9/10, 1, 11/10, 23/20
      (θ_B) and 21/20 (θ_C). This agrees with the "exactly 3/4" remark.
    - The producer's `wall_table.py --tip` replays as stated. For θ_C the facing tip is only partly
      certified at 11/10, which is consistent with the claimed bound 21/20.
  - The region-level statement rests on the producer's polygons. My pointwise comparison cross-validated
    those polygons (item 3).
- **Summary item 2 ("oblique pairs certify facing tips up to gaps ≈ cos a + sin a").** At gap 0.99w some
  facing-tip points are certified by oblique pairs; at gap w none are (8 representations).

### 3. Theorem 7 and wall_core.py: SOUND (with the usual caveat that point sampling is not a proof)

- **The proof holds.**
  - K ∋ 0 is non-empty and bounded, so LP strong duality holds.
  - Basic dual solutions in the plane have at most 2 non-zero multipliers.
  - The basic solutions do not depend on τ' (only the right-hand sides do), so the existential
    quantifiers can be exchanged.
  - Fourier–Motzkin with strictness flags is exact.
  - Each Π_β is open, since it is a union of open sets. So cl Π_β equals the relaxed polygon when that
    polygon has positive area.
  - Omitting far walls is justified: P − c ⊆ 2P0 ⊆ {⟨z,n_e⟩ ≤ 2h_{P0}(n_e)}.
  - The (RW) test uses positive-area intersections of closed pieces. This is equivalent to intersecting
    the open sets, because each open convex piece is the interior of its closure.
- **Implementation versus independent test (`cmp_pieces.py`).**
  - Setup: 96 cases in total. 64 general cases cover 8 tilt families with random sign/swap representations and
    L ∈ {2.829, 3, 3.5, 4.67085, 6}. 32 cases use the E1 tilts θ_B and θ_C. Gap menus include 0, 10⁻⁵,
    every threshold, 0.99 × each threshold, and 0.937.
  - Pieces were dumped with the producer's far-wall omission active (`walls='near'`, `prune=False`).
  - Result: 97,830 soundness points (piece interiors, including 10⁻⁷ from vertices and edges),
    66,505 completeness points (interiors of Q minus the pieces, per type) and 5,760 random points.
    **0 discrepancies.**
  - This exercises the dual enumeration, the strictness handling (via points 10⁻⁷ from piece boundaries)
    and the omitted-wall rule.
  - Boundary points themselves are not compared, which is irrelevant for the open-set (RW) test.
- **Producer replays pass.** Commands: `python -B selftest_wall.py` → SELFTEST: ALL CHECKS PASSED;
  `python -B controls_wall.py` → CONTROLS: ALL AS EXPECTED.

### 4. Theorem 13 (witness violations and controls): SOUND (confirmed)

Checked with my own code (`adv_controls.py`, `adv_r123.py`).

- **Overlapping pairs.** In all four witnesses, exactly (3,6), (5,16) and (7,8) have positive-area
  overlaps. RW can fail only at overlapping pairs, because certified sets and cores lie in the squares.
- **(5,16) is doubly certified in every witness.**
  - Square 5 is certified by an axis-pair {x,y} rule. I derived this rule myself at a grid point of the
    overlap and verified it from the definition.
  - Square 16 is an axis square, so its whole interior is certified.
  - Square 5's right gap is exactly 152749297827/506053191125000, as stated.
  - The dtl-offset-adv rule and the producer's dumped AX rule were also verified from the definition.
- **(3,6) is doubly certified in every witness.**
  - Square 3 is certified by a {y,σ} rule in the two R_off witnesses and by a {y,δ} rule in the two
    anchored witnesses. I derived these rules myself and verified them from the definition.
  - Square 3's left gap is 0.93706. The producer's dumped OYs rule verifies.
- **(7,8) is not doubly certified: exact exclusion proof.** The overlap was covered by 6 polygons (R_off
  witnesses) or 1 polygon (anchored witnesses). On each polygon one of the two squares has no certified
  point. This covers:
  - the octagon core, with a zero-area test;
  - all 6 pair types, by a Minkowski cover of P0 using max_Y⟨m,n⟩;
  - the 4 parallel types.

  For oblique pairs the closed set of uncut z0 is removed. This is justified because the oblique plateau
  parallelograms have n1- and n2-width exactly 1, so an uncut window never fits in an open unit square.
- **Premise (R1)–(R3) of Theorem 13(a).** Verified exactly for all four witnesses. R2 was checked on every
  line in all four directions by evaluating the piecewise-affine budget defect at every breakpoint and at
  both one-sided limits. A duplicated-square negative control is detected.
- **Controls.** Both exact packings at L = V (`e1_rational_at_V`, E1V) are contained and pairwise
  interior-disjoint, and every producer piece (139 and 459) lies in its closed square. So they satisfy
  R_wall, as a packing must.
- **Mandatory negative control (worker rule 6).** The candidate claims no exclusion, so nothing can be
  contradicted by E1.

### 5. Scope honesty: SOUND-WITH-REPAIR (wording only)

The following is honest:
- No configuration is excluded.
- R_wall feasibility below U in E1's class is stated as OPEN.
- The float results are labelled NUMERICAL ONLY.
- The domain-certificate task is stated as not delivered.
- WALL.tex §4 itself says that the continuation did not even reach V, and that E1 at U is feasible.

Overstatements to fix:
1. **WALL.tex title.** "why two-line rules plus walls leave no easy gap below U in the E1 class" asserts
   a conclusion supported only by local float runs. These runs did not reach U, where E1 is
   R_wall-feasible. Suggest: "…and a float search that finds no gap below U in the E1 class".
2. **claim.json statement (7).** The parenthetical "(so the R_off gain uses exactly the two tip overlaps
   that container-aware rules certify)" is an inference from six float ablation runs. Add "in these
   runs". Statement (7) should also carry the caveat that is in the REPORT but missing from claim.json:
   no R_wall run reached U or V, although E1 at U is R_wall-feasible. So the optimiser demonstrably misses
   feasible points, and the runs are no evidence of infeasibility slightly below U.
3. **Minor.** WALL.tex Summary item 4 says the ablations stall at "≥ 4.6757", but the table shows
   4.67569. REPORT.md heads a section "Proved" that includes Proposition 8 and Theorem 13, which are exact
   computations rather than written proofs. The body labels them correctly.

## What remains / what I did not check

- Proposition 8 and Remark 9 at region level: I relied on the producer's polygons, cross-validated
  pointwise. There is no independent polygonal computation of C_θ(g).
- Remark 11 (arbitrary predicates): I checked the argument by hand only. It is outside R_wall.
- The float discovery runs (§4) and the E1 local-lock analysis: not replayed. They are numerical and carry
  no claim weight.
- No concrete load-bearing objection is open. The Theorem 3 strict ⇐ gap is repaired above with a proof
  and an exact check.

## Replay (from `teams/team-b/runs/20260922-01/dtl-wall-adv/`, Python 3.12 stdlib, never `-O`)

| Command | Expected final line | Time |
|---|---|---|
| `python -B cmp_pieces.py --cases 64 --seed 1` | `CMP VERDICT: AGREE (no discrepancy)` | ~8–11 min |
| `python -B cmp_pieces.py --cases 32 --seed 2 --only-e1` | `CMP VERDICT: AGREE (no discrepancy)` | ~5 min |
| `python -B adv_thm3.py --n 3000 --seed 11` | `THM3 VERDICT: NO RULE CERTIFIES OUTSIDE (A)/(B)` | ~5–7 min |
| `python -B adv_controls.py` | `ADV CONTROLS VERDICT: ALL CONFIRMED` | — |
| `python -B adv_thms.py` | `ADV THMS VERDICT: ALL PASS` | ~4 min |
| `python -B adv_extra.py` | `ADV EXTRA VERDICT: ALL PASS` | ~5 min |
| `python -B adv_r123.py` | `R123 VERDICT: ALL FOUR WITNESSES SATISFY (R1)-(R3)` | — |

Logs are in `logs/`. The `producer_*.txt` logs are replays of the producer's own scripts, run with
`python -B` from `dtl-wall/`.
