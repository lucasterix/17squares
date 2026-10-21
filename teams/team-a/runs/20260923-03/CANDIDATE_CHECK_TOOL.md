# Team A tool for checking construction candidates (A-20260923-006 item 6)

Use `resolve/adversary-admit-f0/repaired/admit_indep_R2.py` (sha256
`6549fc62fe51cdc2ac2f1db82a45b90248b61260867ac4032f398611796687ae`).

- It is the resolver's repair R2 of `admission-audit/admit_indep.py` (TEAM-A-R02-ADMIT,
  sha256 004215ae...).
- It fixes R-A (valid big-digit inputs got exit 2), R-B/R-D (docstring and
  claim wording) and R-C (it lists every violation, not only the first 40),
  and adds the field `"improvement" = feasible AND L < U`.
- Exit-0 soundness: the same proof as the audited object (non-author
  adversary-admit: SOUND, 0 disagreements over about 23k decisions). R2 agrees
  with the object and RA1 on 330 cases.
- R2 has not had a separate full audit of its own beyond the resolver's
  sufficiency proof and the equivalence runs.

Usage, for each immutable Team B candidate (CANDIDATE_FORMAT at 00050cf):

    /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-03/resolve/adversary-admit-f0/repaired/admit_indep_R2.py CANDIDATE.json
    /opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-03/resolve/adversary-admit-f0/repaired/admit_indep_R2.py CANDIDATE.json --require-improvement

Report two separate verdicts: exact feasibility (exit 0 on the first call) and
strict L < U (exit 0 on the second call). A feasible packing with L >= U is
control evidence, not an improvement. Every claimed improvement also gets a
non-author audit and master review (RESEARCH_PROGRAM.md).
