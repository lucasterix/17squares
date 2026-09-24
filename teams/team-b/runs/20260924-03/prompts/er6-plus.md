# Worker prompt: er6-plus — the five-obstacle strengthening of ER6 (B-20260924-006 rev 2)

Queue task B-20260924-006 revision 2 (master `8aa475b`, brief
`research/master/update-review-20260924/TEAM_B_NEXT.md` item 2). Launched by the
Team B spawner on 2026-09-24. To resume, relaunch with this text plus the RESUME
NOTE.

---

You are Team B research worker `er6-plus`. Your ONLY writable directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260924-03\er6-plus\ . Read teams/team-b/runs/20260923-01/WORKER_RULES.md, teams/team-b/runs/20260923-02/WORKER_RULES_ADDENDUM.md and teams/team-b/runs/20260924-02/WORKER_RULES_ADDENDUM_rev7.md. No git mutations; stdlib Python exact arithmetic (Fractions), explicit raises, never -O; newline='\n'; checkpoint.json; <= 2 processes. Report text in the final reply.

Inputs: the master's ER6 (research/master/new-routes-20260924/NEW_ROUTES.tex, REPORT.md, robust_erosion_result.json; now also in the working tree after the merge) and the completed non-author ER6 audit teams/team-b/runs/20260924-01/er6-audit/ (AUDIT.md, er6_lib.py, er6_check.py and outputs: SOUND). The audit OBSERVED (computed, not promoted) that in 10 of 30 cases omitting one of the six obstacles keeps the capacity bound at 10, giving seven distinct five-obstacle sets, all containing labels 3 and 7.

Task: state and prove the exact strengthening separately:
- For each of the seven five-obstacle sets (list them exactly), with the same uniform hypotheses as ER6 (reference frames from the pinned E1V construction, per-component radius rho = 1/128 in centre coordinates and cos/sin frame components, actual frames unit frames, 15/16 inner obstacles, 64/65 cores for tilt <= 1/64): at L <= V the available-centre strip capacity for near-axis cores is at most 10, hence five such obstacles plus ELEVEN near-axis squares cannot coexist — even if the remaining squares (the sixth reference obstacle and any seventeenth square) are simply ignored. Count precisely: the eleven near-axis squares are added cores; the five designated obstacles are NOT counted as cores (make sure no designated obstacle could itself be a near-axis square counted twice — its tilt is far from the axis, prove it).
- Re-verify every uniform hypothesis (inner-obstacle lemma per obstacle, strip phase, all strips, all projections, closed/open conventions) with your OWN exact code (you may copy er6-audit's code with attribution only as a second check; your primary checker must be written independently of the master's code).
- Determine exactly which neighbourhood hypotheses are freed (the sixth reference obstacle's) and state the new domains with quantifiers; state what is NOT covered (no claim that all packings contain these five-obstacle neighbourhoods; E1 not excluded: it has seven tilted and ten near-axis squares).
- Controls: E1V-based positive control (ten centres remain admissible with all seven obstacles and with each five-obstacle set), mutation tests (enlarge rho, drop another obstacle, switch strip convention) with expected directions.
Deliverables: ER6PLUS.tex (compile in %TEMP%), exact checker with PASS line, claim.json (id TEAM-B-R03-ER6PLUS, status candidate) only for proved statements, checkpoint.json. Final reply under ~600 words plus the full report text, with what an adversary should attack first.

## RESUME NOTE (append when relaunching)

You are resuming: read checkpoint.json and your files first, continue from next_steps.
