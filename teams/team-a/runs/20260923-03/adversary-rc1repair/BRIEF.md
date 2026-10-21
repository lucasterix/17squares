# Brief — adversary-rc1repair (non-author audit of TEAM-A-R02-RC1REPAIR)

Object (immutable, commit `8cff644`): `teams/team-a/runs/20260923-03/rc1-audit/`
(`RC1_AUDIT.tex`, REPORT.txt, claim for TEAM-A-R02-RC1REPAIR, and the checkers
`rc1_construct_control.py` and `ref_U_sturm.py`). Two statements:
- RC1-Q: an explicit rounding budget of (L'-L)/(2L) for turning a packing at
  L into a strict rational packing at a rational L' in (L, U).
- RC1-A: a penetration repair. If a rational configuration's worst
  violation is eps, then scaling the centres by more than 1/(1-2eps) gives a
  strict packing (with a stated side).
You authored none of it. Re-derive both from PROBLEM.tex:
1. Exact quantifiers. What is "worst violation" (overlap depth per pair, and
   wall overshoot)? Is the scaling about the container centre or the origin,
   and what is the resulting side? Is the resulting side bound correct, and
   does it preserve L' < U when used for a candidate?
2. Proofs: separation after scaling (the SAT depth argument for rotated
   squares), wall margins, and budget arithmetic. Try exact counterexamples
   (two rotated squares with small penetration where scaling by exactly the
   stated factor still overlaps; configurations near walls).
3. Replay the E1 controls with your own code (strict rational packings at V
   and just above U).
Verdict per statement: SOUND / REPAIRABLE (proved repair) / FAILED (exact
counterexample).
