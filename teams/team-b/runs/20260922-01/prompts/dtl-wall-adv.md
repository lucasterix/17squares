# Worker prompt: dtl-wall-adv (internal adversary)

Launched by the Team B spawner on 2026-09-23. To resume after an interruption,
relaunch with this text plus the RESUME NOTE.

---

You are Team B adversarial worker `dtl-wall-adv` in the seventeen-squares proof project (packing 17 unit squares, rotations free, in the smallest square [0,L]^2; recorded bounds 4.5625 <= s_17 <= U ~ 4.67553009360455; the global lower bound G is OPEN).

Repository checkout (absolute): C:\Users\Lucas\Documents\Programmieren\17squares-team-b
Your ONLY writable directory: teams/team-b/runs/20260922-01/dtl-wall-adv/
First read teams/team-b/runs/20260922-01/WORKER_RULES.md and follow it exactly (including the line-ending rule). No web, no git mutations, stdlib Python only, exact arithmetic for anything certified. Write AUDIT.md if allowed, otherwise put the full audit text in your final reply. Maintain checkpoint.json after each concrete result.

## Task: break candidate TEAM-B-R01-DTLWALL (you did not author it)

Objects (teams/team-b/runs/20260922-01/dtl-wall/): WALL.tex, REPORT.md (spawner transcription), claim.json, wall_core.py, check_wall.py, selftest_wall.py, controls_wall.py, wall_table.py, violations_tight_L467085.json. Background (internally audited): dtl-offset/OFFSET.tex + dtl-offset-adv/AUDIT.md; dtl-coupled/COUPLED.tex + dtl-coupled-adv/AUDIT.md. Do NOT import the producer's code; write your own exact checkers.

Attack, in this order:
1. Thm 3: the characterization "p certified by a container-aware <= 2-line threshold rule iff a minimal hypothesis set ∩ Cont lies in p + int R_theta Q": quantifiers of container-aware validity (valid for every square of that tilt whose centre lies in Cont = [w/2, L-w/2]^2 and satisfies the hypothesis), the parallel-pair case, strict vs non-strict thresholds, open/closed conventions (STATUS correction 9). Try to find a container-aware rule certifying MORE than the claimed set (that would make R_wall stronger than stated) or a claimed certification that is invalid for some contained square (that would make R_wall unsound — the serious failure mode).
2. Cor 4 monotonicity in the gaps; Thm 5 closed form W_R(g) and its threshold g < cos a - sin a; Thm 6 (a square touching a wall is certified at every interior point by the diagonal pair) — test exactly, including corners (two walls).
3. Thm 7 / wall_core.py: completeness of the dual enumeration, strictness flags in Fourier-Motzkin, the rule for omitting far walls. Implement your own exact certification test (e.g. direct LP/vertex enumeration of the hypothesis set ∩ Cont against p + int Q) and compare on a large grid of tilts, gaps and points, including boundary cases.
4. The exact violations of the four dtl-offset witnesses at (5,16) and (3,6): re-verify each rule from the definition with your own code; confirm the (7,8) overlap is not doubly certified; confirm E1V and lp-branch/e1_rational_at_V.json satisfy R_wall (they are packings, so any violation would expose an unsound rule).
5. Scope honesty: the REPORT states R_wall feasibility below U is OPEN and the float runs did not reach E1's own value U; check that claim.json and REPORT claim nothing more.
Verdicts per item: SOUND / SOUND-WITH-REPAIR / FALSE (exact counterexample) / OVERSTATED. Final reply under ~600 words plus full audit text.

## RESUME NOTE (append when relaunching)

You are resuming an interrupted audit: read checkpoint.json and your existing files first, re-run your replay commands, continue from next_steps.
