# si4-verify (Team A run 20260924-10; queue A-20260923-007 rev 10)

Status: IN PROGRESS (created at start; updated after each result).

- Claim ID / family: TEAM-A-R10-C14R3-SI4 (candidate), family A-14 (C14 moving residual si 4).
- Object: frozen `teams/team-a/runs/20260924-06/c14r3-moving/work4/certs/` (read-only; FROZEN_SHA256_SPAWNER.txt).
- Bounds unchanged: 461300/99853 < s_17 <= U. G unresolved.

## Progress log
- Read rules, AGENTS, PROBLEM, STATUS, PROTOCOL, claims, templates, BRIEF. PLAN.md is absent from the working tree
  but committed at HEAD 2c1c0c40; read with `git show HEAD:teams/team-a/runs/20260924-10/PLAN.md`.
- RESULT_REVIEW.md read at ce21596.
- 18:00 Frozen object: `shasum -a 256 -c FROZEN_SHA256_SPAWNER.txt` 12/12 OK (10 triple certificates, msingles_summary.json,
  mtriples_summary.json). Start state: the 3 cff8876f files (ahh_mpm, chh_ppm, chh_ppp) in c14r2-merge/certs still have
  their MERGED_R2_CERT_MANIFEST.json sha256; START_mtriples_summary_si4.json records equal the merged records.
- 18:01 `setup_views.py`: kernels copied (9 files, sha256 = c14r2-merge/CODE_SHA256.txt); views built (kc_all: 10 jobs;
  kB_<job>: one job each; all with the 24 si-4 msingles). Kernel B (`kB_run.sh`, 1 process) and kernel A
  (`kernels/kc/kc_replay.py views/kc_all si4 2 --dm 4`, 2 processes) started: 3 compute processes.
- 18:15 Kernel A (kc_replay, non-author; kernel A's own check_tree for decoupled triples): 10/10 PASS; 24 si-4 msingles
  re-checked; leaf counts equal the summary farkas_leaves on every job.
- 18:16 Kernel B runner restarted as lock-aware `kB_runL.sh` (the first view, ahh_mmp, had already passed; the second
  view was killed 1:41 min in and restarted from scratch; no partial output is used).
- 18:20 `prefix_check.py`: PREFIX CHECK PASS (details in the Task 1 section).
- 18:25 Negative controls: `mutant_si4.py M1 M2 M3`: all three mutants rejected by both kernels; E1 control and witness
  controls pass (details below).
- 18:32 Three kernel B runners (3 compute processes).
- 18:50 DONE. Both kernels: 10/10 complete, no disagreement; si 4 closure EMPTY in all 12 variants (A/B/AND x L1/L2 x
  std/refined). The harness refused the full rewrite of this .md file; the full final report is REPORT.txt.
