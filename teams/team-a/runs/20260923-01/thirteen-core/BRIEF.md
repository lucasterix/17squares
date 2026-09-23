# Brief — thirteen-core (new family A-13: regime R-C of the coverage map)

Coverage map (`teams/team-a/runs/20260923-01/coverage-map/COVERAGE_A.md`,
`RESULT.md` at `f505750`), regime R-C: `k = n(1/64 rad) = 4` (thirteen
near-axis squares, four tilted) with `theta_max > 8.28 deg` (conditionally on
RP4 and O1; unconditionally `> 7.4516 deg`), plus the FC1 condition. Nearest
method: RP4 row F1 and O1 row C1. Obstruction: the 8.2856 template limit, and
no 13-core structure. Nobody works on it.

Inputs: the fourteen-core token theory (`fourteen-core/FOURTEEN.tex`, C14-TOK
with the adversary's hand proofs of (c) and (h) in `xaudit-fourteen-core/`),
TOKEN_STRUCTURE.tex (TKPG, re-audited SOUND in `chain-audit-tkpg-ta1/`),
STRUCT.md Lemma W, and the M1+/C14-MAP counting technique (`c14_map.py`,
Thm 5.1/5.2/5.4).
1. Token structure with three missing cells: which C14-TOK statements
   generalise (sorted missing indices monotone; no token changes both
   indices; rows or columns full at generic phases)? Prove them, or give exact
   configurations where they fail (for example with an exact 13-square
   axis-parallel arrangement, like tok14_witness).
2. Counting reductions: an analogue of M1+ / RED15 / C14-MAP for four tilted
   squares, i.e. certified tables of `(t_4, t_max)` (or similar) that exclude
   R-C sub-domains, with exact certificates and safe rounding.
3. Footprint demand for four exceptional squares against three holes, and
   the wall lemma.
4. Exact statements of what remains of R-C, for the coverage map.
Deliverables: `THIRTEEN.md` (or `.txt`/`.tex`), checkers, and `claim.json` per
candidate (`TEAM-A-R03-C13-...`). Label conditional dependencies (RP4, O1,
O1R: Team-A-audited, not master-accepted).
