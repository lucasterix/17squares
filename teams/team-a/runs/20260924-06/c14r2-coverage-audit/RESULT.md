<!-- Materialized by the Team A spawner from the worker's structured final output (wf_570c97f7-4f7). -->

# Result — c14r2-coverage-audit (non-author)

Overall: **SOUND. All five items pass. The merge's open sets and the two-kernel agreement reproduce exactly with my own code, and every counted certificate exactly tiles its domain. The release archive is UNVERIFIED (not read, not needed). The exclusion stays CONDITIONAL on C14-TOK and C14X, and in mode C also on the coupled-row derivation. G is unresolved, and the bounds 461300/99853 < s_17 <= U are unchanged.**

## Verdicts

- **1. Integrity (manifest, origins, RELEASE_R2_FILES.txt, release tar)**: SOUND. All 8140 files in certs/ match the manifest: sha256, sizes and 1,258,646,249 bytes in total. The manifest sha256 is 18af8575...a77d.
- Origins: all 8132 origin files are the same inode (hard links). The 6490 base files match the cbdaffe manifest.
- Release list: all 1660 lines match. They cover all 1650 files that are not base files, plus the kB_out reports and the manifest.
- Code and verdict hashes (24) and HASHES.txt (19 lines) match.
- All 6966 jobs complete in both kernels have files flagged load_bearing.
- The release tarball was not read (outside the permitted read scope): UNVERIFIED, and not needed. Note: The hashes hold as of about 15:25 CEST. certs/ are hard links to the shards' working-tree files, so freeze or package a copy before any shard resumes. The release archive is unverified.
- **2. Own closure recomputation (21 constant, 190 moving; modes D and C)**: SOUND. My own code (no r2_closure.py, make_open_set.py or kernel imports) with my own cell derivation, equal to kernel B's cells: 0 differences.
- Jobs: 8606, of which 6966 are complete in both kernels and 0 in only one.
- Mode D: 19/21 constant (110/120 hole pairs) and 185/190 moving. Open: si 12 (34), si 20 (88), si 4 (2), si 111 (1), si 120 (6), si 138 (39), si 185 (9).
- Mode C: 19/21 constant and 188/190 moving. Open: si 12 (28), si 20 (72), si 4 (2), si 138 (11).
- Open multisets are identical to OPEN_SET_R2.json. Open sign classes are identical to open_signs.json in both modes.
- Reuse of earlier verdicts matches its hash conditions: 6922 kernel-A records, 1610 seeded kc records, and kernel-B base records only for unchanged jobs. Note: None in the closure. The Farkas arithmetic of reused verdicts was not rerun (disclosed evidence level).
- **3. Closure logic (covered multisets and sign vectors, symmetry, both-kernel criterion)**: SOUND. Rule: every multiset of three cells and every one of the 8 sign vectors needs some nonempty sub-multiset with a job complete in both kernels. My derivation is in the report.
- Cells: every job region is a cell, every cell has both sign singles, and no non-hole band meets a live component.
- Symmetry: the 8 maps form a group. 21 orbits of 120 hole pairs; 190 pattern orbits (80 one-chain, 110 two-chain) from my own enumeration of 1400 raw patterns, with keys equal to the kernels'.
- Order-free job keys are sound: every row family is per square or symmetric in the pair, and z-splits need both branches. Under an ordered lookup si 12 gives 72/62 open (refined) and 85/75 (std, the producer's closure_of), but no excluded orbit changes.
- Criterion: kernel A AND kernel B. 0 jobs count on one kernel only.
- Own exact tiling check: 7987 jobs and 708,578 leaf boxes, 0 failures; the mutants are detected. Note: Everything is conditional on C14-TOK, C14X and, in mode C, the coupled-row derivation. I did not re-audit these foundations.
- **4. Reconciliation with r2_closure_prelim.json (15-orbit residual vs final {4,138} / {4,111,120,138,185})**: SOUND. The prelim file is absent: not on disk, never committed. I reconciled against the numbers quoted in DEPMAP.md and si20-depmap-check.
- Kernel B limited to the earlier cbdaffe verdicts reproduces exactly the 15-orbit residual with its counts (4:59 ... 186:12). That residual was a timing artefact: kernel B had not yet checked the round-2 jobs (its views ran 13:22-15:09).
- Kernel A with its coupled/triple checker limited to seeded records, plus at most the first 18 of 269 fresh records, reproduces the quoted states: decoupled {4:10, 111:1, 120:6, 138:39, 185:9} and coupled {4:10, 138:15}.
- Later fresh records: 8 mov-d triples took si 4 from 10 to 2, and 4 mov-a coupled triples took coupled si 138 from 15 to 11.
- The report has a per-orbit table of the new jobs by shard and level. Note: The ledger should cite r2_closure.json (07e9f17e...) and OPEN_SET_R2.json instead of the missing prelim file.
- **5. Controls (E1 outside C14; witness controls)**: SOUND. E1 at U and Team B's rational E1 at V each have exactly 7 tilts above 1/64 (exact test, 0 undecided). C14 requires exactly three, so neither lies in C14.
- The 23 exact relaxation witnesses (si 12, 20, 111, 120, 155) were checked against every merged job on a sub-multiset of their cells, singles included, with every slot matching: 95 jobs, 981 certified boxes, 0 containing a witness.
- PAIR-WITNESS, N1, s' and NCORE_r1 belong to other relaxations and are not applicable. Note: I did not re-derive the witnesses' feasibility; it is taken from their producers and kc_witness.py.

## Report

The round-2 merge's coverage is SOUND on all five items. The harness refused REPORT.md, so the full report is in REPORT.txt; its full text follows this summary.

1. **Integrity.** All 8140 certificate files match the manifest (hashes, sizes and 1,258,646,249 bytes in total).
   - Every origin file is a hard link to its certs/ entry, and the 6490 base files match the cbdaffe manifest.
   - All 1660 release-list lines match the files on disk.
   - The release tarball was not read and is not needed (UNVERIFIED).
2. **Closure recomputation.** My own code, with my own cell derivation from C14X.md, reproduces OPEN_SET_R2.json and open_signs.json with 0 differences in both modes.
   - 8606 jobs, 6966 complete in both kernels, 0 complete in only one kernel.
   - Decoupled only: 19/21 constant orbits, 185/190 moving orbits.
   - With coupled certificates: 19/21 constant, 188/190 moving.
3. **Closure logic.** The rule, the symmetry reduction and the both-kernels criterion are sound.
   - The order-free job lookup is justified. Removing it changes only how many multisets stay open in orbit 12; no orbit exclusion depends on it.
   - My own exact tiling check found 0 gaps or overlaps in 7987 jobs (708,578 leaf boxes).
4. **Prelim reconciliation.** The prelim file no longer exists, so I rebuilt its states from the quoted numbers.
   - The 15-orbit "two-kernel" residual was a timing artefact: kernel B had not yet checked the round-2 jobs.
   - The prelim's kernel-A figures match kernel A before its fresh coupled/triple checks.
5. **Controls.** E1 has 7 tilts above 1/64 (both versions), so it lies outside C14. None of the 23 exact relaxation witnesses lies in any certified leaf box.

--- FULL REPORT (REPORT.txt) ---
# c14r2-coverage-audit: non-author coverage audit of the C14 round-2 merge (A-20260923-007 rev 5)
(The harness refused REPORT.md, so this is REPORT.txt, as WORKER_RULES allow.)

- Claim audited: TEAM-A-R02-C14X-MERGED-R2 (c14r2-merge). Family A-14 (C14, exactly three tilts > 1/64).
- Object: teams/team-a/runs/20260923-03/c14r2-merge/ at cff8876f. The committed files equal the working tree (git diff --stat cff8876f is empty). The on-disk gitignored parts are certs/, kB_out/ and kB_views/.
- Auditor: c14r2-coverage-audit. I did not author the merge, any shard, or any kernel.
- Status: DONE, 2026-09-24. All five items are SOUND. The release archive is UNVERIFIED because it was not read and is not needed. No objection is left open.
- Label: COMPUTED_RIGOROUS (exact, own code) for the coverage and closure facts below. The mathematical exclusion is CONDITIONAL on:
  - TEAM-A-R02-C14-TOK and C14X.md ss1-4, 6: candidates, audited SOUND, not master-accepted, except the scoped C14-FOUND accepted at f2ed548;
  - in mode C, also the coupled-row derivation (c14r2-kernelA-coupled/DERIVATION.md, a candidate).
  I did not re-audit those analytic foundations.
- Domain: admissible packings of 17 closed unit squares in [0,L]^2 with L <= V = 11689/2500, treated in [0,V]^2. Interiors are disjoint and boundary contact is allowed. Chords are open, and generic phases are as in C14-TOK. Exactly three unsigned tilts lie in (1/64, pi/4], with m = tan(t/2) in [1/128, 41422/100000] and both signs. The other fourteen tilts are <= 1/64.
- Not used: WP147, CM9, F15, RC1, RP3/RP4, MP6/MP7, H16-R3, S1/S2/W+, EXT461. The accepted interval 461300/99853 < s_17 <= U is unchanged. G is unresolved. E1 is untouched.

## Item 1. Integrity: SOUND (release tar UNVERIFIED, not needed)

Checker: aud_integrity.py (my own code; it does not use r2_integrity.py). Output: AUD INTEGRITY PASS.
- certs/ holds exactly the 8140 names in MERGED_R2_CERT_MANIFEST.json.
  - For every file, the sha256 and the size equal the manifest. The total is 1,258,646,249 bytes, equal to the manifest field.
  - The manifest sha256 is 18af8575...a77d, equal to HASHES.txt.
- Origins:
  - 8132 of the 8140 files have an origin, and every origin exists as the same inode (a hard link), so the bytes are identical.
  - The 6490 files from c14-merge/certs all equal the sha256 in the cbdaffe MERGED_CERT_MANIFEST.json (git show cbdaffe).
  - The 1642 shard files come from const12 (106), mov-a (274), mov-b (281), mov-c (338), mov-coupled (431) and mov-d (212).
  - The other 8 files are summaries written by merge_build.py.
- The base c14-merge/certs/{*_summary.json, verify.json} equal the cbdaffe manifest.
- RELEASE_R2_FILES.txt has 1660 lines. Every path exists and every sha256 matches.
  - They cover all 1650 files of certs/ that are not base files, plus the 9 kB_out reports and the manifest.
  - The base set is pinned by the cbdaffe manifest.
- The 24 code_and_verdicts_sha256 entries and the 19 lines of HASHES.txt match the disk.
- Every job counted complete by both kernels (6966) is backed by a file flagged load_bearing = true. No such job is without a file.
- Kernel code is byte-identical across cbdaffe and r2: xa_lib, xa_math and xa_replay; c14x_verify 930223c9; kc equals c14r2-kernelA-coupled.
- The release tarball was not read, because it lies outside the permitted read scope: UNVERIFIED.
- Caveat. certs/ are hard links to the shards' working-tree files, so a resumed shard that appends to an INCOMPLETE job would change these bytes. The hashes above hold as of this audit (about 15:25 CEST).

## Item 2. Own closure recomputation: SOUND, 0 differences

Checker: aud_closure.py. It imports nothing from r2_closure.py, make_open_set.py, open_signs.py or any kernel.

Cells are my own derivation (aud_structs.py, from C14X.md):
- Fix/W1/W2 bounds by a closed-form longest path along each sorted chain;
- X4 by a sweep;
- live components by an EXACT sqrt(2) test (the kernels use a decimal lower bound);
- bands and labels.
All 21 + 190 cell lists and pattern keys equal kernel B's reported cells in all 10 of its reports (aud_cells_compare.py: 0 differences).

Verdict inputs:
- Kernel A:
  - kA_out/{singles,msingles,pairs,mpairs}.jsonl;
  - kc/kc_out/merged/coupled.jsonl for triples and coupled levels. Five jobs have a seeded INCOMPLETE record superseded by a fresh PASS; the last record counts.
  - Every kc PASS must match the current certificate sha256 and the summary-entry sha256: 0 mismatches.
- Kernel B:
  - cbdaffe verify.json only for UNCHANGED jobs (summary record identical and certificate sha256 equal to cbdaffe);
  - kB_out/*.json for all 1642 changed or new jobs.
- Missing, FAIL, region/sign mismatch, view failures and conflicting view records: all 0.
- Reuse check (aud_reuse.py):
  - The 6922 unchanged kA_out records equal the cbdaffe kernelA_out records.
  - All 1169 changed or new jobs have fresh records.
  - All 1610 seeded kc records equal their source records in c14r2-kernelA-coupled/kc_out/<tag>/.
- aud_views.py: the 9 kernel-B views are same-inode sub-views. Their summary records equal the merged records.

Result: 8606 jobs, 6966 complete in BOTH kernels, 0 complete in one kernel only. The table uses the refined rule; the std rule gives the same.

| mode | constant | hole pairs | moving | 1ch / 2ch | constant open | moving open |
|---|---|---|---|---|---|---|
| D (decoupled) | 19/21 | 110/120 | 185/190 | 76/80, 109/110 | si12: 34, si20: 88 | 4: 2, 111: 1, 120: 6, 138: 39, 185: 9 |
| C (with coupled) | 19/21 | 110/120 | 188/190 | 78/80, 110/110 | si12: 28, si20: 72 | 4: 2, 138: 11 |

- Open sign classes:
  - D: c12 185, c20 632, m4 7, m111 8, m120 48, m138 280, m185 72;
  - C: c12 137, c20 540, m4 7, m138 67.
- The open multisets are IDENTICAL to OPEN_SET_R2.json (AD/AC/BD/BC_refined).
- The open sign classes are IDENTICAL to open_signs.json in both modes.

## Item 3. Closure logic: SOUND

**Rule (my derivation).** Let P be a C14 packing, reduced by one of the 8 symmetries to a canonical structure si.
- Each T square k lies in some cell c_k of cells(si). The cells are exhaustive by the typing lemma and the sub-labels. Exclusivity is not needed.
- Each T square has a sign s_k.
- For every nonempty I in {1,2,3}, the restriction of P is a point of job (si, {(c_k, s_k) : k in I}).
- Its tilt lies in a certified single leaf, or else in the F-domain product, which a complete job tiles.

So si is excluded iff, for every multiset in combinations_with_replacement(cells(si), 3) and every one of the 8 sign vectors, some sub-multiset has a counted complete job. My program implements exactly this.

**Checks behind the rule.**
- Every job region is a cell of its structure.
- Every cell has both sign singles.
- All singles are checked by both kernels.
- No non-hole band meets a live component in any constant structure, so the '*'/k/k+1/B labels are exhaustive.

**Symmetry.**
- The 8 maps form the dihedral group.
- There are 21 orbits of the 120 hole pairs, with sizes [8,8,4,4,8,8,4,8,2,4,4,8,8,8,8,8,4,4,4,4,2].
- There are 190 Lemma-M pattern orbits (80 one-chain, 110 two-chain). I enumerated them myself from 48 chains: 1 or 2 cell-disjoint chains plus 2 - #chains fixed holes, 1400 raw patterns.
- My keys equal kernel B's keys, in the same order.
- The reflection x -> V - x maps column k to 3 - k exactly (V = 4s + d), and both signs are enumerated. So it is enough to exclude the representatives.

**Order-free keys.** A job is keyed by the multiset of (cell, sign).
- This is sound. In both kernels (I read their options()/row code for information only), every row family is either per square (B1-B3, pk, tc, coupled tc, lc/hc) or symmetric in the unordered pair: tt uses n in {u_i, v_i, u_j, v_j} with g = +-1, and ch involves only the cores.
- z-splits must list both branches.
- The domain is the permuted product of F-domains.
- Dependence on this convention:
  - si 12 has 34/28 open order-free. An ordered refined lookup gives 72/62, and an ordered std lookup gives 85/75. The last reproduces the producer's closure_of numbers (aud_ordered.py).
  - const12 has complete same-cell pp/pm/mm jobs (8 each) and no complete mp.
  - Under the ordered lookup, every excluded orbit stays excluded (aud_ordered_all.py). So no exclusion count depends on this convention.

**Both-kernel criterion.** A job counts only if kernel A AND kernel B report it complete.
- Kernel A means xa_replay, or for triples and coupled levels the non-author kc.
- 0 jobs count on one kernel only, so the A-only, B-only and AND closures are identical.
- Evidence-level caveat. Most verdicts were reused, not rerun: 6922 kA, the base kB and 1610 kc verdicts. They come from byte-identical code on byte-identical inputs, and I verified the hash conditions. I did not rerun the Farkas arithmetic.

**Own coverage check (aud_tiling.py).** I checked every single job and every AND-complete job: 7987 jobs and 708,578 leaf boxes, in exact arithmetic.
- Single leaves together with the open leaves partition [1/128, 41422/100000].
- init_boxes equal the product of the slots' F-domains.
- Every leaf lies in exactly one init box, and every init box is exactly partitioned. This is proved by recursive midpoint splitting.
- Result: 0 failures.
- Mutants (aud_tiling_mutants.py, on a real 18179-box job): dropping, duplicating, shrinking or overlapping a box are all detected.

## Item 4. Reconciliation with r2_closure_prelim.json: SOUND (the file itself is absent)

The prelim file is not on disk and was never committed: `git log --all -- '*r2_closure_prelim*'` is empty. I reconciled against the numbers quoted in 20260924-05 si20-depmap/DEPMAP.md s6 and si20-depmap-check.
- **Kernel B, 15 orbits.** With kernel B restricted to the cbdaffe verdicts (the round-2 jobs not yet verified; the views ran 13:22-15:09), I reproduce EXACTLY the "two-kernel" 15 moving orbits with the cbdaffe counts: 4: 59, 8: 3, 30: 165, 111: 7, 112: 2, 120: 24, 123: 2, 136: 50, 138: 165, 155: 19, 166: 165, 168: 165, 182: 165, 185: 220, 186: 12, plus constant si 12 at 165. So it was a timing artefact, not a disagreement.
- **Kernel A states.** With kernel A's kc limited to the seeded verdicts plus the first p <= 18 of the 269 fresh kc records, I reproduce the quoted AD open {4: 10, 111: 1, 120: 6, 138: 39, 185: 9} and AC {4: 10, 138: 15} (aud_prelim_scan.py).
  - The later fresh kc records took si 4 from 10 to 2: 8 mov-d mtriples at p = 19, 35, 46, 62, 71, 102, 148 and 151.
  - They took AC si 138 from 15 to 11: 4 mov-a mctriples at p = 45, 98, 111 and 123.
- **Per orbit**, from prelim BD to final D/C. The new or changed jobs that both kernels found complete, by level and shard:

| orbit | new or changed complete jobs | shard | open: prelim BD -> final D / C |
|---|---|---|---|
| 4 | 76 mpairs + 70 mtriples | mov-d | 59 -> 2 / 2 |
| 8 | 1 mpairs (replaced record) | mov-coupled | 3 -> 0 |
| 30 | 102 mpairs | mov-a | 165 -> 0 |
| 111 | 22 mpairs + 12 mcpairs | mov-coupled | 7 -> 1 / 0 |
| 112 | 8 mpairs | mov-coupled | 2 -> 0 |
| 120 | 36 mpairs + 48 mcpairs | mov-coupled | 24 -> 6 / 0 |
| 123 | 8 mpairs | mov-coupled | 2 -> 0 |
| 136 | 61 mpairs | mov-d | 50 -> 0 |
| 138 | 84 mpairs + 24 mcpairs + 53 mctriples | mov-a | 165 -> 39 / 11 |
| 155 | 152 mtriples + 28 mcpairs | mov-coupled | 19 -> 0 / 0 |
| 166 | 116 mpairs | mov-b | 165 -> 0 |
| 168 | 156 mpairs | mov-b | 165 -> 0 |
| 182 | 156 mpairs | mov-c | 165 -> 0 |
| 185 | 144 mpairs + 36 mcpairs | mov-c | 220 -> 9 / 0 |
| 186 | 16 mpairs | mov-coupled | 12 -> 0 |

- Constant si 12 goes from 165 to 34 (D) and 28 (C). In the reconstructed prelim state, AC si 12 is 31; the two fresh cpairs_12_0001-0101_{pp,pm} bring it to 28. The quoted prelim gives no si-12 count.
- Recommendation: the ledger should cite r2_closure.json (07e9f17e...) and OPEN_SET_R2.json, not the missing prelim.

## Item 5. Controls: SOUND

- **E1** (aud_controls.py, exact). This covers E1 at U (candidate_data.json, 60-digit decimals read as rationals) and Team B's rational E1 at V (49d4f23).
  - Both have 7 tilts > 1/64, 10 tilts <= 1/64 and 0 undecided. The test uses 1/64 < tan(1/64) < x + x^3/3 + x^5.
  - So E1 is outside C14, which requires exactly three, and no C14 exclusion contains it.
- **Witnesses.** For the 23 exact relaxation witnesses (const12 si 12 coupled; mov-coupled si 111, 120, 155; const-0 si 20), I checked every merged job keyed by a sub-multiset, singles included:
  - a coupled witness was checked against coupled and decoupled jobs;
  - a decoupled witness was checked against decoupled jobs only;
  - every slot matching was tried.
  No witness tilt tuple lies in any closed certified leaf box: 95 job matches, 981 boxes, 0 violations. The validity of the witnesses themselves was taken from their producers and kc_witness.py; I did not re-derive it.
- **Other witnesses.** PAIR-WITNESS, N1, s' and NCORE_r1 belong to other relaxations (fifteen-core and chord budgets), not to the exactly-three class. They are not applicable and were not re-checked.

## Reproduction (from the worktree root; python = /opt/homebrew/bin/python3, stdlib only, never -O)

D=teams/team-a/runs/20260924-06/c14r2-coverage-audit

| check | command | result |
|---|---|---|
| setup | `git show cbdaffe:teams/team-a/runs/20260923-01/c14-merge/MERGED_CERT_MANIFEST.json > $CB`; `git show 49d4f23:teams/team-b/runs/20260922-01/lp-branch/e1_rational_at_V.json > $E1V` (scratch paths) | |
| integrity | `python3 $D/aud_integrity.py` | AUD INTEGRITY PASS (about 1 min) |
| cells | `python3 $D/aud_cells_compare.py` | differences 0 |
| closure | `python3 $D/aud_closure.py $CB` | about 8 s; writes aud_closure.json and aud_and_jobs.txt |
| reuse | `python3 $D/aud_reuse.py $CB` | 0 problems |
| views | `python3 $D/aud_views.py` | 0 problems |
| prelim | `python3 $D/aud_prelim_scan.py` | prefixes (0, 18) |
| order | `python3 $D/aud_ordered.py`; `python3 $D/aud_ordered_all.py` | see item 3 |
| tiling | `python3 $D/aud_tiling.py 0 2` and `1 2` (2 processes, about 2 min) | 0 failures |
| tiling mutants | `python3 $D/aud_tiling_mutants.py` | MUTANTS PASS |
| controls | `python3 $D/aud_controls.py $E1V` | AUD CONTROLS PASS |

Disclosures:
- I read r2_closure.py, witness_control.py, seed_kA.py, seed_kc.py, and the kernel structure and options() code for information only. Nothing was imported.
- My cell derivation was written after reading kernel B's structure code. It uses different algorithms and an exact sqrt(2) test, so it is not authorship-independent of kernel B.
- At most 2 compute processes ran.
- Two small git-show copies were written to the session scratchpad. Nothing was written outside this directory and the scratchpad.

## Coverage and remaining gap

Nothing new is excluded by this audit. It confirms the merge's coverage, CONDITIONAL on C14-TOK/C14X (and the coupled rows in mode C):
- constant: 19/21 orbits (110/120 hole pairs);
- moving: 185/190 decoupled, 188/190 with coupled rows.

Open:
- si 12: 34 decoupled / 28 coupled;
- si 20: 88 / 72 (the separate SI20 candidate is not merged);
- si 4: 2 / 2;
- si 138: 39 / 11;
- decoupled only: si 111 (1), 120 (6), 185 (9).

Remaining gaps:
- master acceptance of the foundations and of the coupled rows;
- no fresh re-run of the reused Farkas verdicts, which is disclosed;
- the release archive is unverified.

C14 is only the exactly-three class. G is unresolved.
