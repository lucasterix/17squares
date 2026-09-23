# Resume plan after the weekly usage limit (reset 2026-09-25 14:00 Europe/Berlin)

State at the stop (committed): run `20260923-03`, research wave `wf_35245cf2-1fb`
and C14 round 2 `wf_d7dc328a-fff`.

| Worker | State | Resume action |
|---|---|---|
| c14-orbit20 | DONE (Lemma S1 kills all si-20 witnesses; partial tiling) | resolve the xaudit GAP on LOST; extend the tiling (pp, pm, mm) of R14 ∧ X14 + S1 to the full domain |
| xaudit-c14-orbit20 | DONE (one GAP: LOST) | one resolver |
| c14r2 mov-b | DONE (si 166, 168 closed, decoupled) | include in the merge |
| c14r2 mov-c | DONE (si 182 decoupled; si 185 coupled only) | include in the merge; si 185 waits for the coupled kernel |
| c14r2 const12, mov-a, mov-d, mov-coupled | INTERRUPTED (partial certs local, logs committed) | relaunch each from its own directory; the driver's summaries let it skip completed jobs |
| c14r2-kernelA-coupled | INTERRUPTED (DERIVATION.md, code partial) | relaunch; finish the derivation, validation and per-job verdicts |
| c14r2-merge | never started | run after the shards and the coupled kernel |
| c13-residual-2 | INTERRUPTED (C13_RESIDUAL2.txt partial) | relaunch from its files |
| rd-zone-2 | INTERRUPTED (RD_ZONE2.md partial) | relaunch from its files; the target must add a domain OUTSIDE the accepted CM9 cube (tilts <= 9) |

Relaunch mechanism: re-invoke each workflow with its `scriptPath` and
`resumeFromRunId` (completed agents return cached results). The scripts are
`20260923-03/launch_c14r2.js` (run `wf_d7dc328a-fff`) and
`20260923-03/launch_research2.js` (run `wf_35245cf2-1fb`). Tell each resumed
worker to read its own INTERRUPTED.md and continue.

New work under queue revision 4, after the reset:
1. **A-20260923-007:**
   - a compact C14-TOK/C14X dependency audit for master (reuse the existing
     audits: xaudit-fourteen-core, xaudit-c14-struct-decide, the resolvers);
   - an accessible certificate package. Options: a GitHub release asset with
     compressed certs, or a deterministic reconstruction with exact commands
     and expected hashes. This NEEDS THE USER'S DECISION on uploading
     hundreds of MB.
2. **A-20260923-006:** a versioned admission release (A7-A10 + R2, strict
   grammar, pinned U digest, -O-safe tests), then a non-author diff check.
3. **A-20260923-008:** when B pushes the WP-2 repair (the push watcher will
   ping), run a bounded non-author review.
4. An updated sorted-tilt coverage ledger (coverage-map v3) with CM9, WP147
   and F15 accepted, H16 conditional, and the C14 residual.
