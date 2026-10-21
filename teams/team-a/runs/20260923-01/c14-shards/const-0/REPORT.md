# Shard const-0 (wave 6, run 20260923-01): C14 constant-hole structures si 3 and si 20

STATUS: FINISHED FOR THIS SESSION (2026-09-23, 10:14 to about 14:45 local). si 3 CLOSED
(verified); si 20 OPEN, with an exact relaxation witness that locates the obstruction.
VERIFY: `C14X_VERIFY_PROCS=2 c14x_verify.py certs` (byte-identical producer verifier), 13:31-14:23:
  VERIFY PASS, 0 failures; 422 jobs verified (204 singles, 210 pairs, 8 cpairs), 252 complete;
  8,046,087 exact Farkas/empty leaves checked (171,089 singles + 7,831,366 pairs + 43,632
  cpairs); smallest normalised margin 3.6e-9 (singles), 2.3e-7 (pairs). Closure:
  structure 3 open multisets 0; structure 20 open multisets 72. (The other 19 structures
  show open multisets only because this shard's certs/ holds no pair jobs of theirs.)
  certs/verify.json sha256 2dd81824c9b6afe6bfbbc9376ca11a2927f700d25f2e9fd1a08798994bd1c664;
  CERT_MANIFEST.json lists sha256 of all 426 files in certs/ (205 hard links, 221 own).
(The chronological log written during the run is kept in SHARD_log_during_run.txt.)

## 0. Claim headers (template fields)

- Claim IDs / family: TEAM-A-R02-C14X-CONST-SI3 (claim.json) and TEAM-A-R02-C14X-W20
  (claim_w20.json); family A-14, typed relaxation R14 ^ X14, constant holes.
- Producer and immutable input: worker c14-shards/const-0, reading c14-struct-decide at
  08b11ad. All 15 copied code/data files are byte-identical to `git show 08b11ad:...`
  (sha256 in COPIED_SHA256.txt). The 205 hard-linked singles files match
  LARGE_CERT_MANIFEST.json.
- Status: candidate.
  - si 3: COMPUTED_RIGOROUS given the dependencies, CONDITIONAL on C14-TOK.
  - W20: a COMPUTED_RIGOROUS statement about the relaxation. No packing is claimed.
- Structures: si 3 = holes {(0,0),(1,1)} (orbit of 4 hole pairs); si 20 = holes
  {(1,1),(2,2)} (orbit of 2 hole pairs).
- Domain, quantifiers and conventions (unchanged from C14X.md):
  - admissible packings of 17 closed unit squares in [0,L]^2 with L <= V = 11689/2500;
    the container is enlarged to [0,V]^2;
  - interiors pairwise disjoint, boundary contact allowed, open chords, generic phases;
  - exactly three unsigned tilts in (1/64, pi/4] (class C14), with constant missing
    multisets K, Lambda (C14^c);
  - tilts are parametrised by m = tan(t/2) in [1/128, 41422/100000], both signs;
  - t_max > 8.03 deg and t_mid > 1.28 deg are NOT used.
- Dependencies:
  - TEAM-A-R02-C14-TOK (e),(g): candidate; non-author audit SOUND; NOT master-accepted.
  - c14-struct-decide/C14X.md sections 1-4: Lemma W14, Theorem X14, typing, the rows with
    their directions, the certificates and the sign-wise pigeonhole. The non-author audit
    xaudit-c14-struct-decide found them SOUND.
  - FOURTEEN Lemmas chord, core and gapm (re-derived in C14X.md).
  - Not used: RP3, RP4 (Team-A-audited, not master-accepted), MP6, MP7 (unaudited),
    TEAM-A-R01-STRUCT, TEAM-A-R01-RP4O1 (candidates), SC1, TA1, FF1.

## 1. Results per structure

### si 3, holes {(0,0),(1,1)}: CLOSED (0 of 165 multisets open)

Cells are written by code 0<lx>0<ly> (x-label, y-label): H0 = 0000 (hole (0,0)),
H1 = 0101 (hole (1,1)), and N = {0001, 000B, 0100, 010B, 0B00, 0B01, 0B0B}.

Every triple of cells contains one of these closing sub-multisets (the verifier's closure):
- **All 9 same-cell pairs**, 4 signs each (36 jobs).
  - (H1,H1) pp: 3573 boxes, 941,690 leaves, 1815 s.
  - (H1,H1) mp: 4755 boxes, 1,294,709 leaves, 2347 s.
  - (H1,H1) mm and pm were derived by D.
- **(H0,X) for all 7 cells X in N**, 4 signs (28 jobs): 14 computed with split weights
  1,16 and 14 derived by D. Examples: (H0,0001) pp 787 boxes/246 s, mm 2042/465 s;
  (H0,010B) pp 2413/624 s.
- **All 21 pairs inside N**, 4 signs (84 jobs).
  - 17 pairs close in under 1 s each (68 jobs).
  - The 4 hard pairs form the 4-cycle 01-10-B1-1B. They took 124-770 s per job
    (10 computed, 6 derived by D).

(H0,H1) is LP-feasible (one T square in each hole) and is not needed. No (H1,X) pair was
needed either. In total si 3 uses 148 pair jobs, all complete (126 computed, 22 derived),
with 7,487,286 Farkas/empty leaves.

**Exclusion statement** (TEAM-A-R02-C14X-CONST-SI3, CONDITIONAL). No admissible packing in
the domain above with constant K, Lambda has its hole set in the dihedral orbit of
{(0,0),(1,1)} (4 of the 120 hole pairs).

*Proof.*
- C14X.md sections 1-4: a packing in the class gives, for each T square, a labelled cell
  and a point of the relaxation. The sign-wise pigeonhole over the three T squares' cells
  then needs a closed sub-multiset.
- The certificates above supply the closed sub-multisets. The byte-identical verifier
  checks them and recomputes the closure from verified jobs only.
- Direction: an actual packing gives a relaxation point, and the certificates exclude
  relaxation points. Nothing is sampled.

### si 20, holes {(1,1),(2,2)}: OPEN (72 of 165 multisets open)

Cells: H1 = 0101, H2 = 0202, and N = {0102, 010B, 0201, 020B, 0B01, 0B02, 0B0B}.

**Closed here:**
- Every same-cell pair except (H1,H1) and (H2,H2):
  - coupled (0102,0102) and (0201,0201), 4 signs each, 20-38 s per job;
  - the other five cells from run 1.
- Every pair (X,0B0B) with X != 0B0B (32 jobs, 24 of them derived by D, H or DH):
  - (H1,BB): pp 1403 boxes/401 s, pm 1169/314 s;
  - (0102,BB): 18 boxes; (010B,BB): 4 boxes per job.

**Open:** the 72 multisets over the 8 cells other than 0B0B that contain no repeated
non-hole cell. These are the 56 triples of distinct cells, plus (H1,H1,Y) and (H2,H2,Y) for
the 8 cells Y. The full list is in closure_view.py output and in verify.json.

**Obstacles, exactly:**

1. **EXACT RELAXATION WITNESS** (TEAM-A-R02-C14X-W20, COMPUTED_RIGOROUS, not a packing).
   The coupled relaxation with two T squares in the labelled cell (0,'1',0,'1') is feasible
   at exact point tilts:
   - signs (+,+) at m = (8490713/25600000, 1828193/5120000), i.e. 36.70 and 39.30 deg;
     minimum option slack 1.575e-4;
   - signs (-,+) at m = (2163319/6400000, 2163319/6400000), i.e. 37.33 deg each;
     slack 6.347e-4;
   - also signs (+,-) and (-,-), and all four sign pairs in (0,'2',0,'2') (hole (2,2));
   - the decoupled relaxation is feasible at the pp and mp points (slack 3.29e-4 and
     1.27e-3).

   Files: witness/*.json (10 files); exact replay: witness_check.py.

   Geometry of the pp witness:
   - T centres (1.5672, 2.0663) and (2.3345, 1.3731);
   - cores (1,2) and (2,1) are pushed to x = 2.2148 and y = 2.2148 respectively, their W14
     maxima;
   - all 36 W2 chain rows hold.

   Consequences:
   - No pair or cpair job of (0101,0101) or (0202,0202), with any signs, can ever be
     complete, because the witness tilts lie in their initial boxes.
   - So (H1,H1,H1) and (H2,H2,H2) can only be closed by triple certificates.
   - (H1,H1,Y) needs either (H1,Y) closed or a triple certificate.

   Why the witness blocks every certificate:
   - over any tilt box, the verifier's rows are enclosures valid at the witness tilts;
   - the variable box contains the point;
   - on the branch of the satisfied options, a Farkas combination would give
     -sum|S_j|hw_j <= sum y rho, which contradicts its defining inequality.

   How it was found: pairs_20_0101-0101_pp and _mp (decoupled, depth 12, 1317 s and 828 s)
   hit an LP-feasible box ('F') and aborted. Both are recorded as incomplete jobs.

2. **Cross pairs** (float discovery, HEURISTIC; disc_cross_20.jsonl, disc_coupled_20.jsonl).
   - Decoupled: every cross pair except those with 0B0B has LP-feasible point tilts.
   - Coupled (one representative per orbit, at most 4 points each): feasible points remain
     for the orbits of (0101,0102), (0101,010B), (0101,0202), (0101,020B) [pp, pm only],
     (0102,0201), (0102,020B), (010B,020B) and (010B,0B01).
   - None were found for (0102,010B) or (010B,0B02).
   - Expanded by symmetry, 22 of the 28 cross pairs among the 8 cells stay feasible. Even
     if all the others closed, 24 distinct triples would still need triple certificates
     (si20_triples_needed.py), plus the (H1,H1,Y) and (H2,H2,Y) multisets.

3. **Triple witness: open.** Attempts so far:
   - composition with a third T square in hole (2,2) at m = 1/64 on a 13x13 grid: none
     found;
   - option-selection LP: stuck at violation 0.0101;
   - coupled triple branch and bound at 20000 nodes: 'open';
   - coupled branch and bound with 300000 nodes (files in witness_failed_attempts/):
     (H1,H1,H2) ppp at the pp witness tilts with m3 = 1/64: 'open' (node limit);
     (H1,H1,0102) mpm at (2163319/6400000, 2163319/6400000, 20711/50000): 'cert', i.e.
     that POINT is infeasible (not a job, not used anywhere);
     (H1,H1,H2) mpp at m3 = 1/64: float simplex failure ('unbounded dual'), no result.

## 2. Method and code (disclosed)

**Driver.**
- The producer's `c14x_run.py batch` subcommand is run on explicit job lists. `shard_jobs.py`
  builds them exactly as the producer's main() does: --labels --fdomain, initial boxes = the
  product of the singles' open leaves, init 4, max_nodes 20000, depth 12 or 14.
- `merge_summ.py` merges the per-job summaries into certs/<level>_summary.json, in the same
  record format as the driver's collect().
- The `--todo` option was NOT used for pairs. With a triple work list it would build
  three-region jobs under the name "pairs"; it is meant for the triple levels.

**CHANGE 1: c14x_tile.py** (diff in c14x_tile.diff).
- New optional env C14X_SPLIT_WEIGHTS. When set, the tiler bisects the dimension that
  maximises weight*width instead of width.
- Default behaviour and the certificate format are unchanged. The verifier's covers()
  accepts any bisection sequence.
- Used with weights 1,16 for (hole, non-hole) pairs: the non-hole square's tilt near 45 deg
  needs refinement, the hole square's does not.
- Effect: 5-6x faster on the tested initial boxes (1220 boxes/290 s -> 249 boxes/55 s).

**CHANGE 2: new helper c14x_symm.py.** It renames a complete decoupled pair certificate into
the certificate of its image under a symmetry of the structure.
- D: (x,y) -> (y,x).
  - Sign flips and u <-> v.
  - Sides L <-> B and R <-> T.
  - Core kl -> lk.
  - T-core options xr <-> yu, xl <-> yd.
- H: (x,y) -> (V-x, V-y).
  - Sign is kept. Every normal n becomes -n, so u+ <-> u-, v+ <-> v-, and tt g -> -g.
  - A z-split at c becomes V-c, with lo <-> hi.
  - Sides L <-> R and B <-> T.
  - Window m -> 4-m with lo <-> hi (since V - gamma = 4).
  - Core kl -> (3-k)(3-l), band j -> 3-j.
- A permutation of the T squares re-sorts the tt pairs and flips g.

Safeguards:
- The helper asserts that the image job's initial boxes equal its own singles' F-domain
  product, and it refuses to overwrite a file.
- Derived jobs carry a "derived" field in their summary record.
- They are NOT trusted: the verifier checks them like every other job.

Tests:
- symm_test.py and symm_tree_test.py run verify_job / check_tree on scratch output for the
  maps D, H, DH and permutations, including singles with pk lo/hi/np/p rows and z-splits.
  All OK.
- preverify.py on 7 production-derived jobs: all OK.

**Verifier and helpers.**
- c14x_verify.py is byte-identical to the producer's (sha256 930223c9...).
- The helpers below are information only, not evidence:
  - discovery: disc_cross.py, disc_coupled.py, disc_triple.py, disc_show.py, nn_scan.py,
    split_exp.py;
  - planning and queueing: closure_view.py (producer-side closure view), mkselect.py,
    chain.sh (queue), derive_si3.sh, derive_si20.sh, si20_triples_needed.py;
  - witnesses: witness_pair.py, witness_lp.py and witness_compose.py (float discovery plus
    exact check), witness_map.py (exact symmetry map of a witness), witness_check.py (exact
    replay).
- Process discipline: at most 2 heavy processes. Short checks ran while one batch was
  paused with SIGSTOP. The verifier ran with C14X_VERIFY_PROCS=2.

## 3. Reproduction

Run from teams/team-a/runs/20260923-01/c14-shards/const-0 with /opt/homebrew/bin/python3.

| command | output | expected |
|---|---|---|
| `C14X_VERIFY_PROCS=2 python3 c14x_verify.py certs` | certs/verify.json, verify_run.log | `VERIFY PASS`; structure 3: 0 open multisets; structure 20: 72 |
| `python3 witness_check.py witness/*.json` | text | 10 x `WITNESS PASS` (exact, no floats) |
| `python3 teams/team-a/runs/20260923-01/c14-shards/const-0/e1_control.py` (from the repository root) | text | `E1 CONTROL PASS` (E1: 7 tilts > 1/64, 10 below, so outside C14) |

- The verifier needs the local certificate files. certs/ is large and kept out of Git, like
  the producer's. Hard links: the 204 singles files plus singles_summary.json.
- To regenerate the certificates:
  1. `C14X_JOB_SECONDS=7200 [C14X_SPLIT_WEIGHTS=1,16] python3 c14x_run.py batch "$(cat jobs_<X>.json)"`
     for X in T, A (weights), B, C, C2, D1 (weights), D2, E;
  2. `./derive_si3.sh` and `./derive_si20.sh`;
  3. `python3 merge_summ.py`.
- Run 1's same-cell jobs came from `c14x_run.py pairs --labels --fdomain --same-first
  --procs 2 --batch 2 --depth 12 --only 3,20 --select sel_easy.json` (log
  run_pairs_easy.log).
- Scope: continuum coverage of the tilt domain by boxes, with exact Fraction checks. Floats
  appear only in the simplex that proposes multipliers and in the labelled discovery scripts.

## 4. Adversarial checks and controls

- **Negative control.** E1 has 7 tilts > 1/64 (e1_control.py, exact), so it is outside
  C14. Team B's E1 at V is outside too (producer's control). Nothing here excludes an actual
  packing outside the class.
- **Known relaxation witnesses.** PAIR-WITNESS, N1, s' and NCORE_r1 are fifteen-core
  objects, not instances of R14 ^ X14 (as in the producer's report). The new si 20 witness
  is itself a positive control: the coupled relaxation is not vacuous on these structures.
- **Vulnerable steps for an adversary:**
  - (a) The symmetry renaming. The verifier checks it, but an adversary should confirm
    that the image JOB NAMES and region orders are the ones the closure looks up
    (closure_view and verify.json agree).
  - (b) The split-weight change. It only changes which bisections are tried.
  - (c) The witness checker's disjunction list: pk for 0 < E < V, tc for all 14 cores,
    tt, plus all valid W2 chain rows. Is it complete?
  - (d) All dependencies listed above.

## 5. Coverage gained and exact remaining gap

**Gained** (conditional on C14-TOK and C14X.md): the constant-hole orbit {(0,0),(1,1)}
(4 hole pairs) is excluded. With the producer's 13 orbits this makes 14 of 21 orbits (82 of
120 hole pairs), pending the other shards.

**Remaining for this shard:** si 20 = {(1,1),(2,2)} (2 hole pairs), with 72 open multisets.
- Pair certificates cannot close it: (0101,0101) and (0202,0202) are exactly feasible in
  the coupled relaxation.
- It needs one of the following:
  - ctriples certificates, at least for (0101,0101,0101) and (0202,0202,0202) (512 initial
    boxes each, since the hole F-domains are full), and for the multisets of obstacle 2 in
    section 1;
  - a stronger relaxation, for example coupling the T squares' fat intervals with the core
    chords;
  - or an exact THREE-square witness, which would show that R14 ^ X14 cannot exclude si 20
    at all.

**Resume command** (si 20, coupled triples, with the verifier's closure as the work list):

    cd teams/team-a/runs/20260923-01/c14-shards/const-0 && C14X_JOB_SECONDS=7200 \
      /opt/homebrew/bin/python3 c14x_run.py ctriples --labels --fdomain --only 20 \
      --todo certs/verify.json --procs 2 --batch 1 --depth 7

Nothing here proves G, changes 73/16, or touches E1.

## 6. Work log (condensed)

- 10:14 Setup: copies, hashes, hard links. The pairs/cpairs summaries and verify.json are
  fresh files, because the driver and the verifier rewrite them in place.
- Run 1 (driver, 1800 s limit):
  - 60 same-cell jobs, 52 complete; si 20 (0102,0102) and (0201,0201) were
    decoupled-feasible.
  - The first cross pairs, (H0,0001) pp/mp, timed out (6-7 of 8 initial boxes).
  - The run was stopped. Its partial files are in partial/ (not evidence).
- Discovery (floats) of all cross pairs; split-weight experiments; the symmetry tool with its
  tests.
- Batches:
  - T: 68 easy pairs, 17 s;
  - A: 14 (H0,X) jobs, 51 min;
  - B: (H1,H1) pp/mp for si 3;
  - C/C2: the hard N pairs of si 3;
  - E, D2, D1: si 20;
  - F1/F2: si 20 (H1,H1) pp/mp. These were LP-feasible and aborted, which led to the exact
    witnesses (witness_pair.py, witness_map.py, witness_check.py).
- 13:31 The final verification started (verify_run.log).
