# Worker prompt: xaudit-a-fifteen — Team B cross-audit of Team A's fifteen-core closure

Launched by the Team B spawner on 2026-09-23 for run 20260923-01 (protocol: Team B
externally audits Team A's fifteen-core/global-facing claims; Team A's handoff at
origin/codex/team-a 3952f75 invites a Team B cross-audit of any one route). To
resume after an interruption, relaunch with this text plus the RESUME NOTE.

---

You are Team B cross-audit worker `xaudit-a-fifteen`. You are not an author of any Team A claim. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\xaudit-a-fifteen\ . Read-only review worktree pinned at Team A's commit 3952f75: C:\Users\Lucas\Documents\Programmieren\17squares-review-a-fifteen (detached; NEVER write there; no git mutations anywhere). Read teams/team-b/runs/20260923-01/WORKER_RULES.md in the Team B checkout first and follow it. Write AUDIT.md if allowed, else put the full audit text in your final reply. Maintain checkpoint.json.

## Object

Team A claims (candidates): "At L <= V = 11689/2500, no admissible packing has fifteen squares of unsigned tilt <= 1/64 rad" (fifteen-core class closed), via three routes in teams/team-a/runs/20260923-01/: joint-x-decide/ (TEAM-A-R02-JX, conditional on STRUCT, and JX-R without STRUCT using SC1 on 920 leaves; 36 classes, exact Farkas certificates), joint-lp-decide/ (Theorem J: relaxation R has no configuration with F <= D, plus SC1), core-plus-x/ (Theorems A, B0, B1, Corollary B); consolidated in closure-writeup/FIFTEEN_CORE_CLOSURE.tex (TEAM-A-R02-FIFTEEN). Team A's own adversaries: xaudit-joint-*/, xaudit-core-plus-x/, xaudit-closure-writeup/. Large certificate sets may be local-only: see teams/team-a/runs/20260923-01/LARGE_CERT_MANIFEST.json. Team A's HANDOFF.md at 3952f75 describes status.

## Tasks

1. Choose ONE route to audit in full depth — prefer the one whose complete evidence (proofs + certificates or regenerating scripts) is present in the commit; state why. If certificates are local-only, regenerate them from committed scripts if feasible within ~2 hours of compute (at most 8 processes), otherwise audit the proof and a seeded random sample of certificate leaves you regenerate, and state exactly what was not replayed.
2. Re-derive the route's key lemmas from the definitions (TKPG, TA1, SC1, STRUCT/Theorem X where used) — quantifiers, open/closed chords (STATUS correction 9), case coverage (every configuration of the class falls into some audited case), direction of every implication (packing -> relaxation), and Farkas certificate validity (write your own exact checker; do not import Team A code).
3. Check how closure-writeup/FIFTEEN_CORE_CLOSURE.tex uses the route: is the stated theorem exactly what the route proves (domain, V, 1/64 rad, fifteen squares, boundary conventions)? Check the E1 negative control (E1 has 10 squares with tilt <= 1/64, so it is outside the class) and that nothing claims more than the class.
4. Verdicts: SOUND / SOUND-WITH-REPAIR (exact repaired statement) / FALSE (exact counterexample) / INCOMPLETE (exact missing step or unreplayed evidence). Cite producer commit 3952f75 (or the earlier commit where each file first appears) for every file. Final reply under ~800 words plus full audit text.

## RESUME NOTE (append when relaunching)

You are resuming an interrupted audit: read checkpoint.json and your files first, re-run replay commands, continue from next_steps.
