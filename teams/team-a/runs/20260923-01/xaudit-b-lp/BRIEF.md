# Brief — xaudit-b-lp (Team A cross-audit of Team B's LP obstruction)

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

## Object

TEAM-B-R01-LPSUPPORT, producer commit `532630f`, internal audit `0369d30`
(SOUND with one repair; the claim carries `statement_as_repaired`). Directory
`lp-branch/` (`DERIVATION.tex`, `check_sat_disjunction.py`,
`check_obstruction.py`, `box_certificate.py`, `claim.json`, `REPORT.md`),
adversary `lp-branch-adv/AUDIT.md`.

Assertion as offered: the complete 8-branch separating-axis disjunction for two
unit squares with threshold `tau = (1 + |cos D| + |sin D|)/2` (`D` the
orientation difference); a pair-supported Farkas certificate on an angle box
needs `>= 45` pairs, `>= 105` on boxes containing a common-tilt point, all 136
near the axis; boxes containing E1's angle vector admit none. Vulnerable steps
named by Team B: hosting-obstruction scope (repaired: squares outside `G_S` at
`(V/2, V/2)`); scope `L <= V` for parts (ii)/(iii).

Specific attacks: (1) re-derive the disjunction: two closed unit squares with
disjoint interiors are separated by a line parallel to an edge of one of them;
the 8 branches (4 normals x 2 signs) with the exact threshold; check the
degenerate cases (equal orientations, `D` a multiple of `pi/2`, boundary
contact) and that no branch is silently dropped (STATUS correction 1 on frozen
MILPs is the cautionary example). (2) The counting obstruction: what exactly is
a "pair-supported certificate" and is the `>= 45` count a theorem about every
such certificate or about one construction? Look for a hidden assumption that
the dual weights are supported only on pair constraints. (3) The repaired
scope: state precisely which relaxation is blocked and which reopening criteria
Team B lists; check that blocking the LP route does not overclaim (a
reformulation obstruction is not an exclusion). (4) Replay every exact
certificate with your own code.
