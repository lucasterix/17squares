# C14 shard const-1: structures si 12..19 of c14-struct-decide (run 20260923-01, wave 6)

- Family and claim: A-14, constant holes. This shard adds certificates to
  TEAM-A-R03-C14X-CONST.
- Producer input: commit 08b11ad, `c14-struct-decide/`. The large certificate files are
  hard links to the local set. Their sha256 equals LARGE_CERT_MANIFEST.json (see
  HARDLINKS_SHA256.txt).
- Status: exact-replayed by the producer's verifier (my byte-identical copy).
- Final verifier run (logs/verify_final.log):
  - VERIFY PASS, 0 failures;
  - 257 jobs verified, 185 of them complete tilings;
  - 8,415,648 exact Farkas leaves;
  - 16:52 wall time with 2 processes;
  - sha256 of certs/verify.json:
    a30207efa925347cc4469b3dd60e6b5876b1857589453a0a36080c7f5264659a.
- The verifier was written by the producer, so this is not an independent analytic audit.

## Domain and quantifiers (from C14X.md, unchanged)
- Admissible packings of 17 unit squares in [0,L]^2 with L <= V = 11689/2500.
- Interiors disjoint, boundary contact allowed, open chords, generic phases.
- Exactly three unsigned tilts lie in (1/64, pi/4]. They are covered as
  m = tan(t/2) in [1/128, 41422/100000], with both signs.
- The missing multisets K and Lambda are constant (C14^c). Up to the 8 symmetries, the
  hole set is the orbit representative si.
- Dependencies, named:
  - C14-TOK (c),(d),(e),(g): candidate, audited SOUND, not master-accepted.
  - C14X.md sections 0-4: Lemma W14, Theorem X14, the typing lemma and sub-labels, the
    poke and linked-window rows, the coupled chain rows, and the closure argument.
  - STRUCT W2.
- The non-author audit xaudit-c14-struct-decide found W14/CONST/MOVE SOUND.
- Not used: RP3/RP4, MP6/MP7, TEAM-A-R01-STRUCT as a whole, RP4O1.

## Result: COMPUTED_RIGOROUS, conditional on the dependencies above
The verifier's closure in certs/verify.json:

| si | holes | open multisets at 08b11ad | open now |
|---|---|---|---|
| 12 | {(0,1),(1,2)} | 165 | 165 (OPEN) |
| 13 | {(0,1),(1,3)} | 20 | 0 CLOSED |
| 14 | {(0,1),(2,1)} | 0 | 0 (the producer's 8 pair jobs re-verified here) |
| 15 | {(0,1),(2,2)} | 56 | 0 CLOSED |
| 16 | {(0,1),(2,3)} | 0 | 0 (re-verified) |
| 17 | {(0,1),(3,1)} | 0 | 0 (re-verified) |
| 18 | {(0,1),(3,2)} | 56 | 0 CLOSED |
| 19 | {(1,1),(1,2)} | 10 | 0 CLOSED |

**Statement.** Assume the dependencies above. There is no admissible packing at
L <= V with exactly three tilts > 1/64 and constant K, Lambda whose hole set lies in
the orbit of si in {13,14,15,16,17,18,19}.

With the producer's 13 orbits this makes 17 of 21 constant orbits. The remaining orbits
are 3 and 10 (other shards), 20 (another shard) and 12 (this shard).

The closure recomputed with shard_closure.py, a sign-wise refinement that reads only
verify.json, gives the same numbers: 12 has 165 open, all others 0.

## Method
- The producer code is byte-identical to 08b11ad (COPIED_SHA256.txt). No producer file
  was changed, so there is no diff.
- certs/ holds:
  - hard links to the 76 singles of si 12..19 and the 24 complete pair jobs of
    14/16/17;
  - new summaries, which are my own files and not links;
  - the new jobs.
- A guard refuses to write any file that has more than one link. After production all
  100 linked files still have their manifest sha256.
- shard_sched.py runs each job through the producer's own entry point,
  `c14x_run.py batch [[level, si, regions, signs, 4, depth, 20000, init_boxes]]`.
  - The init_boxes are the F-domain products, built exactly as `--fdomain` builds them.
  - The verifier checks the init_boxes against the verified singles.
  - Summaries are merged as `c14x_run.main.collect` merges them.
  - Why a scheduler: the driver selects only by region, not by sign. Its `--todo` path
    also turns the 3-cell open multisets into malformed pair jobs.
- Levels, depths and limits:
  - pairs (decoupled): depth 12, except one job at depth 16;
  - cpairs (coupled): depth 12;
  - C14X_JOB_SECONDS 1800, later 3000;
  - at most 2 job processes;
  - no triples or ctriples were run.
- Float screens decided what to run. They are discovery only, not evidence:
  - shard_screen.py applies the producer's center_feasible to every F-domain initial box;
  - its output is in logs/screen_*.log.

Jobs that decided each closure (all complete; details in logs/run_*.log):

**19** (20 pair jobs, 150-430 s each).
- The pairs run are 0*01-0*01, 0*01-0*0B, 0*02-0*02, 0*02-0*0B and 0*0B-0*0B.
- 0*01-0*02 (one T in each hole) is LP-feasible, but it is not needed: every triple
  {01,02,x} contains 01-01, 02-02 or 01-0B.

**13** (15 pair jobs).
- Every open triple contains one of 000*-000*, 001*-001*, 001*-011*, 001*-0B1*, 011*-011*
  or 011*-0B1*. Where one single is complete for a sign, it covers that sign.
- pairs_13_001*-011*_pm is incomplete at depth 12. Decoupled leaves 140 open boxes and
  coupled leaves 144. All of them have t(001*) in [42.2, 45.0] deg and t(011*) in
  [0.895, 1.532] deg.
- The same job closes at DEPTH 16: 1143 boxes, 213 s.

**15** (all 48 same-component pairs).
- Three T squares always put two of them in the same x-component.
- 0*01-0*02 was the costly pair: mm 1343 s, pm 2049 s, mp 475 s, pp 526 s. The producer
  had stopped it at 1200 s.
- 1*01-1*02 took 218-315 s.
- 8 cpairs (0*02-1*0B, 0*02-1*01) were also completed. They are redundant.

**18** (all 48 same-component pairs, same argument as 15).
- 0*01-0*02 took 305-621 s.
- 12 redundant cpairs were also completed.

## Structure 12: open, with an exact obstacle
- The float screens show that 12 of the 165 multisets cannot be closed by any pair
  (logs/plan_12.txt).
- All 12 contain the hole cell 0102, i.e. hole (1,2). Each of their sub-pairs is
  LP-feasible for some sign, in decoupled mode and in coupled mode.
- The remaining 153 multisets can be closed by 25 region pairs, which is 100 pair
  sign-jobs (plan12_greedy.json). None of them was run, for lack of time.
- Triple jobs are therefore required for 12.

**Exact witnesses** of the RELAXATION. They are rational points checked with the
VERIFIER's own rows at point tilts, and they are not packings. Replay:
`python3 shard_witness_check.py <files>`, which prints ALL WITNESSES PASS
(logs/witness_check.log).

1. **wit_12_0102-0102_mm.json** (decoupled): two T squares in hole cell (1,2).
   - Signs -,-. Both at m = 497689/1280000, i.e. t = 42.494 deg.
   - Centres approximately (1.6215, 3.0546) and (2.3222, 2.3387).
   - All 35 disjunctions (14 cores per square, the valid window ends, T-T) have a
     satisfied option. Exact margin 2.47e-4.
2. **wit_12_0001-0002-0102_pmp.json** (decoupled): the TRIPLE (0001, 0002, 0102) with
   signs (+,-,+).
   - m = 212563/6400000 (3.805 deg), 497689/1280000, 497689/1280000.
   - 54 disjunctions, margin 2.47e-4.
   - Hence **triples_12_0001-0002-0102_pmp can never be complete**, and 12 requires
     coupled triples.
   - In float discovery, the 128 F-domain initial-box centres of that ctriples job are all
     LP-infeasible in coupled mode (logs/witness_coupled_12a.log). This is not evidence.
3. **wit_15_c_0x02-1x02_pp.json** (COUPLED): the pair (0*02, 1*02) of structure 15.
   - T0 in cell (0,2): m = 160398421/409600000, t = 42.77 deg.
   - T1 in hole (2,2): m = 3362563/409600000, t = 0.94 deg.
   - All 36 chain rows the verifier accepts hold, and so do the linked window rows of the
     chosen options. Margin 7.0e-6.
   - Hence cpairs_15_0*02-1*02_pp cannot be complete. The job was not needed.

**Direction of the witness argument.**
- Box rows enclose the true row at every tilt of the box (C14X.md s3).
- So a point satisfying the true rows at m satisfies the rows of every box that contains
  m.
- Follow the certificate tree along the options this point satisfies. The path reaches a
  leaf whose rows the point satisfies, which contradicts a Farkas leaf or an empty-Z leaf.
- Therefore no tiling of a job can be complete if an initial box of the job contains m.

## Negative controls
- E1 at U, and Team B's E1 at V, have 10 near-axis squares, so they are outside C14.
  This is the producer's c14x_controls.py, which passed at 08b11ad.
- My copy of c14x_controls.py cannot run from the shard directory: its ROOT is fixed at
  5 levels up. I did not rerun it.
- PAIR-WITNESS, N1, s' and NCORE_r1 are fifteen-core objects and not instances of
  R14 ^ X14.
- The three exact witnesses above show that the relaxation is non-vacuous exactly where
  jobs stall.

## Reproduction (from this directory, /opt/homebrew/bin/python3, standard library)
- `C14X_VERIFY_PROCS=2 python3 c14x_verify.py certs` -> certs/verify.json.
  Expected: VERIFY PASS, 0 failures, open multisets 0 for si 13..19 and 165 for si 12.
- `python3 shard_closure.py certs/verify.json` prints the refined closure, with the same
  counts.
- `python3 shard_witness_check.py wit_12_0102-0102_mm.json wit_12_0001-0002-0102_pmp.json wit_15_c_0x02-1x02_pp.json`
  prints ALL WITNESSES PASS.
- Regeneration of the certificates is producer-side:
  `C14X_JOB_SECONDS=3000 python3 shard_sched.py jobs_D.json --procs 2`.
  - The queue files are jobs_pairs_A/B/C/D.json and jobs_18_order.json.
  - pairs_13_001*-011*_pm must be given depth 16.
- CERT_MANIFEST.json holds sha256 and size for all 261 files in certs/ (87 MB). The files
  are kept local.

## Process disclosures
1. Early on I stopped my own baseline verifier with `pkill -f "c14x_verify.py certs"`.
   That pattern was not directory-scoped. A process list right afterwards showed no
   other verifier running. I cannot exclude that another shard's verifier was hit at that
   instant. Every later kill was scoped to const-1.
2. The scheduler was restarted three times. Some of my own running jobs were killed and
   rerun from scratch, and their partial files were overwritten. A few duplicate runs
   happened; the jobs are deterministic.
3. The queue-addition files were deleted. Their contents are in logs/SHARD_progress_log.txt
   and logs/run_*.log.
4. A few seconds of witness checking ran as a third process next to the verifier.

## Remaining gap and resume
- **12 is open (165 multisets).** To resume:
  - run the 100 pair sign-jobs of plan12_greedy.json;
  - build ctriples for the 12 multisets of logs/plan_12.txt (jobs_triples_plan.json, with
    the level changed to "ctriples"; 96 sign-jobs, up to 512 initial boxes each). Run
    with `C14X_JOB_SECONDS=7200 python3 shard_sched.py <list> --procs 2`, then re-verify.
- Other open work: master acceptance of C14-TOK, and an independent verifier.
- C14 covers only exactly three tilts > 1/64. G is untouched and 73/16 is unchanged.
