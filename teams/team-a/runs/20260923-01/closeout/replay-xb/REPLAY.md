# Closeout replay — replay-xb (run 20260923-01, wave 2)

Scope: reproducibility only (closeout/BRIEF.md). No mathematical judgement.
Input: wave-1 deliverables `xaudit-b-struct`, `xaudit-b-lp`, `xaudit-b-dtl` at commit `8a8f82d`.

## Pre-run tree check

Every file in the three directories was hashed and compared with its blob at
`8a8f82d` (`git show 8a8f82d:<path>`): 0 differences in all three directories
(struct 5 files, lp 12, dtl 14). So the runs used exactly the committed inputs.
Script hashes match the ones declared in the producer's RESULT.md
(`xa_kernel.py` accdc13b…9230, `xa_struct_check.py` fe5a1efc…e82f).

## Replay commands found

| directory | source of the command | script | cwd | declared outputs |
|---|---|---|---|---|
| xaudit-b-struct | RESULT.md l.13 | xa_struct_check.py (imports xa_kernel.py; git show 49d4f23 inputs) | worktree root | none |
| xaudit-b-lp | AUDIT.md §Replay | xa_sat.py | its directory | none |
| xaudit-b-lp | AUDIT.md §Replay | xa_hosting.py inputs/obstruction_certificate.532630f.json | its directory | xa_o3_summary.json |
| xaudit-b-lp | AUDIT.md §Replay | xa_e1_chain.py inputs/e1_rational_at_V.532630f.json ../../../../../archive/legacy_workspace/candidate_data.json | its directory | none |
| xaudit-b-dtl | AUDIT.md §5 | check_dtlc.py (imports rperp_kernel.py) | worktree root | check_dtlc_output.json |
| xaudit-b-dtl | AUDIT.md §5 | check_dtl.py | worktree root | none |
| xaudit-b-dtl | AUDIT.md §5 | tex_structure.py (git show 532630f / f01df2d) | worktree root | none |

Library modules with no entry point (`xa_kernel.py`, `xa_common.py`, `rperp_kernel.py`)
are exercised through the scripts above. None of the three directories has a `claim.json`.

## Results

All commands were run as `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B <script> [args]`.
The whole directory was hashed before and after each run, so undeclared writes would also show up.

| directory | script | command (cwd) | exit | seconds | outputs identical | note |
|---|---|---|---|---|---|---|
| xaudit-b-struct | xa_struct_check.py | root: `python3 -B teams/team-a/runs/20260923-01/xaudit-b-struct/xa_struct_check.py` | 0 | 236.1 | yes (no outputs; no file changed) | last line `VERDICT: PASS` (as declared). Declared time "about 80 s"; slowdown from host load (load average ~55 on 10 CPUs) |
| xaudit-b-lp | xa_sat.py | dir: `python3 -B xa_sat.py` | 0 | 21.6 | yes (no outputs) | `instances 9000 mismatches 0 …`, `XA SAT CHECK PASS`. Declared "< 5 s"; load |
| xaudit-b-lp | xa_hosting.py | dir: `python3 -B xa_hosting.py inputs/obstruction_certificate.532630f.json` | 0 | 6.9 | yes: xa_o3_summary.json 582504e7…a3a6ed before and after (matches AUDIT.md's `582504e7...`) | `min = 14`, `own < claimed: 0 ; own > claimed: 2`, `XA HOSTING CHECK PASS` |
| xaudit-b-lp | xa_e1_chain.py | dir: `python3 -B xa_e1_chain.py inputs/e1_rational_at_V.532630f.json ../../../../../archive/legacy_workspace/candidate_data.json` | 0 | 0.1 | yes (no outputs) | `phi* in (7.85613, 7.85614) deg`; `XA E1/CHAIN/TOY CHECK PASS` |
| xaudit-b-dtl | check_dtlc.py | root: `python3 -B teams/team-a/runs/20260923-01/xaudit-b-dtl/check_dtlc.py` | 0 | 18.8 | yes: check_dtlc_output.json a7894efe…908e91 before and after | `DTLC-REPLAY: ALL EXPECTATIONS MET`. Declared "~4 s"; load |
| xaudit-b-dtl | check_dtl.py | root: `python3 -B teams/team-a/runs/20260923-01/xaudit-b-dtl/check_dtl.py` | 0 | 2.0 | yes (no outputs) | `DTL-CHECKS: ALL EXPECTATIONS MET` |
| xaudit-b-dtl | tex_structure.py | root: `python3 -B teams/team-a/runs/20260923-01/xaudit-b-dtl/tex_structure.py` | 0 | 0.1 | yes (no outputs) | `TEX-STRUCTURE: OK (2 files)` (structural check only; no TeX engine) |

No output differed, so nothing was copied to `diffs/` and nothing was restored.

## Findings

- Checker failures, hangs or missing inputs: **none** (7/7 exit 0, every declared final line reproduced,
  both declared output files byte-identical, no undeclared writes).
- Timing notes (not failures): three scripts ran 3–5x slower than their declared times
  (struct 236 s vs ~80 s, xa_sat 21.6 s vs < 5 s, check_dtlc 18.8 s vs ~4 s). The host
  load average was about 52–57 on 10 CPUs during the run (`uptime`), which accounts for this.
  All stay far below the 1500 s alarm.
- Documentation notes (not checker failures): `xaudit-b-lp/REPORT.md` still says
  "Status: IN PROGRESS" (the final record is in AUDIT.md/RESULT.md);
  `xaudit-b-dtl/REPORT.md` is the interim note (RESULT.md says the harness blocked the final
  write; AUDIT.md holds the full record); `xaudit-b-struct` has no REPORT.md/AUDIT.md, only
  RESULT.md/RESULT.json (as stated there). A spawner transcription may be wanted.
- Environment dependencies: `xa_struct_check.py` and `tex_structure.py` call
  `git show` on commits 49d4f23, 532630f and f01df2d. They replay only in a clone that contains
  those commits. `xa_e1_chain.py` and the dtl scripts read `archive/legacy_workspace/candidate_data.json`.

## Replay of this replay

From the worktree root:
`/opt/homebrew/bin/python3 -B teams/team-a/runs/20260923-01/closeout/replay-xb/replay_driver.py`
It writes `replay_log.json` (per-job command, exit code, seconds, output hashes before and after, changed files, tail).
The driver writes only in this directory and restores nothing. On an unchanged tree it prints `changed=[]` for all seven jobs.
