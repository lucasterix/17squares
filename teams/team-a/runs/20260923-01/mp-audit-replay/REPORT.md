# mp-audit-replay — independent exact replay and geometry audit of MP6/MP7

- Claim ID / approach family: audit record TEAM-A-R02-MPREPLAY (family A-MP, queue A-20260922-002)
- Target: master MP6/MP7, input commit 4973931e85c626729cc079e8a824467787753a26
  (`research/master/adjacent-chord-budgets-20260922/ADJACENT_CHORD_THEOREM.tex`, `certificate.json`, `MANIFEST.json`)
- Status: IN PROGRESS (report created first; sections filled as results arrive)

## Progress log
- started: read rules, theorem, certificate.
- task 1-2 done: `replay_mp.py` PASS (all rows, controls fail as expected; see below).
- task 3 done: `window_geometry_check.py` PASS (51 rational rotations x 4 variants x 2 axes).
