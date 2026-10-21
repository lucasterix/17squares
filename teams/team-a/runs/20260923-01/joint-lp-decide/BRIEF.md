# Brief — joint-lp-decide (family A-JOINT continuation)

Goal: continue the interrupted worker `joint-budget-relaxation` (run 01, commit
`70ac1e4`): `myR.py` (exact evaluator of family C's relaxation `R`, regressions
pass), `joint_lp.py` (exact linear relaxation of `R` over tilt boxes with a
Fraction Phase-I simplex and Farkas verification), `tests_lp.py`,
`explore/scan_fixed.py` (1161 LP jobs at fixed rational tilts: 0 feasible;
pointwise only). No `JOINT_BUDGET.md` was written. Setting and sources:
`../../20260922-01/joint-budget-relaxation/BRIEF.md`.

## Tasks

1. Document, in `JOINT_BUDGET.md`, exactly which necessary conditions
   `joint_lp.py` derives from `R` ((P) fat containment, (W) walls, (K) poke
   windows, poke sums, (S) SAT disjunction as a branch tree), with a PROOF for
   each that `R` implies it, and a proof that the tilt-box linearization is
   conservative (every relaxed inequality is implied by the exact one for
   every parameter in the box; check the direction of every interval
   coefficient). State precisely: LP infeasible on a box => `R` infeasible for
   every tilt pair in the box.
2. Coverage: justify the five representative `(type, k, r)` classes used by the
   scan (constant `kappa` with cells `(0,0), (0,1), (1,1)`, switch types with
   `r in {0,1}`) via the audited type reduction and domination (family C T1-T3,
   xaudit-C F3, boundary-column lemma) and the reflection symmetries; list any
   class NOT covered (e.g. `r in {2,3}`, both squares in different columns
   `(1,2)`, both squares in different rows of one column under `F <= D`) and
   either cover it or state it as a gap.
3. Continuum decision: tile the tilt domain (`m = tan(t/2) in [0, M_MAX]`, both
   signs, per class) into boxes and run `decide2(..., want_cert=True)`
   adaptively; store an exact Farkas certificate per infeasible box and verify
   each with independent code; for any feasible box extract the LP point, test
   it with `myR.py` (all atoms `<= 0` would be an exact witness of `R`; record
   it as a major negative result) or refine the box. Expect the 45-degree
   gap-hiding family (`eps = 1.36e-5` margins) to need very fine boxes: report
   every unresolved box with its size and the smallest LP slack.
4. Result statement: if a complete certified tiling is achieved for the whole
   regime `F <= D` and all classes, the statement "R is infeasible at the
   official scale" would exclude the fifteen-core class (packings satisfy `R`,
   xaudit-C section 1). Label such a claim `candidate`, flag it for immediate
   adversary audit, and write out exactly what would still separate it from G
   (everything outside the fifteen-core class). Do not overclaim; partial
   tilings are partial results with their exact covered domain.
5. Regressions to keep passing: PAIR-WITNESS fails exactly one atom by
   `5157563/8400000`; the `s'` witness passes 25 atoms; N1 fails four atoms;
   the LP at the `s'` scale (if you parametrize `s`) must be FEASIBLE for the
   `s'` witness (control).

Deliverables (this directory only): `JOINT_BUDGET.md`, tiling driver + JSON
certificates (moderate size; summarize, do not print), independent Farkas
verifier, `REPORT.md`, `claim.json` for candidates (`TEAM-A-R02-JOINT-...`).
Final reply: the structured object requested.
