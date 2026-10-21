# Brief — joint-budget-relaxation (family A-JOINT)

Goal: DECIDE family C's relaxation `R(r, kappa)` at the official scale in the
surviving regime `F <= D`: prove it infeasible by an analytic mechanism with a
proved positive excess bound, or exhibit an exact rational witness. Either
result is progress; optimizer agreement is not.

## Setting

Constants and the fifteen-core facts as in `../core-row-geometry/BRIEF.md`
(read that brief's "Setting" and the same source files). The relaxation `R`
is defined in `archive/packing17_proof_7pc6f5x7/responses/r3_20260922/family-C/REPORT.md`
section 1 (atoms R0-R4: containment and disjointness by a separating edge
normal; full rows `l != r`: each open horizontal chord of `Q_1, Q_2` lies in one
closed gap `[m, m+gamma]` and the two chords sum to `<= gamma`; row `r`: sum
`<= gamma + 1`; columns via a nondecreasing step function `kappa` on `I` with
breakpoints; full columns: chords in one gap, sum `<= gamma`; missing column:
sum `<= gamma + 1`), with the generic-phase rule (one-sided affine limits on
knot-free open sub-intervals; an axis-parallel projection endpoint is never an
interior chord). Its derivability from the audited chain is checked in
`.../xaudit-family-C/REPORT.md` section 1.

Known exact facts: no witness found at the official scale (structured
heuristic search, infimum of the total excess `4 eps`, `eps = sqrt2 - gamma - d`
`= 1.356e-5`, attained only by a 45-degree square hiding its fat interval in a
gap); the near-miss N1 (4 atoms violated, total `310885575257/2353338951000000`);
PROVED exact witness for `R` at core side `s' = 12303/12500` (strict margin
`-189/90200000`); two-diamond lemma for constant `kappa` in interior cells
(needs the auditor's N8: `2s + d - sqrt2/2 <= 2`), upgraded by domination to
same-column switch types (xaudit-C F3); the excess bound `4 eps` is
CONJECTURED (do not assume it). Boundary columns 0 and 3 force `kappa` constant
there (master boundary-column lemma), so distinct forced columns reduce to
`(1, 2)`.

## Tasks

1. Write your own exact evaluator `myR.py` (Fraction, one-sided limits at all
   knots and `kappa` breakpoints; do not import `pairgeom.py`). Regressions it
   must reproduce exactly: PAIR-WITNESS (centre `(4556719/3364000,
   112277907/33640000)`, frame `(21/29, 20/29)`, reflected partner in `x = V/2`,
   `r = 3`, switch at `(s+d)/2`) fails exactly one atom, row `C_2` full sum,
   excess `5157563/8400000`; the `s'` witness passes all 25 atoms; N1 fails the
   four recorded atoms with the recorded values.
2. EITHER (A) prove `R` infeasible at the official scale in `F <= D`: an
   analytic case analysis over tilt pairs, forced columns/rows and `kappa`
   types (use the type reduction and domination already proved), producing a
   PROVED positive lower bound `c > 0` on the total excess (any `c > 0`
   suffices; `4 eps` is not required), with every case written out and every
   constant certified in `Fraction`; OR (B) exhibit an exact rational witness
   (all atoms `<= 0` by your evaluator). Places the earlier search may have
   missed: non-45-degree tilt pairs with both squares in different rows of the
   same column (allowed under `F <= D`), `kappa` switch types with the squares
   in columns `(1, 2)`, squares partly outside every band, boundary contacts,
   `r in {0, 3}` with both squares near a wall.
3. Whatever you find, list exactly what `R` loses relative to actual packings
   (the twelve fixed squares' full extents, the three row-`r` cores' positions,
   ...), so that an `R` witness is never mistaken for a packing and an `R`
   exclusion is correctly scoped (it excludes the class only because actual
   packings satisfy `R`, which you must re-derive or cite with its audit).

## Deliverables (in this directory only)

`myR.py`, regression script + JSON, analysis/search scripts, `JOINT_BUDGET.md`
(proofs or the certified witness), `REPORT.md`, `claim.json` for any candidate
(`TEAM-A-R01-JOINT`). Final reply: the structured object requested by the
spawner.
