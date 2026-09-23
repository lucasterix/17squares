# c14-shards/moving-0 — Team A run 20260923-01, wave 6 (C14 shard moving-0)

- Claim ID / family: contributes to TEAM-A-R03-C14X-MOVE (family A-14). No new claim id is
  proposed; this shard extends that claim's closure list (closure_moving).
- Producer input: c14-struct-decide @ 08b11ad (code copied byte-identically, see
  COPIED_SHA256.txt; certificates listed in LARGE_CERT_MANIFEST.json). Nothing committed here.
- Status: partial. 29 of 32 assigned pattern orbits are closed, verified by the producer's
  verifier (my byte-identical copy): VERIFY PASS, 0 failures. 3 orbits (4, 136, 185) stay open.
- The stage-by-stage history is in SHARD_progress_log.txt and stages.log.

## Domain and statement (unchanged from MOVE)
Admissible packings of 17 unit squares in [0,L]^2 with L <= V = 11689/2500. Interiors are
disjoint, boundary contact is allowed, chords are open and phases generic. Exactly three unsigned
tilts lie in (1/64, pi/4]; they are covered as m = tan(t/2) in [1/128, 41422/100000], both signs.
The missing multisets move ("moving holes", C14^m). The token pattern is one of the 190 orbits of
Lemma M (C14X.md s6); si indexes w14_patterns.json.

**Result (COMPUTED_RIGOROUS given the dependencies, so CONDITIONAL).** For each si in
{0,12,14,21,28,34,49,51,69,110,113,121,131,134,141,145,150,152,156,160,162,163,170,176,179,
184,187,188,189}, no packing in the domain above realises pattern si.

Proof: C14X.md s4 applies. Every 3-multiset of labelled cells of si contains a sub-multiset
that is closed sign-wise (single, or F-domain pair, with complete exact interval-Farkas tilings).
The verifier recomputes this closure from the certificates it checked ("open_multisets": [] for
these si in certs/verify.json).

Dependencies, named: C14-TOK (c),(d),(e) (candidate, audited SOUND, not master-accepted);
C14X.md Lemma W14, Theorem X14, the typing lemma and generalised sub-labels, Lemma M, the rows
of s3 in decoupled mode, and s4. Only decoupled mpairs jobs are used: no coupled (mcpairs) and
no triples. RP3/RP4, MP6/MP7, TEAM-A-R01-STRUCT and RP4O1 are NOT used. The non-author
adversary xaudit-c14-struct-decide found W14/CONST/MOVE SOUND; the certificates themselves are
new and have had no non-author replay.

## Per structure (open 3-multisets: producer verify.json -> this shard's verify.json)
Closed (29): 0 (10->0), 12 (56->0), 14 (10->0), 21 (10->0), 28 (10->0), 34 (20->0),
49 (56->0), 51 (10->0), 69 (10->0), 110 (10->0), 113 (20->0), 121 (56->0), 131 (35->0),
134 (10->0), 141 (1->0), 145 (10->0), 150 (10->0), 152 (56->0), 156 (165->0), 160 (20->0),
162 (1->0), 163 (10->0), 170 (10->0), 176 (1->0), 179 (1->0), 184 (10->0), 187 (1->0),
188 (1->0), 189 (56->0). Per-structure job and leaf counts are in shard_summary.txt.

Open (3); the exact multisets are in open_remaining.json:
- **si 4** (chain (0,0)-(0,1), fixed hole (1,2)): 165 -> 59.
  - Obstacle: the same-cell pair in the hole cell 0e111e22 is not certified.
    - The producer's run at 1200 s ended with depth-12-exhausted boxes plus time-outs. Its pp
      depth-exhausted boxes lie in m1 in [0.3300, 0.3380] (36.5-37.4 deg) and
      m2 in [0.3920, 0.4142] (42.8-45.0 deg). This is a near-45-degree thin-margin region, like
      EPS-45.
    - Here the pp and pm jobs ran with a 600 s limit and stayed incomplete; mp and mm were not
      rerun.
  - Cross pairs 0e001e22-0e111e11 timed out at 600 s (4 jobs).
  - Cross pairs 0e001e11-0e111e22 abort at once: the float centre test finds the decoupled LP
    feasible (flag F). Those two cells belong to different holes, so this is expected.
  - Incomplete jobs: see open_remaining.json.
- **si 136** (chain (0,1)-(1,1), fixed hole (2,0)): 165 -> 50.
  - All same-cell pairs are closed, including the hole pair 1e220e00 (95-200 s per sign).
  - Left: 50 triples of three distinct cells, among 8 cells.
  - Three cross jobs were incomplete at 420 s (1e110e11-1e220e11 mp/pp, 1e110e11-1e220e01 pp).
    Their records were lost (see Incident), so they are not in verify.json.
  - Time ran out.
- **si 185** (chain (1,1)-(1,2), fixed hole (2,0)): 364 -> 220.
  - All same-cell pairs are closed (hole pair 0e220e00: 77-202 s).
  - Left: 220 triples of distinct cells, among 12 cells. Cross covers were queued but never
    reached, so this is a time limit, not a mathematical obstruction.

No exact feasible point of R14 ^ X14 was found. The F flags are float centre tests in the
decoupled relaxation, for pairs in non-interacting cells. They are not witnesses and nothing is
claimed from them.

## Verification (evidence)
Command, run from this directory:

    C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 c14x_verify.py

- The script is the byte-identical copy (sha256 930223c9...); it defaults to ./certs.
- Log: verify_shard.log. Result: "jobs verified: 1501, complete tilings: 1064, failures: 0",
  VERIFY PASS, in 18.5 min.
- 6,643,612 exact leaves checked. 186 incomplete pair jobs are listed but unchecked, and the
  closure never uses them.
- The run reports "moving-hole patterns with open multisets: 161 of 190". Only my 32 structures
  have data here: 29 closed, and the other 161 are other shards' or untouched.
- sha256 values:
  - certs/verify.json: 10b02703...
  - certs/mpairs_summary.json: 1692c62c...
  - certs/msingles_summary.json: 555ac98b...
- The constant-family lines of the log ("21 of 21 open") only mean that no constant data is in
  this directory.
- Certificate files are listed with sha256, size and kind in CERTS_SHA256.txt: 1,504 files.
  - 496 msingles files are hard links to c14-struct-decide/certs (hashes equal to
    LARGE_CERT_MANIFEST.json).
  - 1,008 files are new. The 115 MB are kept local, like the producer's.

Scope: continuum coverage of the tilt boxes (never samples), exact Fraction arithmetic in every
leaf check, and the E1 control is inherited. E1 at U and at V has 10 near-axis squares, so it is
outside the "exactly three tilts > 1/64" class and nothing here can exclude it. No relaxation
witness (PAIR-WITNESS, N1, s', NCORE_r1) is an instance of this relaxation, as the producer
noted.

## Code changes to producer code: NONE
Every copied file still matches COPIED_SHA256.txt. The certificate format is unchanged.

New helper files, all information-only. None is used by the verifier.
- plan.py: work list and closure preview.
- stages.py and cover.py: they write --select files; cover.py is a greedy set cover of the
  open triples.
- run_stages.sh and run_queue.sh: they run the driver sequentially.
- shard_summary.py: per-structure table from verify.json.
- recover_p14.py: see Incident.

Driver flags used throughout: `c14x_run.py mpairs --fdomain --same-first --select FILE --only <32
si> --procs 2 --depth 12`, with C14X_JOB_SECONDS between 420 and 2400. The per-stage logs are
run_*.log, and the timeline is in stages.log. --todo was NOT used. For moving levels it reads
vj["closure"] (the constant family) instead of "closure_moving", and it yields 3-region combos
for pair levels. This is a driver defect for moving shards, reported and not patched.

## Incidents (disclosed)
1. **Two queue runners overlapped (13:55-14:16).**
   - Cause: `pkill -f moving-0/run_queue.sh` did not match the runner, because it was started
     with a relative path, so the first runner survived and started stage p13 while I started p14.
   - Effects:
     - For about 20 minutes this shard ran 4 worker processes instead of 2.
     - The two drivers each rewrote certs/mpairs_summary.json from their own view. p13 wrote
       last and dropped p14's index records. The two drivers ran disjoint job names (p13 only
       reached si 4), so no certificate file was written twice.
   - Repair: recover_p14.py rebuilt the index records of the 35 p14 jobs whose log says
     complete. It checks the box and leaf counts against the files, and it sets init_boxes
     exactly as the driver does (product of the singles' open leaves).
   - The verifier independently re-checks the F-domain boxes against the verified singles, the
     coverage of each initial box by leaves, and every leaf. So a wrong record can only fail or
     shrink the closure.
   - The 3 incomplete p14 files (link count 1, my own) were deleted.
2. **Pair jobs killed on purpose (stage 2B, p6, p12)** to re-prioritise. Killed jobs have no
   summary record. None of their files existed, except the partial files of the incomplete p14
   jobs above.
3. **Summaries are copies, not hard links.** The driver rewrites <level>_summary.json in place,
   so a hard link would have truncated the producer's file. Certificate files are hard-linked
   only for msingles, which are never rerun here.

## Resume command (from this directory)

    printf 'cover:136,185:1800:run_p15_cover.log\ncover:136,185:1800:run_p16_cover.log\nsel_p6b_same4.json:7200:run_p6b_same4.log\n' > queue.txt
    nohup /bin/zsh "$PWD/run_queue.sh" >/dev/null 2>&1 &
    # stop: pkill -f "$PWD/run_queue.sh"; pkill -f "$PWD/run_stages.sh"; pkill -f "$PWD/c14x_run.py"
    # (after this session run_stages.sh/run_queue.sh call the driver and each other by absolute
    #  path, so these patterns match only this shard's processes)
    C14X_VERIFY_PROCS=2 /opt/homebrew/bin/python3 c14x_verify.py > verify_shard2.log 2>&1

Before re-running any job name that has a file in certs/, check its link count. A hard-linked
file must be unlinked first, never overwritten.

For si 4, the hole pair probably needs more depth than 12 (edit the --depth argument in
run_stages.sh) or coupled mode (spec `mcpairs=sel_p6b_same4.json:7200:LOG`).
- Coupled rows use only core-box facts: W2 chains, and covering cores from the boxes. So they
  should carry over to slider ranges.
- The verifier supports mcpairs.
- But mcpairs on moving patterns is not yet used or audited anywhere, so it would need its own
  adversary.

## Remaining gap
- si 4, 136 and 185 of this shard: 59 + 50 + 220 open 3-multisets.
- The other shards' structures.
- Master acceptance of C14-TOK.
- A non-author replay of these new certificates.
- C14 is only the class with exactly three tilts > 1/64. G is untouched; 73/16 is unchanged.
