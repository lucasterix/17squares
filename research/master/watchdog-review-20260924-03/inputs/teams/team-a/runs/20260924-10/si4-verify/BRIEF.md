# Brief: si4-verify (queue A-20260923-007 revision 10: verify the adopted si 4 continuation before any claim)

Object (frozen by the spawner, read-only, chmod a-w):
`teams/team-a/runs/20260924-06/c14r3-moving/work4/certs/`. The sha256 values are in
`work4/FROZEN_SHA256_SPAWNER.txt`. The continuation ran `cont_rt.py` (mov-d producer code plus the mov-a rt_run guard;
pins are in work4/COPIED_SHA256.txt and START_SHA256.txt) on copies of the cff8876f job state.

The producer log (`work4/run_si4.log`) reports every si-4 L2-residual job complete (open 0):
- {a,h,h} = {0e001e11, 0e111e22, 0e111e22}, class mpm, with mmp DERIVED by symmetry;
- {c,h,h} = {0e111e11, 0e111e22, 0e111e22}, classes ppp, ppm, mpm, pmm, mpp, mmm, with pmp and mmp DERIVED.

The master's rule (queue rev 15): these stay CANDIDATES until immutable certificate bytes, verification by both
kernels and closure coverage are delivered. Never substitute mutable files. Report symmetry transfers explicitly.

Experiment gate (verification of an already finished bounded computation; no new tiling):
- **Target:** the si 4 L2 residual (2 multisets, 7 sign classes at cff8876f) under the merge's keyed closure rule.
- **Added information:** the new certificates only.
- **Pilot limit:** kernel verification of the 11 frozen files, with at most 3 concurrent processes.
- **Stop condition:** any FAIL, UNSUPPORTED or kernel disagreement stops the claim for that job.

Tasks:
1. Check every file against FROZEN_SHA256_SPAWNER.txt. For the jobs that started from cff8876f state, confirm that
   the original records are byte-identical prefixes, or explain why they are not. Confirm that the derived (symmetry)
   files are genuine certificate files for their own sign class, not merely pointers.
2. Run **kernel B**, the byte-identical `c14x_verify.py` (930223c9...), and **kernel A**, the non-author `xa_replay`
   plus `kc` for triples as pinned in `c14r3-moving/kernels/` (sha256 equal to c14r2-merge/CODE_SHA256.txt), on
   every file. Use restartable views as the merge did (see c14r2-merge/kB_views.py and kA_run.py).
   Record per job: complete, leaves and the verdict of each kernel. Both kernels must agree.
3. Recompute the si 4 closure with the merge's closure rule, on the cff8876f collection plus these verified jobs,
   in both modes (L1 decoupled, L2 coupled). Deliver the exact new open list for si 4: empty, or the exact residual.
4. Package the verified bytes list (path and sha256) for a release. The spawner publishes it.
5. Controls: E1 lies outside C14, and the witness controls of the merge still hold.
Deliver `claim_c14r3_si4.json` (candidate; conditional on C14-TOK/C14X, with TRI for triples; the round-2 merge
admission is pending) and the full report with the relevance section (validity stage, gain versus accepted scopes,
remaining gap, proposed decision). Bounds: 461300/99853 < s_17 <= U.
