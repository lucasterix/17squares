<!-- Materialized by the Team A spawner from the worker's structured final output (wf_7067f8f2-897). -->

# Result: si4-closure-check (non-author)

Overall: **SOUND. Within its stated conditional scope (C14-TOK, C14X, TRI, and the candidate round-2 merge at cff8876f), the certificate facts are confirmed and the si-4 closure is empty in both L1 and L2, with and without the derived files. There is no load-bearing objection. F1 is a numeric erratum in the author's report text: the total leaf count should be 15,399,321. There is no gain against ACCEPTED scopes, and the bounds are unchanged.**

## Verdicts

- **(1) frozen cert hashes equal work4/FROZEN_SHA256_SPAWNER.txt**: SOUND. 12/12 files match. The listing is exact and every file is read-only. The FROZEN file equals the blob at 2c1c0c40. Supplementary check: for the 3 continued jobs, the decompressed round-2 file is a byte prefix of the frozen file, the new boxes lie inside the old 'T' open boxes, and their volume equals the old open volume exactly.
- **(2) both kernels' verdict files exist and agree job by job (complete flags, leaf counts)**: SOUND. Kernel A records are PASS and bound to the frozen sha256 and the summary-record sha256. Kernel B reports are checked, complete and fdomain, with no failures; each view file is the frozen inode, and each log header reads 25/7/0 with VERIFY PASS. Leaves and records agree across A, B and the summary for all 10 jobs. A spot replay of both pinned kernels on chh_ppp reproduced the author's records exactly. The total leaf count in the author's report is wrong (F1). The removed views/*/verify.json files are a provenance note (N1). Repair: F1: si4-verify/REPORT.txt line 113 gives 15,488,548 leaves; the correct total is 15,399,321, the sum of the per-job counts. The fix is to replace the number. It is not load-bearing.
- **(3) symmetry-derived files are genuine certificates verified in their own right**: SOUND. For each of the 3 derived files, the metadata and the sorted boxes are exactly the perm-[0,2,1] image of the source, and the bytes differ. Both kernels verified each file separately under its own hash, and my exact tiling check passes on each. Each derived file has the same order-free key as its source. The closure is empty without the derived files, and drop-one shows that a source and its derived sibling can replace each other. I did not re-derive the Farkas rows in the trees; the kernels did that.
- **(4) si-4 open list on cff8876f plus the verified jobs, under the merge's keyed rule**: SOUND. I recomputed the closure with my own code, with all inputs pinned. It reproduces the round-2 si-4 lists (2 multisets and 7 sign classes) in all variants. After the update the open list is empty for kernel A, kernel B and AND, in modes D and C, under both the refined and std rules, and also without the derived files. The explicit cover of the 7 former classes is given in the report. The orbit counts after the update (L1 186/190, L2 189/190) match the author. I did not recompute kernel B's own closure_of.
- **(5) exact tiling of the new complete jobs' leaf boxes over their F-domains**: SOUND. The 24 si-4 singles partition [1/128, 41422/100000] exactly. For all 10 jobs, init_boxes equals the product of the F-domains, each box lies in exactly one init box, the boxes have pairwise disjoint interiors, and the volumes add up exactly, which gives an exact tiling. My own leaf count equals both kernels and the summary. The tiling checker detects all four mutants.
- **(6) E1 and witness controls**: SOUND. Using an exact tan enclosure, E1 at U and Team B's E1 at V both have 7 tilts above 1/64, 10 at or below and 0 undecided, so neither is in C14 (which needs exactly 3). Of the 23 exact relaxation witnesses, none belongs to moving si 4; they are si 12, 20, 111, 120 and 155.

## Report

FULL REPORT (the harness refused to write it to a file; REPORT.md holds only an early "IN PROGRESS" skeleton, so please materialize this text as REPORT.txt)

# si4-closure-check (Team A run 20260924-10): non-author check of si4-verify (TEAM-A-R10-C14R3-SI4)

STATUS: DONE (2026-09-24, 19:06 CEST). Nothing is running. At most 3 processes ran at any time.

**Verdict: SOUND on all six items. No load-bearing objection. One numeric erratum (F1) and one provenance note (N1).**

**Scope**
- Author: I did not author the continuation, si4-verify, either kernel or the round-2 merge.
- Object: si4-verify, and the frozen certificates in teams/team-a/runs/20260924-06/c14r3-moving/work4/certs/ (read-only, not modified).
- Claim checked: assume C14-TOK, C14X and TRI, plus the round-2 merge at cff8876f. Then no packing in class C14 at L <= V = 11689/2500 realises the moving pattern si 4 (key ((((0,0),(0,1)),),((1,2),)), one chain) or any of its 8 symmetric images. This already holds in L1, and therefore in L2.
- Domain: admissible packings of 17 closed unit squares in [0,L]^2. Interiors are disjoint and boundary contact is allowed.
- Class C14: exactly three unsigned tilts in (1/64, pi/4], with m = tan(t/2) in [1/128, 41422/100000] and both signs. Open chords and generic phases are as in C14-TOK.
- Bounds are unchanged: 461300/99853 < s_17 <= U.

**Own code** (exact Fraction arithmetic; imports no kernel or producer module): cc_hashes.py, cc_verdicts.py, cc_tiling.py, cc_closure.py, cc_controls.py, cc_prefix.py and cc_replay_setup.py.
- cc_closure.py imports only the non-author aud_structs.py, for the cells. The script asserts that its bytes equal the blob at 2ef5a283, and I read it in full.
- My closure is a fresh implementation of the merge's keyed rule. I read r2_closure.py and aud_closure.py as the specification but did not copy them.

**Item 1: frozen hashes. SOUND**
- FROZEN_SHA256_SPAWNER.txt equals the blob at 2c1c0c40.
- The directory holds exactly the 12 listed files. All hashes match and all files are read-only.
- Supplementary check (cc_prefix, not load-bearing), for the 3 continued jobs:
  - the decompressed round-2 file is a byte prefix of the decompressed frozen file;
  - every new box lies in exactly one old 'T' open box;
  - the new volumes equal the old open volume exactly.

| Job | Records (old -> new) | Old open 'T' boxes |
|---|---|---|
| ahh_mpm | 965 -> 1556 | 31 |
| chh_ppm | 521 -> 1187 | 22 |
| chh_ppp | 707 -> 1322 | 19 |

**Item 2: kernel verdicts. SOUND**
- The kernel copies equal CODE_SHA256.txt at cff8876f. Kernel B is 930223c9.
- Kernel A:
  - coupled.jsonl has one PASS record per job;
  - each record's cert_sha256 equals the frozen sha256, and summary_entry_sha256 equals the sha256 of the frozen record;
  - targets equals the number of init boxes;
  - its 24 msingles are ok, and their open lists equal the merged F-domains.
- Kernel B:
  - every report has fail = [], and each triple is checked, complete and fdomain;
  - the other jobs in each view are exactly the 24 si-4 singles;
  - each view file is the same inode as the frozen file;
  - each log header reads "25 verified, 7 complete, 0 failures", followed by VERIFY PASS.
- Leaves and records agree between A, B and the summary:

| Job | Leaves | Records |
|---|---|---|
| ahh mpm, mmp (each) | 2,277,543 | 1556 |
| chh ppp | 1,732,693 | 1322 |
| chh ppm, pmp (each) | 1,099,728 | 1187 |
| chh mpm, mmp (each) | 1,127,193 | 1152 |
| chh pmm | 1,410,089 | 1274 |
| chh mpp | 1,706,806 | 1322 |
| chh mmm | 1,540,805 | 1234 |

- **F1 (erratum, not load-bearing):** si4-verify/REPORT.txt line 113 gives a total of 15,488,548 leaves. The correct total is 15,399,321.
  - Derivation: 2*2,277,543 + 1,732,693 + 2*1,099,728 + 2*1,127,193 + 1,410,089 + 1,706,806 + 1,540,805.
  - Repair: replace the number. The claim json is unaffected.
- **N1 (provenance):** views/*/verify.json has been removed, and kernel B's report carries no certificate hash. The binding therefore rests on the same inode, the read-only frozen hashes and the log headers.
- **Spot replay (informational):** I copied the pinned kernels and ran them on chh_ppp, the job whose removal alone opens a class.
  - Kernel B: VERIFY PASS. All 25 job records are identical to the author's kB_out.
  - Kernel A: PASS. Leaves, records, targets, splits and hashes are identical to the author's record.

**Item 3: symmetry-derived files. SOUND**
- The three derived files are ahh mmp<-mpm, chh mmp<-mpm and chh pmp<-ppm.
- In each, the regions, signs and init_boxes are exactly the perm-[0,2,1] image of the source, and the sorted boxes equal the permuted source boxes.
- Each file's bytes differ from its source.
- Each is verified in its own right:
  - Kernel A's PASS is bound to the derived file's own sha256 and summary record.
  - Kernel B marked it complete as its own sign class.
  - My exact tiling check (item 5) passes on it.
- Under the order-free rule each derived file has the same key as its source.
- Drop-one test:
  - Removing ahh_mpm, chh_ppm or chh_mpm alone leaves si 4 closed, because the sibling file covers the same key.
  - Removing chh_ppp, pmm, mpp or mmm opens exactly 1 multiset.
  - The closure without the derived files is also empty.

**Item 4: closure. SOUND**
- Pins: all round-2 inputs equal their cff8876f blobs, the HASHES.txt list, the manifest, or the cbdaffe manifest (for base verify.json and summaries).
- Structure: pattern 4 has 12 cells and 364 multisets.
- Round-2 jobs: 251 (24 msingles, 152 mpairs, 73 mtriples, 2 mcpairs).
- Kernel B sources: 175 from r2 kB_out; 76 from base verify.json, used only when both the record and the certificate hash are unchanged. Kernel A and kernel B never disagree on a job.
- Round 3:
  - Replaced: ahh_mpm, chh_ppm and chh_ppp. The script asserts each was open at round 2.
  - Added: 7 jobs.
  - The other si-4 triple records are unchanged.
- My round-2 closure reproduces OPEN_SET_R2 and r2_closure for si 4 in all variants: 2 multisets and 7 sign classes.
- After adding the verified jobs, the si-4 open list is empty under kernel A, kernel B and AND, in modes D and C, under both the refined and std rules, and also for AND without the derived files.
- The 7 former residual classes are covered as follows:

| Former residual class | Covering job(s) |
|---|---|
| {a-,h+,h-} | ahh_mpm / mmp |
| {c+,h+,h+} | ppp |
| {c+,h+,h-} | ppm / pmp |
| {c+,h-,h-} | pmm |
| {c-,h+,h+} | mpp |
| {c-,h+,h-} | mpm / mmp |
| {c-,h-,h-} | mmm |

- Orbit counts, recomputed from r2_closure.json, match the author:
  - L1: 186/190 excluded, one-chain 77/80; si 111, 120, 138 and 185 remain open.
  - L2: 189/190 excluded; only si 138 remains open.
- Not recomputed: kernel B's order-sensitive closure_of, and the 67 sign classes of si 138.
- My own derivation of the closure step follows the merge's rule proof. It uses the exact single partitions and exact box tilings, and closed boxes cover the boundaries. TRI and the slot symmetry are dependencies; I did not re-derive them.

**Item 5: exact tiling. SOUND**
- Singles: each of the 24 si-4 singles (bytes equal the manifest) has certified leaves plus open intervals that partition [1/128, 41422/100000] exactly. The open labels are all 'F', and 18 F-domains are nonempty.
- Each of the 10 jobs passes (TILING OK):
  - init_boxes equals the product of the slot F-domains;
  - every box has positive widths and lies in exactly one init box;
  - boxes have pairwise disjoint interiors;
  - volumes add up exactly per init box, with no empty init box.
- Together these give an exact tiling: a finite union of closed boxes with full measure in a closed box is the whole box.
- My own count of the 'f'/'e' leaves equals the summary and both kernels. The 'z' nodes split position variables, not m.
- My checker detects all four mutants: drop, duplicate, shrink and shift.

**Item 6: controls. SOUND**
- E1, counted exactly: with r = min(|c|,|s|)/max(|c|,|s|), r > x/(1-x^2/2) implies t > 1/64, and r <= x implies t <= 1/64, where x = 1/64.
  - E1 at U: 7 tilts above 1/64, 10 at or below, 0 undecided.
  - Team B's E1 at V (49d4f23): the same, 7/10/0.
  - Since 7 != 3, E1 is outside C14.
- The 23 witnesses are constant si 12 (1) and si 20 (10), and moving si 111 (2), si 120 (6) and si 155 (4). None is si 4.

**Reproduction** (from the worktree root; run /opt/homebrew/bin/python3 -B, never -O):

| Command | Expected output |
|---|---|
| cc_hashes.py | HASHES OK |
| cc_verdicts.py | VERDICTS CHECK PASS |
| cc_tiling.py singles / job <10 tags> / derived | TILING OK x10, DERIVED CHECK PASS |
| cc_closure.py | CC CLOSURE EMPTY (all variants) |
| cc_controls.py | E1 PASS, WITNESS PASS, MUTANTS ALL DETECTED |
| cc_prefix.py | PREFIX PASS |
| cc_replay_setup.py <tag>, then the pinned kernels | informational |

**Relevance**
- Validity stage: candidate, verified by two kernels plus this non-author check of closure and tiling. This is not an analytic audit of the Farkas rows, of TRI or of C14-TOK/C14X.
- Gain versus ACCEPTED scopes: none. No accepted C14 scope excludes a moving pattern, and the si-4 exclusion counts only together with the candidate round-2 merge. Bounds are unchanged.
- Remaining gap:
  - si 12 and si 138 (L2), plus si 111, 120 and 185 (L1);
  - admission of the merge, C14-TOK/C14X and TRI;
  - the case k >= 4;
  - G.
- Proposed decision:
  - Accept the si-4 certificate facts and the empty closure as SOUND for the candidate extension.
  - Apply the F1 fix.
  - Publish the release list, and spend no further compute on si 4.
