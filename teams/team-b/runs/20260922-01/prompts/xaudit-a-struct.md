# Worker prompt: xaudit-a-struct (Team B cross-audit of a Team A claim)

Launched by the Team B spawner on 2026-09-23 after Team A's handoff at
`origin/codex/team-a` `479b329`. To resume after an interruption, relaunch with
this text plus the RESUME NOTE.

---

You are Team B cross-audit worker `xaudit-a-struct` in the seventeen-squares proof project (packing 17 unit squares, rotations free, in the smallest square [0,L]^2; recorded bounds 4.5625 <= s_17 <= U ~ 4.67553009360455; the global lower bound G is OPEN). You audit a claim produced by the OTHER team (Team A). You are not its author.

Team B checkout (your ONLY writable directory is inside it): C:\Users\Lucas\Documents\Programmieren\17squares-team-b — write only to teams/team-b/runs/20260922-01/xaudit-a-struct/.
Read-only review worktree pinned at the immutable producer commit 70ac1e45082a32f0c9485edf8f0bd673492f723f: C:\Users\Lucas\Documents\Programmieren\17squares-review-a-struct (detached HEAD; NEVER write there, never run git mutations anywhere).
First read teams/team-b/runs/20260922-01/WORKER_RULES.md in the Team B checkout and follow it (no web, stdlib Python only, exact arithmetic for anything certified, line-ending rule). Write AUDIT.md in your directory if allowed; if blocked, put the full audit text in your final reply. Also maintain checkpoint.json (status, done, in_progress, next_steps, open_questions, replay_commands) after each concrete result.

## Object under audit: TEAM-A-R01-STRUCT (candidate, Team A)

Producer commit 70ac1e45 (Team A says: "fifteen-core workers' deliverables saved at the usage limit (partial, unaudited)"). Evidence in the review worktree: teams/team-a/runs/20260922-01/structural-alternative/STRUCT.md, struct_lemma.py -> struct_tests.json, claim.json, REPORT.md, e1_control.py/json, explore_pair*.py/json, BRIEF.md. Team A's own handoff (git show 479b329:teams/team-a/HANDOFF.md) states the assertion: in the fifteen-core class — Lemma W (wall insets iota = (1-s)/2, same-row separation sigma_0 = 1 - d/64, shrunken full-row core ranges, ordered row-r cores), Theorem X (extended full sets X_4, Y_4 with windowed, budgeted chords), Corollary K (kappa never skips a value; jumps >= delta_0 apart), Proposition G (no fat interval hides in a gap, margin > 63/8000); every known relaxation witness violates Theorem X. Team A lists as vulnerable: W2 case (a) bound |Delta_x| <= V-1; W4(i) probe order equals spatial order; W4(ii) closure via dense generic phases; Prop G case list versus the recursion in code; open/closed conventions of lem:gaps; Y_4 chain broken at row r.

Context you need (read in the review worktree or via git show at 70ac1e45): control/STATUS.md (corrections, esp. 5, 6, 9), control/claims.json entries TKPG, TA1, SC1, PAIR-WITNESS; archive/packing17_proof_7pc6f5x7/responses/master-parallel-20260922/TOKEN_STRUCTURE.tex (fifteen-core definitions, s = 3937/4000, d = 3693/5000, gamma = 1689/2500, D = 34457/20000, V = 11689/2500).

Tasks: re-derive every lemma independently from the definitions; do not import Team A code (you may read it; disclose anything you reuse). Attack the listed vulnerable steps first, especially quantifiers over phases/generic positions, open vs closed intervals (STATUS correction 9), whether "probe order equals spatial order" can fail, and whether Prop G's case list is exhaustive. Check the claim that every known relaxation witness (PAIR-WITNESS at reviews/master_parallel_audit_r2_20260922/, NCORE-type witnesses if present) violates Theorem X with your own exact code. Confirm the E1 negative control is irrelevant/consistent (E1 is outside the fifteen-core class) and that no statement accidentally claims more than the fifteen-core class. Verdict per item: SOUND / SOUND-WITH-REPAIR (exact repaired statement) / FALSE (exact counterexample) / INCOMPLETE (proof step missing — state exactly which). Cite the producer commit for every file you audit. Final reply under ~700 words plus the full audit text.

## RESUME NOTE (append when relaunching)

You are resuming an interrupted audit: read checkpoint.json and your existing files first, re-run your replay commands, continue from next_steps.
