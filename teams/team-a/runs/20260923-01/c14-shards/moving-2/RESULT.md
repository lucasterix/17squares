<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_eadb682e-59b). -->

# Result — c14-shard moving-2

## Summary

Shard moving-2: verified certificates now close 27 of my 32 moving-hole patterns in C14^m. The byte-identical copy of the producer's verifier, run on certs/, gave VERIFY PASS with 0 failures: 1183 jobs, 8,341,701 exact pair leaves and 253,519 single leaves. The closed patterns are 2, 5, 15, 22, 29, 41, 53, 54, 58, 74, 76, 90, 118, 122, 135, 137, 139, 143, 147, 153, 158, 161, 164, 165, 174, 177 and 183. Open multisets fell from 1370 to 825. They sit in five 9-cell patterns (30, 138, 166, 168 and 182, 165 each), whose pair jobs were never run because time ran out. Everything is CONDITIONAL on C14-TOK (c),(d),(e) (candidate, not master-accepted) and on C14X.md sections 1-4 and 6. No producer code was changed. All new certificates are decoupled, so the non-author kernel can re-check them in c14-merge. I disclose three things: summaries were copied, not hard-linked, so nothing is written into c14-struct-decide; the producer's --todo option is broken for moving levels, so I did not use it; and I wrote a new scheduler, sched.py, that only reorders and skips jobs.

## Report

# C14 shard moving-2: certified R14 ^ X14 tiling for 32 moving-hole patterns

- Claim family: A-14 (TEAM-A-R02-C14 moving-hole part). Shard of c14-struct-decide.
- Worker: c14-shards/moving-2, Team A run 20260923-01, wave 6. Producer of this shard's new certificates; no non-author audit of them yet (c14-merge re-checks with the non-author kernel of xaudit-c14-struct-decide).
- Immutable input: commit 08b11ad (producer c14-struct-decide). Its certificates are kept local; their hashes are in LARGE_CERT_MANIFEST.json.
- Status: exact-replayed by the producer's verifier (my byte-identical copy). The result is CONDITIONAL, see Dependencies.
- Structures (moving-hole pattern indices si, the only ones touched): 2,5,15,22,29,30,41,53,54,58,74,76,90,118,122,135,137,138,139,143,147,153,158,161,164,165,166,168,174,177,182,183.

## Domain, quantifiers and conventions (unchanged from C14X.md)
- Packings: admissible packings of 17 closed unit squares in [0,L]^2 with L <= V = 11689/2500 (treated in [0,V]^2). Interiors are disjoint and boundary contact is allowed. Chords are open. Phases are generic in the sense of C14X.md.
- Class: C14^m, i.e. exactly three unsigned tilts in (1/64, pi/4], parametrised by m = tan(t/2) in [1/128, 41422/100000], with both signs. The 14 cores have a moving hole pattern: one of the 190 orbit representatives of Lemma M (w14_patterns.json).
- Exclusion statement for a pattern si: no packing of C14^m whose token pattern is si exists. The mechanism is the sign-wise pigeonhole closure of C14X.md section 4: every multiset of three labelled cells contains a sub-multiset of one or two cells that is closed by complete certified tilings (singles: msingles; pairs: mpairs with F-domain initial boxes).

## Dependencies (named)
- TEAM-A-R02-C14-TOK (c),(d),(e): candidate, audited SOUND by xaudit-fourteen-core, NOT master-accepted. Every exclusion here is CONDITIONAL on it.
- C14X.md at 08b11ad: Lemma M, Lemma W14 (pattern version), Theorem X14, typing lemma, sub-labels, poke-window rows, TT/TC separating-axis rows and the section 4 closure. Non-author adversary xaudit-c14-struct-decide: SOUND (W14, CONST, MOVE).
- Not used: RP3/RP4 (Team-A-audited, not master-accepted), MP6/MP7 (unaudited), TEAM-A-R01-STRUCT and TEAM-A-R01-RP4O1 (candidates), SC1, TA1, FF1. No coupled rows: every new certificate is a decoupled `mpairs` job. So the non-author kernel, which rejects coupled rows, can re-check every one of them.

## Setup (what was copied and linked)
- The producer code was copied byte-identically: c14x_*.py, w14_*.py, w14_*.json and flt_*.py. COPIED_SHA256.txt has the sha256 of every file. I checked each file equal to `git show 08b11ad:teams/team-a/runs/20260923-01/c14-struct-decide/<file>`. At the end they still match (`shasum -a 256 -c COPIED_SHA256.txt`). NO PRODUCER CODE WAS CHANGED, so there is no diff to disclose.
- certs/ has 584 hard links (ln) to the producer's msingles_*.jsonl.gz of these 32 patterns. Their sha256 was checked against LARGE_CERT_MANIFEST.json, with 0 mismatches.
- Disclosed deviation from the brief: the summaries are NOT hard links. The driver and the verifier rewrite `<level>_summary.json` and `verify.json` with open(...,"w"). That truncates the shared inode, so a hard link would write into c14-struct-decide/.
  - certs/msingles_summary.json is a new file: the producer's records of these 32 patterns, record content unchanged.
  - certs/mpairs_summary.json is new: this shard's jobs.
  - The producer's summary and verify json files still match the manifest (7 files checked, 0 mismatches).
- Disclosed bug found in the producer driver, not fixed and not used: `c14x_run.py --todo` reads `closure` (constant holes) even for moving levels. So with `m*` levels it would pick the multisets of the constant structure with the same index. I used the new scheduler `sched.py` instead:
  - It builds exactly the driver's `mpairs --fdomain` job tuple: level, si, regions in the driver's cell order, signs, init 4, depth 12, max_nodes 20000, and init_boxes equal to the product of the single F-domains.
  - It runs each job through the producer's own entry point `c14x_run.py batch '[job]'`.
  - It only changes the ORDER of jobs: small structures first, and pairs by the number of open triples they sit in. It SKIPS pairs whose open triples are already closed.
  - It refuses to overwrite any hard-linked file, and it merges summaries under a file lock.
- New helper files: sched.py, status.py (producer-side progress view, information only) and worklist.py (initial count). Their sha256 is in NEW_CODE_SHA256.txt.

## Runs (logs: sched.log, run_mpairs_*.out)
- Pass 1: decoupled mpairs, 600 s per job (C14X_JOB_SECONDS=600).
- Retry pass: 7200 s per job, for the time-limited same-cell pair 0e110e00|0e110e00 of patterns 2 and 90. All 8 of its sign jobs completed, taking 700 to 1174 s and 325k to 520k leaves each. The producer's 1200 s job for 90 pp had timed out.
- Last pass on 139, 400 s per job, 14:33-14:40.
- At most 2 of my processes ran at any time. The machine load was about 35-45 on 10 CPUs, so a job got about a quarter to half of a core.
- Wall time: 10:05-14:40 for jobs, and 14:40-14:53 for the final verification. (An intermediate full verification ran 14:05-14:32, see verify_shard.log: VERIFY PASS, 26 closed; it is superseded by the final one.)
- 599 pair jobs were run. 567 are complete and 32 are incomplete:
  - 31 are 'F', the tiler found an LP-feasible centre tilt and aborted the job;
  - 1 is 'T', mpairs_41_0e001e22-1e221e22_mm hit the 600 s limit. Pattern 41 closed without it.
- A first scheduler was stopped at 11:20 so that summary writes would become merge-safe (a lock and a merge). Its two running jobs were killed before writing anything, and no orphan files remained.

## Verification (evidence)
Command (from this directory):
`C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 c14x_verify.py certs`
This is the byte-identical producer verifier, pointed at my certs. Output: verify_final.log and certs/verify.json (sha256 b80fb3ecb1151c5e29cff91a9181f83a50a08208590fc827c7ef516c6c06427e).

**Result: VERIFY PASS, 0 failures.**
- 1183 jobs were verified: 584 msingles, of which 323 are complete, and 599 mpairs, of which 567 are complete.
- Every complete job was checked leaf by leaf: 8,341,701 exact Farkas or empty-box pair leaves and 253,519 single leaves.
- For every F-domain pair job the verifier re-derives the initial boxes from the verified single open leaves, and it checks that the certified leaves exactly tile them.
- The 32 incomplete pair jobs are listed and not checked, as for every incomplete job. They do not enter the closure.
- The smallest normalised Farkas margin is about 3.8e-8 (a float, for information). Every leaf is decided in exact arithmetic.
- The closure is recomputed by the verifier from verified jobs only. The constant-hole structures, and the moving patterns outside this shard, show as open here only because their certificates are not linked in this directory.
- Hashes: NEW_CERTS_SHA256.txt covers all 599 new mpairs_*.jsonl.gz files and both summaries. The 584 hard-linked msingles files match LARGE_CERT_MANIFEST.json.

## Verified closure, per structure (closure_moving of certs/verify.json)
**CLOSED, 27 of 32.** Every multiset of three labelled cells contains a closed sub-multiset: 2, 5, 15, 22, 29, 41, 53, 54, 58, 74, 76, 90, 118, 122, 135, 137, 139, 143, 147, 153, 158, 161, 164, 165, 174, 177, 183.

**OPEN, 5 of 32.** 825 open multisets remain, down from 1370:
- 30, 138, 166, 168, 182: 165 open multisets each.
- Each of them has 9 cells whose singles are all open for both signs.
- No pair job was run for them: they were last in the size order when the time budget ran out. The obstacle is time only; nothing was attempted, so nothing failed.
- They need at most 180 pair jobs each. Expect some 'F' cross pairs; the same-cell pairs have always closed so far.

## Obstacles met ('F' = LP-feasible centre in the decoupled pair relaxation)
- The label comes from discovery: a float LP at the centre tilt of an initial box.
- It is NOT an exact feasible point. No exact witness of R14 ^ X14 was extracted.
- It says only that the pair job cannot complete in decoupled mode. It concerns a sub-relaxation with 2 T squares, not a packing.

All 31 'F' jobs pair two different cells. Examples, with the float centre tilts of the first feasible initial box:

| pattern | pair (sign mm unless stated) | centre m | approx. tilts |
|---|---|---|---|
| 2 | 0e001e11 \| 0e110e00 | (2163319/6400000, 212563/6400000) | (37.4 deg, 3.8 deg) |
| 122 | 0e000e11 \| 0e001e22 | — | (22.4 deg, 37.4 deg) |
| 158 | 0e000e22 \| 2e220e22 | — | (3.8 deg, 42.5 deg) |
| 161 | 1e110e22 \| 2e220e22 | — | (3.8 deg, 42.5 deg) |
| 41 | 0e001e22 \| 1e221e11 | — | (42.5 deg, 42.5 deg) |
| 139 | 1e110e11 \| 1e111e33 | — | (42.5 deg, 42.5 deg) |

- In every closed pattern, the 'F' pairs turned out unnecessary: those patterns closed through other pairs. Those were all same-cell pairs (two T squares in one cell, the decisive mechanism of C14X.md) and enough cross pairs.
- The full list is in certs/mpairs_summary.json, in the entries whose open boxes carry the flag "F".
- Every same-cell pair job that was run eventually completed. Eight of them, the four sign jobs of the pair 0e110e00 in patterns 2 and 90, needed 700 to 1174 s.

## E1 and negative controls
- E1, the actual packing at U < V, has 10 near-axis squares, i.e. 7 tilts above 1/64 (producer report and C14X.md). So E1 is outside C14, which has exactly 3 tilts > 1/64. None of these exclusions contains E1.
- The producer's relaxation controls (c14x_controls.py, controls.json) were not re-run: this shard changes no rows and no code. They are the producer's result at 08b11ad and are not claimed anew.
- Since only decoupled rows are used, the known coupled-mode gap (structure 20) is not relevant here.

## Coverage gained and exact remaining gap
**Gained** (COMPUTED_RIGOROUS, CONDITIONAL on C14-TOK (c),(d),(e) and on C14X.md sections 1-4 and 6): 27 more moving-hole pattern orbits of C14^m are excluded: 2, 5, 15, 22, 29, 41, 53, 54, 58, 74, 76, 90, 118, 122, 135, 137, 139, 143, 147, 153, 158, 161, 164, 165, 174, 177, 183.
- Each exclusion is certified: exact Fraction arithmetic, and continuum coverage of the tilt domain by boxes, never samples.
- Each passed the producer's verifier (a byte-identical copy), which is the same author's kernel. The non-author kernel re-check is c14-merge's task. All new certificates are decoupled, so that kernel can check them.

**Remaining in this shard:** 30, 138, 166, 168, 182, with 165 open multisets each.
- If cross pairs are 'F', closing them needs the triple jobs (mtriples) or the coupled mode (mcpairs).
- Coupled rows are NOT accepted by the non-author kernel of xaudit-c14-struct-decide, so a coupled closure would need a new audit.

**Scope:** nothing here proves G, changes the lower bound 73/16, or touches E1. C14 is only the class "exactly three tilts > 1/64".

## Resume command
```
cd teams/team-a/runs/20260923-01/c14-shards/moving-2
/opt/homebrew/bin/python3 sched.py mpairs 600 --procs 2 --only 30,138,166,168,182
/opt/homebrew/bin/python3 sched.py mpairs 7200 --procs 2 --only 30,138,166,168,182 --retry-timeouts
C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 c14x_verify.py certs     # expect VERIFY PASS
/opt/homebrew/bin/python3 status.py      # producer-side view (information only)
```
- `sched.py` resumes from certs/mpairs_summary.json. It skips jobs already done and pairs already closed.
- A replay of this shard's result is the verifier command alone. It takes about 13 to 27 minutes with 2 processes under load.

## Per structure

- si 2: closed (open 0) 
- si 5: closed (open 0) 
- si 15: closed (open 0) 
- si 22: closed (open 0) 
- si 29: closed (open 0) 
- si 30: open (open 165) time budget: no pair jobs run (9 cells, all singles open)
- si 41: closed (open 0) 
- si 53: closed (open 0) 
- si 54: closed (open 0) 
- si 58: closed (open 0) 
- si 74: closed (open 0) 
- si 76: closed (open 0) 
- si 90: closed (open 0) 
- si 118: closed (open 0) 
- si 122: closed (open 0) 
- si 135: closed (open 0) 
- si 137: closed (open 0) 
- si 138: open (open 165) time budget: no pair jobs run (9 cells, all singles open)
- si 139: closed (open 0) 
- si 143: closed (open 0) 
- si 147: closed (open 0) 
- si 153: closed (open 0) 
- si 158: closed (open 0) 
- si 161: closed (open 0) 
- si 164: closed (open 0) 
- si 165: closed (open 0) 
- si 166: open (open 165) time budget: no pair jobs run (9 cells, all singles open)
- si 168: open (open 165) time budget: no pair jobs run (9 cells, all singles open)
- si 174: closed (open 0) 
- si 177: closed (open 0) 
- si 182: open (open 165) time budget: no pair jobs run (9 cells, all singles open)
- si 183: closed (open 0) 

## Verifier

VERIFY PASS, 0 failures, from the byte-identical producer verifier c14x_verify.py run on c14-shards/moving-2/certs with C14X_VERIFY_PROCS=2 (verify_final.log; certs/verify.json sha256 b80fb3ec...6c06427e). It verified 1183 jobs: 584 msingles, of which 323 are complete, and 599 mpairs, of which 567 are complete. It checked 8,341,701 exact pair leaves and 253,519 single leaves. In closure_moving, 27 of this shard's 32 patterns are closed and 5 are open, with 825 open multisets.

## Code changes

I did not change any producer code: all copied files still match 08b11ad (shasum -c COPIED_SHA256.txt reports 0 mismatches). New files are listed below.
- sched.py is a scheduler. It builds the driver's exact mpairs --fdomain job tuples and runs them through the unmodified entry point `c14x_run.py batch`. It only reorders and skips jobs. It refuses to overwrite a hard-linked file and merges summaries under a flock.
- status.py gives a producer-side progress view.
- worklist.py makes the initial count.
- Disclosed deviation: the summaries are new files, not hard links, because the driver and verifier rewrite them in place. msingles_summary.json keeps the producer's records for these 32 patterns unchanged.
- Disclosed producer bug, not used: `c14x_run.py --todo` reads the constant-hole `closure`, not `closure_moving`, so it gives wrong multisets for m* levels.

## Witnesses

- No exact R14^X14 witness was extracted. 31 decoupled pair jobs are 'F': a float LP found a feasible point at the centre tilt of an initial box. This is discovery only, not exact. Example: pattern 2, cells 0e001e11|0e110e00, signs mm, m=(2163319/6400000, 212563/6400000), about (37.4 deg, 3.8 deg). All 31 are cross-cell pairs. None blocks a closed pattern. The full list is in certs/mpairs_summary.json (open boxes with the flag F).

## Resume

`cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-shards/moving-2 && /opt/homebrew/bin/python3 sched.py mpairs 600 --procs 2 --only 30,138,166,168,182 && /opt/homebrew/bin/python3 sched.py mpairs 7200 --procs 2 --only 30,138,166,168,182 --retry-timeouts && C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 c14x_verify.py certs`
