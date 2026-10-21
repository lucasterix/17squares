<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_eadb682e-59b). -->

# Result — c14-shard moving-0

## Summary

Shard moving-0 is partial. 29 of my 32 moving-hole pattern orbits are now closed by exact certificates: 0, 12, 14, 21, 28, 34, 49, 51, 69, 110, 113, 121, 131, 134, 141, 145, 150, 152, 156, 160, 162, 163, 170, 176, 179, 184, 187, 188, 189. My byte-identical copy of the producer's verifier checked them: VERIFY PASS, 1501 jobs, 1064 complete tilings, 6,643,612 exact leaves, 0 failures. Three orbits stay open: si 4 (165 -> 59 open multisets), si 136 (165 -> 50) and si 185 (364 -> 220). Everything is CONDITIONAL on C14-TOK (candidate, audited SOUND, not master-accepted) and on C14X.md. Only decoupled mpairs jobs were used: no coupled jobs, no triples, no code changes. Two queue runners overlapped for about 20 minutes, which meant 4 processes instead of 2 and lost index records. I rebuilt the records exactly with recover_p14.py, the verifier re-checked every fact they contain, and the incident is disclosed. No exact feasible point of R14 ^ X14 was found; the 'F' flags are float tests only. The files are the deliverable and the certificates stay local.

## Report

# c14-shards/moving-0 — Team A run 20260923-01, wave 6 (C14 shard moving-0)

- Claim ID / family: contributes to TEAM-A-R03-C14X-MOVE (family A-14). No new claim id is proposed; this shard extends that claim's closure list (closure_moving).
- Producer input: c14-struct-decide @ 08b11ad. The code was copied byte-identically (see COPIED_SHA256.txt); the certificates are listed in LARGE_CERT_MANIFEST.json. Nothing is committed here.
- Status: partial.
  - 29 of the 32 assigned pattern orbits are closed.
  - My byte-identical copy of the producer's verifier checked them: VERIFY PASS, 0 failures.
  - 3 orbits stay open: 4, 136 and 185.
- Stage-by-stage history: SHARD_progress_log.txt and stages.log.

## Domain and statement (unchanged from MOVE)
- Objects: admissible packings of 17 unit squares in [0,L]^2 with L <= V = 11689/2500.
- Boundary conventions: interiors are disjoint, boundary contact is allowed, chords are open and phases are generic.
- Tilts: exactly three unsigned tilts lie in (1/64, pi/4]. They are covered as m = tan(t/2) in [1/128, 41422/100000], with both signs.
- Holes: the missing multisets move (moving holes, C14^m).
- The token pattern is one of the 190 orbits of Lemma M (C14X.md s6); si indexes w14_patterns.json.

**Result (COMPUTED_RIGOROUS given the dependencies, so CONDITIONAL).** For each si in {0,12,14,21,28,34,49,51,69,110,113,121,131,134,141,145,150,152,156,160,162,163,170,176,179,184,187,188,189}, no packing in the domain above realises pattern si.

**Proof.** C14X.md s4 applies.
- Every 3-multiset of labelled cells contains a sub-multiset that is closed sign-wise.
- "Closed" means a single job, or an F-domain pair job, with a complete exact interval-Farkas tiling.
- The verifier recomputes this closure from the certificates it checked: open_multisets is [] for these si in certs/verify.json.

**Dependencies.**
- C14-TOK (c),(d),(e): candidate, audited SOUND, not master-accepted.
- C14X.md: Lemma W14, Theorem X14, the typing lemma and generalised sub-labels, Lemma M, the s3 rows in decoupled mode, and s4.
- Only decoupled mpairs jobs are used: no coupled (mcpairs) jobs and no triples.
- Not used: RP3/RP4, MP6/MP7, TEAM-A-R01-STRUCT and RP4O1.
- The adversary xaudit-c14-struct-decide found W14/CONST/MOVE SOUND. These certificates are new and have had no non-author replay.

## Per structure (open 3-multisets: producer verify.json -> this shard's verify.json)
Closed (29):
- 0 (10->0), 12 (56->0), 14 (10->0), 21 (10->0), 28 (10->0), 34 (20->0)
- 49 (56->0), 51 (10->0), 69 (10->0), 110 (10->0), 113 (20->0), 121 (56->0)
- 131 (35->0), 134 (10->0), 141 (1->0), 145 (10->0), 150 (10->0), 152 (56->0)
- 156 (165->0), 160 (20->0), 162 (1->0), 163 (10->0), 170 (10->0), 176 (1->0)
- 179 (1->0), 184 (10->0), 187 (1->0), 188 (1->0), 189 (56->0)

Job and leaf counts per structure are in shard_summary.txt.

Open (3). The exact multisets and incomplete jobs are in open_remaining.json.

**si 4** (chain (0,0)-(0,1), fixed hole (1,2)): 165 -> 59.
- Obstacle: the same-cell pair in the hole cell 0e111e22 is not certified.
  - The producer's 1200 s run ended with boxes exhausted at depth 12, plus time-outs.
  - For signs pp, those boxes lie in m1 in [0.3300, 0.3380] (36.5-37.4 deg) and m2 in [0.3920, 0.4142] (42.8-45.0 deg). This is a near-45-degree thin-margin region, like EPS-45.
  - My pp and pm jobs ran with a 600 s limit and stayed incomplete. mp and mm were not rerun.
- The cross pairs 0e001e22-0e111e11 timed out at 600 s (4 jobs).
- The cross pairs 0e001e11-0e111e22 abort at once, because the decoupled LP is feasible at a centre point (flag F). The two cells belong to different holes, so this is expected.

**si 136** (chain (0,1)-(1,1), fixed hole (2,0)): 165 -> 50.
- All same-cell pairs are closed, including the hole pair 1e220e00 (95-200 s per sign).
- What remains: 50 triples of three distinct cells, among 8 cells.
- Three cross jobs were incomplete at 420 s: 1e110e11-1e220e11 mp/pp and 1e110e11-1e220e01 pp. Their records were lost (see Incidents), so they are not in verify.json.
- The obstacle is time.

**si 185** (chain (1,1)-(1,2), fixed hole (2,0)): 364 -> 220.
- All same-cell pairs are closed (hole pair 0e220e00: 77-202 s).
- What remains: 220 triples of distinct cells, among 12 cells.
- The cross-pair covers were queued but never reached. This is a time limit, not a mathematical obstruction.

No exact feasible point of R14 ^ X14 was found. The F flags are float centre tests in the decoupled relaxation, for pairs in cells that do not interact. They are not witnesses, and nothing is claimed from them.

## Verification (evidence)
Replay from the shard directory:

```
C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 c14x_verify.py
```

- The verifier is my byte-identical copy (sha256 930223c9ba380043789804ce47b6dc8e85037a5cb12d42f816cad0567faaf2ae) and defaults to ./certs.
- Log: verify_shard.log. Output: "jobs verified: 1501, complete tilings: 1064, failures: 0", VERIFY PASS, in 18.5 min.
- 6,643,612 exact leaves were checked. 186 incomplete pair jobs are listed but not checked, and the closure never uses them.
- The log line "moving-hole patterns with open multisets: 161 of 190" has a simple reason: this directory holds data only for my 32 structures, and 29 of them closed. The constant-family lines ("21 of 21 open") likewise mean only that no constant data is here.
- sha256 values:
  - certs/verify.json: 10b027032ee619596323133a352bed81b1ad3ea6d80bfaf37346d8dca46500d1
  - certs/mpairs_summary.json: 1692c62c2ba3e3fe2ce858ae44eca137c7026935fa403b9887f86e83bdd39f2b
  - certs/msingles_summary.json: 555ac98b805510e35da9ce9eaaf05a39f6f633fe456578663379db4986c0ac2b
- CERTS_SHA256.txt lists all 1,504 certificate files.
  - 496 msingles files are hard links to c14-struct-decide/certs. Their hashes equal LARGE_CERT_MANIFEST.json.
  - 1,008 files are new. The total is 115 MB, kept local like the producer's.

**Scope.**
- Coverage: continuum coverage of the tilt boxes, never samples.
- Arithmetic: exact Fraction arithmetic in every leaf check.
- E1 control (inherited): E1 at U and at V has 10 near-axis squares, so it lies outside the exactly-three-tilts class. Nothing here can exclude it.
- The known relaxation witnesses (PAIR-WITNESS, N1, s', NCORE_r1) are not instances of this relaxation.

## Code changes to producer code: NONE
Every copied file still matches COPIED_SHA256.txt, and the certificate format is unchanged.

New helper files, all information-only and none used by the verifier:
- plan.py: work list and closure preview.
- stages.py and cover.py: they write --select files; cover.py is a greedy set cover of the open triples.
- run_stages.sh and run_queue.sh: sequential queue runners.
- shard_summary.py: per-structure table built from verify.json.
- recover_p14.py: index-record recovery (see Incidents).

**Driver command.**
- Flags throughout: `c14x_run.py mpairs --fdomain --same-first --select FILE --only <32 si> --procs 2 --depth 12`.
- Per-job limit: C14X_JOB_SECONDS between 420 and 2400.

**Driver defect, reported and not patched: --todo does not work for moving levels.**
- It reads vj["closure"] (the constant family) instead of "closure_moving".
- For pair levels it yields 3-region combos.
- I did not use --todo.

## Incidents (disclosed)
**1. Two queue runners overlapped (13:55-14:16).**
- Cause: `pkill -f moving-0/run_queue.sh` did not match the runner, which had been started with a relative path. The runner survived and started stage p13 while I launched p14.
- Effect on processes: for about 20 minutes this shard ran 4 worker processes instead of 2.
- Effect on data: each driver rewrote certs/mpairs_summary.json from its own view, and p13 wrote last, dropping p14's index records.
- The two drivers used disjoint job names (p13 only reached si 4), so no certificate file was written twice.
- Repair: recover_p14.py rebuilt the records of the 35 p14 jobs the log reports complete.
  - It checks their box and leaf counts against the files.
  - It sets init_boxes exactly as the driver does.
- The verifier independently re-checks the F-domain boxes against the verified singles, the coverage of each initial box, and every leaf. A wrong record can therefore only fail or shrink the closure.
- I deleted the 3 incomplete p14 files (link count 1, my own).

**2. Pair jobs killed on purpose (2B, p6, p12) to re-prioritise.** Killed jobs have no summary record.

**3. Summaries are copies, not hard links.** The driver rewrites the summaries in place, so a hard link would have truncated the producer's file. Only msingles certificate files are hard-linked, and they are never rerun.

## Resume
See resume_command. Before re-running a job name that has a file in certs/, check its link count; a hard-linked file must be unlinked first, never overwritten.

For si 4, the hole pair probably needs depth > 12 or coupled mode (mcpairs).
- The coupled rows use only core-box facts, so they should carry over to slider ranges.
- The verifier supports mcpairs.
- mcpairs on moving patterns is unused and unaudited, so it would need its own adversary.

## Remaining gap
- Open here: si 4, 136 and 185, with 59 + 50 + 220 open 3-multisets.
- Also outstanding: the other shards' structures, master acceptance of C14-TOK, and a non-author replay of these certificates.
- C14 is only the class with exactly three tilts > 1/64. G is untouched, and the lower bound 73/16 is unchanged.

## Per structure

- si 0: closed (open 0) 
- si 4: open (open 59) The hole-cell same pair 0e111e22 is not certified: boxes exhausted at depth 12 near (36.5-37.4 deg, 42.8-45 deg), plus time-outs at 600 s (here) and 1200 s (producer). Cross pairs 0e001e22-0e111e11 timed out at 600 s. Pairs 0e001e11-0e111e22 have a feasible decoupled LP centre (float 'F', cells of different holes).
- si 12: closed (open 0) 
- si 14: closed (open 0) 
- si 21: closed (open 0) 
- si 28: closed (open 0) 
- si 34: closed (open 0) 
- si 49: closed (open 0) 
- si 51: closed (open 0) 
- si 69: closed (open 0) 
- si 110: closed (open 0) 
- si 113: closed (open 0) 
- si 121: closed (open 0) 
- si 131: closed (open 0) 
- si 134: closed (open 0) 
- si 136: partial (open 50) Time. All same-cell pairs are closed; 50 triples of distinct cells (8 cells) remain. Three cross jobs were incomplete at 420 s and their records were lost in the overlap incident.
- si 141: closed (open 0) 
- si 145: closed (open 0) 
- si 150: closed (open 0) 
- si 152: closed (open 0) 
- si 156: closed (open 0) 
- si 160: closed (open 0) 
- si 162: closed (open 0) 
- si 163: closed (open 0) 
- si 170: closed (open 0) 
- si 176: closed (open 0) 
- si 179: closed (open 0) 
- si 184: closed (open 0) 
- si 185: partial (open 220) Time. All same-cell pairs are closed (the hole pair 0e220e00 closed); 220 triples of distinct cells (12 cells) remain. The cross-pair covers were queued but not reached.
- si 187: closed (open 0) 
- si 188: closed (open 0) 
- si 189: closed (open 0) 

## Verifier

VERIFY PASS from my byte-identical copy of c14x_verify.py (sha256 930223c9...), run as C14X_VERIFY_PROCS=2 on ./certs. Output: jobs verified 1501, complete tilings 1064, failures 0, with 6,643,612 exact leaves; 186 incomplete pair jobs were listed but not checked. In closure_moving, all 29 closed si have open_multisets = []; si 4 has 59, si 136 has 50 and si 185 has 220. Log: verify_shard.log. certs/verify.json sha256: 10b027032ee619596323133a352bed81b1ad3ea6d80bfaf37346d8dca46500d1.

## Code changes

None to the producer code: all 15 copied files still match COPIED_SHA256.txt, which equals 08b11ad, and the certificate format is unchanged. The new helper scripts are information-only (plan.py, stages.py, cover.py, run_stages.sh, run_queue.sh, shard_summary.py) and none is used by the verifier. recover_p14.py is a disclosed data recovery: it rebuilt 35 index records in certs/mpairs_summary.json after two queue runners overlapped, and the verifier re-checks every field those records assert. Driver defect found and not patched: `--todo` is unusable for moving levels, because it reads vj['closure'] instead of 'closure_moving' and yields 3-region combos at pair level.

## Witnesses


## Resume

`cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/c14-shards/moving-0 && printf 'cover:136,185:1800:run_p15_cover.log\ncover:136,185:1800:run_p16_cover.log\nsel_p6b_same4.json:7200:run_p6b_same4.log\n' > queue.txt && nohup /bin/zsh "$PWD/run_queue.sh" >/dev/null 2>&1 & ; afterwards: C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 c14x_verify.py > verify_shard2.log 2>&1 && /opt/homebrew/bin/python3 shard_summary.py   (stop: pkill -f "$PWD/run_queue.sh"; pkill -f "$PWD/run_stages.sh"; pkill -f "$PWD/c14x_run.py")`
