# CHECK — rotarc-audit-check (non-author check of the rotarc-audit, B-20260924-010 rev 1)

- **Objects checked.**
  - `teams/team-b/runs/20260924-06/rotarc-audit/AUDIT.md`, sha256 `cb3e5d9f…`, together with the audit's `screen_frozen.py` and `screen_frozen_out.json`.
  - The audited source: `ROTATION_ARCS.tex`, read with `git show origin/main:research/master/spatial-structure-20260924/ROTATION_ARCS.tex` at master `5b7ff746`, sha256 `bcaef021…`.
  - I authored neither object.
- **Method.** I read the proofs myself and wrote my own exact code: stdlib Fractions, explicit raises, never `-O`, LF output. There were no git mutations and no web access.
- **Replay.**
  - `python check_items.py` should end with `CHECK_ITEMS PASS` (about 20 s).
  - `python screen_check.py` should end with `SCREEN_CHECK PASS` (about 30 s; it reads commit `e51c611d` with `git show`).
- **Evidence level.** This is a Team B partial check. It is not a master acceptance.

## (1) The audit's non-SOUND finding

The audit has one non-SOUND finding.

### Item 7: CONFIRMED

The repair is correct and sufficient. The finding bears no load.

**The count.** The TeX proof, lines 513–514, counts O(m+1) sectors (at most one interior split per obstacle, at q = s/(1+c)), O(m²) line pairs taken from 8m+4 lines, and O(m) comparison polynomials per pair. That gives O((m+1)⁴) event polynomials, which is correct.

**As written, the procedure costs more.** Lines 504–507 evaluate the complete predicate (O(m) rows) at every root and at every cell sample. There are at most 4(8m+2) roots and one more cell than roots per pair, so the work is O(m²) row-sign evaluations per pair and O((m+1)⁵) in total. Sorting the roots adds O(m log m) comparisons per pair. So the TeX phrase "this is an arithmetic-operation count" (lines 400–402) misdescribes the procedure as written.

**The sweep bound.** An incremental sweep keeps per-obstacle counts of satisfied half-planes. Each row has at most four roots, so there are O(m) updates per pair. Rows vanishing at the same root are grouped by exact equality after sorting. Sign parity at double roots is settled at the neighbouring cell samples. This gives O((m+1)⁴ log(m+2)).

**Scope of the repaired sentence.** It correctly calls these "unit exact real-algebraic operations", not bit complexity.

**Unaffected.** Finiteness, completeness and the degree-4 witness (Q(q) with q a root of degree at most 4, centre with denominator D, Δ or 1) do not depend on this sentence.

## (2) Spot-checks of two items the audit marked SOUND

### FREE-SQUARE-Q4, extreme-point completeness (TeX lines 437–450): CONFIRMED SOUND

**The argument.**
- Fix a feasible angle. Take one satisfied half-plane per obstacle, plus the four walls. Their intersection is a compact, nonempty, convex set.
- It therefore has an extreme point y.
- If every active normal at y were orthogonal to some d ≠ 0, then y ± εd would stay in the set, and y would not be extreme. So the active normals at y span ℝ².
- y is therefore the intersection of two independent lines from the list of 8m+4. It satisfies every chosen half-plane, so it is feasible.
- The procedure never enumerates which half-plane was chosen.

**Exact test (P3).** At fixed rational angles I compared the line-pair decision with an independent decision: clip the wall box by every one of the 8^m branch selections and check nonemptiness. Every witness was also checked a third way, by vertex SAT.
- 600 seeded instances (seed 20260924, m ≤ 3), 300 of them built to be contact-tight.
- 445 feasible, 155 infeasible. **58 feasible sets have zero area** (a point or a segment).
- **0 disagreements.**

### Determinant-zero endpoints (TeX lines 453–459): CONFIRMED SOUND

**The argument.**
- The FR determinant D = n·v(θ) vanishes exactly when u(θ) ∥ n. For n ∈ {±u_j, ±Ju_j, ±e₁, ±e₂}, that happens only at θ ≡ β_j or θ ≡ 0 (mod π/2), which are the rational sector endpoints.
- A rotating–rotating pair is parallel or perpendicular throughout. A fixed–fixed pair has a constant determinant.
- The endpoints themselves get the rational fixed-angle test.

**Exact test (P2, C1+).** The feasible set is exactly q = 1/2, which is a sector endpoint where D = 0.
- The fixed-angle line-pair test there finds a witness on 3x + 4y = 14.
- Both segment ends are feasible, and the feasible set has zero area.
- q ∈ {49/100, 51/100, 0, 1/4, 3/4} is infeasible under both decision methods.

## (3) Proposal FSX-P1

| Claim in the proposal | Verdict | Exact evidence |
|---|---|---|
| L-CELL lemma | CONFIRMED | See the note on L-CELL below. |
| Prefilter "skip a box if all corners are within a/2 of one obstacle" | **NEEDS-REPAIR** | See the note on the prefilter below. |
| Lemma 6′: 3ρ/2 + (1−6ρ)(1+3ρ)/2 = 1/2 − 9ρ² | CONFIRMED | Polynomial identity. The axis error is at most √2ρ < 3ρ/2 (because 2 < 9/4), and |⟨f,u⟩| ≤ 1. 1500 exact containment tests pass at ρ = 1/100, with actual centres at the corners of the ρ-box, and the same tests confirm Lemma 6 with 2ρ and 1−9ρ. The negative control (side 1−ρ, offset (ρ,ρ), tilted frame) fails, as it should. Needs ρ < 1/6. It is used only in the deferred uniform mode. |
| A priori answers of C1+, C1−, C2, C3, C3−, C4−, C5 | CONFIRMED | See the note on the controls below. |
| Input screen: "no FROZEN state gives a 16-family by deleting one square" | CONFIRMED, **wording NEEDS-REPAIR** | My independent method (exact intersection area by Sutherland–Hodgman clipping, and support extents) reproduces the audit's (pairs, walls) histogram exactly for all 568 records. It also shows something stronger: **every record needs at least 4 deletions** (7 records need exactly 4), so there is no admissible 16-, 15- or 14-subfamily. All 568 dilated records have L > U (the smallest is L ≈ 4.675633), so they cannot serve either. But "the repository holds no OPT-relevant exact 16-family at L < U" goes beyond what was screened. It should say "among the 568 cons-obst FROZEN raw records at `e51c611d`". |
| Witness verification "plus the audited fixed-centre kernel at the witness centre" | **NEEDS-REPAIR** | `exact_rotation.py` takes only rational coefficients (`primitive` uses `.denominator`), and its `Root` class holds only quadratic numbers. So the cross-check cannot apply to a witness whose centre lies in a field of degree 2–4. It should be restricted to rational-centre witnesses, with rational cell samples preferred whenever a feasible open cell exists. An algebraic witness then relies on the ℚ[t]/(minpoly) verifier alone, and that verifier needs its own non-author audit. |
| C6: "60 random instances" | **NEEDS-REPAIR** | No generator, seed or distribution is given. EXPERIMENT_GATE requires explicit inputs fixed before execution. Pin them. Also, the 21×21 grid comparison is one-sided: it can only expose a missed feasible case. |
| I1: "a unit square fits at distance ≥ 1 from the removed centre" | **NEEDS-REPAIR** | This constraint is not a union of half-planes, so Theorem 8 does not decide it. It is also not the spare-hole question: at distances between 1 and √2 the new square can overlap square r. Either drop it or replace it with "full E1V, a = 1". |
| Work limits | triple cap CONFIRMED; **sign-evaluation cap NEEDS-REPAIR** | See the note on work limits below. |
| Added information and scope | CONFIRMED, with a caveat | See the note on added information below. |

**L-CELL.** The far test is sound: a squared distance of at least (a+k)²/2 means the closed circumscribed disks meet in at most one point, so a far obstacle is compatible at every centre in K and every angle. The extreme point of walls ∩ K ∩ (the chosen near half-planes) exists because K is compact. Exact tests (P6):
- the seeded box-local decision (6×6 boxes) agrees with the global line-pair decision on 120/120 instances: 66 feasible, 54 infeasible, and 58 with far obstacles present;
- every box-local candidate passes a full vertex-SAT check against *all* obstacles;
- with L/20 boxes, C3 gives (5/2, 5/2), and C5 finds a rational witness at the removed angle for r = 0, 3, 15.

**Prefilter.** The test is valid only with strict inequality, where "within" means distance to the obstacle *set*. The strict version is valid because {x : dist(x,B) < a/2} is convex. With ≤, the only feasible centre of C3, (5/2, 5/2), is dropped. P4 shows this exactly: the non-strict test keeps 0 of the 4 boxes that contain it; the strict test keeps all 4. The C3 control would catch a wrong implementation, but the text should say "< a/2".

**Controls.**
- **C1±.** The two side-20 obstacles cover every container point outside the strip.
- **C2.** In ℚ(√79): s = (10−√79)/21 is a root of 21s² − 20s + 1, and cos t* + sin t* = 11/10. The values q± = (1/2 ± s)/(1 ∓ s/2) are tan((β ± t*)/2), with exact contact width 11/10. The probes at q = 43/100 and 57/100 are infeasible; 44/100, 1/2 and 56/100 are feasible. Both decision methods agree.
- **C3/C3−.** The unique witness is (5/2, 5/2) at q = 0.
- **C4−.** The inscribed-disk proof holds, because (4175/1000 − 4)² < 1/8.
- **C5.** Holds because E1V is admissible at V.

**Work limits.**
- **Triple cap.** My exact triple counts under the proposal's own definitions are:
  - C3: 6,112;
  - C5: 3,808, 17,784 and 8,568;
  - largest I1 instance: 87,176 (full E1V, a = 1/8).

  All are below 3·10⁵.
- **Sign-evaluation cap.** The 3·10⁶ cap allows about 490 sign evaluations per C3 triple. The procedure as written may need up to about 3·10⁴ per triple: 7 near obstacles give 64 lines, which give at most about 497 candidates, each evaluated on 64 rows.
- **Why it matters.** If C3 hits the cap, the stop gate declares a "cost obstruction". That would be a calibration artefact.
- **Repair.** Before the pilot, fix one of these: an evaluation order that applies K and wall rows first, with short-circuiting; the incremental sweep; or a cap derived from a counted dry run.

**Added information.** FSX makes exact decisions for one free body over all poses, with certificates. Neither cons-frame (axis-parallel, wall-flush, greedy; excludes nothing) nor SAC (fixed centres) provides this. There is no global cover, no large quartic enumeration and no automatic scale-up. The caveat: the brackets in arm I1 are taken for E1V at V, and are probably dominated by the V/U dilation (about 1.5·10⁻⁵) and the 10⁻⁸ rounding. They should not be labelled as E1 rigidity data at U. The mathematical content toward OPT is infrastructure only.

**Recommended, not blocking.** Add a control C8: a feasible set of dimension 0 at an interior root, away from sector and chart endpoints. One example is a tilted rational pose held in place by four obstacle corners in a pinwheel arrangement. The audit's own open question, an irrational isolated pose, remains open.

## Summary verdict

- **No load-bearing objection** to the audit.
  - Item 7: CONFIRMED.
  - The two SOUND spot-checks: CONFIRMED.
  - L-CELL, Lemma 6′, the control answers and the screen: CONFIRMED.
- **FSX-P1: NEEDS-REPAIR before launch**, in six finite wording or calibration points:
  1. make the prefilter inequality strict (<);
  2. restrict the kernel cross-check to rational-centre witnesses;
  3. seed C6;
  4. define or drop the spare-hole item;
  5. calibrate the sign-evaluation cap;
  6. scope the screen wording.
- **Unchanged.** None of these touches the mathematics of the TeX. Bounds are unchanged: 461300/99853 < s₁₇ ≤ U.
