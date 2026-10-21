# Brief — coverage-map (exact map of what is excluded, and of the complement)

Goal: one precise, checkable map of the configuration space of admissible
packings at `L <= V = 11689/2500`, showing which domains each result excludes,
at which status, and what remains. This steers the next rounds and quantifies
what a closure of the fifteen-core class (family A-JX, running) would add
toward G. Synthesis only: it proves no new theorem and claims no coverage
beyond the exact statements.

Inputs (read-only): `control/STATUS.md`, `control/claims.json` (E1, L1, FC1, M1,
TKPG, TA1, SC1, FF1, RP3, RP4, MP6, MP7, PAIR-WITNESS, DTL-DRAFT, G); Team A
results at `8a8f82d`: `teams/team-a/runs/20260922-01/RP4_AUDIT_VERDICT.md`,
`teams/team-a/runs/20260923-01/{mp-audit-analytic,mp-audit-replay,adversary-struct,adversary-rp4o1}/RESULT.md`,
`adversary-rp4o1/claim.json` (O1R), `teams/team-a/runs/20260922-01/rp4-audit-adversary/claim.json` (O1),
`teams/team-a/runs/20260922-01/structural-alternative/claim.json` (STRUCT);
Team B at `49d4f23`: `teams/team-b/HANDOFF.md`,
`teams/team-b/runs/20260922-01/COVERAGE.md`, and each offered `claim.json`
(FRAME, HALFVOID, VOIDBUDGET, DTLCOMMON, DTLC, LPSUPPORT, MINRED). Read them with
`git show 49d4f23:<path>`. Team A's cross-audit verdicts are in
`teams/team-a/runs/20260923-01/xaudit-b-*/RESULT.md` @ `8a8f82d`.

Tasks:
1. Choose coordinates that make the domains comparable, for example `n(delta)`
   = the number of unsigned tilts `> delta`, `theta_max`, and frame/tilt data
   for Team B's frame results. Record each result's exact excluded set in those
   coordinates, with its hypotheses and its status: inherited-audited /
   Team-A-audited, not master-accepted / candidate with an audit verdict /
   conditional (name the dependency).
2. Compute the union for each status level, conservatively: only what the
   statements literally give. Also compute the COMPLEMENT: the surviving
   regimes, each described exactly, for example "exactly three tilts > 1/64 and
   theta_max > 8.03 deg (8.28 conditionally)" or "n(1/64) >= 5 and
   theta_max > 8.2x".
3. Place E1 (10 near-axis squares, 7 tilts of about 39.8 deg), E1R/E1V and the
   known relaxation witnesses in the map. E1 must lie in the complement.
4. Frontier: for each surviving regime, name the nearest method (the result
   whose hypothesis fails by the least) and the exact obstruction, citing the
   exact witness or no-go (for example DTLC's R_perp witness at 93/20 blocks
   FC1/RP/MP-type arguments on domains containing E1-class tilts). Rank the
   regimes by how much a plausible next result would remove.
5. What exactly changes if the fifteen-core class (exactly two tilts > 1/64)
   closes, conditionally on STRUCT via A-JX: which regime disappears, and what
   stays between it and G.
Deliverables: `COVERAGE_A.md` (or `.txt` if a `.md` write is refused),
`coverage.json`, and a small checker script that validates the JSON's
internal consistency (the unions, and E1 in the complement). This directory only.
