# Brief — xaudit-b-dtl (Team A cross-audit of Team B's directional-transversal family)

## Common instructions for Team B cross-audits

Team B offered these claims in `teams/team-b/HANDOFF.md` at commit `49d4f23`
(read it: `git show 49d4f23:teams/team-b/HANDOFF.md`). Read every input from
the named immutable producer commit with
`git ls-tree -r --name-only <commit> teams/team-b/runs/20260922-01/<dir>/` and
`git show <commit>:<path>`; later Team B commits only add audit records (read
their internal adversary `AUDIT.md` too, but form your own verdict). Never
check out or fetch `codex/team-b`. Do not import Team B code as evidence; you
may run their checkers on a copy for information and must disclose it. Their
proofs are `.tex` files compiled on Windows; here there is no TeX engine.
Re-derive every statement from `PROBLEM.tex` conventions (closed unit squares,
disjoint interiors, boundary contact allowed, open chords). Every exclusion
"at `L <= V`" must be tested against E1 and against Team B's exact rational
packings at `L = V` (`lp-branch/e1_rational_at_V.json`,
`struct-extremal/e1v_certificate.json` at `49d4f23`). Verdict per claim:
SOUND / GAP (with exact repair) / REFUTED (with exact counterexample) /
UNVERIFIED, plus the exact domain each claim removes and what complement
remains. Write `AUDIT.md`, your checkers and `REPORT.md` in your directory.
Final reply: the structured object requested by the spawner.

## Objects

| Object | Producer commit | Team B internal audit | Assertion (as offered) | Team B's vulnerable steps |
|---|---|---|---|---|
| DTL-DRAFT audit (inherited r4 E2) | `532630f` | `6714775` | the archived lemma is sound after repairs (window shifted by the lowest support value, open/closed, SIGNED angles mod `pi/2`; the unsigned reading is false with exact counterexample); the delivered `cert_e1_univ.py` Part A certifies a one-sign tilt set, not E1's; single-direction DTL cannot certify `L >= 4.0822` universally | signed-angle requirement |
| TEAM-B-R01-DTLCOMMON | `532630f` | `6714775` | all 17 signed angles within `eps` of `theta_0`, `fold(theta_0) <= beta_2`; four certified pairs up to `(7.495 deg, 0.1375 deg)`, excluded at `L <= V` | common-tilt corollary; negligible measure |
| TEAM-B-R01-DTLC | `f01df2d` | `3979743` | exact obstruction: relaxation `R_perp` (containment; interior-chord budgets on every line in directions 0/45/90/135 deg; interior-disjoint octagon cores; optionally chord anchoring) is feasible at `L = 93/20` (with anchoring `233/50`) for a signed tilt vector within 0.0187 deg of E1's; hence FC1 and the complete RP3/RP4/MP6/MP7 arguments as written cannot prove any bound above `93/20` on a domain containing E1-class tilts (remark P4 in `PROPOSED_SHARED_EDITS.md`) | continuum line-budget check at breakpoints; which inference steps of each named method lie inside `R_perp` |

Directories: `dtl-audit/` (`AUDIT.md`, `DTL_REPAIRED.tex`, `check_facts.py`,
`cert_dtl_audit.py`, `claim.json`), `dtl-coupled/` (`COUPLED.tex`,
`check_witness*.py`, witnesses, `claim.json`), adversaries `dtl-audit-adv/`,
`dtl-coupled-adv/`. Also read the archived draft
`archive/packing17_proof_7pc6f5x7/responses/r4_20260922/family-E2/lemma.md`.

Specific attacks: (1) DTL repairs: re-derive the chord profile in a general
direction with SIGNED angles and the window shift; reproduce the exact
counterexample to the unsigned reading; verify the "cannot certify `L >= 4.0822`"
no-go is a proof, not a search. (2) DTLCOMMON: verify the four certified pairs
with your own kernel and state the (tiny) domain removed; check it does not
contain E1. (3) DTLC: replay the `R_perp` witnesses at `L = 93/20` and
`233/50` with your own exact continuum line-budget check (piecewise-affine
chords, one-sided limits at breakpoints in all four directions); then audit
the P4 inference independently: list each step of RP3/RP4 (`c91f22d4`) and
MP6/MP7 (`4973931`) and decide whether it is valid for every `R_perp`
configuration (five-chain from octagon cores? chord windows from chord budgets?
capacities from line budgets?); a single step outside `R_perp` refutes the
scope remark for that method. Team A's own verdict on RP3/RP4 is in
`../../20260922-01/RP4_AUDIT_VERDICT.md`; the scope remark does not contradict
it, but decide that yourself.
