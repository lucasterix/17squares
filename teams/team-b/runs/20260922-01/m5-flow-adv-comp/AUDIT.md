# AUDIT (computational) — TEAM-B-R01-M5 (M5..M12), worker m5-flow-adv-comp

Status: IN PROGRESS (interim; see checkpoint.json). Final text replaces this file.

Audited objects: `teams/team-b/runs/20260922-01/m5-flow/` at commit `cca7218`
(all producer `.py` files identical to HEAD; replays use `git show HEAD:` copies).

Interim results:
- Task 1 (generator): all 55 (row, m) levels reproduced exactly by an independent,
  unpruned enumerator; sets identical at F1 m=6,7,8 and F13 m=8. 4-line J-sets are
  geometrically impossible (producer's universe is a strict superset).
- Task 2 (box tests): independent code refutes every case of F1 m=6..9 (full), rows
  F2-F13 m=7,8 (full), and 2,500-case seeded samples for F1 m=9..12.
- Task 4: m=10 witness verified exactly (min slack 0.000400; dense excess 0.089666).
