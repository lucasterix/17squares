<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_eadb682e-59b). -->

# Result — c14-merge

- constant orbits excluded: 19/21
- moving orbits excluded: 175/190
- kernels agree: False

## Disagreements

- Constant si 20 {(1,1),(2,2)}: kernel B (producer verifier) leaves 72 open multisets and kernel A (non-author) leaves 88. The 16 extra are exactly the multisets with a repeated cell (0,1,0,2) or (0,2,0,1). Kernel B closes them with 8 coupled jobs from const-0 (cpairs_20_0102-0102_{pp,pm,mp,mm} and cpairs_20_0201-0201_{pp,pm,mp,mm}); kernel A rejects coupled rows by design. si 20 is open in both kernels, so no exclusion depends on coupled certificates.
- Otherwise the kernels agree: 0 job-level differences in checked/complete status across all 6461 decoupled jobs; leaf counts are identical on every job; kernel A's closure equals kernel B's decoupled-only closure exactly, for every structure in both families; the excluded lists are the same (19 constant, 175 moving).

## Summary

I merged the producer's certificates (08b11ad) and all seven shards into c14-merge/certs/: 6490 hard links plus 5 merged summaries that I wrote as new files. Both kernels were run on the whole set. The non-author kernel (the xaudit-c14-struct-decide code, byte-identical, with only its directory globals rebound) checked 6461 decoupled jobs with 0 failures and 49,950,365 exact leaves. The producer's verifier (byte-identical copy) gave VERIFY PASS, 6970 jobs and 0 failures. On every decoupled job the two kernels agree on checked/complete status and give the same leaf count. Conditional on C14-TOK and C14X.md, this excludes 19 of 21 constant orbits (110 of 120 hole pairs) and 175 of 190 moving orbits. What stays open is constant si 12 and si 20, plus 15 moving orbits with 1223 open multisets. The kernels differ in one place, si 20: the producer kernel closes 16 more multisets there using 8 coupled cpairs, which the non-author kernel cannot check. si 20 stays open in both, so no exclusion rests on a coupled certificate. There were 151 name conflicts; all are listed. 111 of them come from const-1, which misread its assignment as the range 12..19. Its versions for si 13, 15 and 18 were verified separately in certs_alt/ by both kernels, and they alone also close si 13, 15 and 18. E1 has 7 tilts above 1/64, so it lies outside C14.

## Report

# c14-merge -- merged C14 certificate set, non-author verification (Team A, run 20260923-01, wave 6)

(The harness refused REPORT.md, so this is REPORT.txt. The merged statement is MERGED_STATEMENT.txt.)

- Claim ID / family: TEAM-A-R02-C14X-MERGED (claim.json), family A-14. It merges
  TEAM-A-R03-C14X-CONST/-MOVE (c14-struct-decide @ 08b11ad) with the seven wave-6 shards.
- Producer inputs:
  - c14-struct-decide/certs at 08b11ad: 3672 files, all equal to LARGE_CERT_MANIFEST.json at 08b11ad;
  - c14-shards/{const-0..3, moving-0..2}/certs: working tree, uncommitted; every file equals the shard's own hash list.
- Status: candidate. Replayed exactly by the NON-AUTHOR kernel and by the producer kernel.
  Label COMPUTED_RIGOROUS, CONDITIONAL.
- Domain:
  - admissible packings of 17 closed unit squares in [0,L]^2 with L <= V = 11689/2500 (container enlarged to [0,V]^2);
  - interiors disjoint, boundary contact allowed, open chords, generic phases (C14-TOK);
  - EXACTLY three unsigned tilts in (1/64, pi/4], covered by m = tan(t/2) in [1/128, 41422/100000], both signs;
  - t_max > 8.03 deg and t_mid > 1.28 deg are not used.
- Dependencies:
  - TEAM-A-R02-C14-TOK (c),(e),(g): candidate, audited SOUND, not master-accepted;
  - C14X.md ss1-4 and 6 = TEAM-A-R03-C14X-W14/-CONST/-MOVE: candidates, audited SOUND by xaudit-c14-struct-decide, not master-accepted.
- Not used: RP3/RP4 (Team-A-audited, not master-accepted), MP6/MP7 (unaudited), TEAM-A-R01-STRUCT and TEAM-A-R01-RP4O1 (candidates), SC1, TA1, FF1, coupled rows.

## Result

Excluded, CONDITIONAL on the dependencies. Both kernels give the same lists.
- Constant holes: 19 of 21 orbits, which is 110 of 120 hole pairs: si 0..11 and 13..19.
  - Wave 3 had 13 orbits and 78 pairs.
  - New: si 3, 10, 13, 15, 18, 19 (+32 pairs).
- Moving holes: 175 of 190 Lemma M orbits (69 of 80 one-chain, 106 of 110 two-chain).
  - All orbits except 4, 8, 30, 111, 112, 120, 123, 136, 138, 155, 166, 168, 182, 185, 186.
  - Wave 3 had 95; +80.

Open:
- constant si 12 {(0,1),(1,2)}: all 165 multisets of its 9 cells;
- constant si 20 {(1,1),(2,2)}: 88 multisets by kernel A, 72 by kernel B (see the disagreement below);
- moving: 15 orbits with 1223 open multisets (4:59, 8:3, 30:165, 111:7, 112:2, 120:24, 123:2, 136:50, 138:165, 155:19, 166:165, 168:165, 182:165, 185:220, 186:12).

The exact lists are in MERGED_STATEMENT.txt and OPEN_SET.json. The merged closure contains the producer's closure (monotone check passed).

## Proof or certified construction

The argument is the sign-wise pigeonhole of C14X.md s4:
- an actual packing gives a point of R14 ^ X14 for every sub-multiset of the three T cells;
- so no certified leaf may contain that point;
- a multiset is excluded when some sub-multiset is closed for every sign vector by complete exact tilings (singles, or F-domain pairs).

Kernel A recomputes the closure from its own replay results and its own structures and cells. Kernel B recomputes it from its own verify.json.

## Reproduction (from c14-merge/, python = /opt/homebrew/bin/python3)

| step | command | result |
|---|---|---|
| integrity | `python3 shard_integrity.py` | INTEGRITY PASS |
| merge | `python3 merge_build.py` (only on an empty certs/) | 6490 hard links, 5 new summaries, 151 conflicts (merge_log.json) |
| kernel A | `python3 kA_run.py singles 6`, then msingles, pairs, mpairs | each level 'finished, failures 0' (logs/kA_*.log); a resumed re-invocation exits 0 |
| kernel A closure | `python3 kA_closure.py` | 19/21 constant, 175/190 moving (kA_closure.json) |
| kernel B | `cd kernelB && C14X_VERIFY_PROCS=4 python3 c14x_verify.py ../certs` | exit 0, VERIFY PASS, 6970 jobs, 5469 complete, 0 failures, 50:57 wall |
| kernel B closure | `python3 kB_closure.py` | same lists; its decoupled-only closure equals kernel A's |
| compare | `python3 compare_kernels.py` | 0 job differences; leaf counts equal on 6461 jobs; only si 20 differs (coupled) |
| alt versions | `python3 kA_run.py singles 5 certs_alt kernelA_alt_out` (then pairs); `cd kernelB && python3 c14x_verify.py ../certs_alt` | 111/111 complete, 0 failures; VERIFY PASS; si 13/15/18 closed |
| controls | `python3 kA_controls.py`; `python3 e1_control.py` | XA_CONTROLS PASS; E1 CONTROL PASS |
| manifest | `python3 manifest_merged.py` | MERGED_CERT_MANIFEST.json |

**Counts.**
- Kernel A, 49,950,365 exact leaves in total, smallest normalised margin 1.03e-9:
  - 204 singles (44 complete, 171,089 leaves);
  - 549 complete pairs (22,949,790 leaves);
  - 3132 msingles (2271 complete, 1,040,135 leaves);
  - 2576 complete mpairs (25,789,351 leaves).
- Kernel B: the same 6461 jobs with identical leaf counts, plus 29 complete cpairs (165,906 leaves).
- 114 pair records and 353 mpair records are incomplete. Both kernels skip them by design, and the closure never uses them.

**Hashes.**
- certs/verify.json: 36ea51899988fb029195ae8ebd6ef2a12bea751c2af26371bccd1faca820df5c.
- MERGED_CERT_MANIFEST.json: d63d90f6446d9f7cfc22af2e5efcfd8d126787bf5b8a72c5d77b831cc74396b6. It holds the sha256 of all 6496 files of certs/ and all 318 of certs_alt/, with their hard-link origins.
- certs/ is 525,150,895 bytes and is kept local, like the producer's.

**Merge conflicts** (merge_log.json lists all 151).
- 10 producer-incomplete jobs where a shard verified a complete version; the shard version was kept:
  - pairs_10_0000-0001_{mm,pm}, pairs_10_0000-0100_{mp,pp}, pairs_10_0001-0B00_mm and pairs_10_000B-0100_pp (const-2);
  - pairs_13_001*-011*_pm and pairs_15_0*01-0*02_pm (const-1, later replaced by the assigned shard's version, see below);
  - mpairs_51_0e110e00-0e110e00_mm (moving-0);
  - mpairs_90_0e110e00-0e110e00_pp (moving-2).
- 30 producer-incomplete versus shard-incomplete jobs. The producer record was kept; none is used. They are pairs_20 x10, pairs_13 x8, pairs_18 cross x8, pairs_10 x2 and mpairs_04 x2.
- 111 shard-versus-shard conflicts where both versions were verified complete:
  - const-1 against const-3: si 13 (15 jobs) and si 18 (48);
  - const-1 against const-2: si 15 (48).
  - The assigned shard's version is in certs/, and const-1's version is in certs_alt/.

## Adversarial checks

- **Kernels.** Kernel A is the non-author adversary's code, byte-identical. The wrappers only rebind PROD and OUT. A one-line closure patch makes it return the open list; it is disclosed. Kernel B is the producer's own code: a second arithmetic kernel, not an independent analytic audit.
- **DISAGREEMENT (finding), si 20.**
  - Kernel B closes 16 more multisets: those with a repeated (0,1,0,2) or (0,2,0,1).
  - It uses the 8 coupled jobs cpairs_20_0102-0102_* and cpairs_20_0201-0201_* from const-0. Kernel A cannot check coupled rows.
  - si 20 stays open in both kernels, so no exclusion rests on a coupled certificate.
  - A resolution is needed only if si 20 is ever closed through these jobs: a non-author check of the coupled rows (ch/lc/hc).
- **Process finding.** const-1 misread its assignment [12,19] as the range 12..19. The overlap produced independent duplicate certificates for si 13, 15 and 18, and both sets were verified by both kernels. There is no other overlap.
- **Shard code changes do not affect soundness.** The changes were: const-0's split weights and symmetry-derived certificates, const-2's C14X_ZDEPTH (never set), and moving-0's recovered summary records. Both kernels re-check every leaf, every F-domain initial box and every tiling here.
- **Controls.** E1 at U and at V has 7 tilts > 1/64, so it lies outside C14. No certified leaf of the merged constant set contains any of the six exact actual configurations.
- **Disclosures.**
  - Kernel B's single run took 51 min in the background. It cannot be resumed, and this is above the ~20 min guideline.
  - A copy of the 08b11ad manifest was briefly written to the session scratchpad, outside the repo, and then deleted.
  - Nothing was written outside c14-merge/.

## Coverage gained and exact remaining gap

Gained (conditional): 6 constant orbits (+32 hole pairs) and 80 moving orbits, now verified by the non-author kernel. The totals are 19/21 constant orbits (110/120 hole pairs) and 175/190 moving orbits.

Remaining:
- constant si 12 and si 20. The shards report exact relaxation witnesses there, so pair certificates cannot close them; coupled triples or a stronger relaxation are needed.
- 15 moving orbits: mostly left open by time limits, some with decoupled-feasible 'F' sub-pairs.
- master acceptance of C14-TOK and C14X.md.

C14 covers only the class with exactly three tilts > 1/64. G is unresolved, 73/16 is unchanged, and E1 is untouched.

## Remaining open

Two constant orbits remain open. si 12 = {(0,1),(1,2)} has all 165 multisets of its 9 cells open. si 20 = {(1,1),(2,2)} has 88 open under kernel A: all multisets over its 8 cells other than (0,B,0,B) in which only (0,1,0,1), (0,1,0,2), (0,2,0,1) or (0,2,0,2) may repeat. Kernel B, using the coupled pairs, leaves 72 open. 15 moving orbits remain open with 1223 multisets: 4:59, 8:3, 30:165, 111:7, 112:2, 120:24, 123:2, 136:50, 138:165, 155:19, 166:165, 168:165, 182:165, 185:220, 186:12. Exact lists are in c14-merge/OPEN_SET.json and MERGED_STATEMENT.txt. Everything is CONDITIONAL on TEAM-A-R02-C14-TOK and C14X.md, both candidates that are not master-accepted. C14 covers only packings with exactly three tilts > 1/64. G is unresolved and 73/16 is unchanged.
