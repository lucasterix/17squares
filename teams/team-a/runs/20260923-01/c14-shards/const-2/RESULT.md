<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_eadb682e-59b). -->

# Result — c14-shard const-2

## Summary

Shard const-2 finished. Both of its constant-hole structures are now closed with verified exact certificates. si 10 (holes (0,1),(1,0)) and si 15 (holes (0,1),(2,2)) each go from 56 open multisets to 0. The copy of the producer's verifier reports VERIFY PASS with 0 failures (332 jobs; 126 new complete pair jobs). This is CONDITIONAL on C14-TOK (candidate) and C14X.md sections 1-4. Only pair jobs were needed: depth 16 instead of 12, and a 7200 s job limit. No coupled pairs or triples were run.

## Report

Full text in teams/team-a/runs/20260923-01/c14-shards/const-2/SHARD.txt (identical copy in REPORT.md).

# c14-shards/const-2 (FINISHED)

TEAM-A-R02-C14X-CONST2 (candidate, COMPUTED_RIGOROUS, CONDITIONAL). The input is c14-struct-decide at 08b11ad.

**Dependencies.**
- TEAM-A-R02-C14-TOK (e),(g). It is a candidate that its adversary judged SOUND, but it is not master-accepted.
- C14X.md sections 1-4: W14, X14, typing, B3 sub-labels, poke rows, TT/TC separating-axis rows and the sign-wise pigeonhole closure.
- Not used: RP3/RP4, MP6/MP7, STRUCT, RP4O1, coupled mode, triples.

**Domain.** C14^c at L <= V = 11689/2500: exactly three tilts > 1/64 and constant missing multisets. Squares are closed with disjoint interiors, and boundary contact is allowed. The tilt domain is m = tan(t/2) in [1/128, 41422/100000], with both signs.

**Statement.** No packing in C14^c has its hole set in the orbit of si 10 {(0,1),(1,0)} (4 pairs) or si 15 {(0,1),(2,2)} (8 pairs).

**Closure.**
- si 10:
  - Cells 0101, 010B and 0B01 are closed by singles.
  - Among the 6 open cells, every pair multiset is closed except H1-H2 (0001-0100), H1-0B00 and 000B-H2. These three pairs form no triangle, and every same-cell pair is closed. So all 165 multisets are closed.
  - The work list was {0000,0001,0100}. The producer's pairs 0000-0001 pm/mm and 0000-0100 pp/mp had stopped at depth 12. At depth 16 they complete (1517-1683 boxes each).
- si 15:
  - There are two live x-components.
  - All 12 within-component pair multisets are closed (48 jobs).
  - The unclosed pairs are exactly the 9 cross-component pairs, which form a bipartite graph. So all 56 multisets are closed.
  - The producer's 0*01-0*02 pm had timed out at 1200 s. It completes in 2396 s.

**Checks.**
- Verifier (the byte-identical copy): `C14X_VERIFY_PROCS=2 python3 c14x_verify.py certs` gives `jobs verified: 332, complete tilings: 170, failures: 0` and `VERIFY PASS`, with structure 10 and structure 15 at 0 open multisets.
  - si 10: 1,436,708 exact leaves, minimum margin 3.4e-8.
  - si 15: 3,520,079 leaves, minimum margin 3.3e-7.
  - The other 19 structures show as open only because this shard holds none of their pair jobs.
- A separate loop, `closure_explain.py`, reads only verified jobs and also finds 0 uncovered multisets.
- Two jobs are incomplete and not used: `pairs_10_0001-0B00_mp` and `pairs_10_000B-0100_mp`, each with 2121 open depth-16 leaves.

**Setup and code.**
- The producer's code was copied byte-identically (COPIED_SHA256.txt; every file equals its 08b11ad blob).
- The 204 singles certificates and their summary are hard-linked; 205/205 match the sha256 in LARGE_CERT_MANIFEST.json.
- Nothing was written into c14-struct-decide.
- One code change (CODE_CHANGES.diff): an optional environment variable C14X_ZDEPTH in c14x_run.py. It was never set, so every certificate was produced by producer behaviour and the certificate format is unchanged.
- Discovery used floats and is not evidence (discovery/flt_boxscale.py): the depth-12 failing boxes certify once they are shrunk by a factor of 4.

**Controls.** `run_controls.py` runs the byte-identical controls script with ROOT fixed and prints CONTROLS PASS; its controls.json is byte-identical to the producer's. E1 at U and at V have 10 near-axis squares, so they lie outside C14 and are not excluded. The hole-cell singles and the cross-component pairs are LP-feasible, so the relaxation is not vacuous. No exact R14 ∧ X14 point is claimed.

**Replay.** From the shard directory, after removing certs/pairs_*:
`C14X_JOB_SECONDS=7200 /opt/homebrew/bin/python3 c14x_run.py pairs --labels --fdomain --same-first --procs 2 --batch 1 --depth 16 --only 10,15 --select select_B.json`
This takes about 3 h wall at load 30. Then run the verifier command above. Hashes are in NEW_CERTS_SHA256.txt. certs/ is 52 MB and is kept local.

**Coverage.** With the producer's 13 orbits, 15 of 21 constant orbits (90 of 120 hole pairs) are now excluded.

**Remaining.**
- The other shards' structures and the moving-hole patterns.
- Master acceptance of C14-TOK.
- A non-author replay by c14-merge (my verifier is the producer's own kernel).

Nothing here proves G, changes 73/16, or touches E1.

## Per structure

- si 10: closed (open 0) none; the producer's depth-12 limit on pairs 0000-0001 pm/mm and 0000-0100 pp/mp was lifted by depth 16. Unused incomplete jobs: pairs_10_0001-0B00_mp and pairs_10_000B-0100_mp (2121 open depth-16 leaves each)
- si 15: closed (open 0) none; 0*01-0*02 pm completes with a 7200 s limit (2396 s). Cross-component pairs are LP-feasible and not needed (two x-components)

## Verifier

Byte-identical copy of c14x_verify.py on const-2/certs with C14X_VERIFY_PROCS=2: jobs verified 332, complete tilings 170, failures 0, VERIFY PASS; structure 10 and structure 15 at 0 open multisets. si 10: 78 complete pair jobs, 1,436,708 leaves, minimum normalised margin 3.4e-8. si 15: 48 complete pair jobs, 3,520,079 leaves, minimum margin 3.3e-7. The separate closure_explain.py also finds 0 uncovered multisets. Controls: CONTROLS PASS, and controls.json is identical to the producer's.

## Code changes

One change to c14x_run.py in the shard copy (CODE_CHANGES.diff): run_job reads the optional environment variable C14X_ZDEPTH into TT.ZDEPTH, defaulting to the producer's value of 1. It was never set in any production run, so every certificate was produced by producer behaviour and the certificate format is unchanged. All other code files are byte-identical to 08b11ad. New helper scripts, none of them evidence generators: run_controls.py (fixes ROOT for the deeper directory), closure_explain.py, shard_status.py (information only), and discovery/flt_*.py (floats, discovery only).

## Witnesses

- No exact R14 ∧ X14 point is claimed. The LP-feasible float points (discovery only) are the hole-cell singles, the si-10 pair H1-H2 (0001-0100) and the si-15 cross-component pairs; the closure uses none of them.

## Resume

`None needed: si 10 and si 15 are closed. To replay from teams/team-a/runs/20260923-01/c14-shards/const-2/: C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 c14x_verify.py certs`
