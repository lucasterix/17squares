# Brief: c14r3-moving (A-20260923-007 rev 5: finish the moving residual si 4 and si 138; new coverage)

Ledger: `teams/team-a/runs/20260924-06/c14-residual-ledger/LEDGER.txt` (section "Next concrete obstacles").
At L2 the open moving residual is:
- **si 4:** {a,h,h} with only sign class (a-,h-,h+) open, job mtriples_04_0e001e11-0e111e22-0e111e22_mpm (31 open
  time-limit boxes); and {c,h,h} with 6 sign classes (ppp and ppm partial; pmm/mpp/mpm/mmm not started; about 8-9
  CPU hours). The obstacle is TIME only; there is no LP-feasible centre.
- **si 138:** 11 multisets, all containing hole cell E = 1e220e22. The obstacle is COST; there is no exact witness.
  Partial resumable jobs and cost estimates are in the ledger; the sources are c14r2-shards/mov-a and mov-d RESULT_RUN04.md.

Rules:
1. **Never resume a shard in place.** `c14r2-merge/certs` hard-links the shard working files, and the released
   bytes must stay frozen. Copy the job state and code you need into your directory. Pin the code by sha256 against
   the committed shard `COPIED_SHA256.txt`. Use the byte-identical producer tiler/verifier and the mov-a `rt_run.py`
   flt_lp guard.
2. Run si 4 first (smallest). Then run si 138 in order of estimated cost, with at most 3 concurrent processes and
   checkpoints.
3. Every new or deepened certificate must be verified by BOTH kernels:
   - kernel B, the byte-identical c14x_verify.py (930223c9...);
   - kernel A, the non-author xa_replay, plus kc from c14r2-kernelA-coupled for coupled/triple levels, pinned.
   Recompute the closure for si 4 / si 138 with the merge's closure rule. Report per multiset and sign class what
   closed and at which level (L1 decoupled, L2 coupled).
4. Deliver the new certificates, both kernels' verdict files, an updated open list for si 4 and si 138, and
   `claim_c14r3_moving.json` (candidate; conditional on C14-TOK/C14X and the coupled rows).
5. If a job turns out to have an LP-feasible centre, extract and exactly verify a relaxation witness instead of
   burning time.
6. Controls: E1 lies outside C14. Keep the witness controls.

Bounds: 461300/99853 < s_17 <= U. Report exact residuals; no percentages.
