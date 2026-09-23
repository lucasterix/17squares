# AUDIT (computational) — TEAM-B-R01-M5 (M5..M12), worker m5-flow-adv-comp

Status: INTERIM (final version follows when Task 3/5 and the F1 m=11,12 full runs finish).

Audited objects: `teams/team-b/runs/20260922-01/m5-flow/` at commit `cca7218`
(every producer `.py` file equal to HEAD; replays use `git show HEAD:` copies).

## Confirmed so far

- Task 1: independent unpruned enumerator reproduces pattern and case counts of all 55
  (row, m) levels exactly; sets (with capacities and pair vectors) identical to
  `certify_shave.patterns` and `certify_refined.patterns` at F1 m=6,7,8 and F13 m=8, and to
  `certify_m6.patterns` / `certificate_m6_F1.json` at F1 m=6. The five 4-line J-sets of the
  producer's universe are geometrically impossible in every row (margin >= 0.0397); the
  producer's case lists are strict supersets of the geometrically possible ones.
- Task 2: independent box code (own kernel, bounds, shaving, search; floats only to choose
  which exact inequality to try) refutes EVERY case of: all rows m=6,7,8,9 (full), F1 m=10
  (full, 49,610), and 2,500-case seeded samples of F1 m=9..12. No disagreement.
- Task 3: replays byte-identical (certify_m5/m6/refined: after CRLF->LF, as they write in
  Windows text mode); certify_dense2 F1 12 chunks 0-10 replayed so far, identical.
- Task 4: m=10 witness exact: non-dense system holds (min slack 0.000400, pin P1), dense
  probe excess 0.089666 at s=0.983742 in gap (q0,r3).
- M5 combinatorics / (N1)-(N5) margins / E1 control: recomputed with own kernel, confirmed.
