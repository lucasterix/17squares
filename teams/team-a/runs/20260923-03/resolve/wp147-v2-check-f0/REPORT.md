# wp147-v2-check-f0: objection resolver for wp147-v2-check item 1 (F1, F2)

- Status: IN PROGRESS (early stub; updated after every result).
- Object: WP147_PROOF.tex (65d74da) vs WP147_PROOF_v2.tex (5849d32), findings F1, F2
  of teams/team-a/runs/20260923-03/wp147-v2-check/REPORT.txt.
- No mathematical claim is made here; no claim.json.

## Result 1 (static, exact): f_static_check.py -> F STATIC CHECK OK (52 checks)
- F1 confirmed: v2 title drops "independent audits pending"; the "changed places" enumeration
  does not list it; the unchanged "Trusted base" paragraph still says acceptance requires
  independent audits and master review.
- F2 facts (AST of pinned wp_verify_v2.py, and v2_1): after the VERIFIED print the only statement
  is `return finish(True, ..., EXIT_OK, ...)`; finish = rec.update; [stats]; write_log; return;
  write_log writes `<log>.tmp` then `os.replace(<log>.tmp, <log>)` as its last statement; no try
  encloses these; module ends `sys.exit(main())`; no excepthook override; SIGINT recorded only.

## Result 2 (informational, object under attack): f2_dynamic.py -> F2 DYNAMIC CHECK OK
Pinned wp_verify_v2.py copy (sha256 67d20201...f068), tiny true certificate 2 6 1 1 / 3 3 1.
- S0 control: VERIFIED, exit 0, log VERIFIED (1044 bytes).
- S1 RLIMIT_FSIZE=944 (RUNNING record 529 bytes fits, final does not): VERIFIED printed, then
  OSError errno 27 traceback, exit 1; <log> keeps RUNNING; truncated <log>.tmp (944 bytes) left.
- S2 log dir missing: exception at the INITIAL write, no verdict line, exit 1.
- S3 pre-existing READ-ONLY log file in a writable dir: VERIFIED, exit 0, file replaced (POSIX
  rename). File permission of the --log file is not a trigger.
- S4 <log>.tmp is a directory: exception at the initial write, no verdict line, exit 1.
- S5 (SIGSTOP while <log> holds RUNNING, chmod 444 on the log FILE, SIGCONT): VERIFIED, exit 0,
  record replaced, no exception. So "the --log file can no longer be written", read as a file
  permission, is NOT an instance of an exception after VERIFIED on POSIX.
- S6 (same protocol, chmod 555 on the log DIRECTORY): VERIFIED printed, PermissionError
  traceback, exit 1, log RUNNING. This is the instance used in the repair below.

## FINAL: see REPORT.txt (the harness refused the final .md write). Resolution: REPAIR, cosmetic.
