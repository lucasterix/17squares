<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_eec18441-e2f). -->

# Objection resolution — resolve/wp1-repaired-check-f0

- resolution: **repair**
- severity_if_defect: cosmetic

## Derivation

RESOLUTION of wp1-repaired-check item 5 (WP147_PROOF.tex vs R1-R6): REPAIR. The repair is to wording only; severity: cosmetic.

WP147_PROOF.tex at 65d74da (sha256 6dec42b0...31aa1) derives s_17 >= 147/32 from its lemmas and one premise: the pinned wp_verify_v2.py (67d20201...f068) prints VERIFIED and exits 0 on the certificate (b91dc884...588f). Four descriptive sentences are literally false, each with an exact counterexample. No inference uses any of them. The replacement text is in wording_repair.tex (RW-1 to RW-5). Line numbers below refer to the 65d74da blobs.

1. What the proof uses.
- prop:verifier needs, for every top box B0, that its task returned status 'complete' for its own box; then lem:cover and lem:nodup apply.
- It also needs these exact checks: G-invariance, sqrt2-1 < T_M, the tiling of D, and total < nsq*W0 for (b).
- VERIFIED is printed only at line 602. That line comes after traverse (584), decide (586) and "if not verdict: return" (598).
- decide() accepts (line 468) only if there are no problems, 0 missing tasks, N >= 1 complete tasks (complete = N), 0 failures and no error. A duplicate id or a wrong box counts as a problem.
- So each id 0..N-1 has exactly one result, carrying its own box, status 'complete' and both tree identities.
- In solve_task, the status stays 'complete' only if the stack emptied and the failure list is empty. The budget break changes the status. Every other break, and every give-up, comes right after a fails.append. That is exactly the hypothesis of lem:cover.
- The statement and proof of prop:verifier never use interrupts, dead workers or "17W_0".

R6 is sound as well:
- lem:clip needs only c_x >= r(tau). lem:contain gives this for every contained square.
- prop:verifier needs only c in [0,L'/2]^2 and tau <= sqrt2-1 < T_M.
- Neither needs L' >= 3/2. The article's stronger hypothesis holds (150528 >= 49152) and is checked.

2. W1 (confirmed).
- Line 375 says VERIFIED only if total < 17W0. The code (line 294) checks total < nsq*W0, where nsq is the value of --nsq, default 17 (line 509).
- Counterexample X1a: the certificate "2 6 1 1 / 3 3 17" with --nsq 18 --grid 1 --tgrid 1 gives VERIFIED and exit 0, with total = 17 W0. X1b is the auditor's B43.
- The printed claim s_18 >= 3/2 is true: the centre c lies in [1/2,1]^2, so |c - (3/4,3/4)| <= sqrt2/4 < 1/2.
- thm:main passes no --nsq, so n = 17. (b) also holds directly: 16,973,646,912 < 17*10^9.
- Repair RW-1: "total < nsq*W0 (default 17)".

3. W2 (confirmed and sharpened).
- Interrupts are checked in only two places: at the top of each loop pass while tasks are pending (line 387), and after the loop if tasks are still pending (line 409).
- decide() ignores INTERRUPTED. The handlers only append, and stay installed to the end.
- Counterexamples:
  - X2a: the test hook set to N = 1.
  - X2b: the auditor's B44.
  - X2c: a real SIGINT is delivered to the verifier process after traverse() returns. INTERRUPTED = [2], and the run still prints VERIFIED and exits 0.
- A worker that dies after all N results have arrived fails no future. This is derived from CPython's _terminate_broken, not exercised.
- This is sound, because acceptance still needs all N tasks complete.
- Repair RW-2: interrupts found by the loop's checks, and exceptions or a broken pool on a collected task, give a rejection. Later interrupts or worker deaths cannot cause a rejection.
- The auditor's wording is correct if "observed" means "found by those checks". An interrupt that arrives during the final wait is not found.

4. W3 (new).
- The article says "Any other outcome prints NOT VERIFIED and exits nonzero". This is false:
  - X3a: -h exits 0 with no verdict line.
  - X3b: a 5000-digit token raises an uncaught ValueError at line 258. The run prints a traceback, exits 1 and prints no NOT VERIFIED line; the --log file stays at RUNNING.
  - L1 below: the run can fail to terminate.
- This is harmless, because none of these prints VERIFIED.
- Repair RW-3.

5. L1 (confirmed; liveness only, not soundness).
- Mechanism, from CPython 3.14.6 process.py lines 482-498 and 565-568:
  - on a broken pool, the pending futures get BrokenProcessPool;
  - every worker then gets Process.terminate(), which sends SIGTERM (popen_fork.py line 61);
  - each worker is then joined.
- v2's worker_init (lines 220-226) ignores SIGTERM. A survivor that is already initialized therefore stays alive, so the join blocks, and shutdown(wait=True) (line 417) blocks with it.
- X4 results: the pinned code hung in 2 of 6 runs, both when the survivor had already processed tasks. An initializer that does not ignore SIGTERM hung in 0 of 6. No run printed VERIFIED.
- Team B's control record does not name the interpreter or platform.
- Repair RW-4 qualifies the bullet. A code fix (ignore only SIGINT/SIGBREAK) is optional and would change the pinned hash.

6. Identity items given by reference: not a gap.
- The article, the manifest (7c4269b4...) and v2 are pinned together at 65d74da and agree.
- Optional RW-5 adds, inline: the v2 sha256, Python 3.12.10, and the orbits 227x8 + 8x4 (recomputed exactly).

SUFFICIENCY.
- After RW-1 to RW-4, every sentence of the acceptance paragraph and of the control bullet is true of the pinned code.
- The proof of prop:verifier uses exactly the conjuncts of section 1, and RW-1 to RW-3 keep them.
- thm:main, prop:verifier and all lemmas are unchanged.

REPLAY (worktree root, /opt/homebrew/bin/python3):
- resolve_check.py -> "54 checks, 0 failures".
- run_counterexamples.py -> "22 rows, 0 unexpected". This runs v2 only as the object under attack, on a sha256-checked copy, and is never evidence for 147/32.

REMAINING.
- WP147 still needs Team A's independent kernel replay and its audit, then master review.
- G is open.
- 147/32 < 4.6755 < U, so E1 is not excluded.
