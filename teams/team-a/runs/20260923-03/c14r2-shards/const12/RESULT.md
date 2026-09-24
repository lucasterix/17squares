<!-- Materialized by the Team A spawner from the worker's structured final output. -->

# Result — c14r2 shard const12 (resumed)

## Summary

Shard const12 (si 12) was resumed in run 04 and stopped cleanly at 03:25 CEST. It is PARTIAL. All results are CONDITIONAL on C14-TOK and C14X, and the coupled certificates also wait on the non-author coupled kernel. A new scheduler, sched2.py, adds a disclosed "deepen" mode: it re-tiles the open boxes of an incomplete job with the producer's own tiler and appends the new certified leaves to the job's certificate file, in the same format. With it, two coupled pair jobs were completed: cpairs_12_0001-0101_pm and _pp, with 720,452 and 969,696 leaves. The byte-identical verifier gave VERIFY PASS: 124 jobs, 88 complete tilings, 0 failures, and it accepted both deepened coupled files as complete. Open multisets for si 12 went from 165 (merged baseline) to 75 under the verifier's own closure. Under the sign-wise refined closure, 34 remain open with decoupled jobs only and 28 with coupled jobs allowed. Of the drop to 28, run 03's pair jobs account for 165 -> 31 and this run for 31 -> 28. The remaining obstacles are three. Tilt-box enclosures stay loose in stuck strips: boxes must shrink to widths of 2.4e-4 down to 3e-5 in m even though every sampled point tilt is infeasible. Coupled triples are still needed for 22 sign vectors; none were run. One job, cpairs_12_0101-0102_pm, crashes in the producer's float LP. No new relaxation witness was found.

## Report

# C14 round 2, shard const12 (Team A; started in run 20260923-03, resumed in run 20260923-04)
[REPORT.txt: the harness refused REPORT.md in run 03; kept as .txt]

- Claim ID / family: certificates for TEAM-A-R02-C14X-MERGED (family A-14, constant holes). No new claim.json: the shard delivers certificates and an exact open list; the round-2 merge owns the claim. Assignment: constant-hole structure si = 12 ONLY (holes {(0,1),(1,2)}, orbit size 8). Explicit list, not a range.
- Producer and base: merged certificate set at commit cbdaffe (c14-merge/certs, MERGED_CERT_MANIFEST.json). Producer code: c14-struct-decide @ 08b11ad plus the round-1 disclosed speed-ups, all byte-identical (COPIED_SHA256.txt, re-hashed at resume on 2026-09-23 23:36: all OK). Worktree branch codex/team-a at ece1cd5 (queue revision 4, be99299).
- Status: PARTIAL (stopped cleanly at the wall-time budget). si 12 is NOT closed.
- Label: COMPUTED_RIGOROUS for the verified certificates, CONDITIONAL on the candidates listed under Dependencies. The floating-point diagnostics are labelled DISCOVERY and are not evidence.

## Exact domain and quantifiers
- Objects: admissible packings of 17 closed unit squares in [0,L]^2 with L <= V = 11689/2500 (container enlarged to [0,V]^2).
- Conventions: interiors disjoint, boundary contact allowed, open chords, generic phases as in C14-TOK.
- Tilts: EXACTLY three unsigned tilts in (1/64, pi/4], parametrised by m = tan(t/2) in [1/128, 41422/100000], both signs.
- Structure: constant K and Lambda; hole set in the orbit of {(0,1),(1,2)} (si = 12).
- Relaxation: R14 AND X14 of C14X.md.
- Scope: a certificate shows that the relaxation is infeasible on a box of tilts. It says nothing about packings outside C14.

## Dependencies
- TEAM-A-R02-C14-TOK (c),(e),(g): candidate, audited SOUND by Team A, not master-accepted. Everything here is CONDITIONAL on it.
- C14X.md sections 1-4: C14X candidate, audited SOUND by xaudit-c14-struct-decide, not master-accepted.
- The coupled certificates (cpairs_*) also depend on the coupled rows of C14X.md section 3. The non-author kernel does not yet check those rows (c14r2-kernelA-coupled is pending).
- Not used: WP147, CM9, F15, RC1, RP3/RP4, MP6/MP7, TEAM-A-R01-STRUCT, TEAM-A-R01-RP4O1, SC1, TA1, FF1, C13-TOK, RD-EXT, H16-R3, S1, S2, W+.

## What this run added (2026-09-23 23:35 -> 2026-09-24 03:25 CEST)
1. **sched2.py** (NEW, disclosed; producer code unchanged). It can DEEPEN an incomplete job:
   - Its open boxes ('-' depth-exhausted or 'T' time-limited; 'F'/'A' boxes are refused) are re-tiled by the producer's own c14x_tile.tile with init_boxes set to those open boxes.
   - The new leaf records are APPENDED to certs/<job>.jsonl.gz. Old records stay byte-identical and the record format is unchanged.
   - The job summary keeps its init_boxes (the F-domain product) and receives the new open list.
   - Why the verifier accepts this: covers() accepts any bisection tiling and does not enforce depth. The verifier also re-checks every Farkas tree exactly.
   - partition_check.py (NEW, uses the verifier's covers()): 7/7 deepened files are exact partitions.
2. **Two coupled jobs completed by deepening and verified:**
   - cpairs_12_0001-0101_pm: 470 boxes, 720,452 leaves, min normalised margin 4.30e-7.
   - cpairs_12_0001-0101_pp: 628 boxes, 969,696 leaves, min normalised margin 1.20e-6.
   - Together they close 0001-0002-0101, 0001-0101-0102 and 0001-0101-0B02.
3. **Verification.** The byte-identical c14x_verify.py ran on certs/ with 1 process, 02:01-02:38 CEST: VERIFY PASS, 124 jobs, 88 complete tilings, 0 failures.
   - si-12 pairs: 80 of 97 records complete, 1,941,628 leaves.
   - si-12 cpairs: 8 of 9 records complete, 2,915,559 leaves.
   - verify.json sha256: 430d68ee4f09cd777f987ce94b7c1c8eca6b954dffc9daa59f577cee1e2d8629.
4. **Closure for si 12.** The verifier's own closure goes from 165 to 75 open multisets. The sign-wise refined closure (closure_refined.py) leaves 34 open with decoupled jobs only and 28 with coupled jobs allowed. Run 03's pair jobs, verified here for the first time, account for 165 -> 31. This run's coupled jobs account for 31 -> 28.

## Per structure
si 12 is PARTIAL: 28 multisets remain open with coupled jobs allowed, 34 with decoupled jobs only.

Open multisets (uncovered sign vectors in parentheses):
- 0001-0002-0102 (all 8), 0001-0002-0B02 (ppp, mpp), 0001-0102-0102 (all 8), 0001-0102-0B02 (all 8)
- 0002-0101-0102 (all 8), 0002-0101-0B02 (ppp, pmp), 0002-0102-0102 (all 8), 0002-0102-010B (all 8), 0002-0102-0B02 (ppp, pmp), 0002-010B-0B02 (ppp, pmp)
- 0101-0102-0102 (all 8), 0101-0102-0B01 (6), 0101-0102-0B02 (all 8), 0101-0102-0B0B (4), 0101-0B01-0B02 (4), 0101-0B02-0B0B (4)
- 0102-0102-0102 (all 8), 0102-0102-010B (all 8), 0102-0102-0B01 (5), 0102-0102-0B02 (all 8), 0102-0102-0B0B (ppp, ppm)
- 0102-010B-0B01 (6), 0102-010B-0B02 (all 8), 0102-010B-0B0B (4), 0102-0B01-0B02 (3), 0102-0B02-0B0B (ppp, ppm)
- 010B-0B01-0B02 (4), 010B-0B02-0B0B (4)

Six more are open when only decoupled jobs count: 0001-0002-0101, 0001-0002-010B, 0001-0101-0102, 0001-0101-0B02, 0001-0102-010B, 0001-010B-0B02.

Obstacles:
- **(a) Loose tilt-box enclosures (DISCOVERY; not a witness).** Every sampled point tilt is LP-infeasible, but boxes stay LP-feasible until their width in m drops to:
  - 2.4e-4 for 0101-0102;
  - 6.1e-5 to 3.05e-5 for 0101-0B02 pp.
  - Incomplete jobs (open boxes): 0001-0002 mp 5796, pp 4832; 0001-0B02 mp 1807, pp 1823; 0002-0102 pm 599; 0101-0102 mp 2427, pp 1316; 0101-0B02 mp 1455, pp 2432; 0102-0102 pp 360; 0102-010B pm 1537, pp 1061; 0102-0B01 mp 675; 0102-0B02 mp 1675, pp 2379; 010B-0B02 mp 1408, pp 2591; cpairs 0102-0102 pm 51 'T'.
  - The 0101-0102 open counts grow with depth.
  - Cost: about 0.4 s per box solve at load 30-45, so each stuck job needs 1e4 to 1e5 solves.
- **(b) Exact witnesses, inherited and replayed.** witness/wit_12_c_0102-0102_mm.json (coupled pair 0102-0102 mm) and the round-1 decoupled witnesses for pairs 0102-0102 mm and triples 0001-0002-0102 pmp. So those jobs can never be complete.
  - Planning statement, proved only for the witnessed jobs: 22 sign vectors in 12 multisets (plan_uncovered.json) need coupled triple jobs (3200 initial boxes). None was run.
- **(c) cpairs_12_0101-0102_pm is NOT RUN.** The producer's flt_lp raises "unbounded dual" at depth 7, deterministically on both attempts. This is a numerical failure of the discovery LP, not a mathematical statement.

No exact R14 AND X14 feasible point was found in this run.

## Final state and incidents
- The complete-job set did not change after the 02:38 verification, so the 75 / 34 / 28 closure is final for this run. Incomplete files were extended afterwards and checked as partitions only.
- Incident 1: for about 15 s, two schedulers ran the same deepen job. The duplicate was killed before it wrote anything.
- Incident 2: an orphaned deepen child was merged with `sched2.py merge`.
- certs_deep/ (41 MB) is redundant: its records have already been appended to certs/.

## Negative control
This shard only refines tilings inside an unchanged domain and relaxation. The claim that E1 is not in C14 is inherited from the producer's c14x_controls.py (CONTROLS PASS in round 1). It was not rerun here: in this copy, ROOT points one directory too high for the round-2 layout. Nothing here excludes any configuration outside C14.

## Reproduction
Run from teams/team-a/runs/20260923-03/c14r2-shards/const12:
- `shasum -a 256 -c COPIED_SHA256.txt`
- `/opt/homebrew/bin/python3 partition_check.py cpairs_12_0001-0101_pm cpairs_12_0001-0101_pp`
- `C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 c14x_verify.py certs` (expected: VERIFY PASS)
- `/opt/homebrew/bin/python3 closure_refined.py certs/verify.json` (expected: 75 | 34 | 28)
- `/opt/homebrew/bin/python3 shard_witness_check.py witness/wit_12_c_0102-0102_mm.json` (expected: WITNESS PASS)

## Resume and next steps
Resume command: `rm -f STOP && echo 2 > PROCS && C14X_JOB_SECONDS=2400 /opt/homebrew/bin/python3 sched2.py items_R4c.json --procs 2 >> logs/run_R4e.log 2>&1`, then re-verify and rerun closure_refined.py.

Recommended next steps:
1. Coupled triples for the 22 sign vectors, smallest first (16-box jobs).
2. An exact witness search on the 0101-0B02 strip.
3. A repair of the flt_lp "unbounded dual" failure.

## Coverage and remaining gap
Three si-12 multisets are newly closed by verified coupled certificates, and si 12 now stands at 28 open multisets (refined, coupled). This concerns the relaxation of the C14 family only. The interval 147/32 <= s_17 <= U is unchanged, and G remains open.

## Per structure

- si 12: partial (open 28) 28 open with coupled jobs allowed (34 decoupled-only, 75 under the verifier's own closure). Obstacles: (a) pair jobs stuck on loose tilt-box enclosures, where boxes need widths of 2.4e-4 down to 3e-5 in m (0101-0102, 0101-0B02, 0102-0B01, 0102-010B, 0102-0B02, 010B-0B02, 0001-0B02, 0001-0002, 0002-0102 pm, 0102-0102 pp); (b) exact witnesses rule out cpairs 0102-0102 mm and decoupled triples 0001-0002-0102 pmp, and 22 sign vectors need coupled triples (not run); (c) cpairs_12_0101-0102_pm crashes in the producer LP ('unbounded dual').

## Verifier

Byte-identical c14x_verify.py on const12/certs (1 process, 02:01-02:38 CEST, 2026-09-24): jobs verified 124, complete tilings 88, failures 0, VERIFY PASS. si 12: pairs 80 of 97 complete (1,941,628 leaves, min margin 9.78e-7); cpairs 8 of 9 complete (2,915,559 leaves, min margin 5.66e-8). This includes the two deepened coupled jobs cpairs_12_0001-0101_pm/_pp. verify.json sha256 430d68ee4f09cd777f987ce94b7c1c8eca6b954dffc9daa59f577cee1e2d8629. closure_refined.py: verifier closure 75, refined decoupled 34, refined with coupled 28. Final partition_check: 7/7 deepened files OK.
