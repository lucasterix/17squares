<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_eec18441-e2f). -->

# Result — wp1-repaired-check

## Summary

wp1-repaired-check: WP-1 against Team B's pinned repaired producer 65d74da.

The harness refused the REPORT.md write, so REPORT.txt is the authoritative report; REPORT.md holds only interim checkpoints 1-2.

HEADER
- Claim: WP147 (s_17 >= 147/32). Queue A-20260923-005, deliverable 3; BRIEF items 1-5. Own candidate: TEAM-A-R02-WP1RES.
- Producer: Team B 65d74da. v1 provenance is at 58f2fd1 and d1b700c. Auditor: Team A, non-author.
- Scope: WP-1 only (the program and the article). The 147/32 certificate itself rests on Team A's own kernel replay from run 02, which is still being audited.
- Premises:
  - A1: CPython runs the pinned file as written, and the pool returns each future's value or raises.
  - A2: the file is unchanged during a run.
  - No mathematical dependency. RP3/RP4, MP6/MP7, CM9, R01-STRUCT, RP4O1 and the fifteen-core closure are not used.
- Disclosure: v2 was run only as the object under attack, on a sha-checked copy. All harnesses are my own. Team B's guard review, read only after my own analysis, also reports W1 (its N7), W2 (its N4) and the stale log (its N2). It does not report L1.

VERDICT: WP-1 RESOLVED against 65d74da.

ITEM 1: pins (SOUND)
- pin_check.py: 87 checks, 0 failures.
- All 18 manifest entries match their 65d74da blobs in sha256 and bytes, and are LF-only.
- Every committed_at blob and the 3 master entries (at 04b96a7 and 00050cf) also match.
- v2 = 67d20201...f068; certificate = b91dc884...588f.

ITEM 2: guards (SOUND)
- The nine Team A cases and f1's tenth variant are all rejected with invalid-option, exit 2.
- Own fuzzing, 108 rows, 0 nonconforming:
  - Options: numeric forms, Unicode digits, abbreviations, repeats, procs, nsq, minw, node-budget and hook values. All rejected.
  - Certificates: grammar, sign and range violations, exact-check violations, and false certificates under many option combinations. All rejected.
  - Positive controls accept.
  - `-h` exits 0 without a VERIFIED line, so the exit code alone is not an acceptance signal.
- Line-by-line proof: VERIFIED plus exit 0 implies all of the following.
  - The strict grammar and all exact checks passed.
  - grid and tgrid are at least 1, and the N >= 1 top boxes tile the domain.
  - Every id 0..N-1 returned exactly once, with its own box and status 'complete' (stack emptied, no failure).
  - Every break in solve_task follows fails.append. traverse stops early only on the way to a rejection.
- decide() fuzz: 29 targeted mutations are all rejected. 20,000 random mutations: every one of the 6,330 accepted cases satisfies property P.
- Hostile pools are rejected. SIGINT, SIGTERM and process-group SIGINT on the real certificate give "interrupted", exit 3.

NEW L1 (liveness only; never an acceptance)
- After a worker dies, v2 can hang forever.
- Mechanism: CPython's broken-pool cleanup ends the surviving workers with Process.terminate(), which sends SIGTERM. v2's worker_init ignores SIGTERM, so shutdown(wait=True) never returns.
- Frequency: 4 of 10 repetitions hung, with 0 accepts. A SIGKILL of a worker on the real certificate hung past 300 s.
- Causal control: a one-line mutant that does not ignore SIGTERM hung 0 times in 10.
- Repair: ignore only SIGINT and SIGBREAK in the workers, or kill() the pool processes on error.

ITEM 3: v1 -> v2 diff (SOUND)
- rlow, process_box and init_globals are source- and AST-identical, and the constants are identical.
- The solve_task loop gains only an inert budget guard, a split counter and a comment.
- The box lists are identical, and the default minw integers are equal.
- Every other change is a guard, accounting or transport change.

ITEM 4: positive run (reproducibility only, not independence)
- With --procs 2 on Python 3.14.6: 2048 of 2048 tasks complete; nodes 749,512 (closed 374,871, empty 909, split 373,732); 0 failures; VERIFIED; exit 0; 445 s.
- These counters are identical to Team B's record.

ITEM 5: article (REPAIRABLE, wording only)
- Structure checked only (no TeX engine): 40 checks, 0 failures. My own recomputation confirms the certificate identity, including orbits of 227 x 8 and 8 x 4.
- R1-R5 are present. R6 is handled differently but soundly. There are no method-ceiling claims.
- W1: the article says acceptance needs "total < 17W0", but the code checks nsq*W0. Exact counterexample: "2 6 1 1 / 3 3 17" with --nsq 18 prints VERIFIED about s_18, which is true.
- W2: the article says "no interrupt occurred". An interrupt hook firing after all 2048 tasks still gives VERIFIED; this is sound.
- The v2 hash and the interpreter version are given only by reference.

NEGATIVE CONTROL
147/32 < U < V. E1 is not excluded, and the false certificate at L' = 5 is rejected.

GAP
WP147 still needs Team A's independent kernel replay, its audit, and master review. W1, W2 and L1 are non-blocking fixes. G, OPT and the Lean objective remain open.

REPLAY (worktree root)
- pin_check.py: 87 checks, 0 failures.
- diff_v1_v2.py: 18 checks, 0 failures.
- tex_check.py: 40 checks, 0 failures.
- v2_cli_attack.py: 108 rows, 0 nonconforming.
- v2_decide_fuzz.py: 0 violations.
- v2_signal_test.py: 0 violations.
- die_repeat.py 10: 0 accepts.
- stale_log_test.py: stale VERIFIED log survives an option error (information).
- Item 4 command (in REPORT.txt).

## Overall

WP-1 is RESOLVED against Team B commit 65d74da.
- Pins verified: 87 of 87.
- All nine Team A false-acceptance cases and the tenth variant are rejected with a nonzero exit.
- Extensive own fuzzing (CLI, decide(), hostile pools, real signals) produced no acceptance.
- A line-by-line proof shows that VERIFIED plus exit 0 implies completion of every top-level task.
- The geometric kernel is identical to v1.
- The positive run reproduces 2048/2048, 749,512 nodes, 0 failures, VERIFIED.

Remaining issues are non-blocking:
- W1 and W2: wording repairs in WP147_PROOF.tex, each with an exact counterexample.
- L1: a new liveness defect. The run can hang after a worker dies because the workers ignore SIGTERM. The mechanism is confirmed by a causal mutant, and the hang never produces an acceptance.

WP147 still needs Team A's independent kernel replay and its audit, and master review. G, OPT and Lean remain open, and E1 is not excluded.

### 1 Manifest pins at 65d74da — SOUND

pin_check.py (own, git blobs): 87 checks, 0 failures. 18 file entries match their blobs (sha256, bytes, LF-only). The committed_at blobs and the 3 master entries (04b96a7, 00050cf) match. v2 67d20201...f068, certificate b91dc884...588f. The 76 unpinned files are unused by the proof.

Repair / gap: None

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/wp1-repaired-check/pin_check.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/wp1-repaired-check/pin_check_out.txt

### 2 Guards: nine false-acceptance cases, own fuzzing, acceptance-path proof — SOUND

All 9 Team A cases plus the tenth are rejected with invalid-option, exit 2. Own fuzzing: 108 CLI rows with 0 nonconforming; 29 targeted and 20,000 random decide() mutations with 0 violations; 5 hostile pools and real SIGINT/SIGTERM/process-group SIGINT all rejected. A line-by-line proof (REPORT.txt 2c) shows that VERIFIED plus exit 0 implies all N >= 1 tasks returned exactly once and complete (stack emptied, no failure). New liveness defect L1: after a worker death the run hangs in 4 of 10 repetitions, with 0 accepts. Mechanism: the workers ignore SIGTERM, which CPython's broken-pool cleanup uses. Causal control: the mutant hangs 0 times in 10. Information: -h exits 0 with no VERIFIED line; a stale VERIFIED log survives an option error.

Repair / gap: L1 (non-blocking): have the workers ignore only SIGINT and SIGBREAK, or kill() the pool processes on error before shutdown. Acceptance must be read as stdout VERIFIED plus exit 0, never from a log.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/wp1-repaired-check/v2_cli_attack_out.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/wp1-repaired-check/v2_decide_fuzz_out.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/wp1-repaired-check/v2_signal_test_out.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/wp1-repaired-check/die_repeat_out.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/wp1-repaired-check/die_repeat_mutant_out.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/wp1-repaired-check/stale_log_test_out.txt

### 3 v1 -> v2 diff — SOUND

diff_v1_v2.py: 18 checks, 0 failures. rlow, process_box and init_globals are source- and AST-identical, and the constants are identical. The solve_task loop adds only an inert budget guard (default None), a split counter and a comment. The top-level box lists are identical, and the default minw integers are equal. Every other change is a guard, accounting or transport change. The geometric decision path is unchanged.

Repair / gap: None

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/wp1-repaired-check/diff_v1_v2.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/wp1-repaired-check/diff_v1_v2_out.txt

### 4 Positive default run (--procs 2) — SOUND

Reproducibility check of the producer, not independence. 2048 of 2048 tasks complete, 0 missing; nodes 749,512 (closed 374,871, empty 909, split 373,732); 0 failures; both identities hold; VERIFIED; exit 0; 445.1 s on Python 3.14.6. Identical to Team B's record.

Repair / gap: Independence rests on Team A's own kernel replay (run 02), not on this run.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/wp1-repaired-check/positive_run/v2_default_procs2.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/wp1-repaired-check/positive_run/v2_default_procs2.json

### 5 WP147_PROOF.tex vs repairs R1-R6 — REPAIRABLE

Structural check only (no TeX engine): 40 checks, 0 failures. R1-R5 are present; R6 is handled differently but soundly (L >= 3/2 is the hypothesis of lem:req). The article states 147/32, the certificate identity (confirmed by my own recomputation, including orbits of 227x8 and 8x4) and the repaired acceptance rule, with no method-ceiling claims. Two wording errors, each with an exact counterexample. W1: the article says 'total < 17W0' but the code checks nsq*W0; '2 6 1 1 / 3 3 17' with --nsq 18 prints VERIFIED about s_18, which is true. W2: 'no interrupt occurred'; an interrupt hook after all 2048 tasks still gives VERIFIED, which is sound. The article's control 'a worker that dies -> worker-failure' is unreliable on macOS/CPython 3.14 (L1). The v2 hash and the interpreter version are given only by reference.

Repair / gap: Reword W1 to '< nsq*W_0'. Reword W2 to 'no interrupt observed while tasks were pending'. Qualify or fix the worker-death control (L1). Optionally state the v2 sha256 and the orbit structure in the article itself.

Evidence: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/wp1-repaired-check/tex_check.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/wp1-repaired-check/tex_check_out.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-03/wp1-repaired-check/v2_cli_attack_out.txt

