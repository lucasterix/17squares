# Brief — xaudit-b-struct (Team A cross-audit of Team B's structural / void family)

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

| Claim | Producer commit | Team B internal audit | Exact assertion (as offered) | Team B's own vulnerable steps |
|---|---|---|---|---|
| TEAM-B-R01-HALFVOID | `8788a6b` | `487a15e` | if every square meeting the open width-`h` frame (`h <= 1/sqrt2`) has `sin(tilt) >= h`, the void is `>= 2L^2 h/(L+2h)`; at `L <= V` some square within about 0.6686 of the boundary has tilt `< ~41.96 deg` | apex-section triangle claim; line slice at height `h` (open chords); trapezoid accounting |
| TEAM-B-R01-FRAME | `f20a049` | `e4fcf62` | if every square not inside `[h, L-h]^2` has `sin(fold tilt) >= h` (`0 < h <= 1/sqrt2`, `L > 2h + sqrt2`) then `L^2 - N >= 2h(L-h) - 4 gamma(h)`; at `L <= V` some square meeting the width-`49/80` frame has tilt `< 37.8 deg` | corner lemma (one exceptional square per corner, orientation-based assignment, convexity); margin only 0.0138 |
| TEAM-B-R01-MINRED | `8788a6b` | `487a15e` | minimizers exist; each has a wall-to-wall chain of touching squares; least-total-tilt minimizers are saturated and tilted squares have `>= 2` contacts (pinned if exactly 2) | barrier/shift argument; degenerate contacts in (c) |
| TEAM-B-R01-VOIDBUDGET | `f01df2d` | `d63ea70` | corner-triangle interface lemma, mixed-wall lemma, void-budget theorem; at `L <= V` no packing has `k` all-tilted walls (width 0.6686) and `m` disjoint clean triangles with `(k, m) >= (3,12), (2,23), (1,35), (0,46)` | Lemma 2 uniqueness; Lemma 3 section shift; thin margins at `k = 1` and `k = 4` |

Directories: `struct-extremal/` (`FRAME_VOID_AND_MINIMIZERS.tex`,
`check_halfvoid.py`, `claim.json`, `claim_minred.json`), `large-band/`
(`FRAME_THEOREM.tex`, `FRAME_THEOREM_part2.tex`, `certify_frame.py`),
`struct-void/` (`VOID_BUDGET.tex`, `check_void_budget.py`), adversaries
`struct-adv/`, `large-band-adv/`, `struct-void-adv/`.

Specific attacks: the void lower bounds are area arguments, so test them
exactly on E1 (which has ten axis-parallel squares at the walls; every claimed
exclusion must be consistent with E1 at `L = U < V`); check that "meeting
the frame" and "not inside `[h, L-h]^2`" are used with the same open/closed
convention throughout; in MINRED check existence of minimizers (compactness of
the admissible set with rotations) and whether "least-total-tilt" is well
defined (tilts mod quarter turns); in VOIDBUDGET recompute the thin margins.
