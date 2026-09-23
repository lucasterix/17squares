# Worker prompt: cons-e1local (B-CONS, LABELLED E1-neighbourhood comparison track)

Launched by the Team B spawner on 2026-09-23 (queue B-20260923-004). This is the
labelled local comparison track; it does NOT substitute for the independent
searches `cons-free` and `cons-assembly`. To resume after an interruption,
relaunch with this text plus the RESUME NOTE.

---

You are Team B construction worker `cons-e1local`. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260923-01\cons-e1local\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md, teams/team-b/runs/20260923-01/CONSTRUCTION_RULES.md, PROBLEM.tex, and (via `git show ba22bc4:<path>`) control/RESEARCH_PROGRAM.md and research/master/open-search-20260923/{PLAN.md, SEARCH_BRIEF_B.md, CANDIDATE_FORMAT.md, campaign.example.json, reference_U.json, control_packing_at_V.json}. You MAY use E1's data: archive/legacy_workspace/candidate_data.json (60-digit), teams/team-b/runs/20260922-01/struct-extremal/e1v_certificate.json, teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json.

Goals:
1. Local analysis of E1: its contact graph (which pairs/walls are tight), a numerical first-order (KKT / LP on the linearized contact constraints with side-length objective) test of whether E1 is a local minimum of L among nearby actual packings, and the degree of rigidity (free motions, rattlers).
2. Branch exploration near E1 (a labelled local search): release one or two contacts at a time, flip orientation signs, permute tilted and axis squares, move rattlers, and re-optimize L with all 17 squares free under exact-geometry penalties; also continuation along one-parameter families. Report every branch tried, its best L and residuals, and its distance from E1 by an explicit metric.
3. Exact export of the best configurations; run the master's exact verifier (`--require-improvement` only if a candidate appears below U; FREEZE rule applies).
State clearly that this track is local and cannot substitute for independent runs far from E1, and that no local finding proves global optimality or any lower bound.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps; never overwrite earlier records or frozen candidates.
