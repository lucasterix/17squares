<!-- Materialized by the Team A spawner from this worker's structured final output (workflow run wf_ada48bba-bae). The harness refused some workers' own report-file writes; the text below is the worker's, verbatim. -->

# Result — closeout/pin-route3

## Summary

# Claim or experiment

- Claim ID / approach family: CERT-PROVENANCE repair for Route III, the certificates in core-plus-x/cert2 behind Theorems B0 (r = 0) and B1 (r = 1) of core-plus-x/CORE_PLUS.md, which TEAM-A-R02-FIFTEEN uses. This is provenance only and makes NO new mathematical claim.
- Producer and immutable base commit:
  - Certificates: core-plus-x at 7bac6d4.
  - Kernel: the non-author adversary xaudit-core-plus-x (xk.py and xverify.py) at 7bac6d4.
  - Replayer: closeout/pin-route3. I am the author of neither.
- Status: exact-replayed, COMPUTED_RIGOROUS as a replay statement (scope below). The harness refused REPORT.md, so the report is REPORT.txt in this directory.
- Domain (inherited, unchanged):
  - R_cert with missing core row r, for all pairs of closed unit squares.
  - Q1: t in [0,1], x in [1/2, V/2] (WLOG by x -> V - x), y in [1/2, V - 1/2].
  - Q2: t in [0,1], centre in [1/2, V - 1/2]^2.
  - V = 11689/2500. Open chords, open bands and windows, as in xk.py.
- Statement replayed:
  - The byte-pinned files r0_jb/* and r1_jb/* encode complete box trees rooted at the two root boxes.
  - The adversary's exact Fraction kernel re-proves every leaf.
  - Hence R_cert(r) has no data for r = 0 and r = 1 on the full JB domain.
- Dependencies (unchanged, not re-audited):
  - Soundness of the xk kill tests and of "packing => R_cert". Both were audited SOUND by xaudit-core-plus-x, conditional on TKPG, SC1, AH1/thm:anisotropic and CF1 (inherited-audited, not master-accepted).
  - Nothing depends on RP3/RP4, MP6/MP7, STRUCT or RP4O1.

## What was done

1. Hashes (pin_hashes.py -> out/hashes.json, PIN_HASHES OK at the start and at the end):
   - cert2/ has 48 files. 41 are certificate files: 9 in ctl_r0_nojb, 18 in r0_jb, 14 in r1_jb. Each directory holds a domain.json and its tasks_*.jsonl files; r0_jb and r1_jb also hold a verify_progress.jsonl.
   - All 41 equal their git blobs in the tree at 7bac6d4 (ls-tree).
   - The 7 *.log files are gitignored and hashed for information only.
   - pin_aggregate.py re-hashes every file after the replay and finds each one unchanged since the pin.
2. Kernel: kernel_copy/xk.py (sha256 baf007a2...0044) and kernel_copy/xverify.py (2af19f88...5a9d) are byte-identical to the adversary's files, to the blobs at 7bac6d4 and to the adversary's checker_hashes.txt. The driver asserts both hashes. No producer code was imported or run.
3. Driver (DISCLOSED, new code of mine):
   - pin_replay.py runs the unchanged xverify.replay (which calls xk.kill) on the tasks of one task file. It loads all task files so that every U -> child-task link is checked, and records per-task leaf counts against the producer's stored stats.
   - pin_aggregate.py repeats xverify.main's global checks: the domain, task 0 = the root pair, r/jb consistency, unique child ids equal to the task ids minus {0}, and every task replayed with no failure, repair or incomplete trace.
   - run_all.sh caps each shard with perl alarm 1500; the driver pauses at 1400 s. No shard needed a resume.
4. Results (PINNED_REPLAY.txt, PINNED_REPLAY.json; aggregate result PINNED REPLAY ALL OK):
   - r1_jb (B1): VALID.
     - 12 shards, all exit 0; 741 s total, longest 165 s.
     - 1,236 tasks and 3,206,184 leaves re-proved, with 0 repairs and 0 failures. The tree is complete.
     - Per-task leaf counts equal the producer's in 1236/1236 tasks, and equal verify_progress.jsonl.
     - Per-reason totals equal the adversary's earlier summary.
   - r0_jb (B0): VALID.
     - 16 shards, all exit 0; 4,571 s total, longest 822 s.
     - 7,267 tasks and 16,750,399 leaves re-proved, with 0 repairs and 0 failures. The tree is complete.
     - Per-task counts equal the producer's in 7267/7267 tasks, and equal verify_progress.jsonl.
     - Per-reason totals equal the adversary's earlier r0 summary. P4 fires on 3,248,400 leaves and P3 on 7,509,251.
   - ctl_r0_nojb (negative control, jb false, not a certificate): as expected.
     - 8 shards, each exit 3 (the control code); 2,743 s total, longest 1,118 s.
     - All 13,581,098 stored leaves are re-proved with JB off, and the counts equal the producer's.
     - 3,496 U leaves have no child task, each giving exactly one link failure, so the global tree check fails. The pipeline cannot pass an open tree.
     - There are no P4 kills.
5. Reflection to r = 2, 3:
   - The argument is written in CORE_PLUS.md (B0/B1 and the "Symmetry used for r = 2" paragraph): y -> V - y maps C_k to C_{3-k}, B_m to B_{3-m} and r to 3 - r.
   - I checked the endpoints myself: V - (k+1)s = (3-k)s + d and V - ks - d = (4-k)s; V - (i+1) = 3 - i + gamma and V - i - gamma = 4 - i.
   - The adversary also re-derived that the reflection preserves R_cert.
6. The adversary kernel supports r = 0 natively (A4 only for r in {1, 2}). No extension was needed or made.

## Reproduction

All commands are run from closeout/pin-route3 with /opt/homebrew/bin/python3, never -O.
- pin_hashes.py, run from the worktree root -> PIN_HASHES OK.
- `PROCS=5 bash run_all.sh r1_jb r0_jb ctl_r0_nojb` runs the replay. Each shard's command is recorded in out/runlog.jsonl; for example `pin_replay.py ../../core-plus-x/cert2/r0_jb tasks_0006.jsonl out/ckpt/r0_jb__tasks_0006.jsonl --procs 5 --alarm 1400` -> exit 0, SHARD OK.
- pin_aggregate.py -> PINNED REPLAY ALL OK. Then make_pinned_txt.py writes PINNED_REPLAY.txt.
- pin_tamper.py -> PIN_TAMPER PASSED.

## Adversarial checks

- Tamper controls: each of five tampered copies makes the driver exit 1, and the baseline exits 0. The tampers were:
  - a trace K changed to '.';
  - a truncated trace;
  - a stats count increased by 1;
  - a changed child-task box;
  - a changed listed child box.
- The UNMODIFIED xverify.py main on r1_jb gives XREPLAY VALID with identical totals and reasons. It took two invocations: 1,400 s ending PAUSED, then 11 s. Note that xverify exits 0 even when PAUSED.
- The unmodified driver was not re-run on r0 because of time and machine load (about 30 on 10 CPUs).
- E1 and the known witnesses were not re-run here. The adversary's xe1/xcontrols results are cited: E1 has 10 near-axis squares and is outside the class, and the witnesses die only by P4. This is consistent with the JB-off control not closing.

## Coverage gained and remaining gap

- Gained: the Route III CERT-PROVENANCE gap is closed. All 41 cert2 files carry full sha256 pins, and a non-author kernel replay is tied to exactly these bytes, for r = 0 and for r = 1.
- Remaining:
  - Analytic soundness rests on the adversary audit plus TKPG, SC1, AH1 and CF1 (not master-accepted), and master review is pending.
  - The *.log files are not pinned in Git.
  - This is not a lower bound on s_17. G is unresolved, and 4.5625 stands.

## Replay table

| directory | script | exit | identical | note |
|---|---|---|---|---|
| r1_jb | domain.json | 0 | 8e03e77200a989d2dd8a8ab076274cd93161a1f7313d0f27bcf21f0e1d99f6fe pinned=git | domain {r:1,jb:true} |
| r1_jb | tasks_0000.jsonl | 0 | 48c4da8766b105e58f9c8b7b7317fb67890979bcdf9915abda62574132e0f887 pinned=git | leaves 14999=14999 mism 0 fail 0 rep 0 |
| r1_jb | tasks_0001.jsonl | 0 | 7b6a767f6c546b251601a4fea8db4db87c714927c07efeb696f39cf234af91ee pinned=git | leaves 30136=30136 mism 0 fail 0 rep 0 |
| r1_jb | tasks_0002.jsonl | 0 | 52587075317982f0c3b2ca165945446f6c38533e0e4d619937b156c865342f07 pinned=git | leaves 134650=134650 mism 0 fail 0 rep 0 |
| r1_jb | tasks_0003.jsonl | 0 | a1c31dcefa04205c7481590548f641c47240a438507aa1a011ce50f6562e3405 pinned=git | leaves 277691=277691 mism 0 fail 0 rep 0 |
| r1_jb | tasks_0004.jsonl | 0 | 19c8463f36b4a84d7ad164137e14424ef6ccb75783e57baedf2ae27d2b1a117c pinned=git | leaves 461716=461716 mism 0 fail 0 rep 0 |
| r1_jb | tasks_0005.jsonl | 0 | 53dbbd2037e09c518eb5127a2905816cfdab90cff378b088ed7d2e4cf5760cca pinned=git | leaves 683012=683012 mism 0 fail 0 rep 0 |
| r1_jb | tasks_0006.jsonl | 0 | aafee7c9529c088b92d0fd468f1ac7995477fa500105c604da41da0d8ddaae94 pinned=git | leaves 777707=777707 mism 0 fail 0 rep 0 |
| r1_jb | tasks_0007.jsonl | 0 | 06b61a0fb471d05894680e32493d6165b735b04893748715ff70a10c1115cf97 pinned=git | leaves 534195=534195 mism 0 fail 0 rep 0 |
| r1_jb | tasks_0008.jsonl | 0 | 116fd4b84452505a94679081fba51a22d8afd374bd37166c927c11fffad21e79 pinned=git | leaves 199975=199975 mism 0 fail 0 rep 0 |
| r1_jb | tasks_0009.jsonl | 0 | 6b1498a2e731b4bfb7d3085d32ff1414d2586cb87da37fda4d2335e90467d7dd pinned=git | leaves 42553=42553 mism 0 fail 0 rep 0 |
| r1_jb | tasks_0010.jsonl | 0 | 885bb7de29c3ec1f748c642b7a0408ff908587fcade82a19d42624eb00251164 pinned=git | leaves 44179=44179 mism 0 fail 0 rep 0 |
| r1_jb | tasks_0011.jsonl | 0 | f7f459c4d056a83fb6c3a5e17acbcabeb5a80d4786331c1ce2537302ea45979d pinned=git | leaves 5371=5371 mism 0 fail 0 rep 0 |
| r1_jb | verify_progress.jsonl | 0 | f87544c50c064a8238a2e6645c4505254974163e5edcbf9749326eeb09fb452d pinned=git | producer verify_progress; per-task counts equal |
| r0_jb | domain.json | 0 | 7f57a80b07f81ec1026ac62aa497653066336bf3735448be8429f4b3665f12fc pinned=git | domain {r:0,jb:true} |
| r0_jb | tasks_0000.jsonl | 0 | 0c6453edd516b5a5807d76d13ed1b39320cf7c935b39425960f21a9940511bd5 pinned=git | leaves 14995=14995 mism 0 fail 0 rep 0 |
| r0_jb | tasks_0001.jsonl | 0 | 5ba37bbb5b6b39cc96988efe16868ea14cbe632a67d26a46cdb174f2b379262b pinned=git | leaves 47545=47545 mism 0 fail 0 rep 0 |
| r0_jb | tasks_0002.jsonl | 0 | 3f9b5acadb4ded1d2f761afc1a08bf1d8f9efe9d374e73bdf2396dd9d14c98c2 pinned=git | leaves 163000=163000 mism 0 fail 0 rep 0 |
| r0_jb | tasks_0003.jsonl | 0 | 8c4188a58d5a956704024d870fd6fbcc542f5f49d42a99bdc187e562c467f234 pinned=git | leaves 536264=536264 mism 0 fail 0 rep 0 |
| r0_jb | tasks_0004.jsonl | 0 | fd7ca9afdc4fb3862b124eba795b630cd90d3114cb29063b239e97d6addaf10f pinned=git | leaves 1244071=1244071 mism 0 fail 0 rep 0 |
| r0_jb | tasks_0005.jsonl | 0 | fa2b855658f2178adc9540e10521cbce2acee174526cbeb39bc9594e24902c56 pinned=git | leaves 2188965=2188965 mism 0 fail 0 rep 0 |
| r0_jb | tasks_0006.jsonl | 0 | 373a333f21fd7b4a828b45afedededfe0fe8cb4aadc737eda99fe30af831cb2d pinned=git | leaves 2891578=2891578 mism 0 fail 0 rep 0 |
| r0_jb | tasks_0007.jsonl | 0 | 6d6fdcee600276adc8e5ee48c4eebbb6a4a16c5d94fc234c008443ccc54628de pinned=git | leaves 2736133=2736133 mism 0 fail 0 rep 0 |
| r0_jb | tasks_0008.jsonl | 0 | 701d0e34c67fe389fcb07330870d7b7767f68a8388ff5ae21ab993b78dd721d5 pinned=git | leaves 2092613=2092613 mism 0 fail 0 rep 0 |
| r0_jb | tasks_0009.jsonl | 0 | e351568bc88f9e1831f80e04bfb9c2f836210314b9d965714aa8b023935c47cd pinned=git | leaves 1577569=1577569 mism 0 fail 0 rep 0 |
| r0_jb | tasks_0010.jsonl | 0 | 68e5010a46293d3eef471617e834d44e4276e00bf408bb3c56383dbb390157da pinned=git | leaves 1175311=1175311 mism 0 fail 0 rep 0 |
| r0_jb | tasks_0011.jsonl | 0 | 9c27ba2cca73e768365504072c23f0ce1688a07bfac3dacf2a613638e70cc25d pinned=git | leaves 940414=940414 mism 0 fail 0 rep 0 |
| r0_jb | tasks_0012.jsonl | 0 | 6fd7b40e8fab48cb09e53817983de0e1e4beed97602059eabd40e48d71291e9a pinned=git | leaves 650325=650325 mism 0 fail 0 rep 0 |
| r0_jb | tasks_0013.jsonl | 0 | f0f81cd55fee96c436e19302a932036ee842794bc6fb53bc1eb48fea0ae49ab8 pinned=git | leaves 366665=366665 mism 0 fail 0 rep 0 |
| r0_jb | tasks_0014.jsonl | 0 | be1c218441df6eb89aa37e3b04c0aef58346bd05ab8cd4019d23a6154d7415a8 pinned=git | leaves 111304=111304 mism 0 fail 0 rep 0 |
| r0_jb | tasks_0015.jsonl | 0 | 60bcdfd0980d8a46a3e254479f5ed81fcd9157db10f3f22a61865054e0a1ff59 pinned=git | leaves 13647=13647 mism 0 fail 0 rep 0 |
| r0_jb | verify_progress.jsonl | 0 | 1225fc58c67f18a93af41bca4b40381d43902356ec2e723247551dd9f175a50a pinned=git | producer verify_progress; per-task counts equal |
| ctl_r0_nojb | domain.json | 0 | ca58b3475ad27f9374943df83b92be6888f8d1e440c5992b3a4c653d096e125b pinned=git | control domain {r:0,jb:false} |
| ctl_r0_nojb | tasks_0000.jsonl | 3 | fd11348d3747ca4eef75fda7e4bec8f900162842db970b682d8461e26b473437 pinned=git | control; leaves 14997=14997 open 0 |
| ctl_r0_nojb | tasks_0001.jsonl | 3 | 2dee8b3e9ce4599556eab308b3c49251bf67f3d3c05add5b095e236c4e074b2f pinned=git | control; leaves 48818=48818 open 0 |
| ctl_r0_nojb | tasks_0002.jsonl | 3 | a5b8e51d3141c5965564cf32dafbf92b43cd475968dd5771409dfccdd7ea3a57 pinned=git | control; leaves 178433=178433 open 0 |
| ctl_r0_nojb | tasks_0003.jsonl | 3 | ca514bba12bdb5290517a7b9dd1a943ca6e521b3c61eea3b66b45fdde7f86ce0 pinned=git | control; leaves 613879=613879 open 0 |
| ctl_r0_nojb | tasks_0004.jsonl | 3 | ae16eea1878becd771734d531d1176f380c9d1f7bd021565bba0bdd20decaacd pinned=git | control; leaves 1649392=1649392 open 0 |
| ctl_r0_nojb | tasks_0005.jsonl | 3 | d56cab495c530c593421a090fd9529e7eb45790e0910e0d0fe8ff1e1bba75b8c pinned=git | control; leaves 3678779=3678779 open 0 |
| ctl_r0_nojb | tasks_0006.jsonl | 3 | be2e2dbdffab2c3b8f76b71b7aff54ad190d5203d0a32ff108cbc2af4e46b7b7 pinned=git | control; leaves 6377399=6377399; 3032 open U leaves (expected link failures) |
| ctl_r0_nojb | tasks_0007.jsonl | 3 | 82b43bf97b9ebabfd2c67767c60171aaabfd2f04f52380cc67d5472b556555ac pinned=git | control; leaves 1019401=1019401; 464 open U leaves (expected link failures) |

## Findings

- All 41 Route III certificate files in core-plus-x/cert2 now have full sha256 pins, and every one equals its git blob at 7bac6d4. The 7 *.log files are gitignored and are pinned for information only.
- r0_jb (Theorem B0) is VALID under the non-author kernel xaudit-core-plus-x/xk.py via xverify.replay (byte-identical copies, hash-asserted): 7,267 tasks and 16,750,399 leaves re-proved in exact Fractions, 0 repairs, 0 failures, complete tree. Per-task leaf counts equal the producer's in 7267/7267 tasks.
- r1_jb (Theorem B1) is VALID: 1,236 tasks and 3,206,184 leaves, 0 repairs, 0 failures, complete tree, per-task counts equal in 1236/1236 tasks. The unmodified xverify.py main agrees exactly.
- Per-reason kill totals for r0 and r1 equal the adversary's earlier summaries. This ties the earlier unpinned r0 replay to the pinned bytes, so the CERT-PROVENANCE gap for Route III is closed.
- The adversary kernel supports r = 0 natively, so no kernel extension was needed. The reflection to r = 2, 3 (y -> V - y) is written in CORE_PLUS.md, and I checked its band and window endpoint maps.
- Negative control ctl_r0_nojb (JB off) behaves as a control: all 13,581,098 stored leaves are re-proved, 3,496 open U leaves with no child task make the tree check fail, and there are no P4 kills.
- Five tamper controls are all rejected by the driver, and the untampered baseline passes.
- Disclosure: the per-file driver pin_replay.py and the aggregator are new code of mine; the kernel is not. xverify.py returns exit 0 even when PAUSED, so that exit code alone is not a pass signal.
- Provenance only: no new mathematical claim. The dependencies (TKPG, SC1, AH1, CF1) are not master-accepted, G is unresolved, and the lower bound stays 4.5625.

## Files written

- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3/REPORT.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3/PINNED_REPLAY.txt
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3/PINNED_REPLAY.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3/pin_hashes.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3/pin_replay.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3/pin_aggregate.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3/pin_tamper.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3/make_pinned_txt.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3/run_all.sh
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3/kernel_copy/xk.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3/kernel_copy/xverify.py
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3/out/hashes.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3/out/pinned_replay.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3/out/runlog.jsonl
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3/out/tamper.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3/out/xverify_unmodified_r1_summary.json
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3/out/xverify_unmodified_r1.log
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3/out/ckpt/
- /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260923-01/closeout/pin-route3/out/logs/
