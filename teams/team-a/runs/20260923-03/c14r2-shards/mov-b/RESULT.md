<!-- Materialized by the Team A spawner from the worker's structured final output. -->

# Result — c14r2 shard mov-b

## Summary

Shard mov-b is done: both of its structures, si 166 and si 168, are now closed by verified certificates. My byte-identical copy of the producer's verifier, run on certs/, gave VERIFY PASS with 0 failures. It checked 329 jobs, of which 284 are complete tilings, with 1,737,628 exact leaves in the complete jobs. In its moving-hole closure, si 166 and si 168 each have 0 open multisets, down from 165 each at the merge. My own script, closure_check.py, recomputes the closure from the verifier's output and also finds 0 open for both. The new certificates are all decoupled pair jobs, so the non-author kernel can re-check them in the round-2 merge; no coupled rows were used anywhere. The result is conditional on C14-TOK (c),(d),(e) and on C14X.md sections 1-4 and 6. Both are candidates audited SOUND but not accepted by the master. My own E1 control passes: E1 has 7 tilts above 1/64, so it lies outside C14, which needs exactly 3. No producer code was changed. I disclose that I added my own launcher, runjobs.py, and a merge helper. One runner was stopped at the point where it met the other, and its last summary was merged by hand with merge_pending.py.

## Report

# C14 round-2 shard mov-b: si 166 and si 168 (REPORT.txt; the harness refused REPORT.md)

**Claim:** TEAM-A-R02-C14R2-MOVB, family A-14. Status: candidate, COMPUTED_RIGOROUS, CONDITIONAL.

**Input:** commit cbdaffe (c14-merge/certs). The code is c14-struct-decide @08b11ad, plus moving-2's sched.py and status.py @cbdaffe, all copied byte-identically (COPIED_SHA256.txt; all 17 files still match).

**Domain:**
- Admissible packings of 17 closed unit squares in [0,L]^2 with L <= V = 11689/2500, treated in [0,V]^2.
- Interiors are disjoint, boundary contact is allowed, chords are open and phases are generic.
- Class C14^m: exactly three unsigned tilts in (1/64, pi/4], with m = tan(t/2) in [1/128, 41422/100000] and both signs.

**Dependencies:**
- Used: C14-TOK (c),(d),(e) and C14X.md sections 1-4 and 6. Both are candidates, audited SOUND, not master-accepted.
- Not used: RP3/RP4, MP6/MP7, TEAM-A-R01-STRUCT, TEAM-A-R01-RP4O1, SC1, TA1, FF1, and coupled rows.

## Result (verified)

`C14X_VERIFY_PROCS=2 c14x_verify.py certs` gives:
- VERIFY PASS, 329 jobs, 284 complete, 0 failures;
- in closure_moving, si 166 has 0 open multisets and si 168 has 0 open.

`closure_check.py` (my own code) agrees.

| si | holes | open before | open now | complete jobs used (leaves) | incomplete, unused |
|---|---|---|---|---|---|
| 166 | chain H row 1 cols 0..2, fixed (3,0) | 165 | **0, closed** | 6 msingles + 116 mpairs (6,919 + 36,921) | 6 mpairs |
| 168 | chain H row 1 cols 0..2, fixed (3,2) | 165 | **0, closed** | 6 msingles + 156 mpairs (9,519 + 1,684,269) | 3 mpairs |

**How it closes:**
- The singles close the three cells with x-label 0e00.
- The other nine cells are open only at about 35-45 deg. The exception is the fixed-hole cell, which is open over the whole tilt domain.
- All nine same-cell pairs are closed. This includes two squares in the fixed hole; for si 168 the mm job needed 582 s.
- Enough cross pairs are closed that every triple contains a closed pair.

**Conditional theorem:** no packing in C14^m has pattern si 166 or si 168, or any of their 8 symmetric images.
- The proof is the pigeonhole argument of C14X.md section 4, applied through the direction proposition of section 3.
- Every step is re-checked by the verifier.

**E1 control:** my own exact e1_control.py finds 7 tilts above 1/64 for E1 at U and 7 for Team B's packing at V. Neither is in C14. Result: PASS.

## Relaxation limits (discovery only, not exact, not used)

- **F:** mpairs_166_1e220e11-1e330e00_mm and mpairs_168_1e220e11-1e330e22_mm. One square is in the fixed hole with t <= 6.7 deg; the other has m in [500189/1600000, 1162941/3200000].
- **T at 600 s:**
  - 166: 1e330e00-1e330e11 and 1e330e00-1e230e11, signs mm and mp;
  - 168: 1e330e11-1e330e22, signs mm and mp.
- **Depth limit:** 166 1e220e01-1e330e00_mm.
- No exact witness was extracted.

## Disclosures

- certs/ holds 48 hard links to the merged msingles files; their sha256 matches the manifest with 0 mismatches.
- certs/msingles_summary.json is a new file with the merged records unchanged.
- New code:
  - runjobs.py: runs the same job tuples through the unmodified `c14x_run.py batch`;
  - merge_pending.py, open_view.py, closure_check.py and e1_control.py.
- Process:
  - I stopped sched.py pass 1 at 16:52.
  - I then ran the 168 pairs that do not involve the hole cell with two runners on disjoint parts of the job list. One runner's parent was stopped where the two met, and its last job summary was merged by merge_pending.py.
  - Retries at 7200 s closed four jobs: 168 1e330e22-1e330e22_mm, 1e220e11-1e230e22_mp, 1e330e11-1e230e22_mp and 1e230e11-1e230e22_mp.
  - At most two processes ran at any time.
- certs/verify.json has sha256 b9697812a1c71432d89a9dba5900c2ca93150b68cc015927e01619e65cc38464.

## Remaining gap

- The non-author kernel has not yet re-checked these certificates; that is pending in the round-2 merge. All jobs are decoupled, so that kernel can check them.
- The dependencies above are still candidates.
- This shard takes the moving orbits from 175/190 to 177/190, subject to the merge. It does not affect G or the bound 73/16.

## Replay

```
cd teams/team-a/runs/20260923-03/c14r2-shards/mov-b
C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 c14x_verify.py certs
/opt/homebrew/bin/python3 closure_check.py
/opt/homebrew/bin/python3 e1_control.py
```

## Per structure

- si 166: closed (open 0) none; 6 unused incomplete pair jobs (1 F: hole cell x 1e220e11 mm; 4 T at 600 s; 1 depth-limited)
- si 168: closed (open 0) none; 3 unused incomplete pair jobs (1 F: hole cell x 1e220e11 mm; 2 T at 600 s: 1e330e11-1e330e22 mm/mp)

## Verifier

Byte-identical c14x_verify.py, run with C14X_VERIFY_PROCS=2 on mov-b/certs: VERIFY PASS, 329 jobs verified, 284 complete, 0 failures. closure_moving has si 166 open 0 and si 168 open 0. The own-code closure_check.py agrees. certs/verify.json sha256 is b9697812a1c71432d89a9dba5900c2ca93150b68cc015927e01619e65cc38464.
