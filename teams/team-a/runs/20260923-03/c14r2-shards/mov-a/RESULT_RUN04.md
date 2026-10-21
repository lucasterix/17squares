<!-- Materialized by the Team A spawner from the worker's structured final output (wf_4170cbe7-b0b). -->

# Result — c14r2-resume:mov-a (resumed in run 20260923-04)

## Summary

Shard mov-a (si 30 and 138) was resumed and then stopped cleanly after about 4 h 10 min.
- si 30 stays CLOSED with decoupled certificates.
- si 138 went from 15 to 11 open multisets: four multisets that contain the hole cell E (ABE, EGC, EHC, AEC) are now closed.
- Those four closures depend on coupled certificates. So far only the producer's byte-identical verifier has checked them (checkpoint 2: VERIFY PASS, 328 jobs, 281 complete, 0 failures). The non-author coupled kernel has not re-checked them yet.
- If coupled certificates are left out, si 138 has 39 open multisets.

The 11 remaining multisets all contain E. What blocks them is cost, not an LP-feasible point: no 'F' leaf appeared in any job this run, and no witness was found.
- Triples with one E take about 0.7-0.9 h CPU per sign.
- EE-X triples take about 3 h CPU per sign.
- The EE pair takes about 5 h CPU per sign.

CDE has 5 of 8 signs complete; BEG ppp, EEG ppp and the EE pair (pp) are partly done. All of this is resumable.

New code files, all disclosed; the producer files are unchanged:
- `rt_run.py` catches the float-LP RuntimeError that had killed ABE pmm three times in run 03.
- `r4_unit.py` and `r4_driver.py` form a resumable scheduler with checkpoints.
- `cost_profile.py` is information only.

The E1 negative control passes: E1 has 7 tilts above 1/64, so it lies outside C14^m.

Everything here is CONDITIONAL on C14-TOK and C14X.

## Report

# c14r2 shard mov-a -- REPORT (run 20260923-03, resumed in run 20260923-04; structures si 30, 138 ONLY)

- Approach: C14 round-2 certified R14 & X14 tiling, moving-hole shard mov-a. Contributes certificates to the round-2 merge. No new claim id.
- Producer: Team A worker mov-a. Immutable inputs: cbdaffe (c14-merge certs + manifest) and producer code 08b11ad. The copies are byte-identical; `shasum -a 256 -c COPIED_SHA256.txt` passes for all 15 files at the end of run 04.
- Status: si 30 CLOSED (decoupled). si 138 OPEN: 11 open multisets, down from 15 at the resume. Verified by the byte-identical c14x_verify.py (checkpoint 2, VERIFY PASS, 0 failures).
- Dependencies (CONDITIONAL): C14-TOK (c),(d),(e) and C14X sections 1-4 and 6. These are candidates: audited SOUND but NOT master-accepted.
- Coupled certificates (mcpairs/mctriples) are verified only by the producer-side verifier. The non-author coupled kernel (c14r2-kernelA-coupled) has not yet re-checked them.

## Domain and quantifiers (unchanged from the round-1/2 briefs)

- A job excludes one thing: for moving-hole structure si, T-square cells (regions), and signs, no point of the linearised relaxation R14 & X14 exists with those T squares in those cells at unsigned tilts m = tan(t/2) in the job's F-domain.
- The F-domain is the product of the open leaves of the complete single jobs. Outside it, a single job excludes the tilt.
- Exclusion is proved by exact Farkas certificates (Fractions) over bisection leaves that cover the recorded init_boxes.
- Closure (c14x_verify.closure_of) counts a 3-multiset of cells as excluded if some one, two or three of its cells are closed for every sign combination.
- Boundary conventions and generic phases: as in C14X.md. They were not changed here.
- This is a relaxation statement. It excludes actual packings only through C14-TOK/C14X.

## Results

| si | status | open multisets (verified closure, coupled+decoupled) | decoupled-only closure |
|---|---|---|---|
| 30 | CLOSED | 0 | 0 |
| 138 | OPEN | 11 | 39 |

- Closed in run 04: 4 multisets of si 138. Every sign job is complete and verified, in coupled mode (mctriples). Cells: A=1e110e11, B=1e110e22, C=1e120e22, D=1e220e11, E=1e220e22 (the hole cell), G=1e220e12, H=1e120e11.
  - ABE (1e110e11-1e110e22-1e220e22):
    - the 7 signs from run 03 were verified here for the first time;
    - pmm was completed in run 04: 19 boxes, 248,741 Farkas leaves, 3305 s CPU.
  - EGC (1e220e22-1e220e12-1e120e22): 8 signs, ~80-110 s each.
  - EHC (1e220e22-1e120e11-1e120e22): 8 signs, ~100-130 s each.
  - AEC (1e110e11-1e220e22-1e120e22): 8 signs, ~60-75 s each.
- Still open for si 138 (all contain the hole cell E):
  - one E: BDE, BEG, BEH, CDE;
  - E twice: AEE, BEE, DEE, CEE, EEG, EEH;
  - E three times: EEE.
- Partial, resumable progress. Each job record keeps init_boxes; open = 'T' leaves not yet examined.

  | job | state |
  |---|---|
  | CDE | 5/8 signs complete (ppp, ppm, pmp, pmm, mpp, each 2400-3100 s CPU); mpm 29/32 boxes; mmp 9 boxes certified (23 leaves open); mmm not started |
  | BEG ppp | 21/32 boxes |
  | EEG ppp | 27 boxes certified, 106 leaves open (128 initial boxes) |
  | EE pair mcpairs pp (from run 03) | 59 boxes certified, 59 leaves open (64 initial boxes) |

- Obstacle (COST, not an LP-feasible point):
  - No 'F' leaf (LP-feasible centre) appeared in any run-04 job.
  - Coupled float discovery (run 03) found no feasible centre for EE and the triples tried.
  - cost_profile.py (information only) shows:
    - every CDE initial box was certified without tilt splitting;
    - each box took 15k-26k Farkas leaves of disjunction branch-and-bound (~100 s per box);
    - the dearest boxes pair a highly tilted D/C square (m about 0.35-0.41) with E at m >= 0.1.
  - The E-E pair is dearest where one square is near-axis and the other is at m 0.26-0.41 (run 03: up to 325k leaves in one initial box).
  - Estimated remaining cost, 2 processes:
    - one-E triples: ~0.7-0.9 h CPU per sign;
    - EE-X triples: ~3 h CPU per sign;
    - EE pair: ~5 h CPU per sign.
- No exact R14 & X14 feasible point was found. No witness/ directory was created.

## Code changes (disclosed; producer files unchanged, certificate format unchanged)

- rt_run.py (NEW): a guard around c14x_tile.solve_box.
  - The float discovery LP (flt_lp) raised RuntimeError "unbounded dual" deterministically on one box of ABE pmm, which killed that job 3 times in run 03.
  - The guard reports such a box as uncertified, so the tiler bisects it.
  - It fired twice: in ABE pmm and in CDE ppm. Both jobs then completed and passed verification.
- r4_unit.py + r4_driver.py (NEW): a resumable, checkpointed scheduler.
  - A unit tiles a chunk of a job's pending boxes with a deadline. Each pending box is an F-domain initial box or an earlier 'T' leaf, so it is a node of the job's bisection tree.
  - The unit's certified boxes are appended as a new gzip member to certs/<job>.jsonl.gz.
  - The summary record keeps init_boxes equal to the full F-domain product. The record is updated under a file lock with an atomic replace.
  - Job tuples are those of `c14x_run.py --fdomain`: mctriples init 2, depth 15; mcpairs init 4, depth 12; max_nodes 20000.
  - A resumed box restarts the tiler's depth counter. The verifier's covers() checks the bisection structure, not the depth.
- cost_profile.py (NEW, information only). Hashes: R4_NEW_FILES_SHA256.txt.
- Target orders: r4_targets1..5.json. The driver was restarted 3 times to reorder; see logs/r4_driver.log.
  - First restart: the first driver had been started with a relative path, so the first pkill missed it. It relaunched two BEG units, which were killed (rc -15).
  - A failed unit writes nothing, so no state was damaged.

## Replay

```
cd teams/team-a/runs/20260923-03/c14r2-shards/mov-a
shasum -a 256 -c COPIED_SHA256.txt
C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 c14x_verify.py   # ~15 min
/opt/homebrew/bin/python3 closure_split.py
/opt/homebrew/bin/python3 e1_control.py
```

- Expected results:
  - c14x_verify.py: VERIFY PASS, jobs verified 328, complete tilings 281, failures 0 (log in logs/verify_ckpt2.log; copy of the report in verify_ckpt2.json).
  - closure_split.py: all_verified {30: 0, 138: 11}, decoupled_only {30: 0, 138: 39}.
  - e1_control.py: E1 CONTROL PASS.
- Minimum normalised Farkas margin over the verified jobs: 5.1e-08 (> 0).
- The certs directory is ~101 MB (local).

## Adversarial checks / negative control

- E1 negative control (exact):
  - E1 at U has 7 tilts > 1/64; Team B's rational E1 at V also has 7 tilts > 1/64;
  - so neither lies in C14^m (exactly three tilts above 1/64), and no exclusion here contains E1.
- Pending audit steps:
  - the non-author coupled kernel must re-check every mcpairs/mctriples job (closure 11 vs 39 shows how much depends on it);
  - the round-2 merge must re-verify with the merged certs.

## Remaining gap and resume

- si 138 needs its 11 open multisets closed. The next steps:
  - finish CDE (3 signs);
  - then BEG, BDE and BEH (one-E triples);
  - then either the EE pair (4 signs, which alone would close AEE, BEE, DEE, CEE, EEE, EEG and EEH) or the EE-X triples.
- A likely speed-up for the EE family is a better disjunction branching order inside a box. It would be a producer code change, and certificates would still pass the byte-identical verifier.
- Resume command (continues every partial job; completed jobs are skipped):

```
cd teams/team-a/runs/20260923-03/c14r2-shards/mov-a && /opt/homebrew/bin/python3 r4_driver.py r4_targets5.json --procs 2 --unit-secs 900 --hours 4.5 --chunks 2 ; C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 c14x_verify.py && /opt/homebrew/bin/python3 closure_split.py
```

- To resume the EE pair: add `["mcpairs", 138, [[1,"e22",0,"e22"],[1,"e22",0,"e22"]]]` to the target file.

## Run 04 progress log (times CEST)

- 23:37 resume. INTERRUPTED.md read. No mov-a process was alive. Producer-side view at the start: si 30 had 0 open multisets and si 138 had 15.
- 23:42 driver started. It had to be killed after the first pkill missed it (relative path); see Code changes.
- 00:02-00:16 EGC closed. ABE pmm complete.
- 00:36 reordered.
- 00:45 EHC closed. 00:52 ACE closed.
- 01:10 EEG test: too slow.
- 01:29 CDE given priority. 01:35-03:05 CDE ppp, ppm, pmp, pmm and mpp complete.
- 03:26 driver stop (time budget).
- 03:27-03:42 verifier checkpoint 2: VERIFY PASS.
