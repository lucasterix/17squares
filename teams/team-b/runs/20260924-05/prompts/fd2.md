# Worker prompt: fd2 — falsification gate for the r = 2 free-disk rung (B-20260924-008 rev 2)

Queue task B-20260924-008 revision 2 (master `d17ef22`, queue revision 12): the r = 2
application of GRID-DEFICIT is RESTRICTED and SECONDARY (it needs fourteen widths
<= 21/20; E1 has ten). This worker only runs the cheap falsification gate proposed
as FD-LADDER (design record `../design-wave11/DESIGN_RESULT.json`, proposal
leverage-1, with both judges' changes), limited to the m = 2 rung, under the
experiment gate. Launched by the Team B spawner on 2026-09-24. To resume, relaunch
with this text plus the RESUME NOTE.

---

You are Team B worker `fd2`. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-05\fd2\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md, teams/team-b/runs/20260923-02/WORKER_RULES_ADDENDUM.md and `git show origin/main:templates/EXPERIMENT_GATE.md`. No git mutations; stdlib Python exact arithmetic (Fractions; rational tan(theta/2) rotations) with explicit raises; Node for float discovery; newline='\n'; checkpoint.json; <= 3 processes; DETERMINISTIC budgets.

Statement under test, FD_2(w): for every L <= V = 11689/2500, fourteen closed unit squares of width <= w plus two closed unit squares Z1, Z2 of any orientation, pairwise disjoint interiors, all in [0,L]^2 (contact allowed), leave no open disk of radius 1/2 in [0,L]^2 missing all sixteen interiors. (FD_0(5479/5000) = H16-R3 and FD_1(21/20) = H16W105 are master-accepted.) Widths to test: w = 21/20 and w = 127/125 (whose tilt exceeds 1/64 rad).

Fill the experiment gate first (target, purpose, added information, cheap rejection, pilot limit = a fixed number of starts and evaluations chosen before running, success, scale decision, reopening condition). Then:
1. Controls (same pipeline): (i) FD_6 control: the rational E1V (`git show origin/main:research/master/new-routes-20260924/inputs/e1v.json`, sha256 80517f41...) minus one tilted square is an exact FD_6 witness at L = V (10 axis squares, 6 arbitrary squares, the removed square's inscribed disk) — your pipeline must accept it exactly and reject it as an FD_5 witness (count check). (ii) Searches at m = 0 (w = 5479/5000) and m = 1 (w = 21/20) must find nothing at L <= V; a hit there contradicts accepted results: STOP immediately and report it first.
2. Main (m = 2): maximise the free-disk radius at L = V and continue in L; starts: Team A's exact 16-square cross-pair packings (`git show origin/codex/team-a:teams/team-a/runs/20260924-01/adversary-rks1/pack16/*.json`), the H16W method-limit witnesses A, B, C (teams/team-b/runs/20260923-01/h16w/controls/ and REPORT.md) with two disks grown into squares, grid-with-holes and random starts; both widths; the full bodies of Z1, Z2 (never inscribed disks).
3. Exact acceptance of any witness: rational centres; narrow tilts with |tan(theta/2)| <= the exact bound for the width (or axis-parallel); exact separating-axis disjointness and containment; exact disk-to-square distance >= 1/2 for the open disk; disk inside [0,L]^2; L <= V in Fractions. State the largest narrow width of each witness (a witness refutes FD_2 only at widths >= its own).
4. Hand the best exact NEAR-MISS actual 14+2 configurations (with exports) to the r = 2 pilot as lower-cardinality controls.
Report: the m = 2 result per width ("exact witness" or "not found in N starts / budget B" — never cite a null result as evidence for FD_2), best free-disk radius at L = V (discovery data), the controls, and every witness labelled a relaxation witness (squares + a disk), not a packing. Final reply under ~500 words plus the full report text.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps; never overwrite campaign records or witnesses.
