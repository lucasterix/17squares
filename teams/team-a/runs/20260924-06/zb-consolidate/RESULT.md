<!-- Materialized by the Team A spawner from the worker's structured final output (wf_8aad1c6b-831). -->

# Result — zb-consolidate

Status: **exact-witness**

## Report

This run consolidates the metadata of the delivered ZB release (TEAM-A-R04-RDZ2-ZB, master id RDZB). It adds no geometry, runs no bin scan and makes no new mathematical claim.

Deliverables, all in teams/team-a/runs/20260924-06/zb-consolidate/:
- claim_zb_v2.json: versioned metadata.
- ZB_DEPENDENCIES.md: compact dependency list for master.
- STALE_NOTES.md: 23 stale statements in the frozen files, each with its corrected reading.
- zb_consolidate.py: exact checker.
- zb_pins.json: deterministic output of the checker.

What the checker verifies (711 checks, all pass):
- **Release and pins.** The release is 1822393e. Its files are byte-identical at d52f4619 (codex/team-a) and at de617024 (the master's source head). All 9 audit sha256 prefix pins match the committed blobs; 30 producer, 20 audit and 5 foundation files are pinned in full.
- **Producer certificates.** Every certificate JSON pins the correct weight and bin-list hashes.
- **Auditor certificates.** All 41 match certs/SHA256SUMS. Every record is PASS, carries the pinned weight hash, and has the producer's theta.
- **Leaf totals.** Auditor WA 413,869 and WB 186,678. Producer WA 258,769 and WB 114,214.
- **Bins used.** 23 WA bins cover [0,22] and 18 WB bins cover [0,20] after drop_bins. The only non-PASS bin, WA_tail2 [18,19] at 81/250, is dropped.
- **Master inputs.** zb-claim.json, zb-spec.json and zb-audit.md are byte-identical to the producer and audit files, and PROVENANCE records the same sha256.
- **Scope.** Exactly 60 orthants, with y_1 between 19/2 and 21. Exact containment against the run-03 candidate cubes (Z95, K3-K8) leaves 38 orthants in no single cube. This matches the bold entries of RD_ZONE2 s.12.2, and the 38 are listed. They are not additions to an accepted cover.
- **E1 control.** The E1 source at 49d4f23 is identical to the producer and audit copies. Some E1 square has tilt > 22.5 deg, above every y_1, so E1 is outside all 60 orthants.

Observations:
1. *.log is gitignored repository-wide. The seven log evidence paths in claim_zb.json and the audit's logs are therefore in no commit. The kernel-2/3 AGREE records exist only in the local working tree: 40 per-bin AGREE lines, no disagreement. This is not load-bearing, because the auditor's committed certificates cover all 41 used bins independently.
2. The correctness of rdz4_kernel3.py itself (the producer's attack item 5) was never audited. The auditor's own kernel replaced it rather than verifying it.
3. Frozen statement (d) says "exactly k"; the orthants prove the stronger "at most k".

Bounds: 461300/99853 < s_17 <= U.

The harness refused the REPORT.md write; REPORT.txt points to this output. The full report follows.

# Claim or experiment: zb-consolidate (Team A run 20260924-06, queue A-20260924-012 rev 1, part 1)

- **Claim ID / family:** TEAM-A-R04-RDZ2-ZB (master RDZB), area/zone family. Metadata consolidation only.
- **Producer / base commit:** release 1822393e.
  - Producer: teams/team-a/runs/20260923-03/rd-zone-2/
  - Audit: teams/team-a/runs/20260923-04/xaudit-rd-zone-2/
  - Unchanged at d52f4619 and de617024. Master review: 8425ba2.
- **Status:** delivered. claim_zb_v2.json status is candidate-master-integration-pending.
- **Domain (unchanged):**
  - Every admissible packing of 17 closed unit squares in [0,L]^2 with L <= V = 11689/2500.
  - Interiors disjoint; boundary contact allowed.
  - Unsigned tilts in [0,45] deg; tilt conditions closed; the 1/64rad tail is exact.
  - Exactly the 60 downward-closed orthants of r04/spec_ZB.json (8030db1b...).
- **Statement (unchanged):** no such packing has its sorted tilt vector in any of the 60 orthants.
- **Dependencies (details in ZB_DEPENDENCIES.md):**
  - RD_AREA foundations at 061367e1: adversary SOUND; not master-accepted; no RD-ZONE/RD-EXT entry in the master registry.
  - Lemma IR and the D4 reduction: re-proved in AUDIT_ZB A5.
  - Theorem PC as a whole: not a dependency. Only its |D| <= 9 step is used, and A4 re-derives it.
  - Not used: CM9, WP147, F15, RC1, EXT461, RP3/RP4, MP6/MP7, STRUCT, RP4O1.
- **Bounds:** 461300/99853 < s_17 <= U.

## Results (COMPUTED, exact metadata checks)
1. **Pins:** 30 producer, 20 audit and 5 foundation files. 9/9 audit prefix pins match. Certificates pin their weight and bin-list hashes. 41/41 auditor archives match SHA256SUMS. The info_replay copies are identical to the producer files. The three master inputs are identical and equal PROVENANCE.
2. **Bins:**
   - WA: 23 bins covering [0,22]; auditor 413,869 leaves, producer 258,769.
   - WB: 18 bins covering [0,20]; auditor 186,678 leaves, producer 114,214.
   - Coverage is contiguous. The only FAIL (WA_tail2 [18,19] at 81/250) is dropped.
3. **Scope:** 60 orthants with y_1 in [19/2, 21], each inside its weight's certified range. 38 are in no single run-03 candidate cube (listed in claim_zb_v2.json); the other 22 are inside one.
4. **E1:** the files are identical. A tilt above 22.5 deg exceeds every y_1, so E1 is outside all 60 orthants.
5. **Stale statements (23, in STALE_NOTES.md):**
   - producer_commit is null and the audit status is pending in the frozen claim.
   - "WA [8,9] primary kernel only".
   - The old bounds 147/32 and 73/16.
   - The audit's "not committed" remark.
   - "exactly k" should read "at most k".
   - Log paths that are gitignored.
   - The team registry's "uncommitted" wording.

## Reproduction
cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260924-06/zb-consolidate/zb_consolidate.py

Expected output: ZB CONSOLIDATION: ALL CHECKS PASS, then ZB CLAIM V2: CONSISTENT (711 checks). It takes about 2 s and uses the standard library and read-only git only. zb_pins.json sha256 d30b971a...

## Adversarial notes
- The kernel-2/3 AGREE logs are in no commit. This is not load-bearing because of the independent auditor certificates.
- rdz4_kernel3.py itself was never audited.
- This run re-verified no area integral.

## Remaining gap
- Master integration of the foundations, Theorem ZB, the 41 bins and the profile inequalities.
- Nothing with tau_1 > 21 deg is covered.
- R45: m_W(45) = 0 for every band weight, so this weight-only mechanism cannot handle an arbitrary exceptional square.
- G is unresolved. E1 is never excluded.

## Exact statements

- **ZB-PINS** [COMPUTED] (File identities in immutable commits 1822393e, d52f4619, de617024, 8425ba2, 061367e1 and 49d4f23; read-only git show.): Every load-bearing file of the ZB release is pinned by recomputed sha256 at 1822393e and is byte-identical at d52f4619 and de617024. This covers 30 producer files, 20 audit files and 5 foundation files. All 9 sha256 prefixes printed in the audit match. The certificate JSONs pin their weight and bin-list hashes correctly. All 41 auditor certificate archives match certs/SHA256SUMS. The master inputs zb-claim/zb-spec/zb-audit are byte-identical to the producer and audit files and equal the PROVENANCE sha256.
  Replay: cd /Users/lucas/Documents/ChatGPT/maths/17squares-team-a && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260924-06/zb-consolidate/zb_consolidate.py
- **ZB-BINS-META** [COMPUTED] (Certificate metadata of r04/certs/*.json and xaudit-rd-zone-2/certs/*.jsonl.gz at 1822393e.): After drop_bins, the release uses 23 WA bins covering [0,22] and 18 WB bins covering [0,20], contiguous from 0, all PASS. The single FAIL, WA_tail2 [18,19] at 81/250, is dropped. The auditor's per-bin certificate records carry the producer's thetas and the pinned weight hashes, are all PASS, and sum to 413,869 WA leaves and 186,678 WB leaves. This checks certificate metadata only; no area integral is recomputed.
  Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260924-06/zb-consolidate/zb_consolidate.py
- **ZB-SCOPE-38** [COMPUTED_RIGOROUS] (The profile orthants of r04/spec_ZB.json (sha256 8030db1b...), with the 1/64rad tail read exactly.): spec_ZB.json lists exactly 60 orthants, with y_1 between 19/2 and 21, each within its weight's certified range. By exact rational containment, 38 are contained in no single run-03 candidate cube (Z95: all tilts <= 9.5; K_k: at most k tilts > 1/64 rad and all tilts <= 17.46, 12.5, 11.18, 10.4, 10, 9.75 for k = 3..8). The other 22 are contained in at least one cube. The cubes are themselves candidates, so the 38 are not additions to an accepted cover.
  Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260924-06/zb-consolidate/zb_consolidate.py
- **ZB-E1-OUTSIDE** [PROVED] (E1 rational packing at L = 11689/2500; the 60 ZB orthants.): The exact rational E1 at L = V (49d4f23, sha256 80517f41..., identical to the producer and audit copies) has exact unit rotations. Some square has min(|c|,|s|) > (4143/10000) max(|c|,|s|), and 4143/10000 > sqrt2 - 1, so its tilt exceeds 22.5 deg. That exceeds every generator y_1 <= 21, so E1 lies outside all 60 downward-closed orthants.
  Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260924-06/zb-consolidate/zb_consolidate.py
- **ZB-LOGS-UNCOMMITTED** [COMPUTED] (Repository tree at 1822393e and the local working tree (read-only).): Because .gitignore contains *.log, no .log file exists in commit 1822393e. The 7 log evidence paths of claim_zb.json and the audit's xa_*.log paths are uncommitted. The kernel-2/3 AGREE records exist only in the local working tree (40 per-bin kernel-3 AGREE lines, no disagreement). This is not load-bearing, because the committed auditor certificates cover all 41 used bins.
  Replay: /Library/Developer/CommandLineTools/usr/bin/git ls-tree -r --name-only 1822393e | grep -c '\.log$'

## Remaining gap

Consolidation only; the ZB mathematics is unchanged. Remaining:
- Master integration of the RD_AREA/phase-count foundations, Theorem ZB, the 41 bins and the profile inequalities. None of these is master-accepted.
- The kernel-2/3 AGREE logs are not in any commit.
- rdz4_kernel3.py itself was never audited.
- ZB covers nothing with tau_1 > 21 deg, and R45 blocks weight-only extensions to an arbitrary exceptional square.
- G is unresolved; the bounds are 461300/99853 < s_17 <= U.
- REPORT.md on disk is the early skeleton, because the harness refused the full write. REPORT.txt points to the structured output.
