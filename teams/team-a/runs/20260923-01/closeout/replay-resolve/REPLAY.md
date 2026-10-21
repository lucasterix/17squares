# Closeout replay — resolve/ group

Worker: closeout/replay-resolve. Brief: closeout/BRIEF.md. Input: commit 8a8f82d (codex/team-a).
Worktree HEAD at replay time: 479b329ecf2becc7602a1b69eecc46191633eedd. Before the runs,
`git diff --stat 8a8f82d -- teams/team-a/runs/20260923-01/resolve/` was empty for all five directories,
so the replayed files are byte-identical to 8a8f82d. Reproducibility only; the mathematics is not judged.

Invocation (all from the worktree root, as every replay command in the directories expects):
`perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B <script>`
The harness is `run_one.sh` in this directory (sha256 of each named output before and after, exit code,
wall time). Full stdout/stderr: `logs/<tag>.out`; hashes: `logs/<tag>.sha`; exit/time: `logs/<tag>.rc`.
The six runs were started concurrently, so wall times include CPU contention.

## Checkers identified (from RESOLUTION.md / REPORT.md / RESULT.json)

| directory | script | documented replay | documented expectation | outputs written |
|---|---|---|---|---|
| xaudit-b-lp-f0 | rf_check.py | `PYTHONDONTWRITEBYTECODE=1 python3 .../rf_check.py` | last line `RF CHECK PASS` | none (reads inputs/e1_rational_at_V.532630f.json, blob-id checked, and archive candidate_data.json) |
| adversary-rp4o1-f0 | check_item9.py | `PYTHONDONTWRITEBYTECODE=1 python3 .../check_item9.py` | last line `ITEM 9 CHECKS: ALL PASS` | check_item9.json |
| xaudit-b-dtl-f0 | check_resolution.py | `python3 -B .../check_resolution.py` | 32 `ok` lines, last `X-DTL-1 RESOLUTION CHECKS: ALL EXPECTATIONS MET` | none |
| xaudit-b-dtl-f1 | check_p4.py (imports rperp_exact.py) | `python3 -B .../check_p4.py` | 34 PASS, `CHECK-P4: ALL EXPECTATIONS MET` (~2.5 min) | check_p4_output.json, robust_witness_E1tilts_L465.json |
| xaudit-b-dtl-f1 | crosscheck.py (imports check_p4, rperp_exact) | `python3 -B .../crosscheck.py` | `CROSSCHECK: ALL EXPECTATIONS MET` | none |
| xaudit-b-dtl-f1 | rperp_exact.py | library module (no `__main__`), exercised via the two scripts above | — | none |
| adversary-struct-f0 | check_X5.py | `python3 .../check_X5.py` | `ALL CHECKS PASS` (~1 s) | check_X5.json |

## Results

| directory | script | command | exit | seconds | outputs identical | note |
|---|---|---|---|---|---|---|
| xaudit-b-lp-f0 | rf_check.py | perl alarm 1500 python3 -B teams/team-a/runs/20260923-01/resolve/xaudit-b-lp-f0/rf_check.py | 0 | 1.48 | n/a (writes none) | last line `RF CHECK PASS`; no FAIL lines |
| adversary-rp4o1-f0 | check_item9.py | perl alarm 1500 python3 -B teams/team-a/runs/20260923-01/resolve/adversary-rp4o1-f0/check_item9.py | 0 | 7.91 | yes (check_item9.json fe686e05…2ea4) | last line `ITEM 9 CHECKS: ALL PASS` |
| xaudit-b-dtl-f0 | check_resolution.py | perl alarm 1500 python3 -B teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f0/check_resolution.py | 0 | 1.21 | n/a (writes none) | 32 `ok` lines; last `X-DTL-1 RESOLUTION CHECKS: ALL EXPECTATIONS MET` |
| xaudit-b-dtl-f1 | check_p4.py | perl alarm 1500 python3 -B teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f1/check_p4.py | 0 | 183.43 | yes (check_p4_output.json 1fa9db3e…68f8; robust_witness_E1tilts_L465.json 15b95094…6dd6) | 34 PASS; `total 183.3s`; `CHECK-P4: ALL EXPECTATIONS MET` |
| xaudit-b-dtl-f1 | crosscheck.py | perl alarm 1500 python3 -B teams/team-a/runs/20260923-01/resolve/xaudit-b-dtl-f1/crosscheck.py | 0 | 10.50 | n/a (writes none; the two f1 JSONs were unchanged after it) | last `CROSSCHECK: ALL EXPECTATIONS MET`; R2 part is labelled "sampling aid only" by the producer |
| adversary-struct-f0 | check_X5.py | perl alarm 1500 python3 -B teams/team-a/runs/20260923-01/resolve/adversary-struct-f0/check_X5.py | 0 | 3.57 | yes (check_X5.json 1d6509c7…30ef) | last `ALL CHECKS PASS` |

No output differed, so `diffs/` is empty and no restore from 8a8f82d was needed.
After all runs, `git diff --stat 8a8f82d` over the five directories is still empty; no new file
appeared in them (two new files seen under resolve/ belong to wave-2 directories
`adversary-o1r-f0/` and `ff1-manuscript-audit-f0/`, outside this group, written by other workers).

sha256 of the replayed scripts (as run, equal to 8a8f82d):
- rf_check.py e9dbfa01f95dbb597392cc2eb172f454b953c76d8902cc5498121c8950fb45e4 (matches RESOLUTION.md)
- check_item9.py d49a3c3ecd01baa52cae4214b4593c2376f4ea8eebfe20ae69121e9d30b15977
- check_resolution.py 0c548a34f256411dc911e09c0a39692cde66d16377112c7b7bb89dd3ff03bab9
- check_p4.py 1bb06be37dc92b048c24768dd469af324dc4c2232b0486f0998f4dc92d042366
- crosscheck.py 0d9d93a8a420a67c9d2d1be21fbdc72e045ee6c2dad06fc0165b6294f2e18a07
- rperp_exact.py f09410b2813867e3cf3c8363494c1800326cab334f26701e1b2f5a2a98b15f81
- check_X5.py 2cb3efa03000cbf59635fa435e76b888bd6446ca3b568046c632c228d36c64cb

## Findings (none is a checker failure)

1. No checker failed, hung or lacked inputs. All six exit 0 with the documented final lines.
2. check_item9.py part G runs `git diff --stat <producer> HEAD` and `git diff ... <upstream> HEAD`, so its
   outcome depends on the checkout's current HEAD, not only on 8a8f82d. It passed at HEAD 479b329; a future
   HEAD that touches the O1 directory or CHORD_CORE_THEOREM.tex would make this replay fail without any
   change in the mathematics. Informational (git calls are read-only: show, ls-tree, diff).
3. Record hygiene, not replay: `adversary-rp4o1-f0/REPORT.md` and `xaudit-b-dtl-f1/REPORT.md` at 8a8f82d are
   early skeletons still marked IN PROGRESS; the final text lives in RESOLUTION.md / RESULT.json (the
   rp4o1 RESOLUTION.md says so explicitly). `xaudit-b-dtl-f0` has no REPORT.md.
4. Documented replay commands mix `-B` and `PYTHONDONTWRITEBYTECODE=1`, and check_X5.py's command has neither;
   the brief's `-B` form was used for all, and no `__pycache__` was created.
5. crosscheck.py's R2 check is sampling (declared "not a proof" by the producer); reproducibility confirmed only.
