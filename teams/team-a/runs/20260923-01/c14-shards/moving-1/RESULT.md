<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_eadb682e-59b). -->

# Result — c14-shard moving-1

## Summary

Shard moving-1 is partly done: 24 of its 31 moving-hole patterns are now closed and verified; 7 patterns (69 multisets) remain open. The shard ran pair tilings from byte-identical copies of the producer's code (c14-struct-decide @ 08b11ad); no producer code was changed. The shard's copy of the producer's verifier gives VERIFY PASS with 0 failures: 1001 new complete pair jobs, 7,604,473 exact leaves, verified through the producer's closure rule. Closed: si 3,16,26,31,32,33,42,50,66,75,77,133,140,142,144,148,154,157,159,167,169,172,175,178. Open: si 8 (3 multisets), 111 (7), 112 (2), 120 (24), 123 (2), 155 (19), 186 (12). Open multisets in the shard fell from 1370 to 69. The obstacles are pairs that are feasible in the decoupled relaxation (float test at box centres), pairs not yet run, and two timeouts. Most notably, in si 155 two T squares in cell (1,e22,0,e11) near 38.6-45 deg are feasible when decoupled. Everything is CONDITIONAL on C14-TOK and the proofs in C14X.md, and the non-author kernel replay happens at merge. The shard directory (hard-linked msingles certs, SHA-256 manifests, logs, open_detail.txt) is the deliverable; the harness refused REPORT.md, so SHARD.txt serves as the report.

## Report

# c14-shard moving-1 — Team A run 20260923-01, wave 6 (finished, partial: 24 of 31 closed)

Claim: TEAM-A-R02-C14M1. Status: candidate, COMPUTED_RIGOROUS relative to its dependencies (CONDITIONAL).
- Producer input: c14-struct-decide/ @ 08b11ad.
- The code was copied byte-identically. Hashes are in COPIED_SHA256.txt and were re-checked at the end; all OK.
- No producer code was changed.

## Domain
- Admissible packings of 17 unit squares in [0,L]^2 with L <= V = 11689/2500.
- Interiors disjoint, boundary contact allowed, open chords, generic phases.
- Exactly three unsigned tilts lie in (1/64, pi/4]. They are covered as m = tan(t/2) in [1/128, 41422/100000], both signs.
- The missing multisets realise a moving-hole pattern of Lemma M: index si of w14_patterns.json, which the verifier enumerates independently.

## Statement (verified)
For each of the 24 patterns si in {3,16,26,31,32,33,42,50,66,75,77,133,140,142,144,148,154,157,159,167,169,172,175,178}, no admissible packing of the domain realises the pattern.
- Every three-cell labelled multiset of T squares is excluded by the verifier's closure: certs/verify.json closure_moving has open_multisets = [].
- Verifier: this shard's byte-identical copy of the producer's c14x_verify.py, run with C14X_VERIFY_PROCS=2.
  - Result: VERIFY PASS. 4266 jobs verified, 3272 complete tilings, 0 failures (verify_shard.log).
- New pair certificates: 1001 complete mpairs jobs with 7,604,473 exact Farkas leaves.
  - The smallest normalised margin is 5.7e-8, an exact strict inequality.

## Dependencies
- C14-TOK (c),(d),(e),(g): candidate, audited SOUND, not master-accepted.
- The proofs of C14X.md: W14, X14, typing, sub-labels, poke and linked windows, Lemma M, and the closure argument. The adversary xaudit-c14-struct-decide found them SOUND.
- FOURTEEN Lemmas chord, core and gapm.
- Not used: RP3/RP4 (Team-A-audited, not master-accepted), MP6/MP7 (unaudited), TEAM-A-R01-STRUCT and TEAM-A-R01-RP4O1 (candidates).

## Proof chain (no new mathematics)
1. Take a packing whose T squares sit in labelled cells (a,b,c) with signs (s_a,s_b,s_c). It satisfies every row of R14 ∧ X14, including the rows of every sub-multiset. The direction of each row is proved in C14X.md.
2. A complete job for a sub-multiset with given signs consists of exact interval Farkas certificates on every box of its F-domain.
   - The F-domain is the product of the verified singles' open leaves.
   - The singles partition the tilt domain.
3. Verifier rule closure_of: a multiset is excluded if one sub-multiset is closed for all sign combinations. That means a complete job, or a complete single of one cell with that sign.

## Per-structure result
Closed (24): 3,16,26,31,32,33,42,50,66,75,77,133,140,142,144,148,154,157,159,167,169,172,175,178.

Open: 7 patterns, 69 multisets; details are in open_detail.txt. Each pair status lists the four sign pairs in the order pp/pm/mp/mm, using these codes:
- C = complete;
- F = LP-feasible box centre in DECOUPLED mode (float discovery);
- T = time limit;
- O = open at the depth limit;
- `-` = no job.

**si 8** — chain (0,0)-(0,1), fixed hole (2,2): 3 open multisets.
- 0e001e{11,22,12} with 1e221e11: FFFF.
- 1e221e11 with 1e221e22: CCTC. The mp job timed out at 900 s.
- 0e001e* with 1e221e22: not run.

**si 111** — chain (0,1)-(0,2), fixed hole (1,0): 7 open multisets.
- Pairs with 0e001e22: FFFF.
- 0e000e* with 0e110e00 or 0e010e00: not run.
- 0e000e01 with 0e110e00: OCOC.

**si 112** — chain (0,1)-(0,2), fixed hole (1,1): 2 open multisets.
- 0e000e11 with 0e001e22: FFFF.
- 0e000e11 with 0e110e11: TT-- (240 s limit, then phase 3 was stopped).
- The other sub-pairs were not run.

**si 120** — chains (0,1)-(0,2) and (1,0)-(2,0): 24 open multisets.
- 0e000e{00,11} with 0e001e22: FFFF.
- 1e220e00 with 0e{11,01}0e{00,01}: FFFF.
- The other sub-pairs were not run.

**si 123** — chains (0,1)-(0,2) and (1,1)-(2,1)-(3,1): 2 open multisets.
- 0e000e11 with 0e001e22: FFFF.
- The other sub-pairs were not run.

**si 155** — chains (0,1)-(1,1) and (2,2)-(2,3): 19 open multisets.
- Two T squares in cell (1,e22,0,e11) are LP-feasible when decoupled, for all four sign pairs.
  - Both m lie in about [0.3507, 0.4142], i.e. tilts of about 38.6 to 45 deg.
- The same cell is also FFFF with 1e110e11, 1e220e22, 1e220e12 and 1e120e11.
- In 7 multisets all three sub-pairs are FFFF. These need coupled pairs or triples.

**si 186** — chain (1,1)-(1,2), fixed hole (2,1): 12 open multisets.
- Pairs within {0e110e11, 0e111e22, 0e220e11, 0e221e22}: FFFF.
- 0e120e11 with 0e121e22: FFFF.
- Sub-pairs involving 0e12*: not run.

Notes on the open part:
- No exact feasible point of R14 ∧ X14 was produced. The F flags are float centre tests in decoupled mode only.
  - This is like the producer's DECOUPLED-WEAKNESS finding, which its coupled mode closed.
- Information only (m1_finer.py): a finer sign-wise closure rule closes none of the 69 open multisets.

## Files
- **Linked singles.** certs/msingles_* (3132 files plus the summary) are HARD LINKS to ../../c14-struct-decide/certs. They share the inodes and were never written. SHA-256 hashes are in LINKED_SHA256.txt.
- **New certificates.**
  - certs/mpairs_*.jsonl.gz: 1001 complete jobs.
  - certs/mpairs_summary.json: 1134 records.
  - certs/verify.json: sha256 ce92f31484b1b6d6ce94c346483bcad37e9738aff2c55b84c17537fc69555b4c.
  - SHA-256 hashes of all new files are in NEW_SHA256.txt.
- **Deleted files.** The certificate files of the 133 incomplete pair jobs were deleted after verification, following the producer's convention. The verifier never opens incomplete pair jobs, so the result is unchanged.
- **Logs.** run_mpairs_p1.log, run_mpairs_p2.log, run_mpairs_p3.log, verify_shard.log.
- **New helpers (not producer code).**
  - m1_select.py builds work lists from closure_moving. It is information only.
  - m1_collect.py uses the driver's own collect() logic to gather per-job summaries whose driver was stopped. It refuses hard-linked files.
  - m1_finer.py is information only.

## Producer-driver observations (not changed)
- `--todo` reads `vj["closure"]` (the constant structures) and passes three-cell multisets as pair regions, so it cannot be used for moving levels. The existing `--select` option was used instead.
- A job already listed in the summary is treated as done even if it is incomplete. To rerun a timed-out job, first delete its record from this shard's own summary.

## Resume (from the shard directory)
1. Run the untried pairs:
   - `python3 m1_select.py certs/verify.json cover sel_cover4.json certs/mpairs_summary.json`
   - `C14X_JOB_SECONDS=1800 python3 c14x_run.py mpairs --fdomain --same-first --select sel_cover4.json --only 8,111,112,120,123,155,186 --procs 2 --batch 1 --depth 12`
   - To also retry the timed-out jobs, first delete their records (mpairs_08_1e221e11-1e221e22_mp and mpairs_112_0e000e11-0e110e11_{pp,pm}) from certs/mpairs_summary.json.
2. Run the coupled pairs:
   - `python3 m1_select.py certs/verify.json ccover sel_ccover4.json certs/mpairs_summary.json certs/mcpairs_summary.json`
   - `C14X_JOB_SECONDS=3600 python3 c14x_run.py mcpairs --fdomain --same-first --select sel_ccover4.json --only 8,111,112,120,123,155,186 --procs 2 --batch 1 --depth 12`
3. Run the triples:
   - `python3 m1_select.py certs/verify.json triples sel_tri.json certs/mpairs_summary.json certs/mcpairs_summary.json`
   - `python3 c14x_run.py mtriples --fdomain --select sel_tri.json --only 8,111,112,120,123,155,186 --procs 2 --depth 10` (or mctriples for coupled triples).
4. Verify: `C14X_VERIFY_PROCS=2 python3 c14x_verify.py`.

## Adversarial checks and gap
- **Verifier independence.** The verifier is the producer's own kernel, so it is not independent. The non-author kernel of xaudit-c14-struct-decide runs at c14-merge.
- **E1 control.** E1 at U and at V has 10 near-axis squares, so it lies outside the class with exactly three tilts and is not excluded. This control is inherited from the producer's c14x_controls.py.
- **Non-vacuity.** Many pair jobs abort with LP-feasible centres, so the relaxation is not vacuous.
- **Gap.**
  - 7 patterns (69 multisets) remain open in this shard.
  - Everything is CONDITIONAL on C14-TOK and C14X.md.
  - C14 is only the class with exactly three tilts above 1/64. G is untouched and 73/16 is unchanged.

## Log
- **Phase 0.** Same-cell pairs of si 140, 159, 169 and 178 (16 jobs). All complete.
  - Incident: an outer alarm stopped the driver before it collected si 178's summaries. They were collected with m1_collect.py.
- **Machine load.** The load average was about 40 on 10 CPUs.
- **Phase 1** (10:26–11:59). Same-cell pairs, 484 jobs, 900 s per job. 496 of the 500 same-cell jobs are complete. The only incomplete same-cell pair is si 155 (1e22,0e11), which is decoupled-feasible. 612 open triples remained, in the producer-side view.
- **Phase 2** (12:00–14:02). Greedy hitting-set cover pairs, 568 jobs. 102 open triples remained, in the producer-side view.
- **Phase 3** (14:04–14:17). Second cover round with a 240 s limit, stopped by hand after 66 jobs. m1_collect.py found 0 orphaned summaries.
- **Verification** (14:17–14:38). VERIFY PASS.
- The harness refused REPORT.md, so SHARD.txt is the report.

## Per structure

- si 3: closed (open 0) 
- si 8: open (open 3) 0e001e*+1e221e11 decoupled LP-feasible (FFFF); 1e221e11+1e221e22 mp timed out (900 s); 0e001e*+1e221e22 not run
- si 16: closed (open 0) 
- si 26: closed (open 0) 
- si 31: closed (open 0) 
- si 32: closed (open 0) 
- si 33: closed (open 0) 
- si 42: closed (open 0) 
- si 50: closed (open 0) 
- si 66: closed (open 0) 
- si 75: closed (open 0) 
- si 77: closed (open 0) 
- si 111: open (open 7) pairs with 0e001e22 decoupled-feasible (FFFF); 0e000e*+0e110e00/0e010e00 not run; 0e000e01+0e110e00 OCOC
- si 112: open (open 2) 0e000e11+0e001e22 FFFF; 0e000e11+0e110e11 pp,pm timed out at 240 s (phase 3 stopped); others not run
- si 120: open (open 24) 0e000e{00,11}+0e001e22 and 1e220e00+0e{11,01}0e{00,01} decoupled-feasible; other sub-pairs not run
- si 123: open (open 2) 0e000e11+0e001e22 FFFF; other sub-pairs not run
- si 133: closed (open 0) 
- si 140: closed (open 0) 
- si 142: closed (open 0) 
- si 144: closed (open 0) 
- si 148: closed (open 0) 
- si 154: closed (open 0) 
- si 155: open (open 19) two T squares in cell (1,e22,0,e11) decoupled LP-feasible for all signs, m ~[0.3507,0.4142] (float centre test); 7 multisets have all three sub-pairs FFFF, so they need mcpairs or triples; others not run
- si 157: closed (open 0) 
- si 159: closed (open 0) 
- si 167: closed (open 0) 
- si 169: closed (open 0) 
- si 172: closed (open 0) 
- si 175: closed (open 0) 
- si 178: closed (open 0) 
- si 186: open (open 12) pairs within {0e110e11,0e111e22,0e220e11,0e221e22} and 0e120e11+0e121e22 FFFF; sub-pairs with 0e12* not run

## Verifier

VERIFY PASS: byte-identical copy of the producer's c14x_verify.py, C14X_VERIFY_PROCS=2, cdir = shard certs. 4266 jobs verified, 3272 complete tilings, 0 failures. mpairs: 1134 records, 1001 complete and checked, 7,604,473 leaves, min normalised margin 5.7e-8. closure_moving: all 24 listed shard patterns have empty open_multisets; 7 remain open with 69 multisets. certs/verify.json sha256 ce92f31484b1b6d6ce94c346483bcad37e9738aff2c55b84c17537fc69555b4c. This is the same kernel as the producer's; the non-author kernel runs at merge.

## Code changes

None to producer code: all copies are byte-identical, and COPIED_SHA256.txt was re-checked at the end. The existing driver option --select was used instead of --todo, because --todo reads the constant-structure closure and is not usable for moving levels. New helper files, which are not producer code: m1_select.py (work lists), m1_collect.py (the driver's collect() logic for orphaned summaries) and m1_finer.py (information only). After verification, the cert files of the 133 incomplete pair jobs were deleted, following the producer's convention.

## Witnesses

- HEURISTIC, float only, not an exact witness: si 155, two T squares in cell (1,e22,0,e11), m1 in [4489201/12800000,1162941/3200000] and m2 in [1162941/3200000,20711/50000] (or the equal-box variant), all four sign pairs: the box centre is LP-feasible in DECOUPLED R14^X14. Not tested in coupled mode.

## Resume

`cd teams/team-a/runs/20260923-01/c14-shards/moving-1 && /opt/homebrew/bin/python3 m1_select.py certs/verify.json cover sel_cover4.json certs/mpairs_summary.json && C14X_JOB_SECONDS=1800 /opt/homebrew/bin/python3 c14x_run.py mpairs --fdomain --same-first --select sel_cover4.json --only 8,111,112,120,123,155,186 --procs 2 --batch 1 --depth 12 ; then the ccover/mcpairs and triples/mtriples steps from SHARD.txt ; then C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 c14x_verify.py`
