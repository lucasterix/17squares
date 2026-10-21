<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_49015aa4-1b1). -->

# Objection resolution — resolve/wp147-v2-check-f0

- resolution: **repair**
- severity_if_defect: cosmetic

## Derivation

RESOLUTION of wp147-v2-check item 1 (F1, F2): REPAIR, severity COSMETIC. The full report is in REPORT.txt; the harness refused the final .md write, so REPORT.md holds only the interim checkpoint.

Scope. This is a text and program audit; there is no geometric claim. 147/32 < U, so E1 is untouched, and WP147 stays a candidate. Nothing is used as a dependency. The pinned wp_verify_v2.py ran only as an object under attack, on a sha256-checked copy; those runs are informational.

Inputs. All were read with git show and their sha256 checked:
- v1 document 6dec42b0 (65d74da);
- v2 document 03de5608 (5849d32);
- wp_verify_v2.py 67d20201 (65d74da);
- wp_verify_v2_1.py 1d76cf4f (5849d32).

F1: valid finding; the auditor's fix is sufficient.
- v1's title says "(status: \emph{candidate}, independent audits pending)". v2 drops the phrase, and it occurs nowhere else in v2.
- v2's paragraph "About this version" says "The changed places are:" and lists RW-1..3, RW-4, RW-5 and the abstract, but not this edit. Team B's REPORT_WORDING_V2 says "every change listed". The list is therefore literally incomplete by exactly this edit.
- The phrase is still true. At 5849d32, Team B's own report says the master review is pending and asks for an adversary attack on the RW-3 sentence. The unchanged Trusted-base paragraph says acceptance requires independent audits and master review.
- Correction to the auditor's reason: the Team A kernel audit was not running at that point. It had finished at 931d296 (13:06:39), before 5849d32 (14:08:45).
- The phrase is not load-bearing: all 26 environments are byte-identical.
- Repair: restore the phrase. The status text then equals v1's, and every remaining change is either listed, describes itself (the version line and the paragraph), or is the \label that RW-5 needs.

F2: valid finding; I supply a refined repair.

Facts, from the AST of the pinned v2 (the same holds for v2_1):
- (i) The only statement after the VERIFIED print is `return finish(True, ..., EXIT_OK, ...)`, and no try encloses it.
- (ii) finish is rec.update, then stats, then write_log, then return.
- (iii) write_log writes <log>.tmp and ends with os.replace(<log>.tmp, <log>).
- (iv) write_log is called exactly twice (the initial RUNNING record and finish), and finish runs at most once.
- (v) The module ends with sys.exit(main()), there is no excepthook override, and SIGINT only records the signal.

Consequences. Take any uncaught exception after VERIFIED, other than the final SystemExit.
- Apart from interpreter failures such as MemoryError, it arises only while the final log record is written or renamed.
- It prints a traceback and gives exit code 1.
- <log> is left unchanged, still holding the RUNNING record, because a rename that reports failure has not happened. A partial <log>.tmp may be left behind.

Assessment of the v2 wording "only makes the exit code nonzero":
- The word "only" leaves out the traceback and the RUNNING log.
- Its example is imprecise in timing: a log that cannot be written from the start fails before any verdict (runs S2, S4).
- It is also imprecise in mechanism: on POSIX, a read-only log file is replaced by the rename, with no exception. S3 (read-only before the run) and S5 (made read-only mid-run, using SIGSTOP/SIGCONT so there is no race) both gave VERIFIED, exit 0.

The auditor's fix has two imprecisions:
- (a) It presupposes --log.
- (b) Its example, read as a change of file permission, is not an instance; S5 is an exact counterexample to that reading.

Supplied repair (repair.diff):
"(an uncaught exception after it can arise, apart from failures of the interpreter itself such as memory exhaustion, only while the final record of the optional \tv{--log} file is written to \tv{<log>.tmp} and renamed onto the log file, for instance when the disk has become full, or on POSIX systems the directory of the log file read-only, after the initial \tv{RUNNING} record was written; it prints a traceback, ends the run with exit code $1$ and, if \tv{--log} was given, leaves that \tv{RUNNING} record in place)"

Why this is sufficient:
- Each clause is one of the consequences derived above.
- S6 (directory made read-only mid-run) instantiates the example: VERIFIED, PermissionError, exit 1, log RUNNING.
- S1 (a file-size limit, errno 27) exercises the disk-full code path.
- An error during interpreter shutdown, such as a failed stdout flush with exit status 120, is out of scope and can never produce VERIFIED with exit 0.
- Nothing is inferred from the parenthesis: Proposition prop:verifier requires VERIFIED and exit 0, and it and all proofs are byte-identical to v1.

P1 was rechecked and is true as a necessary condition. Fraction(s.strip()) with v>0 accepts 1/3, 0.25 and 1e-7, and rejects 0, -1/3, 1/0, nan and inf.

Replay, from the worktree root, run with /opt/homebrew/bin/python3; the three scripts are in teams/team-a/runs/20260923-03/resolve/wp147-v2-check-f0/:
- f_static_check.py prints F STATIC CHECK OK (52 checks).
- make_repair.py prints REPAIR STRUCTURE OK. The diff from v2 has 2 hunks, the 26 environments are identical, and braces, labels, references and $ all pass. There is no TeX engine here, so the file was not compiled.
- f2_dynamic.py prints F2 DYNAMIC CHECK OK (informational, about 15 s).

Remaining gap:
- Team B should apply both wording repairs, or reject them with a reason.
- REPORT_WORDING_V2 repeats the P2 phrase; fixing it there is optional.
- WP147 stays pending master review, and G/OPT remain open.
