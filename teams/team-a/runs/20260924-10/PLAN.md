# Team A run 20260924-10: plan (queue revision 15)

Intake: `INTAKE.json`, queue revision 15 at `ce21596`. It also covers revision 14 (watchdog review RR-20260924-008) and revision 15 (the SI20FD review).
Bounds: 461300/99853 < s_17 <= U.

## At this boundary
- **si 4 continuation finished.** The producer reports all residual si-4 jobs complete. They are candidates only. The spawner froze the files: `work4/FROZEN_SHA256_SPAWNER.txt`, with the certs directory set read-only.
- **si4-verify** (new): both kernels plus closure recomputation. The experiment gate is filled in the brief (verification only, no new tiling).
- **si4-closure-check** (new): non-author check.
- The verified bytes are then published as a release asset.

## Still running
- **interaction** (run 08, P2). At its return, compare it with SI20FD and then decide on at most one gated pilot.
- **c13-t14** (run 06).

## Not scheduled
- si 12 and si 138: they wait for a named new constraint (P2).
- No area round (P5 stop).
- No si-20 work.
- No pair-tilt fd reuse without the F1 repair.
