<!-- Materialized by the Team A spawner from the worker's structured final output (wf_8aad1c6b-831). -->

# Result — zb-consolidate-check (non-author)

Overall: **SOUND with one REPAIRABLE item: STALE_NOTES S8 is misattributed. Nothing FAILED. ZB remains candidate-master-integration-pending; bounds unchanged at 461300/99853 < s_17 <= U.**

## Verdicts

- **sha256 recomputation vs audit pins (9 prefix pins; 30 producer, 20 audit, 5 foundation full pins; identity at d52f4619 and de617024)**: SOUND. zbc_pins.py: all 9 RESULT.md prefix pins match the 1822393e blobs; every full pin in claim_zb_v2.json matches; every file is byte-identical at both heads; 41 certs match SHA256SUMS; the E1 copies equal 49d4f23.
- **Master inputs (zb-claim/zb-spec/zb-audit) and PROVENANCE at 8425ba2**: SOUND. The three master copies are byte-identical to the producer and audit files, and the sha256 in PROVENANCE equals both the source and the copy.
- **Certificate metadata, drop_bins, bin coverage, leaf totals, 41-row table**: SOUND. Producer certificates pin the weight and bins hashes. The 5 dropped bins include the only FAIL. After the drops, WA covers [0,22] with 23 bins and WB covers [0,20] with 18. All 41 auditor jsonl certificates are PASS, carry the pinned weight and theta, and tile the grid. Totals: producer 258,769/114,214, auditor 413,869/186,678. The ZB_DEPENDENCIES s.4 table matches row by row.
- **60-profile count and 38 new-profile list vs spec_ZB.json and run-03 cubes**: SOUND. Exactly 60 orthants, y_1 in [19/2,21]. Exact containment against Z95/K3-K8 (thresholds parsed from the claim statements) gives 38 new and 22 inside. Both index sets equal claim_zb_v2's lists, and 38 equals the bold count in RD_ZONE2 s.12.2. The cubes named for the inside-list are correct.
- **Dependency citations (ZB_DEPENDENCIES.md, claim_zb_v2.json)**: SOUND. Each citation exists and says what is claimed: AUDIT_ZB A1-A5, the 9 SOUND verdicts, RD_AREA lemmas at 061367e1, the claim_rd_zone/ext/pc statuses (pending), xaudit-rd-area SOUND, and the master RDZB/EXT461 entries with no RD-ZONE entry. The log facts (gitignored; 40 local AGREE lines) and the kernel-3 non-audit also check out. Cosmetic: the 0.0005 T_z margin is attributed to AUDIT_ZB A4 but appears in audit RESULT.md. Repair: Optional: cite RESULT.md line 40 for the 0.0005 margin.
- **STALE_NOTES.md (23 entries)**: REPAIRABLE. 22 of the 23 anchors are present in the named files, and all corrected readings are right. S8 is listed under claim_zb.json, but the string 'x in {' does not occur there. It occurs in RESULT_RUN04.md (ZB-KTABLE), and the audit's wording note is in RESULT.json, not RESULT.md. claim_zb.json has the analogous phrase '(and further e = 2, 3 and x = 9.5, 10 rows ...)'. Repair: Move S8 to the RESULT_RUN04 section, or quote the claim_zb phrase, and cite RESULT.json for the wording note.
- **No text calls ZB accepted or the 38 additions to an accepted cover**: SOUND. A search of all consolidation files finds only 'EXT461 accepted', 'accepted CM9 cube', 'not master-accepted' and 'not additions to an accepted cover'.
- **E1 negative control**: SOUND. E1 rotations are exactly unit. 7 squares satisfy min/max > 4143/10000 > sqrt2-1, so their tilt exceeds 22.5 > 21 >= every y_1, and E1 is outside all 60 orthants. The copies equal 49d4f23.
- **Consolidator observations 1-3 (logs uncommitted, kernel3 unaudited, at most k)**: SOUND. *.log is in .gitignore and no .log file is in the release tree. The audit ran kernel 3 on a copy for information only. A 1/64-rad tail orthant contains every profile with at most n tilted squares, so 'at most k' is the correct reading.

## Report

This is a non-author check of the ZB metadata consolidation (teams/team-a/runs/20260924-06/zb-consolidate/). The consolidation files are uncommitted in the working tree; I checked these versions (sha256 prefixes):
- claim_zb_v2.json 16b0e5ad
- ZB_DEPENDENCIES.md 61d1d7e7
- STALE_NOTES.md 43c59d89
- zb_pins.json d30b971a

I wrote three exact checkers of my own. They read only git blobs and import nothing from the producer, the auditor or the consolidator. All pass:
- **zbc_pins.py (261 checks).** The nine audit prefix pins from RESULT.md match the committed blobs at 1822393e. All 30 producer, 20 audit and 5 foundation full pins match, and every pinned file is byte-identical at d52f4619 and de617024. All 41 certificates match SHA256SUMS. The master inputs zb-claim.json, zb-spec.json and zb-audit.md, and the three zb entries in PROVENANCE, all agree. The E1 copies equal the 49d4f23 source.
- **zbc_certs.py (350 checks).**
  - Each producer certificate pins the right weight and bin-list hashes.
  - drop_bins removes exactly 5 bins, including the only FAIL (WA_tail2 [18,19] at 81/250).
  - After the drops, 23 WA bins cover [0,22] and 18 WB bins cover [0,20] without gaps.
  - All 41 auditor certificates are PASS, carry the pinned weight hash and the producer's theta, and tile the 512-chunk grid exactly.
  - Leaf totals: producer WA 258,769 and WB 114,214; auditor WA 413,869 and WB 186,678.
- **zbc_scope.py (278 checks).**
  - spec_ZB.json has exactly 60 orthants, with y_1 between 19/2 and 21.
  - Containment against the run-03 cubes (thresholds taken from their claim statements) leaves 38 orthants in no single cube and 22 inside one. Both index lists equal claim_zb_v2's, and 38 equals the number of bold entries in RD_ZONE2 s.12.2.
  - E1 has 7 squares with tilt above 22.5 deg (exact test), so it lies outside all 60 orthants.
  - The 41-row leaf table in ZB_DEPENDENCIES.md matches my recomputation row by row.

The citations in ZB_DEPENDENCIES.md and claim_zb_v2.json (AUDIT_ZB A1-A5, the nine audit verdicts, RD_AREA and its audit statuses, claim_pc, the master registry entries RDZB and EXT461, the absence of any RD-ZONE entry, .gitignore *.log, and the local kernel-3 AGREE lines 6+6+16+12=40) exist and say what the files claim. No text calls ZB accepted, or calls the 38 additions to an accepted cover.

Defects found:
- **STALE_NOTES S8 is misattributed.** The phrase "x in {...}" is not in claim_zb.json. It appears in RESULT_RUN04.md, and the audit's wording note is in RESULT.json.
- **Cosmetic citation slip.** The 0.0005 margin is cited under AUDIT_ZB A4, but it appears in the audit's RESULT.md.

For information only: the consolidator's checker, run on a scratch copy, reproduced its output byte-identically.

The harness refused the full REPORT.md write. REPORT.txt in my directory points to this output, and the full report follows.

# zb-consolidate-check (Team A run 20260924-06, A-20260924-012 rev 1 part 1, NON-AUTHOR)

- **Claim:** TEAM-A-R04-RDZ2-ZB (master id RDZB). This is a metadata check only: no geometry, no bin scan, no new claim.
- **Objects checked:** claim_zb_v2.json 16b0e5ad, ZB_DEPENDENCIES.md 61d1d7e7, STALE_NOTES.md 43c59d89, zb_consolidate.py 5da4cad6, zb_pins.json d30b971a.
- **Frozen inputs:** release 1822393e, heads d52f4619 and de617024, master 8425ba2, foundations 061367e1, E1 at 49d4f23.
- **Overall:** SOUND, with one REPAIRABLE attribution slip (STALE_NOTES S8). Nothing FAILED.
- **Bounds:** 461300/99853 < s_17 <= U. E1 is never excluded.

## Method
Three exact checkers (Fraction and sha256, no float decisions). Replay each from the worktree root; run zbc_certs.py before zbc_scope.py:

    PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260924-06/zb-consolidate-check/zbc_pins.py

Expected results:
- zbc_pins.py: PINS: ALL PASS (261 checks)
- zbc_certs.py: CERTS: ALL PASS (350 checks)
- zbc_scope.py: SCOPE: ALL PASS (278 checks)

For the containment test, an orthant O lies in a cube (k,T) iff y_1 <= T and n <= k. Here n is the number of generators when the tail is 1/64 rad, and 17 otherwise. This is valid because 1/64 rad < 1 deg < 9 <= every generator. The cube thresholds are K3 17.46, K4 12.5, K5 11.18, K6 10.4, K7 10, K8 9.75 and Z95 9.5. Using the exact K3 threshold 17.4692 changes nothing.

## Manual checks
- **AUDIT_ZB.** A1 (P0), A2 (CH and Z/Z', including the null set at t = 0), A3 (C), A4 (ZB, |D| <= 9, WB-A exact, the strict inequality in Lam, rounding, dropped bins) and A5 (Lemma IR, D4) are all present and SOUND.
- **Audit verdicts.** The nine verdicts equal those in claim_zb_v2.
- **Foundations.** RD_AREA.txt contains WB, WB-A, CH, Z and C. claim_rd_zone and claim_rd_ext are candidates with audit pending. xaudit-rd-area rates RD-ZONE and RD-EXT SOUND. claim_pc is pending.
- **Master registry.** RDZB is candidate-master-integration-pending. EXT461 is accepted-master-audited. There is no RD-ZONE entry.
- **Logs.** *.log is gitignored and the release tree contains no .log file. The local kernel-3 logs have 40 AGREE lines and no disagreement.
- **Kernel 3.** It was run by the auditor only on a copy, so observation 2 holds.
- **Statement (d).** "At most k" is the correct reading: a tail of 1/64 rad means the orthant contains every profile with at most n tilted squares.

## Verdicts
1. Pins: SOUND.
2. Master inputs and PROVENANCE: SOUND.
3. Certificate metadata, leaf totals and bin coverage: SOUND.
4. The 60 orthants and the list of 38: SOUND.
5. Dependency citations: SOUND. Cosmetic: the 0.0005 margin appears in the audit's RESULT.md (line 40), not in AUDIT_ZB A4.
6. STALE_NOTES: REPAIRABLE (S8 misattributed).
7. No overclaim of acceptance or additions: SOUND.
8. E1 control: SOUND.
9. Observations 1-3: SOUND.

## Remaining gap
ZB is still candidate-master-integration-pending. Master still has to integrate the RD_AREA and phase-count foundations, Lemma IR and D4, the 41 bins and the profile inequalities. rdz4_kernel3.py remains unaudited, which is not load-bearing. Nothing with tau_1 > 21 deg is covered.
