<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_2667ff48-83f). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Objection resolution — resolve/wp147-analytic-f1

- resolution: **repair**
- severity_if_defect: statement
- files: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f1/REPORT.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f1/REPAIR_VERIFIER_PROP.tex, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f1/claim.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f1/resolve_checks.py, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f1/resolve_checks_out.json, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f1/controls/, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f1/derived/, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f1/info_run/WP_L1176_256.txt, /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-02/resolve/wp147-analytic-f1/info_run/guarded_147_32_procs1.txt

## Derivation

RESOLVER wp147-analytic-f1: Item 5b (frozen implementation and WP-1)
The harness refused the REPORT.md write, so the report is in REPORT.txt. This text reproduces it in shortened form.

**Object**
- The objection is the finding of worker wp147-analytic (verdict REPAIRABLE).
- It targets Proposition prop:verifier in WP_THEOREM.tex: "if wp_verify.py prints VERIFIED, then (a) and (b) of thm:weights hold, hence s_17 >= Lint/2^K". The proposition places no hypotheses on the program's options.
- Producer: Team B commit 58f2fd1. The frozen copy at 04b96a7 has sha256 30cd14c9...f6836 and is byte-identical to the 58f2fd1 blob.
- I am a non-author of both WP147 and the audit. My own candidate claim is TEAM-A-R02-WP147F1.

**Result: repair; severity = statement**
- As written, the proposition is false. Exact counterexamples are given below.
- The repaired proposition, with explicit hypotheses, is proved.
- The recorded default run satisfies those hypotheses, so WP147 is not refuted.
- Every component of the auditor's finding is confirmed by my own derivation, with two refinements (R-i and R-ii below).

**1. Code-path derivation**
Each fact below was also checked mechanically on the frozen source's syntax tree (checks B1–B14).
- **Only one route to VERIFIED.** The single VERIFIED print is reached only after "if not ok: return 1" and "if fails: return 1". Exit code 0 comes only from the return that follows it.
- **Lemma task (per top-level task).**
  - Each processed box is exactly one of: empty, closed, failure, or split into two children.
  - Hence nodes_i = 2(C_i+E_i+F_i) + Rem_i - 1, where C, E, F count closed, empty and failed boxes and Rem is the stack size at return.
  - Every break in solve_task (lines 176, 180, 186, 192) comes immediately after fails.append.
  - So an empty returned failure list means the stack was emptied and every leaf is closed or empty.
  - The children of a split cover the clipped parent box.
- **Main loop.** Its only break is under len(fails) >= maxfail. With maxfail >= 1, a break implies a failure, so VERIFIED implies the loop ended normally.
- **Tiling.** The breakpoints floor(H*i/g) tile [0,H] when g >= 1. When g <= 0, range(g) is empty and no boxes are created.

**2. Exact counterexamples to the unconditional proposition**
All were observed on the frozen copy with procs 1; each mechanism is derived from the code above.
- **grid <= 0 or tgrid <= 0.** No tasks are created, so every certificate that passes the integer checks is accepted.
  - Certificate "1 10 1 0": L' = 5, W0 = 1, no points.
  - The square [0,1]^2 lies in [0,5]^2 and has weight 0 < 1, so (a) is false.
  - The printed claim s_17 >= 5 also contradicts E1 (U < 5).
- **maxfail <= 0.** The loop stops after the first result, which is task 0.
  - Task 0's clipped box is empty because floor(H/16) < 2^(S-1) = rlow(0).
  - Both "1 10 1 0" and "2 12 1 1 / 6 6 1" are accepted; in the second, [0,1]^2 misses the point (3/2,3/2).
- **nsq -1.** Two certificates are accepted and print a meaningless "s_{-1}" conclusion.
  - thm:weights requires W0 >= 1 and total weight < 17 W0; both fail.
  - nsq = 0 is rejected.
- **Tally.** My matrix has 10 acceptances: the auditor's 9 plus a "grid 0" variant.
  - R-i: 8 of them are genuinely false acceptances, meaning (a) is false.
  - The 2 nsq -1 cases print (a) and (b_{-1}) that are literally true, but the conclusion is meaningless.
- **R-ii (new; affects the wording only).** "2 6 1 1 / 3 3 17" with --nsq 18 is accepted.
  - (a) is true: the centre of any contained square lies in [1/2,1]^2, so the point is within squared distance 1/8 < 1/4 of it.
  - The printed claim s_18 >= 3/2 is true.
  - Hypothesis (b) of thm:weights (17 < 17) is false.
  - So the s_17 form of the proposition needs nsq <= 17. The auditor's guard G3 already covers this.

**3. Repair (proved in REPAIR_VERIFIER_PROP.tex)**
Premises:
- R1: the multiprocessing iterator delivers at most one solve_task value per task, and the loop ends normally only after one value per task.
- R2: every process runs the pinned file.

Statement: assume grid, tgrid, maxfail >= 1 and nsq = n >= 1. If the program prints VERIFIED, then:
- every weight w_i > 0 and W0 >= 1;
- (a) holds, and (b_n) holds: total weight < n W0;
- hence s_n >= L';
- if n <= 17, hypothesis (b) of thm:weights holds and s_17 >= L'.

Proof: follow a required placement through the clipped boxes (lem:clip) to a closed leaf.
- The surely-in points counted along that path are distinct, because each child receives only its parent's undecided list.
- Each counted point lies in the square (lem:surely).
- lem:d4 extends the result to all squares, and thm:weights with 17 replaced by n gives the conclusion.

Section 2 shows that each hypothesis is necessary. The proof depends on lem:d4, lem:clip (for tau <= sqrt2-1) and lem:surely, which I did not re-audit.

**4. Recorded default run**
This rests on premise E: master's execution record default_replay.json.
- Only --procs 4 was passed, so the defaults grid 16, tgrid 8, maxfail 1, nsq 17 were in force. Exit code 0 means VERIFIED was printed.
- The repaired proposition therefore gives s_17 >= 147/32, conditional on E, R1, R2, items 2–4 and the certificate's identity.
- **Independent check from the counters.**
  - R - Rem = 2(C+E+F) - N = 2048.
  - Since R <= 2048 and Rem >= 0, all 2048 tasks were delivered and every stack emptied.
  - WP-1 does not affect this run.
- **Information only (not independent verification).** I reran my guarded copy on the pinned certificate with one worker.
  - It reproduced master's counters exactly: 749512 nodes, 374871 closed, 909 empty, 0 failures.
  - It passed the G4 completeness check and exited 0 after 749.6 s.

**5. Guards (proved sufficient)**
- **G1–G3 suffice.** Reject grid < 1, tgrid < 1, maxfail < 1, nsq < 1 or W0 < 1 before any VERIFIED, and require a non-empty failure list before the loop may break.
- **G4 weakens R1.** Index each result, require per-task Rem = 0, the exact index set and zero failures.
- **G5–G9 are hygiene.** For example, python -O removes only the assert at line 211. That affects which certificate was checked, not soundness.
- **Demonstration copy** derived/wp_verify_guarded.py (sha 04d89024...): information only, not Team B's repair.
  - It rejects all 10 false or meaningless cases and accepts the true controls.
  - I built two mutants of both copies: a truncated stack and skipped tasks. The frozen copy accepts both on a false certificate; the guarded copy rejects both.

**Replay**
Run `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-02/resolve/wp147-analytic-f1/resolve_checks.py`. Expected: 37 PASS lines, then "ALL RESOLVER CHECKS PASSED".
- Sections B and C are exact (integers and Fraction).
- Section D is finite sanity models; section E runs the program and is information only.
- The .tex file was checked structurally only; no TeX engine is available.

**Disclosures**
- The producer code was run only as the object under attack, on hash-checked copies.
- I imported none of the auditor's checkers and did not read the Python standard-library source; R1 is stated as a premise.
- Negative control: 147/32 < U < V, so E1 is not excluded.

**Remaining gap**
- **Blocked:** the WP-1 check against a pinned repaired Team B commit waits on handoff B-20260923-003. Team B's HANDOFF.md says that commit will follow its audits. When it arrives, run wp1_cli_matrix.py --verifier and the mutants, and rerun the 147/32 certificate.
- **Still pending:** items 1–4, the item-6 replay, the article gaps and master review.
- **Unresolved:** G and the Lean objective.
