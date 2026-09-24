<!-- Materialized by the Team A spawner from the worker's structured final output (wf_4170cbe7-b0b). -->

# Result — c14r2-resume:mov-d (resumed in run 20260923-04)

## Summary

Resumed shard mov-d (si 4 and si 136). Everything here is conditional on C14-TOK and C14X. si 136 remains closed in decoupled mode (verify_v1). For si 4, 6 more open 3-multisets were closed during the resume, all with decoupled triple jobs: {h,h,d}, {h,h,e}, {b,h,h} and {h,h,h}, where h = 0e111e22. A restricted run of my byte-identical verifier copy (verify_v2a) passed with 0 failures: 48 triple jobs are complete, 9 of them derived by symmetry, with 4.31M exact leaves. After that run, si 4 has 4 verified open multisets: {a,h,h}, {b,c,h}, {c,h,h} and {c,h,e}. {b,c,h} and {c,h,e} already have complete certificates from run 03 that have not been verified yet. {a,h,h} has one sign job left (mpm, 31 open boxes that hit the time limit). {c,h,h} needs about 8-9 CPU hours. Two new producer tools are disclosed: c14x_cont.py (continues a job in checkpointed slices) and c14x_msymm.py (derives a job by swapping squares in the same cell). The machine was very heavily loaded, so the full verification was replaced by the restricted run. Nothing is running now.

## Report

# c14r2-shards/mov-d -- REPORT (C14 round 2, moving-hole structures si 4 and 136)
(The harness refuses REPORT.md, so this is REPORT.txt.) Producer: Team A worker mov-d, runs 20260923-03 (interrupted) and 20260923-04 (this resume). Directory: teams/team-a/runs/20260923-03/c14r2-shards/mov-d/. Input certificates: c14-merge/certs @ cbdaffe (hard links, sha256 checked). Code: c14-struct-decide @ 08b11ad, byte-identical copies (COPIED_SHA256.txt).

## Claim / experiment
- Family: the C14 residual tiling of the typed relaxation R14 AND X14 (C14X.md), in decoupled mode, for the moving-hole patterns si 4 and si 136 only (an explicit list, not a range).
- Status: COMPUTED_RIGOROUS for the certificate facts below. Every exact Farkas leaf was re-checked by my byte-identical copy of the producer verifier c14x_verify.py. The non-author kernel A has NOT yet re-checked the round-2 certificates.
- These facts are CONDITIONAL on C14-TOK and C14X, which are candidates and not master-accepted. They say nothing about the unrestricted problem.
- Domain:
  - Packings at L <= V = 11689/2500 in class C14: exactly three unsigned tilts lie in (1/64, pi/4] and the rest are <= 1/64.
  - C14-TOK/C14X reduce this class to the moving-hole pattern si.
  - A "multiset" is the set of region cells of the three tilted (T) squares.
  - Tilt boxes are in m = tan(t/2), over [1/128, 41422/100000].
  - Interiors are disjoint and boundary contact is allowed (as in C14X.md).
- Statement:
  - For si 136, no region multiset of the three T squares admits a feasible point of the relaxation. All 50 open 3-multisets of the merged OPEN_SET are closed.
  - For si 4, the open 3-multisets fall from 59 to 4 (verified). Complete producer certificates also exist for 2 of those 4, but they have not been verified yet (see below).

## Per structure
- si 136: CLOSED (decoupled). Evidence: verify_v1.log from run 03 (VERIFY PASS, 0 failures, closure 0 open).
- si 4: OPEN. The restricted verification verify_v2a (VERIFY PASS, 0 failures) leaves 4 open multisets: {a,h,h}, {b,c,h}, {c,h,h}, {c,h,e}.
  - Cell names: h = 0e111e22 (the fixed-hole cell (1,2)), a = 0e001e11, b = 0e001e22, c = 0e111e11, e = 0e011e22.
- Producer state for si 4:
  - {b,c,h} and {c,h,e}: all 8 sign jobs are COMPLETE (stage t1, run 03; 6.72M and 4.61M leaves). Verification is pending; it was too heavy for the loaded machine in this session.
  - {a,h,h}: 6 of 8 sign jobs are complete (ppp, ppm, pmm, mpp, mmm computed; pmp derived).
    - mpm has 31 open time-limit (T) boxes; mmp will be derived from mpm once it completes.
    - Obstacle: time only. No LP-feasible centre was found, and every open box is a T box.
  - {c,h,h}: ppp has 19 T boxes and ppm has 22.
    - pmm, mpp, mpm and mmm are not started; pmp and mmp will be derived.
    - Obstacle: time only, about 2 min per T box, an estimated 8-9 CPU hours in total.
- Why every open multiset needs its own triple job:
  - The decoupled pair h-h has an LP-feasible centre near 42.5 deg for signs mm, mp and pm.
  - The pairs a-h, b-h, c-h, h-d and h-e are each feasible for some signs.
- Closed and verified this session: {h,h,d}, {h,h,e}, {b,h,h}, {h,h,h}. From run 03, now also verified: {b,h,d}, {h,d,e}.

## Proof / certificate
- Each complete job tiles its F-domain (the product of the singles' open leaves) by boxes. Each box carries an exact Farkas tree that branches over all options of valid disjunctions (C14X.md).
- A multiset is excluded when some sub-multiset is excluded for every sign (verifier function closure_of).
- An excluded multiset has no feasible configuration of the relaxation, and hence no actual packing of that type exists.

New producer-side tools (disclosed). They are not evidence by themselves; the unchanged verifier re-checks everything they produce.
1. c14x_cont.py continues a job in checkpointed slices.
   - A job stopped by its time limit keeps its "T" boxes, which are unexamined nodes of the bisection tree of its initial boxes.
   - Tiling them further and appending the new leaves keeps a bisection refinement, which the verifier's covers() accepts (it has no depth bound).
   - Test: {h,h,d} run in 8-second slices reproduced the unsliced leaf counts exactly and verified complete.
2. c14x_msymm.py derives a job from the complete job in which the T squares of the SAME cell are relabelled.
   - It uses the permutation only, reusing Map from the round-1 c14x_symm.py (byte-identical copy) with core keys fixed.
   - Rows are per square or per unordered pair, so relabelling maps one instance's Farkas certificate onto the other's.
   - 9 derived jobs (perms (1,0,2), (0,2,1), (1,2,0), (2,0,1)) all verified complete in verify_v2a.
3. The round-1 split-weight option was timed on chh T boxes and NOT used: there was no consistent gain.

c14x_tile.py, c14x_run.py, c14x_verify.py, c14x_geom.py and the other copied files are byte-identical to 08b11ad.

## Reproduction
Paths are relative to this directory; Python is /opt/homebrew/bin/python3 (standard library only).
- Restricted verification:
  `C14X_VERIFY_JOBS=verify_v2a_jobs.json C14X_VERIFY_PROCS=2 python3 c14x_verify.py certs`
  Expected output: "VERIFY PASS" and "jobs verified: 248, complete tilings: 200, failures: 0", with a si-4 closure of 4 open multisets as listed above.
- Full verification of all certificates (about 23.3M leaves):
  `C14X_VERIFY_PROCS=2 python3 c14x_verify.py certs`
- Producer summary view: `python3 plan.py -v`.
- Certificate hashes: verify_v2a_sha256.txt (all files unchanged after the run).
- Negative control: `python3 e1_control.py` reports that E1 at U and at V has 7 tilts > 1/64, so it is not in C14: E1 CONTROL PASS (e1_control.log). No exclusion here applies to E1.

## Adversarial checks
- My verifier copy is byte-identical to the producer verifier, so this is the author-side kernel B. The non-author kernel A must still re-check round 2 in the planned two-kernel merge.
- The coupled jobs (mcpairs h-h, signs pp/pm, both incomplete) are not used for any closure.
- No R14 AND X14 witness was found.

## Coverage gained and remaining gap
- Gained (conditional on C14-TOK and C14X):
  - si 136 is closed.
  - si 4 goes from 59 to 4 verified open multisets; complete certificates for 2 of these await verification.
- Remaining:
  - {a,h,h}: one sign job with 31 T boxes.
  - {c,h,h}: about 8-9 CPU hours.
  - Verification of {b,c,h}, {c,h,e} and the {a,h,h} jobs.
  - The non-author kernel re-check.
- Resume (continues both multisets, then runs the full verification):
  `zsh teams/team-a/runs/20260923-03/c14r2-shards/mov-d/run_resume.sh`
