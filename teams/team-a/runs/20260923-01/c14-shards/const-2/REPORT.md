# c14-shards/const-2: Team A run 20260923-01, wave 6 (status: FINISHED)

## Claim or experiment

- Claim ID / family: TEAM-A-R02-C14X-CONST2 (candidate, A-14). This is a shard extension of
  TEAM-A-R03-C14X-CONST from c14-struct-decide @ 08b11ad.
- Producer: const-2 shard worker. Immutable input: commit 08b11ad. The certificates of
  c14-struct-decide are kept local; their hashes are in LARGE_CERT_MANIFEST.json.
- Status: COMPUTED_RIGOROUS, CONDITIONAL. It depends on TEAM-A-R02-C14-TOK parts (e) and (g),
  which are a candidate that its non-author adversary judged SOUND but that is not
  master-accepted. It also depends on the proofs in c14-struct-decide/C14X.md sections 1-4:
  Lemma W14, Theorem X14, the typing lemma, the sub-labels (B3), the poke rows (P), the TT/TC
  separating-axis rows, and the sign-wise pigeonhole closure. xaudit-c14-struct-decide judged
  W14/CONST/MOVE SOUND.
- Not used: RP3, RP4, MP6, MP7, TEAM-A-R01-STRUCT, TEAM-A-R01-RP4O1, coupled mode, triples.
- Domain: C14^c. This is the class of packings of 17 unit squares in [0,L]^2 with L <= V = 11689/2500
  in which exactly three squares have unsigned tilt > 1/64 and the fourteen fixed cores have
  constant missing multisets (the constant-hole subclass). Squares are closed, interiors are
  pairwise disjoint and boundary contact is allowed. The tilt domain is m = tan(t/2) in
  [1/128, 41422/100000], which covers every t in (1/64, pi/4]. Both signs are covered.
- Statement: no packing in C14^c has its hole set in the orbit of structure si = 10
  (holes {(0,1),(1,0)}, orbit size 4) or of structure si = 15 (holes {(0,1),(2,2)}, orbit
  size 8). That is 12 more of the 120 hole pairs.

## Result per structure

| si | holes | open multisets at 08b11ad | now | how it closes |
|---|---|---|---|---|
| 10 | (0,1),(1,0) | 56 of 165 | **0 (closed)** | 3 cells closed by singles; all pair multisets of the 6 open cells closed except H1-H2, H1-E, D-H2, which contain no triangle |
| 15 | (0,1),(2,2) | 56 of 56 | **0 (closed)** | two live x-components; all 12 within-component pair multisets closed (48 jobs); the open pairs are exactly the 9 cross-component ones (bipartite) |

Cell codes are `<x-comp><x-label><y-comp><y-label>`. For si 10: H1 = 0001 (hole (0,1)),
H2 = 0100 (hole (1,0)), D = 000B, E = 0B00. These three are closed by singles: 0101, 010B and 0B01.

## Proof or certified construction

The exclusion argument is the one in C14X.md section 4, unchanged. Take a packing whose three
T squares occupy cells c1, c2, c3 (the typing lemma plus the exhaustive sub-labels (B3)). If
some sub-multiset is closed, then for every sign assignment either a member's single job is
complete, or the sub-multiset's job is complete over the product of the F-domains. Either way
some exact Farkas or empty-box certificate applies, which is a contradiction.

Here every 3-multiset has a closed sub-multiset:
- **si 15.** There are two live x-components, so some two of the three cells lie in one
  component. All 12 within-component pair multisets are closed.
- **si 10.** Every multiset {x,x,y} has {x,x} closed, because all 6 same-cell pairs of open
  cells are closed. A multiset of three distinct open cells would need a triangle in the
  unclosed graph {H1-H2, H1-E, D-H2}, and that graph has none. Any multiset containing a
  single-closed cell is closed by that single.

The pigeonhole is checked two ways:
- by the verifier's own closure_of (verify.log: open multisets 0 for structures 10 and 15);
- by a separate loop, `closure_explain.py`, which reads only verified jobs from
  certs/verify.json (closure_explain.log).

Neither the pair H1-H2 (feasible) nor the two incomplete jobs is used.

## Work done and code changes

1. Setup:
   - Producer code copied byte-identically. The sha256 of each file is in COPIED_SHA256.txt, all
     equal to the 08b11ad blobs.
   - The 204 constant singles certificates and singles_summary.json are HARD-LINKED from
     ../../c14-struct-decide/certs/. All 205 match LARGE_CERT_MANIFEST.json.
   - Nothing was written into c14-struct-decide/.
2. Pair jobs (decoupled mode, --labels --fdomain --same-first, 2 processes,
   C14X_JOB_SECONDS=7200):
   - run_pairs_A_stopped.log: depth 12, 10 jobs, then stopped deliberately;
   - run_pairs_B.log: depth 16, 118 jobs, selection select_B.json.

   In total 128 jobs: 126 complete and 2 incomplete. The incomplete ones are
   `pairs_10_0001-0B00_mp` and `pairs_10_000B-0100_mp`, each with 2121 open depth-16 leaves;
   they are not needed.
   - Why depth 16: the producer's si-10 pairs 0000-0001 (pm, mm) and 0000-0100 (pp, mp) stopped
     at depth 12 with 162-211 open leaves, in the corner m(0000) in [0.38, 0.414] and
     m(hole) in [1/128, 0.0134].
   - Discovery (floats, `discovery/flt_boxscale.py`, `flt_point.py`; NOT evidence): those boxes
     certify once they are shrunk by a factor of 4. At depth 16 all four jobs are complete, with
     1517-1683 boxes each.
   - si 15, 0*01-0*02 pm: it had hit the producer's 1200 s limit. It completes in 2396 s.
3. Code change, one only (CODE_CHANGES.diff): an optional environment variable C14X_ZDEPTH in
   c14x_run.py. Unset, the code behaves exactly as the producer's. It was NEVER set in any
   production run, so every certificate was produced by producer behaviour, and the certificate
   format is unchanged.
4. Coupled pairs and triples were not needed and not run.

## Reproduction

From `teams/team-a/runs/20260923-01/c14-shards/const-2/`:

- `C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 c14x_verify.py certs`
  - output: `jobs verified: 332, complete tilings: 170, failures: 0`, then
    `structure 10 ... open multisets: 0`, `structure 15 ... open multisets: 0` and `VERIFY PASS`;
  - it takes about 15 minutes at load 30;
  - the other 19 structures show open multisets only because this shard holds no pair jobs for
    them;
  - it writes certs/verify.json.
- Stats from verify.json:
  - si 10: 78 complete pair jobs, 1,436,708 exact leaves, minimum normalised margin 3.4e-8.
  - si 15: 48 complete pair jobs, 3,520,079 leaves, 37,907 z-splits, minimum margin 3.3e-7.
  - Every margin is an exact strict Fraction inequality, not a float.
- `/opt/homebrew/bin/python3 closure_explain.py`: 0 uncovered 3-multisets for si 10 and si 15
  (closure_explain.log).
- `/opt/homebrew/bin/python3 run_controls.py` prints `CONTROLS PASS`. It is the byte-identical
  controls script with ROOT set to the repository root, and its controls.json is byte-identical
  to the producer's.
- To regenerate the certificates (about 3 h wall at load 30):
  `C14X_JOB_SECONDS=7200 /opt/homebrew/bin/python3 c14x_run.py pairs --labels --fdomain --same-first --procs 2 --batch 1 --depth 16 --only 10,15 --select select_B.json`.
  Run it after removing certs/pairs_*. Rerunning the 10 phase-A jobs at depth 16 gives the
  same leaves.
- Hashes: NEW_CERTS_SHA256.txt covers 128 pair files and verify.json. certs/ is 52 MB, so it is
  kept local, like the producer's.

Scope: this is continuum coverage of the tilt boxes (no samples). Every leaf is an exact
Fraction Farkas certificate or an empty box. Floats appear only in the simplex that proposes
multipliers and in discovery/.

## Adversarial checks

- **Negative control.** E1 at U and Team B's E1 at V each have 10 near-axis squares, so they lie
  outside C14 and nothing here can exclude them (controls.log).
- **Relaxation witnesses.** The relaxation is not vacuous: the hole-cell singles (0001, 0100
  and 0*01, 1*02) are LP-feasible over the whole domain, and cross-component pairs of si 15
  and the pair H1-H2 of si 10 are LP-feasible (discovery 'F' aborts). None of these is an exact
  R14 ∧ X14 point, and none is claimed as one.
- **Verifier independence.** The verifier is the producer's own copy. It is a second
  implementation inside the producer's work, not a non-author kernel. The c14-merge worker
  replays everything with the non-author kernel of xaudit-c14-struct-decide.
- **Vulnerable steps.** As for the producer: the (P) poke-window limit argument, the (B3)
  sub-label exhaustiveness for these two structures, and the transposition relation between
  si-10 jobs (not used: every sign case was run explicitly).

## Coverage gained and exact remaining gap

Gained, conditional on C14-TOK and C14X.md sections 1-4: orbits 10 and 15 of the constant-hole
subclass are excluded. With the producer's 13, that makes 15 of 21 orbits and 90 of 120 hole
pairs.

Remaining:
- the other shards' structures;
- the moving-hole patterns;
- master acceptance of C14-TOK;
- a non-author replay by c14-merge.

Nothing here proves G, changes 73/16, or touches E1. No resume is needed for si 10 and 15.
