# snredock-codecheck (non-author), SN-REDOCK part 1: PASS

Non-author static review plus tiny own tests (about 12 CPU-s). No Stage 0, smoke or Stage P ran; all 39 pins were unchanged afterwards.

1. **Pins.**
   - All 39 pins match the file bytes. The 14 copied inputs match their `git show commit:path` blobs, and all 11 documents match.
   - `core_v1.js` is d517369f…, identical to the e51c611d blob.
   - The pinned admission tools are the ones that run; no network access.
   - New files have no commit yet: commit them before part 2.
2. **Rigid expansion** (`own_rigid_v1.py`: exact isometry, 5 random rational rotations with reflected 7- and 4-square groups, plus the identity).
   - Engine squares match the exact images within 8.9e-16. Intra-group gaps are preserved exactly.
   - The energy bits (with and without gradient) equal a fresh unchanged core_v1 in 6 of 6 cases; five of them are nonzero.
   - The bit-equality criterion is preregistered and justified: the same function receives the same doubles.
3. **M4** (`own_m4_v1.py`).
   - The master's state is reproduced exactly: k 7→11, edges 13→24, and it stays contained.
   - The code recomputes k and the graph from actual poses. Group labels are only a parametrization.
4. **Duplicates** (`own_duplicate_v1.py`).
   - A quarter-turn re-parametrization, a singleton reflection toggle, a container reflection and a label exchange all compare as "same". A 0.01 shift compares as "different".
   - Each start counts at most once, so redundancy cannot inflate the per-start gate (the proposal's threshold). Decision 1 accepted.
5. **Admission** (`own_wiring_v1.py`, the actual CLI).
   - The engine's identity record is SUCCESS at 4675599/1000000.
   - W and both SAC17 choices, each with a falsely set zero flag, are FAILURE_SIDE_ABOVE_V: their dilated exact sides are all above V.
   - W without the flag gives FAILURE_NO_RIGID_ZERO. S3 is false everywhere.
   - The exact census gives W's ten M2 overlaps and SAC17's single (7,15) and (3,15).
6. **Controller** (own test plan).
   - An injected 1 s cap terminated the engine at 1.19 CPU-s, and the 3 unrun starts were listed with their seeds.
   - After an abrupt controller kill the engine died, the ledger chain stayed intact and the start was marked interrupted.
   - Grandchild CPU is counted. A third process fails with error 1816.
7. **Prereg.**
   - P1–P3 are applied: the P1/P2 order alternates, seeds (1001,i) and (1002,i) are fixed and all 213 RNG states are distinct.
   - The thresholds are 80/100 and 10/100.
   - The final limits depend on smoke cost only.
   - S1–S5 are present, and `stage_W_authorized: false` is enforced.

**Non-blocking notes:**
- **N1.** A killed invocation's CPU is logged only up to its last 5 s heartbeat. Never resume after an abrupt controller death.
- **N2.** `stageP` is not refused after STOP_S3/S4. Never re-invoke it.
- **N3.** The flags omit C13-T135 and the other listed scopes. The pilot check should apply them to the stored exact classifications.
- **N4.** The prereg says the master verifier runs in-process; it actually runs as a subprocess, still within the 3-process cap.
- **N5.** Team A R2 at dad9678a is reachable only via `origin/codex/team-a`. v1.1 (43f9fa9c) changes only the argparse guards.
