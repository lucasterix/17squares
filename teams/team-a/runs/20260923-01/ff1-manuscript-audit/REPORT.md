# ff1-manuscript-audit — fresh adversarial audit of FF1 and the SC1/FF1 manuscript write-up

- Worker: ff1-manuscript-audit (Team A, run 20260923-01, wave 2)
- Immutable input: commit 8a8f82d (branch codex/team-a); objects are archived, read-only.
- Status: IN PROGRESS (created as first action).

## Log
- [start] Read WORKER_RULES, AGENTS, PROBLEM, STATUS, PROTOCOL, claims.json, templates, PLAN, WAVE2, BRIEF.
- [read] FF1 evidence (F1_THEOREM.md, certificate, exact_kernel, family-F REPORT), old xaudit-family-F REPORT,
  SOLUTION.tex lines 1-135 and 700-1497, SAME_CELL.tex, TOKEN_STRUCTURE.tex, RESEARCH_LEMMAS.tex (M1),
  FIVE_CHAIN.tex (FC1), master_update_check_20260922_r3/REPORT.md (U1-U3), PAIR-WITNESS checker.
  Note: archive/.../audit-manuscript-sec6/REPORT.md is an unfinished earlier audit (empty log); not relied on.
- [next] own Fraction kernel + FF1 replay (ff1_replay.py), manuscript constants (manuscript_constants.py),
  LaTeX structure check (tex_structure.py).
