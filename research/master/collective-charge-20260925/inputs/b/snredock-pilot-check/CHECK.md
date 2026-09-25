<!-- Transcribed verbatim by the Team B spawner on 2026-09-25 from the snredock-pilot-check final
reply (workflow wf_8ba9ab06-0ef); its CHECK.md write was blocked. -->

**snredock-pilot-check (non-author): CONSISTENT**

I did not write CHECK.md, because this agent may not write report `.md` files. The full CHECK text follows; please save it. My only writes went to `teams/team-b/runs/20260925-01/snredock-pilot-check/`, and `snredock/` is unchanged. All code is my own, the exact parts use Fractions, and nothing ran with -O. Total cost was about 5 CPU-s. I made no git mutations.

1. **Ordering.**
   - My own parse of the ledger (8a0d6d58…) finds 1169 events in one invocation, with the hash chain and seq intact.
   - `prereg.json` (ae0d62fa…) was written 21 minutes before the invocation.
   - The final limits (dbd86172…) sit at ledger seq 125, between the last smoke event (124) and the first Stage-P start (127). The file's mtime is before the first P task.
   - Both hashes are unchanged.
   - An exact re-evaluation of the formula, using only the logged smoke costs, gives 200000/200/1000. The per-start budget covers 8.3 times the 200000-evaluation ceiling, so the ceiling binds.

2. **Caps and scope.**
   - CPU use was 0.25 (Stage 0), 0.15 (smoke) and 2.15 (P) CPU-min, 2.55 in total, over 2.89 elapsed minutes. No cap or stop event occurred.
   - Tasks ran strictly one after another: 332 exited 0, and c4_kill was killed by design. Task CPU plus controller CPU plus the small helper jobs adds up to the total.
   - Start ids, seeds, caps and job files match the prereg lists, in the balanced order. There were no extra starts and no Stage W, and nothing was unrun or interrupted.
   - The at-most-3-processes limit is not visible in the ledger. It is shown by the Job Object setting and by control c4_spawn_two (error 1816).

3. **Recounts.**
   - P1: 100 successes, of which 1 is distinct. P2: 0 successes and 100 failures (54 stopped at max_steps, 46 at max_evals).
   - No two starts share initial poses; the closest pair differs by 0.045.
   - Gate: P1 PASS, P2 FAIL, so S2 applies. This matches the ledger.
   - I re-admitted all 106 claimed successes exactly with my own checker (unit frames, containment, pairwise separating axes). All are feasible with side ≤ V and side > U.
   - For U < 4675599/1000000 I used my own proof: Descartes' rule gives exactly one root in (9351/2000, V), and then the sign of the polynomial at L decides.
   - Every exact file is within 8.4e-13 of its engine record.
   - My checker rejects W (10 overlaps), SAC17− at (7,15), SAC17+ at (3,15) and the forced files. It accepts E1V.
   - Duplicate rule, reimplemented: all 100 P1 successes match P1-000 within 8.7e-5 in position and 2.6e-4 rad (tolerance 1e-3). P1-000 itself equals E1V within 5e-5.

4. **Controls.**
   - All 11 Stage-0 tasks have begin/end entries in the ledger, a pid, CPU > 0, logs and matching result hashes.
   - All 128 control outputs were written inside the Stage-0 window.
   - My own M4 re-run from the Git blobs gives k 7→11 and edges 13→24, stays contained, preserves distances and relative frames, and equals the master's state exactly.

5. **Determinism.** I re-ran two starts drawn at random from OS entropy, P1-074 and P2-073 (0.86 CPU-s). The records are identical apart from cpu_us and wall_ms.

6. **Reporting.**
   - There is no L < U claim and no S3 or S4.
   - My exact classification of all 106 files gives k = 7, 13 edges and 6 components, the same as E1V and as stored.
   - The admitted-theorem conclusions hold: EXT461, F15, H16W105, CM9 and H16-R3.
   - The hypotheses of four theorems fail, so they do not apply:
     - C13-T135 needs k = 4.
     - SI20 needs k = 3.
     - S1J-78 needs a larger tilt: the maximum tan(t/2) here is 0.362, below 0.385.
     - WALL-ADAPTIVE-CORE needs L ≤ 2337/500.
   - The report presents the gate as functionality only and makes no Stage-W recommendation. I recomputed every number in it.

**Was the P2 failure an implementation fault?**
- The start generator, reseat, flip and move probabilities match the prereg, by code and by the observed ranges.
- The rigid gradient agrees with finite differences at generic states (relative error 1e-7).
- The best P2 states sit on nonsmooth kinks in rotation (the two one-sided derivatives have opposite signs). That explains the finite-difference mismatch in v1.
- No best P2 state comes within 0.53 of E1V (a lower bound) under any container symmetry.
- So there is no evidence of a fault, though this does not prove there is none.

**Non-blocking notes:**
- **Provenance.** `snredock/` is still uncommitted at HEAD f90b7b1e. Its bytes are bound by 39/39 pins, 11/11 documents and 1729/1729 manifest entries, all re-verified now. The spawner should commit both directories and re-run `pc_pins_manifest_v1.py` on the checkout.
- **Unencoded scopes.** MULTI-NOTCH, FULL-COLUMN-FENCE, UNIT-CHORD-FENCE and THREE-CORE-BUDGET are not encoded, here or by the producer. No claim depends on them.
- **P1 pass.** P1 passes by counting 100 starts that reached one packing with zero basin-hopping steps. This is the preregistered rule, and S2 is unchanged either way.
- **Superseded file.** `pc_fd_grad_v1.json` has PASS false; v2 supersedes it.

Verdict: CONSISTENT.
