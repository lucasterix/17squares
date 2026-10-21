# Brief — fourteen-core (new family A-14: the class after fifteen-core)

Setting: `V = 11689/2500`, `s = 3937/4000`, `d = 3693/5000`, `gamma = 1689/2500`,
`delta_A = 1/64` rad. M1 (inherited-audited): at `L <= V` at least two tilts
exceed 1/64. The fifteen-core class (exactly two) is being attacked by
A-CORE/A-JOINT/A-JX. FF1 (inherited-audited) excludes at most three tilts
`> 1/64` when all tilts are `<= 8.03 deg`. RP3/RP4 and TEAM-A-R01-RP4O1 /
TEAM-A-R02-O1R (Team-A-audited or candidate, NOT master-accepted, so
CONDITIONAL) exclude up to four tilts `> 1/64` for all tilts `<= 8.28 deg`.
MP6/MP7 are Team-A-audited, not master-accepted.

Target class C14: EXACTLY three tilts `> 1/64` (fourteen near-axis squares),
with `theta_max > 8.03 deg` (unconditionally outside FF1). Nobody works on it.

Read first: `archive/packing17_proof_7pc6f5x7/responses/master-parallel-20260922/TOKEN_STRUCTURE.tex`
(how fifteen near-axis cores force the 4x4 token grid, one constant missing
cell, pinned full rows), `teams/team-a/runs/20260922-01/structural-alternative/STRUCT.md`
(Lemma W: full-square insets, same-row separation), SAME_CELL.tex's setup,
and `control/STATUS.md` Corrections.

Tasks:
1. Token structure for fourteen near-axis cores: which parts of TKPG survive
   with two missing cells? (the 4x4 grid; constancy of the missing-cell
   indices; pinned full rows or full columns; the gap lemma). Prove what
   survives, with Fraction constants. Give an exact configuration wherever a
   TKPG step fails (for example, the two missing cells can move, or rows stop
   being pinned).
2. Footprint budget for three exceptional squares: an analogue of TA1 (`f_i`,
   `F = f_1 + f_2 + f_3` against the budget of two missing cells, with
   same-cell and different-cell cases), and what Lemma W adds. Derive exact
   necessary conditions with proofs.
3. Use `theta_max > 8.03 deg`: the largest square's footprint forces its
   placement. Determine whether the missing cells must be adjacent, in one
   row, or at walls. Seek a theorem excluding a sub-regime (for example both
   missing cells in different rows and columns) with an exact certificate.
4. Negative controls: E1 has 10 near-axis squares, so it is outside C14.
   Construct exact relaxation witnesses where your necessary conditions stay
   feasible, and name the lost information.
5. Map exactly which parts of C14 remain, for `coverage-map` and for Team B
   (large-angle bands). Do not duplicate Team B's frame/void results. Cite
   them where they cover part of C14 (read-only at `49d4f23`).
Deliverables: `FOURTEEN.md`, exact checkers with replay commands, report, and
`claim.json` per candidate (`TEAM-A-R02-C14-...`). Label every use of an
unaccepted result CONDITIONAL.
