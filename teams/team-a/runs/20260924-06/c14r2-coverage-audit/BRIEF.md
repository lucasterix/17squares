# Brief: c14r2-coverage-audit (non-author coverage audit of the round-2 merge; A-20260923-007 rev 5)

You did not write the merge or any shard. Object: `teams/team-a/runs/20260923-03/c14r2-merge/` at cff8876f
(RESULT.md, REPORT.txt, OPEN_SET_R2.json, open_signs.json, r2_closure.json, r2_integrity.json,
MERGED_R2_CERT_MANIFEST.json, kA_out/, kB_out/ on disk (gitignored; byte list with sha256 in RELEASE_R2_FILES.txt),
certs/ on disk). Inputs: C14X.md / C14-TOK definitions (accepted scoped C14-FOUND at f2ed548 where applicable).

1. Integrity: every manifest entry's sha256 matches the bytes on disk (certs/ and origins); RELEASE_R2_FILES.txt
   matches; the release tar (scratchpad copy may not be readable; if not, say UNVERIFIED) is not needed.
2. Recompute the closure yourself, with your own code (do not import r2_closure.py or make_open_set.py):
   from the per-job complete/incomplete verdicts of kernel A (kA_out, plus the coupled extension verdicts in
   teams/team-a/runs/20260923-03/c14r2-kernelA-coupled/) and kernel B (kB_out), derive for every constant orbit
   (21) and every moving orbit (190) the open multisets/sign classes in two modes: decoupled only; coupled allowed.
   Compare with OPEN_SET_R2.json / open_signs.json. Any difference is an objection.
3. Check the closure logic itself: which multisets/sign vectors must be covered for an orbit to be excluded,
   the symmetry reduction, and that a job counts only if BOTH kernels report it complete (state the criterion used
   and whether any job counts on one kernel only).
4. Reconcile with the earlier preliminary file r2_closure_prelim.json (if present): it reportedly gave a
   "two-kernel" residual of fifteen moving orbits (4, 8, 30, 111, 112, 120, 123, 136, 138, 155, 166, 168, 182, 185, 186),
   while the final merge reports moving open {4,138} with coupled and {4,111,120,138,185} decoupled. Explain exactly
   what changed (e.g. kernel-B views completed later, coupled rows now checked by kernel A) per orbit.
5. Controls: E1 outside C14; the witness controls.
Verdict per item SOUND / REPAIRABLE / FAILED / UNVERIFIED. At most 2 compute processes.
