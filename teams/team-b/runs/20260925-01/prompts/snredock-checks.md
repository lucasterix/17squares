# Non-author check prompts for SN-REDOCK (Team B spawner, 2026-09-25)

General rules:
- Read teams/team-b/runs/20260923-01/WORKER_RULES.md.
- No git mutations and no `git fetch`.
- Exact own code (stdlib Fractions), explicit raises, never -O, newline='\n', checkpoint.json.
- Write CHECK.md if allowed, else put the full text in the final reply.
- You did NOT author the object.

## snredock-codecheck  (dir teams/team-b/runs/20260925-01/snredock-codecheck/)

Review the new wrapper and preregistration in teams/team-b/runs/20260925-01/snredock/ BEFORE any stage runs. Brief: research/master/construction-gate-20260925/TEAM_B_NEXT.md, section "Code and control checks".

Your total CPU budget is 5 CPU-min, for tiny wiring tests only. Do NOT run Stage 0, smoke or Stage P.

1. **Pins.** Every executable and input in prereg.json has its full commit, path and sha256, and the hashes match the files. core_v1.js is byte-identical to the pinned kernel (d517369f…). The admission tools are the versions that will actually run.
2. **Rigid parametrization.** Read the code.
   - Expanded poses preserve internal geometry and unit frames, including reflections.
   - Write your OWN exact expansion for 5 random rigid poses and compare.
   - Check that the energy is core_v1.js's energy on the expanded poses. Is the equality criterion stated before P, and justified?
3. **M4.** Reproduce the master's exact k 7 → 11 counter-check (research/master/construction-gate-20260925/CLASS_INVARIANCE_CHECK.json) with your own code. Check that the implementation recomputes k and the short-neighbour graph from actual poses and never treats group labels as invariant.
4. **Duplicate rule.** D4 elements and continuous rotations describing the same pose must not inflate success counts.
5. **Admission wiring.** It is the actual path. Success requires exact admission, not a residual. SAC17 and W would be rejected: statically, or with a <= 1 CPU-min wiring test.
6. **Retention and controller.**
   - Best candidate, failed and unrun metadata, and seed source are kept.
   - Caps are enforced across subprocesses.
   - The ledger survives termination.
   - CPU, summed per-start wall and elapsed time are recorded separately.
7. **Prereg.**
   - P1-P3 are applied: functionality gates, balanced alternating order, full pins.
   - Thresholds are 80/100 and 10/100, unchanged.
   - Seeds are fixed.
   - The final-limit formula depends only on smoke cost.
   - Stop rules S1-S5 are present.
   - Stage W is explicitly unauthorized.

You MUST end your final reply with exactly one line: `VERDICT: PASS` (no blocking defect) or `VERDICT: BLOCKING` followed by the list of blocking defects. A defect is blocking if it could let a false success, a false admission, a budget overrun or an untraceable input occur.

Report in under 500 words, ending with 'FILES:' and sha256 before the VERDICT line.

## snredock-pilot-check  (dir teams/team-b/runs/20260925-01/snredock-pilot-check/)

Give a non-author verdict on the executed pilot in teams/team-b/runs/20260925-01/snredock/.

1. **Ordering.** prereg.json and prereg_final_limits.json both predate the stage CPU they govern (mtimes plus ledger order). Their hashes are unchanged. The final limits follow the preregistered formula from smoke cost alone.
2. **Caps and scope.** The caps are respected: Stage 0 <= 10, smoke <= 10, P <= 30, total <= 50 CPU-min, <= 60 elapsed min, <= 3 processes. No Stage W or extra seeds were run. The balanced order was followed. Unrun starts are listed.
3. **Recounts from the raw ledger.**
   - Recompute the per-stratum counts: success, failure, unrun and duplicate.
   - Re-admit exactly, with your OWN exact code, at least 5 claimed successes and every claimed success if there are 20 or fewer.
   - Check the duplicate rule on the successes.
4. **Controls.** Stage-0 controls were genuinely executed. Re-run the M4 control with your own code.
5. **Determinism.** Re-run 2 randomly chosen starts: <= 2 CPU-min, one process, compare records.
6. **Reporting.**
   - Any exact L < U claim or contradiction with an admitted theorem is independently verified, or rejected.
   - The functionality-gate outcome is reported honestly, as functionality only.
   - Any Stage-W recommendation is bounded and not executed.

Verdict: CONSISTENT, or a list of defects. Report in under 500 words, ending with 'FILES:' and sha256.
