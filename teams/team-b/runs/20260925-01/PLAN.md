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

## Delivery (2026-09-25): SN-REDOCK functionality pilot — P2 FAIL, stop (S2)

- **Code check** `snredock-codecheck`: VERDICT PASS, with non-blocking notes N1-N5.
  It asked for a commit of `snredock/` before the pilot. That did not happen,
  because the workflow ran straight on. Every byte was bound by 39/39 prereg pins
  and 1729 manifest entries, and the pilot check re-verified all of them.
  Process note: in future gates the spawner commits between the check and the pilot.
- **Pilot:** one controller invocation, 153 CPU-s (2.55 min), 174 s elapsed, <= 3
  processes, no cap events and no unrun starts.
  - Stage 0: 11/11 controls pass.
  - Smoke: limits frozen at 200000 evals / 200 steps / 1000 local iterations.
  - Stage P, P1 mild: 100/100, but only 1 distinct packing (E1V) and no
    basin-hopping steps used. PASS as a functionality count.
  - Stage P, P2 scramble: 0/100, best residual 0.0248. FAIL.
  - S2: no demonstrated re-docking functionality. No Stage-W recommendation.
  - All 106 admitted files are E1V re-docked at side <= V (all > U). No S3/S4.
- **Pilot check** `snredock-pilot-check`: CONSISTENT.
  - Ledger hash chain and ordering verified; all 106 successes re-admitted exactly
    with its own code; M4 reproduced.
  - Determinism: 2 random starts replay identically.
  - P2 diagnosis: no evidence of an implementation fault. The best P2 states sit on
    non-smooth rotation kinks, at least 0.53 from E1V.
- **Proposed decision (the master decides):** stop SN-REDOCK at this pilot; reopen
  only with a new mechanism.
