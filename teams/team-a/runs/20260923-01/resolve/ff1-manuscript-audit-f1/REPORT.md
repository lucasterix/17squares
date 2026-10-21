# Objection resolver: ff1-manuscript-audit, finding f1 (T3: sec:complement exactness)

- Claim ID / approach family: objection resolution for `sec:complement` of
  archive/legacy_workspace/SOLUTION.tex, finding T3 of worker ff1-manuscript-audit.
- Producer and immutable base commit: worktree codex/team-a (run 20260923-01); objects archived, read-only.
- Status: IN PROGRESS (created as the first action).

## Log
- [start] Read WORKER_RULES, AGENTS, PROBLEM, STATUS, PROTOCOL, claims.json, templates, PLAN,
  ff1-manuscript-audit BRIEF/REPORT/PROPOSED_MANUSCRIPT_EDITS/manuscript_constants.out.
- [read] SOLUTION.tex lines 1-135, 700-1500 (sec:fivechain .. sec:complement), 1815-1835, 1940-1960;
  PAIR-WITNESS certificate data (phase_witness_certificate.json) and check_phase_witness.py (read for
  definitions only; not imported, not used as evidence); Team B exact rational E1-at-V file
  (git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json), read-only.
- [plan] Own Fraction kernel `complement_check.py`: (A) constants; (B) own replay of the thm:threetilted
  hypotheses (C1)-(C3) at (1/64 rad, 8.0317 deg), (1/2 deg, 8.1416 deg), (0, 8.2892 deg);
  (C) exhaustive propositional check that the repaired complement equals the conjunction of the named
  results; (D) explicit tilt vectors showing the current text is not exact; (E) exact E1 negative control
  at L=V (own admissibility replay) and E1 decimals at U (labelled); (F) pair-witness facts incl. r=3 forced.
