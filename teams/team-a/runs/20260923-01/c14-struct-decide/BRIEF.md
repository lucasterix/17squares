# Brief — c14-struct-decide (family A-14: R14 plus full-square insets, certified tiling)

Inputs at `f505750`: `teams/team-a/runs/20260923-01/fourteen-core/` (`FOURTEEN.tex`
§6 relaxation R14, `r14_check.py`, `c14common.py`, the `claim_c14_*.json`
files, `RESULT.md` including the remaining gap) and its adversary
`xaudit-fourteen-core/` (verdicts: TOK, CHAIN, M1PLUS, M1+, RED15 and MAP are
SOUND; C14-FOOT and C14-LABELWIT have gaps with exact repairs, whose
resolutions run in parallel as `resolve/xaudit-fourteen-core-f0/-f1`). Use the
auditor's repaired forms, labelled "pending resolution". Technique references:
`teams/team-a/runs/20260922-01/structural-alternative/STRUCT.md` (Lemma W,
Theorem X, Prop G; audited SOUND after the X(5) repair) and, read-only, the
running wave-1 worker `teams/team-a/runs/20260923-01/joint-x-decide/` (A-JX,
unaudited and in progress: a source of technique only, never of evidence).

Target (the fourteen-core worker's stated next step): on the class C14 (exactly
three tilts `> 1/64`, `theta_max > 8.03 deg`, `t_mid > 1.28 deg`, outside the
certified tables T16/T15):
1. Lemma W for fourteen cores: with constant K and Lambda every token is fixed.
   Derive wall insets, same-row separation and shrunken core ranges, and the
   analogue of Theorem X / Prop G (the end-interval coverage of gaps by the
   extended full set). Prove each; say where two holes weaken it.
2. Define `R14 ∧ X14` precisely (necessary conditions only; prove the
   direction packing ⇒ relaxation, and prove every linearization conservative).
3. Decide it per hole structure with an adaptive tiling and exact Farkas
   certificates, verified by independent code, or exhibit an exact witness.
   The fourteen-core worker names the central `G_2` hiding place for
   corner-diagonal holes as the hard branch (the insets do not reach it):
   treat it separately and honestly.
4. Report covered domains exactly and list unresolved boxes. Candidates go in
   `claim.json` (`TEAM-A-R03-C14X-...`), CONDITIONAL on STRUCT-type lemmas
   and on any pending repair.
