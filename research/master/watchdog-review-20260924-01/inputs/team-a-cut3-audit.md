<!-- Materialized by the Team A spawner from the worker's structured final output (wf_265016f0-dd7). -->

# Result: c14-cut3-audit (non-author)

Overall: **SOUND with one REPAIRABLE scope wording: CUT3-DOMAIN, CUT3-BOXES and CUT3-CONTROLS are SOUND, and CUT3-NOGAIN is REPAIRABLE (pin the baseline to cff8876f). The no-gain result is confirmed; no exclusion is claimed and no adapter is needed.**

## Verdicts

- **CUT3-DOMAIN**: SOUND. Re-derived independently.
- In C14 the A squares have width <= 65/64 < 21/20 < 5479/5000.
- H16W105 (e0e12a3) therefore gives all three T widths > 21/20 (strict), and H16-R3 (f2ed548) gives two T widths > 5479/5000.
- Exact root-side checks give r3 < (20-sqrt359)/41 and r2 < the smaller root of 10479m^2-10000m+479. w is increasing on [0, sqrt2-1], and M > sqrt2-1.
- So m > r3 for every T square and m > r2 for at least two. Each subtuple lies in D1/D2/D3, and both the closed and the strict conventions are valid.
- Scope: the argument uses exactly three exceptional squares and is invalid with four or more (C13). The producer applies it to C14 jobs only, and no C13 directory imports C14 certificates.
- Sign mapping: C14X s3, the Tilt class (identical in 5 shard copies), kernel A's TiltBox and kernel B's constructor all use unsigned m >= 0 with the sign only on the sine component. All 36,148 boxes lie in [1/128, M].
- Erratum E3: the report attributes kernel B's m >= 0 assertion to tilt(); it sits in the constructor at line 381. Harmless. Note: None needed. Any future adapter must be tagged C14-only (exactly three exceptional squares).
- **CUT3-BOXES**: SOUND. Own exact recomputation (own parser, own enumeration, own classifier).
- The 39 residual jobs equal the ledger's attempted_incomplete_jobs. There are 36,148 open boxes.
- Split: 2,483 removed / 149 reduced / 33,516 unchanged. The strict convention and r3 alone give the same split; the rank cut alone gives 0/0/36,148.
- 0 box endpoints equal r3 or r2.
- Removed boxes: all untagged ('-'), with the cell-0001 coordinate below r3, in pairs_12_0001-0002_{mp,pp} and pairs_12_0001-0B02_{mp,pp}.
- Reduced boxes: all 149 are single-straddle boxes with the other coordinates >= r2, with kept fractions 0.4956-0.6484.
- Exact open and kept volumes equal the producer's for every job. The overlap of D2 is handled correctly. Note: Text erratum E1: the report says 8 summary-only jobs (5 mpairs_04); there are 9 (6 mpairs_04). The JSON and the report's table are correct. Disclosed scope note: 'A' and 'F' leaves are counted as open; on '-'/'T' boxes alone the split is 2,483/144/33,479.
- **CUT3-NOGAIN**: REPAIRABLE. The computation is confirmed.
- The class lists equal the ledger's. My own keyed-job enumeration over all merged summaries equals the producer's residual-job sets, and no keyed job is complete.
- All 1,017 witness points are strictly inside the true cut domain, strictly inside open single leaves (3,051 checks) and strictly inside an open box under every slot assignment (912 checks).
- Beyond the producer: 141 certificate files (80,066 boxes) have 0 witnesses in a closed certified box. Box counts equal the summaries, and certified + open volume equals the init-domain volume exactly in all 141 files. The init domain is the product of the single jobs' open leaves.
- The 13 unmerged certs_deep files also have 0 hits.
- Objection O1 (scope): the claim says no class closes with "existing certificates, verified or not". The live si-4 continuation (work4, unmerged, unverified) now shows complete triple jobs for 3 of the 7 si-4 classes, so read literally the sentence is false today, although the cut plays no role there. Note: Restate the claim as: no class or multiset closes with the certificates of the round-2 merge pinned at cff8876f (manifest 18af8575), verified or not, plus the cut, under the merge's keyed (cell,sign) closure rule. Erratum E2: the report's section 7 work4 snapshot is stale, and its hash (d621b4ef) disagrees with the JSON (4c18d4f8).
- **CUT3-CONTROLS**: SOUND. Own E1 check (exact rationals): L < V; 7 tilts > 1/64 and 10 below, 0 undecided; so E1 is not in C14. It has 7 widths > 21/20 and 7 > 5479/5000.
- My own glob of the witness directories finds exactly the 23 listed witnesses, and all lie strictly inside the true cut domain.
- The producer's selftest, replayed on copies, detects 3/3 mutants. My own selftest passes 15 unit tests and detects 4/4 mutants, including one caught by the certificate scan.
- Informative: 5 of the 19 hole-placement three-square configurations lie outside the cut domain. They are not R14^X14 witnesses and not packings, so there is no conflict. Note: None.
- **ADAPTER**: SOUND. No adapter was written and none is needed, because no class closes. The producer's scripts import only the standard library and use read-only git show. The repaired rank-cut adapter's sha256 is d02989df both on disk and at HEAD. The binding checks are vacuous. Note: Any future adapter must bind the exactly-three hypothesis and must never be imported into C13.

## Report

Non-author audit of c14-cut3 (run 20260924-07). The report is at teams/team-a/runs/20260924-07/c14-cut3-audit/REPORT.txt; the .md write was refused, so the content is in .txt.

Verdicts:
- CUT3-DOMAIN: SOUND.
- CUT3-BOXES: SOUND (one text erratum).
- CUT3-NOGAIN: REPAIRABLE. The computation is confirmed; only the statement's scope wording needs a fix.
- CUT3-CONTROLS: SOUND.
- Adapter: none was written and none is needed. The repaired rank-cut adapter is unchanged (d02989df).
- Nothing is promoted. The bounds 461300/99853 < s_17 <= U are unchanged and G is unresolved.

Inputs (hashes re-checked): the manifest at cff8876f (18af8575, byte-equal to git show), the eight summaries, ledger.json at 2ef5a28 (627ee0d1) and open_signs.json (50697938).

1. Domain re-derivation. In C14 the fourteen A squares have width <= 65/64 < 21/20. So H16W105 (at least three widths > 21/20) forces ALL three T squares to have width > 21/20, and H16-R3 forces two T widths > 5479/5000.
   - w(m) = 21/20 iff 41m^2 - 40m + 1 = 0, with smaller root m* = (20-sqrt359)/41. Exact checks give r3 < m*, with p1(r3) > 0 and r3 < 20/41.
   - The same argument with 10479m^2 - 10000m + 479 gives r2 < m**.
   - w is increasing on [0, sqrt2-1], so m > r3 for every T square and m > r2 for at least two, all strict. Every subtuple lies in D_N; closed and strict conventions are both valid.
   - Scope: the argument needs exactly three exceptional squares and is invalid in C13. No C13 directory imports C14 certificates.
   - Sign mapping: m >= 0 is asserted in the Tilt class of all shards, kernel A's TiltBox and kernel B's constructor (line 381), and the sign acts only on the sine component. The cut on |m| is therefore sign-independent.

2. Box classification (own exact code). The 39 residual jobs equal the ledger's list. The 36,148 open boxes split 2,483 removed / 149 reduced / 33,516 unchanged.
   - The strict convention and r3 alone give the same split. The rank cut alone gives 0/0/36,148.
   - 0 box endpoints equal r3 or r2.
   - All removed boxes are untagged, with the cell-0001 coordinate below r3, in four si-12 pair jobs.
   - All 149 reduced boxes straddle r3 in exactly one coordinate.
   - Exact per-job volumes equal the producer's.
   - Erratum E1: there are 9 summary-only jobs, including 6 mpairs_04, not "8 (5)" as the report says.
   - Scope note: 39 'A' and 3 'F' leaves are counted as open. On the '-'/'T' boxes alone the split is 2,483/144/33,479.

3. No-gain check. I enumerated the keyed jobs myself; my sets equal the producer's for all six orbits, and none of these jobs is complete. All 1,017 witness points pass:
   - strictly inside the true cut domain;
   - strictly inside open single leaves (3,051 checks);
   - strictly inside an open box under every slot assignment (912 checks).
   Beyond the producer:
   - A scan of 141 certificate files (80,066 certified boxes) found 0 witnesses in any closed certified box. Box counts equal the summaries, and certified + open volume equals the init-domain volume exactly in all 141 files.
   - The 13 unmerged certs_deep files also have 0 hits.
   - Objection O1 (scope wording). The claim says no class closes with "existing certificates, verified or not". The live si-4 continuation (PID 79260; not merged, not kernel-verified) now has complete triple jobs for 3 of the 7 si-4 classes, and the cut plays no role there. Repair: pin the baseline to the cff8876f merge.
   - Erratum E2: the report's work4 snapshot is stale, and its hash disagrees with the one in the JSON.

4. Controls (own code).
   - E1 has 7 tilts > 1/64, 0 undecided, so it is not in C14. It has 7 widths > 21/20 and 7 > 5479/5000.
   - My own glob finds exactly the 23 witnesses, and all lie strictly inside the cut domain.
   - The producer's replay is byte-identical (49ae045d) and its selftest detects 3/3 mutants. My own selftest passes 15 unit tests and detects 4/4 mutants.
