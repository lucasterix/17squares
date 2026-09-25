# Team B run 20260925-01 — wave 15 (queue revision 28): SN-REDOCK functionality pilot

Receipt: `INTAKE.json` (source `6943f6e`, queue revision 28). Planning boundary:
nothing was running. Stage 2b was delivered at `7ce1b581`; RETRO repairs at
`bdf5c334`.

B-20260923-004 rev 11 authorizes SN-REDOCK for implementation, Stage 0, smoke and
Stage P only (brief `research/master/construction-gate-20260925/TEAM_B_NEXT.md`).
Stage W is NOT authorized.

## Workflow (one pipeline; hard gate between the check and the pilot)

1. `snredock` part 1 (`prompts/snredock-impl.md`):
   - the new versioned engine `sn_redock_v1.js`, which calls core_v1.js
     unchanged;
   - the admission and retention wiring;
   - the controller with enforced caps and a durable ledger;
   - the immutable `prereg.json`, which carries:
     - P1-P3: functionality gates, a balanced alternating order and full pins;
     - M4: k and the short-neighbour graph are recomputed from actual poses;
       group labels are only a parametrization;
     - the fixed thresholds 80/100 and 10/100;
     - the rule for the final limits, which uses smoke cost only.
   - No stage runs in this part.
2. `snredock-codecheck` (non-author; `prompts/snredock-checks.md`): pins,
   parametrization, M4 reproduction, the duplicate rule, admission wiring,
   controller and prereg. It ends with `VERDICT: PASS|BLOCKING`.
3. Only if PASS: `snredock` part 2 (`prompts/snredock-pilot.md`).
   - Stage 0 (<= 10 CPU-min), smoke (<= 10), `prereg_final_limits.json`, then
     Stage P (<= 30; E1V's six pieces at V; 100 P1 mild + 100 P2 scramble).
   - Totals: <= 50 CPU-min, <= 60 elapsed min, <= 3 processes.
4. `snredock-pilot-check` (non-author verdict on the executed pilot).
If BLOCKING, the workflow stops before any stage runs. The spawner then plans a
versioned repair and a re-check.

## Construction track record

Ten formulations plus the RETRO calibration, and no L < U. SN-REDOCK is a new move
space: rigid re-docking of short-neighbour groups. This pilot tests only the
functionality of the engine on known E1V pieces. A pass authorizes nothing further;
the master decides about Stage W.
Launched as workflow run `wf_8ba9ab06-0ef` (hard gate: the pilot runs only on `VERDICT: PASS`).
