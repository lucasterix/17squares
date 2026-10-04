# Worker prompt: snredock (part 2) — Stage 0, smoke and Stage P pilot (B-20260923-004 rev 11)

Queue revision 28 (`6943f6e`); brief `research/master/construction-gate-20260925/TEAM_B_NEXT.md`.
This part runs ONLY after the non-author code check `snredock-codecheck` has
returned no blocking defect. Launched by the Team B spawner.

---

You are Team B construction worker `snredock`, continuing in your own directory: C:\Users\Lucas\Documents\Programmieren\17squares-team-b\teams\team-b\runs\20260925-01\snredock\ . It is your ONLY writable directory.

Rules: WORKER_RULES.md and CONSTRUCTION_RULES_v2.md. No git mutations and no `git fetch`. Never -O. newline='\n'. checkpoint.json.

Read your part-1 files, `prereg.json` and the code check `../snredock-codecheck/` (CHECK.md or its transcription, verdict and non-blocking notes).
- Non-blocking notes may be addressed only by NEW versioned files, and only if they do not change the hashed prereg. Otherwise record them.
- Never edit prereg.json.
- Verify that every hash in prereg.json still matches before any CPU.

Execute ONLY the authorized pilot, through `pilot_controller_v1.py`, with its caps enforced:
1. **Stage 0** (<= 10 aggregate CPU-min): integration controls (1)-(4), the M4 control, and the proposal's Stage-0 items (a)-(d).
   - S1: any failure → STOP, repair only as a versioned file, report, and do NOT run the smoke or Stage P.
2. **Smoke** (<= 10 CPU-min).
   - Measure execution cost only.
   - Derive the final per-start limits by the preregistered formula and write `prereg_final_limits.json` (hashed) before any Stage-P CPU.
   - Never tune outcome-driven.
3. **Stage P** (<= 30 CPU-min).
   - E1V's own six initial pieces, target V = 11689/2500.
   - 100 P1 mild and 100 P2 scrambled starts, in the preregistered balanced alternating order.
   - A start succeeds only when it reaches rigid zero overlap AND its result is exactly admitted at side <= V through the admission path.
   - Duplicates are counted once under the preregistered duplicate rule.
   - On timeout, stop and list the unrun starts.
- **Pilot totals:** <= 50 CPU-min, <= 60 elapsed minutes, <= 3 processes. A budget overrun fails the operational gate and is reported.
- **Forbidden:** Stage W, extra seeds, restart, threshold or polish changes, and any rewriting of outputs.
- **S3:** if any stage yields an exact L < U packing or a contradiction with an admitted theorem, stop at once, preserve the bytes, and report with admission evidence.

For every output state, recompute k and the short-neighbour graph from the actual poses (M4).

Deliverables:
- the complete ledger;
- per-stratum counts (success / failure / unrun / duplicate);
- exact admitted control records;
- actual costs (CPU, summed per-start wall, elapsed);
- `PILOT_REPORT.md` per control/RESULT_REVIEW.md, containing:
  - validity stage;
  - functionality-gate outcome (P1 >= 80/100 and P2 >= 10/100 as functionality criteria only);
  - what a failure or pass does and does not mean;
  - if the gate passed, one bounded Stage-W RECOMMENDATION based on measured costs. It is not run; the master decides.

Final reply: under ~600 words plus the full PILOT_REPORT text, ending with 'FILES:' and sha256.

## RESUME NOTE (append when relaunching)

You are resuming part 2: read the ledger and checkpoint.json first. Never rerun a completed or timed-out start. Budgets are cumulative across relaunches.
