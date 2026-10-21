<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_ada48bba-bae). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — closeout/pin-route2

## Summary

Non-author, hash-pinned replay of the Route II (joint-lp-decide) certificates at input commit 7bac6d4. Two harness notes: a REPORT.md write was refused, so the report is REPORT.txt, and the table is PINNED_REPLAY.txt plus pinned_replay.json.

1. Hashes (COMPUTED): computed the full sha256 and byte size of all 24 files in joint-lp-decide/{certs (12), certs_full (10), certs_patch (2)}. All 24 match LARGE_CERT_MANIFEST.json as committed at 7bac6d4 (read with git show) and the working-tree copy. No manifest entry is missing and there are no extra files. After each run I re-hashed the stream just read, then re-hashed all 24 files at the end. Nothing changed.

2. Replay: the verifier is the adversary's own xaudit-joint-lp-decide/xv_verify.py @ 7bac6d4 (sha256 a68d9f23af3574f3a0efbfe2dab8d64e378fa7e5ff85b751473eda96c91b1153), unmodified. I ran a byte-identical copy at adv/xv_verify.py. Its hard-coded input path goes through read-only symlinks inside my directory, so nothing was written outside it. The producer's verify_certs.py was never run. Each of the 12 certificate streams got its own run under a 1500 s perl alarm with NPROC=4.
- Theorem J and JB-COR rely on certs/ only. All six classes gave exit 0 and COMPLETE: switch0 22,677 leaves, switch1 85,042, const00 80,143, const01 570,641, const10 554,151, const11 1,773,973. Total 3,086,627 Farkas leaves, 0 uncovered, 0 failures, max wall time 111 s.
- certs_full: all five classes gave exit 0 and COMPLETE, 2,756,014 leaves in total.
- certs_patch/const11 gave exit 1, which is the verifier's code for INCOMPLETE: 2,822 records certified, 1,774,752 leaves, 230 uncovered boxes, 0 failures.
- All 12 verifier summaries are identical, on every field except run time, to the adversary's summaries committed at 7bac6d4.

This is provenance and reproducibility only. Running the same kernel a second time is not an independent analytic audit. No mathematical status changes: Theorem J is still a candidate pending master review, and JB-COR is still CONDITIONAL on TKPG, xaudit-C sec. 1 and SC1. G stays open.

FULL REPORT TEXT (REPORT.txt):
# closeout/pin-route2 — hash-pinned non-author replay of Route II certificates
Claim/family: CERT-PROVENANCE follow-up for Route II: joint-lp-decide Theorem J (= JB-TILE-WEAK, candidate TEAM-A-R02-JOINT-TILE), JB-TILE-STRONG5 and JB-COR. Status: exact-replayed (provenance). Label: COMPUTED. The verifier certifies each leaf in exact Fraction arithmetic (b > 0); the min_bound it prints is only a float rendering.
What was done:
(1) Hashed all 24 files: 24/24 match the manifest at 7bac6d4 and the working-tree copy.
(2) Copied the verifier byte-identically (git show) to adv/xv_verify.py. Its PROD path resolves through symlinks joint-lp-decide/{certs,certs_full,certs_patch} -> ../../../joint-lp-decide/<dir>. The producer verifier was not run.
(3) One run per stream, NPROC=4, alarm 1500 s. Streams re-hashed after each run; all 24 files re-hashed once more at the end; no change.
Results, certs/ (relied on):
- switch0 8023fd95...9238532: exit 0, 1.7 s, 22,677 leaves, 1072/1072 records, COMPLETE
- switch1 0e9a959a...32ee41: exit 0, 5.9 s, 85,042 leaves, 1837/1837, COMPLETE
- const00 1b342741...b09d7e4: exit 0, 5.0 s, 80,143 leaves, 684/684, COMPLETE
- const01 950c8a7d...a122d53: exit 0, 28.0 s, 570,641 leaves, 2019/2019, COMPLETE
- const10 a97a1480...1bc941ba: exit 0, 27.7 s, 554,151 leaves, 2019/2019, COMPLETE
- const11 181749fc...71101e: exit 0, 111.1 s, 1,773,973 leaves, 4017/4017, COMPLETE
Results, not relied on by Theorem J:
- certs_full switch0, switch1, const00, const01, const10: exit 0, COMPLETE. Leaves 32,801, 100,978, 247,877, 1,205,544 and 1,168,814. 32 empty variable boxes in each switch class.
- certs_patch/const11 9ff2a357...cb347767: exit 1 = INCOMPLETE, 113.2 s, 2822/2822 records certified, 1,774,752 leaves, 230 uncovered boxes, 0 failures. It also reads its roots from certs/const11.jsonl.gz, which is pinned above.
The *.summary.json files are hashed and match, but the verifier does not read them. compare_prior.json reports ALL IDENTICAL against the adversary's results at 7bac6d4.
Replay (from closeout/pin-route2):
- /opt/homebrew/bin/python3 pin_replay.py 4 — delete logs/*.result.json first for a fresh run of about 8 minutes.
- /opt/homebrew/bin/python3 compare_prior.py — expected output: ALL IDENTICAL.
- Single file: perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 adv/xv_verify.py DIR CLASS 4
- Prerequisite: the local, gitignored certificate directories must be present with the pinned hashes.
Caveats:
- No judgement is made here on whether the verifier's rows encode R correctly or whether R is a valid relaxation.
- certs/switch0 ran in a first test invocation; the full run reused its checkpoint after its hash was checked again.
- Spawner: joint-lp-decide/ in this directory holds symlinks into gitignored directories. Do not commit them as certificates.
- The E1 control does not apply because no exclusion is claimed.
Gap: the Route II provenance gap is closed. const11 with F>D stays undecided by R (230 boxes), JB-COR stays conditional (TKPG, xaudit-C sec. 1, SC1), and G stays open.

## Replay table

| directory | script | exit | identical | note |
|---|---|---|---|---|
| certs | switch0 | 0 | yes | sha256 8023fd95555bb4fb5121deb9f012f4650b9e5f86f88070f923491eead9238532; 22677 leaves; 1072/1072 records (328 regime); COMPLETE; relied on by Theorem J |
| certs | switch1 | 0 | yes | sha256 0e9a959ad0cf00263372bf2132e1452dd2c76d0f351699be1856e74bad32ee41; 85042 leaves; 1837/1837 records; COMPLETE; relied on |
| certs | const00 | 0 | yes | sha256 1b3427411ef7ee1d4b4685fb4fd997948430eb3a501ac1ccac31a3c98b09d7e4; 80143 leaves; 684/684; COMPLETE; relied on |
| certs | const01 | 0 | yes | sha256 950c8a7db661d647b252ba29e66ced0b05d6c06e3a5ad0c7ac3e13e48a122d53; 570641 leaves; 2019/2019; COMPLETE; relied on |
| certs | const10 | 0 | yes | sha256 a97a14804e402e26f9996e49f62e7741feeed9a91907295f816a308f1bc941ba; 554151 leaves; 2019/2019; COMPLETE; relied on |
| certs | const11 | 0 | yes | sha256 181749fc66f4517a73867cee86b4b721734a1845dc1f42607f54ddf8f871101e; 1773973 leaves; 4017/4017 (340 regime); COMPLETE; relied on |
| certs_full | switch0 | 0 | yes | sha256 2ab43796ad59781280865748269d7b8368638102b1d546c89a7fd1fd11a72aa3; 32801 leaves; 32 empty varboxes; COMPLETE; informational |
| certs_full | switch1 | 0 | yes | sha256 b5f83a880dda420f0085e44523fae61081c51f2245dde3aa19ffade42edaab36; 100978 leaves; 32 empty varboxes; COMPLETE |
| certs_full | const00 | 0 | yes | sha256 960fa1051a8f51a9da8081b0d4938c03b8e9d362ac9bc1e9235cc19a408af37f; 247877 leaves; COMPLETE |
| certs_full | const01 | 0 | yes | sha256 4d226bc227d424f321d7154de19b89b8aeff8cbc4dd6631a91dbe697eead0846; 1205544 leaves; COMPLETE |
| certs_full | const10 | 0 | yes | sha256 22f59bfbb1b3ac1987aec6b07fd7a2952528bfe7f51074d93fe96425dc24f980; 1168814 leaves; COMPLETE |
| certs_patch | const11 | 1 | yes | sha256 9ff2a357d76cda0371435db0c884e2ce21310ca8c2c74c5c18b64b47cb347767; exit 1 = INCOMPLETE by design; 2822/2822 records certified, 1774752 leaves, 230 uncovered, 0 failures; roots read from certs/const11 |

## Findings

- All 24 Route II files (certs 12, certs_full 10, certs_patch 2) match LARGE_CERT_MANIFEST.json at 7bac6d4 by full sha256 and byte size. Nothing is missing, there are no extra files, and all hashes were unchanged after the replays.
- The non-author verifier xaudit-joint-lp-decide/xv_verify.py @ 7bac6d4 (sha256 a68d9f23...1153) was run unmodified. It certified all six certs/ classes that Theorem J and JB-COR rely on as COMPLETE: 3,086,627 Farkas leaves, 0 uncovered, 0 failures.
- certs_full: all five classes COMPLETE, 2,756,014 leaves. certs_patch/const11: INCOMPLETE as designed (exit 1), 230 uncovered boxes, 2,822 records certified, 0 failures.
- All 12 verifier summaries are identical, on every field except run time, to the adversary's committed results at 7bac6d4.
- The producer's verify_certs.py was never run. This is provenance only, not an independent analytic audit, and it changes no mathematical status (JB-COR stays conditional on TKPG, xaudit-C sec. 1 and SC1; G stays open).
- Spawner caution: pin-route2/joint-lp-decide/ contains symlinks into gitignored certificate directories. Do not stage them as certificates.
- Harness note: the REPORT.md write was refused; REPORT.txt and PINNED_REPLAY.txt carry the content.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route2/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route2/PINNED_REPLAY.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route2/pinned_replay.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route2/compare_prior.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route2/pin_replay.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route2/compare_prior.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route2/adv/xv_verify.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route2/adv/xv_results/
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route2/logs/
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route2/joint-lp-decide/ (symlinks only)
