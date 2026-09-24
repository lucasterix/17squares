<!-- Materialized by the Team A spawner from the worker's structured final output. -->

# Result — c14r2 shard mov-coupled (resumed)

## Summary

The mov-coupled shard is finished for all seven assigned structures (si 8, 111, 112, 120, 123, 155, 186). I ran the byte-identical producer verifier on the whole certs/ directory: 1016 jobs, 712 complete, 0 failures, VERIFY PASS. Five structures close without coupled rows: si 8, 112, 123, 155 and 186 (si 155 through 152 complete triple jobs). si 111 and si 120 close only with coupled jobs; they need 28 of them, down from 56 at run 03. The last decoupled job blocking si 111 was completed at depth 28. For the 7 multisets that still need coupling, exact triple witnesses, re-checked on every sub-pair and single, show that the decoupled mode cannot close them at any depth. The non-author kernels have not yet checked these certificates. Everything depends on the unaccepted candidates C14-TOK and C14X.

## Report

# c14r2 shard mov-coupled: report (run-03 shard, resumed and finished in run 04)

## Scope and dependencies
- **Assignment:** moving-hole patterns si = 8, 111, 112, 120, 123, 155, 186 only (an explicit list).
- **Class:** C14^m, i.e. exactly three squares have unsigned tilt > 1/64 and the fourteen cores follow a Lemma-M pattern.
- **Conventions:** L <= V = 11689/2500. Closed unit squares with disjoint interiors; boundary contact is allowed. Tilt boxes use m = tan(t/2) on the closed interval [1/128, 41422/100000]; signs are ±.
- **Dependencies:** conditional on the candidates C14-TOK and C14X (W14/X14/G14 and Lemma M; audited SOUND but not master-accepted). No master-accepted result is used.
- **Code:** byte-identical to c14-struct-decide @ 08b11ad; the hash check passed at resume. No producer code was changed.
- **Input certificates:** c14-merge @ cbdaffe, as hard links.

## Result
Label: COMPUTED_RIGOROUS against the producer verifier, and CONDITIONAL on C14-TOK and C14X.

I ran the full verifier on certs/ (verify_5):
- 1016 jobs verified, 712 complete tilings, 0 failures, VERIFY PASS.
- sha256(certs/verify.json) = 6686b08e...c751c3.
- The closure was computed with the verifier's own closure_of.

| si | open at merge | open with decoupled jobs only | open with coupled jobs | status |
|---|---|---|---|---|
| 8 | 3 | 0 | 0 | closed, decoupled |
| 111 | 7 | 1 | 0 | closed with coupled |
| 112 | 2 | 0 | 0 | closed, decoupled |
| 120 | 24 | 6 | 0 | closed with coupled |
| 123 | 2 | 0 | 0 | closed, decoupled |
| 155 | 19 | 0 | 0 | closed, decoupled (via 152 complete mtriples) |
| 186 | 12 | 0 | 0 | closed, decoupled |

Jobs per level (verified / complete / exact leaves):
- msingles: 144 / 56 / 72,218
- mpairs: 604 / 416 / 5,184,318
- mtriples: 168 / 152 / 1,053,191
- mcpairs: 100 / 88 / 276,758

**Load-bearing coupled jobs: 28** (7 families × 4 signs, listed in coupled_needed.json):
- mcpairs_111_0e000e11-0e001e22
- mcpairs_120_ for these pairs: 0e000e00-0e001e22, 0e000e11-0e001e22, 0e000e01-0e001e22, 0e001e22-0e110e00, 0e001e22-0e010e00, 0e001e22-0e010e01

These exclusions cover a restricted class only. They give no bound on s_17 and do not prove G.

## What run 04 did
1. **Controls re-run, all pass (exact arithmetic):**
   - E1 control passes: E1 has 7 tilts > 1/64, so it is not in C14.
   - The coupled core system alone is feasible for all 7 patterns (BASE FEASIBLE PASS), so no coupled certificate comes from a contradiction among the cores.
   - All 12 stored witness files re-check exactly.
2. **Last decoupled blocker for si 111:** mpairs_111_0e000e01-0e110e00_mp.
   - At depth 20 it still had 1662 open boxes, none LP-feasible.
   - These lie in t1 in [36.73°, 39.08°] and t2 in [0.8952°, 0.9294°], i.e. pressed against t2 = 1/64.
   - Float discovery, labelled as such: point tilts are infeasible, including t2 = 1/64 exactly.
   - At depth 28 the job is complete: 18,179 boxes, 345,673 leaves. It was verified alone and again in the full run. Its minimum normalised Farkas margin is 2.9e-9, which is small, but the arithmetic is exact.
3. **New exact check, witness_subpairs.py:** covers the 8 decoupled triple witnesses (one multiset of si 111, six of si 120).
   - Each witness, restricted to every sub-pair and every single, is still an exact point of that sub-multiset's decoupled relaxation, with the same cells, signs and tilts.
   - The rows of a sub-multiset are a subset of the triple's rows, so no decoupled job of any sub-multiset with those signs can be complete.
   - So these 7 multisets need the coupled rows. The witnesses are relaxation points, not packings.
4. **Snapshot cross-check:** the snapshot verification of all other jobs plus the separate one-job verification, merged, give the same closure as the single full run.

## Remaining gap
- **Non-author checks pending:**
  - The 28 coupled jobs need the non-author coupled kernel (c14r2-kernelA-coupled). Until then, si 111 and si 120 stay pending.
  - The decoupled jobs, including the 152 mtriples and the depth-28 job, need the non-author kernel in the c14r2 merge.
- **Dependencies:** everything remains conditional on C14-TOK and C14X.
- **Certificates and housekeeping:**
  - certs/ is 75 MB and stays local; it is meant for the compressed release package. Its hashes are in CERT_SHA256_FINAL.txt.
  - certs_v2/ and certs_111/ are hard-link snapshots used only for verification.
  - The 16 si-111 mtriples jobs are incomplete and not load-bearing.

## Replay (from the shard directory)
- `shasum -a 256 -c COPIED_SHA256.txt`
- `C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 c14x_verify.py certs` gives "jobs verified: 1016, complete tilings: 712, failures: 0 ... VERIFY PASS".
- `/opt/homebrew/bin/python3 final_closure.py certs/verify.json`
- `/opt/homebrew/bin/python3 witness_subpairs.py`
- `/opt/homebrew/bin/python3 mwitness_check.py witness/*.json`
- `/opt/homebrew/bin/python3 e1_control.py`
- `/opt/homebrew/bin/python3 base_feasible.py`

## Per structure

- si 8: closed (open 0) none (decoupled closure, producer-kernel verified; non-author kernel pending)
- si 111: partial (open 0) Closed only with 4 coupled jobs (mcpairs_111_0e000e11-0e001e22_*). The decoupled mode provably cannot close multiset 0e000e11+0e001e22+0e110e00 (exact triple witness). The coupled non-author kernel is pending.
- si 112: closed (open 0) none (decoupled)
- si 120: partial (open 0) Closed only with 24 coupled jobs (6 families). The decoupled mode provably cannot close its 6 multisets (exact triple witnesses). The coupled non-author kernel is pending.
- si 123: closed (open 0) none (decoupled)
- si 155: closed (open 0) none (decoupled, via 152 complete mtriples)
- si 186: closed (open 0) none (decoupled)

## Verifier

Byte-identical c14x_verify.py on certs/: 1016 jobs verified, 712 complete, 0 failures, VERIFY PASS (sha256 verify.json 6686b08e...c751c3). Closure with coupled jobs: 0 open multisets for all 7 structures. Decoupled only: si 111 has 1 open multiset, si 120 has 6, the other five have 0. witness_subpairs, mwitness_check, e1_control and base_feasible all PASS.
