<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_eadb682e-59b). -->

# Result — c14-shard const-0

## Summary

Shard const-0 (si 3 and si 20). si 3, holes {(0,0),(1,1)}, is CLOSED: 148 pair jobs, all complete (126 computed, 22 derived by the diagonal symmetry). The byte-identical producer verifier (C14X_VERIFY_PROCS=2) gives VERIFY PASS with 0 failures: 422 jobs, 8,046,087 exact leaves, 0 open multisets for structure 3. The exclusion is CONDITIONAL on C14-TOK (candidate, not master-accepted) and on C14X.md sections 1-4.

si 20, holes {(1,1),(2,2)}, stays OPEN: 72 of 165 multisets remain (120 at the start of this shard). The obstruction is an exact point of the coupled relaxation (not a packing): two T squares in hole cell (1,1) at m = (8490713/25600000, 1828193/5120000), signs (+,+), and at m = (2163319/6400000, 2163319/6400000), signs (-,+). Ten exact witnesses cover all four sign pairs for both holes, coupled and decoupled, and all pass. So pair certificates can never close (0101,0101) or (0202,0202); triple certificates are required. No three-square witness was found in 5 attempts.

Code changes, all disclosed: an optional split-weight env var in c14x_tile.py (format unchanged, 5-6x faster on the tested boxes), and a new symmetry-renaming helper c14x_symm.py. The verifier checks every derived certificate like any other job.

## Report

# Shard const-0 (wave 6, run 20260923-01): C14 constant-hole structures si 3 and si 20

STATUS: FINISHED FOR THIS SESSION (2026-09-23, 10:14 to about 14:45 local). si 3 CLOSED (verified); si 20 OPEN, with an exact relaxation witness that locates the obstruction.

VERIFY: `C14X_VERIFY_PROCS=2 c14x_verify.py certs` (byte-identical producer verifier), 13:31-14:23.
- VERIFY PASS, 0 failures.
- 422 jobs verified (204 singles, 210 pairs, 8 cpairs), 252 complete.
- 8,046,087 exact Farkas/empty leaves checked: 171,089 singles, 7,831,366 pairs, 43,632 cpairs.
- Smallest normalised margin: 3.6e-9 (singles), 2.3e-7 (pairs).
- Closure: structure 3 has 0 open multisets; structure 20 has 72. The other 19 structures show open multisets only because this shard's certs/ holds none of their pair jobs.
- certs/verify.json sha256 2dd81824c9b6afe6bfbbc9376ca11a2927f700d25f2e9fd1a08798994bd1c664.
- CERT_MANIFEST.json lists the sha256 of all 426 files in certs/ (205 hard links, 221 own files).

The chronological log written during the run is kept in SHARD_log_during_run.txt.

## 0. Claim headers

- **Claim IDs:** TEAM-A-R02-C14X-CONST-SI3 (claim.json) and TEAM-A-R02-C14X-W20 (claim_w20.json).
- **Family:** A-14, typed relaxation R14 ^ X14, constant holes.
- **Immutable input:** c14-struct-decide at 08b11ad.
  - All 15 copied code and data files are byte-identical to `git show 08b11ad:...` (sha256 in COPIED_SHA256.txt).
  - The 205 hard-linked singles files match LARGE_CERT_MANIFEST.json.
- **Status:** candidate.
  - si 3: COMPUTED_RIGOROUS given the dependencies, CONDITIONAL on C14-TOK.
  - W20: COMPUTED_RIGOROUS, and a statement about the relaxation only; no packing is claimed.
- **Domain:**
  - Admissible packings of 17 closed unit squares with L <= V = 11689/2500, with the container enlarged to [0,V]^2.
  - Interiors disjoint, boundary contact allowed, open chords, generic phases.
  - Exactly three unsigned tilts in (1/64, pi/4], with constant K and Lambda.
  - m = tan(t/2) ranges over [1/128, 41422/100000], both signs.
  - The conditions t_max > 8.03 deg and t_mid > 1.28 deg are not used.
- **Dependencies:**
  - C14-TOK (e),(g): candidate; audited SOUND; NOT master-accepted.
  - C14X.md sections 1-4, audited SOUND by xaudit-c14-struct-decide.
  - FOURTEEN Lemmas chord, core and gapm.
- **Not used:** RP3/RP4 (Team-A-audited, not master-accepted), MP6/MP7 (unaudited), TEAM-A-R01-STRUCT and RP4O1 (candidates), SC1, TA1, FF1.

## 1. Results

### si 3, holes {(0,0),(1,1)}: CLOSED (0 of 165 multisets open)

Cells are named by their x and y labels: H0 = 0000, H1 = 0101, and N = {0001, 000B, 0100, 010B, 0B00, 0B01, 0B0B}.

The closing sub-multisets are:
- **All 9 same-cell pairs, 4 signs each.**
  - (H1,H1) pp: 3573 boxes, 941,690 leaves, 1815 s.
  - (H1,H1) mp: 4755 boxes, 1,294,709 leaves, 2347 s.
  - mm and pm are derived by D.
- **(H0,X) for all 7 cells X in N, 4 signs each.** 14 jobs were computed with split weights 1,16 and 14 derived by D.
- **All 21 pairs inside N, 4 signs each.**
  - 17 pairs close in under 1 s.
  - The 4-cycle 01-10-B1-1B takes 124-770 s per job (10 computed, 6 derived).

(H0,H1) is LP-feasible and is not needed.

Total: 148 jobs, all complete (126 computed, 22 derived), 7,487,286 leaves.

**Exclusion (CONDITIONAL).** No packing in the domain has its hole set in the dihedral orbit of {(0,0),(1,1)} (4 of the 120 hole pairs).

*Proof.*
- C14X.md sections 1-4: an actual packing gives a relaxation point, and the sign-wise pigeonhole needs a closed sub-multiset.
- The certificates are checked by the byte-identical verifier, which recomputes the closure from verified jobs only.

### si 20, holes {(1,1),(2,2)}: OPEN (72 of 165 multisets open)

**Closed:**
- Every same-cell pair except (H1,H1) and (H2,H2). The coupled pairs (0102,0102) and (0201,0201) take 20-38 s each.
- All 32 pairs (X,0B0B), 24 of them derived by D, H or DH.

**Open:** the 56 triples of distinct cells among the 8 non-(B,B) cells, plus (H1,H1,Y) and (H2,H2,Y).

**Obstacles:**

1. **Exact relaxation witness (TEAM-A-R02-C14X-W20).** The coupled relaxation with two T squares in cell (0,'1',0,'1') is feasible at exact tilts:
   - (+,+) at m = (8490713/25600000, 1828193/5120000), about 36.70 and 39.30 deg; slack 1.575e-4.
   - (-,+) at m = (2163319/6400000, 2163319/6400000), about 37.33 deg each; slack 6.347e-4.
   - Also (+,-) and (-,-), and all four sign pairs in hole (2,2).
   - The decoupled relaxation is feasible at the same tilts.
   - Replay: witness_check.py on the 10 files in witness/ gives WITNESS PASS for all 10.
   - Consequence: no pair or cpair job of (0101,0101) or (0202,0202) can ever be complete. (H1,H1,H1) and (H2,H2,H2) need triple certificates.
   - Why the witness blocks certificates: over any tilt box the verifier's rows are enclosures valid at the witness tilts, and the variable box contains the point. A Farkas leaf on the branch of the satisfied options would then contradict its own inequality.
2. **Cross pairs (float, heuristic).** 22 of the 28 cross pairs among the 8 cells have coupled-feasible points. Even in the best case, 24 distinct triples would still need triple certificates.
3. **Triple witness: open.** Attempts that found none:
   - composition on a grid;
   - an option-selection LP;
   - branch and bound with 20000 nodes: open;
   - branch and bound with 300000 nodes, (H1,H1,H2) ppp: open;
   - (H1,H1,0102) mpm at one point: 'cert', meaning that point is infeasible (not used);
   - (H1,H1,H2) mpp: float failure.

## 2. Code changes (disclosed)

- **c14x_tile.py:** optional env C14X_SPLIT_WEIGHTS, which bisects the dimension that maximises weight*width (diff in c14x_tile.diff).
  - Default behaviour and the certificate format are unchanged, and covers() accepts any bisection.
  - Weights 1,16 make the (hole, non-hole) jobs 5-6x faster.
- **c14x_symm.py (new):** renames a decoupled certificate under a symmetry of the structure.
  - D swaps x and y, flips the sign, and swaps u<->v, L<->B, R<->T, kl->lk, xr<->yu, xl<->yd.
  - H maps z to V-z, keeps the sign, sends n to -n, flips g in tt rows, sends window m to 4-m with lo<->hi, and sends core kl to (3-k)(3-l).
  - It asserts that the image's F-domain initial boxes are correct, and it refuses to overwrite.
  - Its output is not trusted: the verifier checks every derived job. Tests and preverify of 7 derived jobs: OK.
- **Driver use:** the batch subcommand with job lists built exactly as main() builds them (shard_jobs.py); merge_summ.py merges the summaries.
  - `--todo` was not used for pairs: given a triple work list it would build 3-region jobs named "pairs".
- **c14x_verify.py:** byte-identical to the producer's.

## 3. Reproduction

Run from c14-shards/const-0:
- `C14X_VERIFY_PROCS=2 python3 c14x_verify.py certs` gives VERIFY PASS, structure 3 with 0 open multisets and structure 20 with 72.
- `python3 witness_check.py witness/*.json` gives 10 x WITNESS PASS.
- From the repository root, `python3 .../e1_control.py` gives E1 CONTROL PASS (E1 has 7 tilts > 1/64, so it lies outside C14).

To regenerate the certificates: run the batch files jobs_{T,A,B,C,C2,D1,D2,E}.json (A and D1 with C14X_SPLIT_WEIGHTS=1,16), then derive_si3.sh, derive_si20.sh and merge_summ.py.

## 4. Controls and vulnerable steps

- **E1:** outside the class, checked exactly.
- **Positive control:** the si 20 witness itself.
- **For an adversary to check:**
  - the job names and region order produced by the symmetry renaming;
  - the split-weight change;
  - completeness of the witness checker's disjunction list;
  - the dependencies above.

## 5. Coverage and remaining gap

**Gained:** the constant orbit {(0,0),(1,1)} (4 hole pairs), conditional on C14-TOK. With the producer's 13 orbits, that makes 14 of 21 orbits (82 of 120 hole pairs).

**Remaining:** si 20 (2 hole pairs, 72 multisets). Closing it needs one of:
- ctriples certificates, at least for (0101,0101,0101) and (0202,0202,0202), which have 512 initial boxes each;
- a stronger relaxation;
- an exact three-square witness, which would show that R14 ^ X14 cannot exclude si 20 at all.

**Resume command:**
`cd teams/team-a/runs/20260923-01/c14-shards/const-0 && C14X_JOB_SECONDS=7200 /opt/homebrew/bin/python3 c14x_run.py ctriples --labels --fdomain --only 20 --todo certs/verify.json --procs 2 --batch 1 --depth 7`

Nothing here proves G, changes 73/16, or touches E1.

## Per structure

- si 3: closed (open 0) none; 148 verified complete pair jobs (126 computed, 22 derived by D), VERIFY PASS
- si 20: open (open 72) Exact coupled R14^X14 witness: two T squares in hole cell (1,1) (and by symmetry (2,2)) at m=(8490713/25600000,1828193/5120000) signs (+,+) and m=(2163319/6400000,2163319/6400000) signs (-,+), all four sign pairs; so (0101,0101),(0202,0202) pair jobs can never complete and triple certificates are required; 22 of 28 cross pairs also coupled-feasible at float points (heuristic); no triple witness found

## Verifier

VERIFY PASS (c14x_verify.py byte-identical, C14X_VERIFY_PROCS=2, certs dir of this shard): 0 failures, 422 jobs verified (204 singles, 210 pairs, 8 cpairs), 252 complete, 8,046,087 exact leaves; structure 3 open multisets 0; structure 20 open multisets 72. verify.json sha256 2dd81824c9b6afe6bfbbc9376ca11a2927f700d25f2e9fd1a08798994bd1c664. Witness replay: witness_check.py witness/*.json -> 10 x WITNESS PASS. E1 control PASS.

## Code changes

1) c14x_tile.py (copy of producer): new optional module constant SPLIT_W from env C14X_SPLIT_WEIGHTS; in tile(), when set, split dim = argmax (width*weight) instead of argmax width (diff in c14x_tile.diff; default behaviour and certificate format unchanged; verifier covers() accepts any bisection sequence). 2) New c14x_symm.py: derives certificates of symmetric image jobs (D swap-xy, H half-turn, permutations) by renaming rows/options/z-splits; asserts F-domain equality and no overwrite; every derived job was checked by the unchanged verifier. c14x_verify.py and all other producer files are byte-identical (COPIED_SHA256.txt).

## Witnesses

- si20 coupled R14^X14, cells (0101,0101), signs (+,+), m=(8490713/25600000,1828193/5120000): witness/w20_H1H1_pp_coupled.json (slack 1.575e-4)
- si20 coupled, cells (0101,0101), signs (-,+), m=(2163319/6400000,2163319/6400000): witness/w20_H1H1_mp_coupled.json (slack 6.347e-4)
- si20 coupled (0101,0101) (+,-) and (-,-) [the latter mapped by D]; (0202,0202) all four sign pairs [mp mapped by H]: witness/w20_H1H1_pm_coupled.json, w20_H1H1_mm_coupled_mapD.json, w20_H2H2_{pp,mm,pm}_coupled.json, w20_H2H2_mp_coupled_mapH.json
- si20 decoupled (0101,0101) pp and mp at the same tilts: witness/w20_H1H1_pp_decoupled.json, w20_H1H1_mp_decoupled.json
- All are relaxation witnesses (not packings), replay: python3 witness_check.py witness/*.json -> 10 x WITNESS PASS

## Resume

`cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-shards/const-0 && C14X_JOB_SECONDS=7200 /opt/homebrew/bin/python3 c14x_run.py ctriples --labels --fdomain --only 20 --todo certs/verify.json --procs 2 --batch 1 --depth 7`
