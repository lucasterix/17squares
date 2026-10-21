# Brief — c14-hole-placement (family A-14: where can the two missing cells be?)

Inputs at `f505750`: `teams/team-a/runs/20260923-01/fourteen-core/` (FOURTEEN.tex,
checkers, claims) and `xaudit-fourteen-core/` (the verdicts; the repaired
C14-FOOT and C14-LABELWIT, marked pending resolution). The fourteen-core
worker left this open: "It is open whether the missing cells must be adjacent,
in one row, or at a wall: there is neither a proof nor an exact
counter-configuration."

Class: C14, exactly three tilts `> 1/64` at `L <= V = 11689/2500`, with
`theta_max > 8.03 deg` (outside FF1) and `t_mid > 1.28 deg` (outside T16/T15).
Use a different mechanism from `c14-struct-decide`, which works on the
relaxation plus insets: combinatorial and extremal placement.
1. Classify the two-hole patterns allowed by C14-TOK (constant or moving
   holes; same row, same column, adjacent, diagonal, corner, wall). For each,
   state the exact budget the three exceptional squares must meet (repaired
   C14-FOOT demand, wall lemma `w + f >= 2`, TA1-type pair bounds).
2. Use the largest square: `theta_max > 8.03 deg` gives `w_max >= cos + sin`
   at 8.03 deg and footprint `f(w_max)`; `t_mid > 1.28 deg` constrains the
   second square. Show which patterns cannot host them (exact Fraction proofs),
   for example non-adjacent holes in different rows and columns.
3. For every pattern that survives, give an exact counter-configuration at
   the level of the proved necessary conditions, and name exactly the
   information a relaxation lacks there.
4. Deliverables: `PLACEMENT.md` (or `.txt`), checkers, and `claim.json` per
   candidate (`TEAM-A-R03-C14P-...`). Every use of a pending repair is
   labelled CONDITIONAL.
