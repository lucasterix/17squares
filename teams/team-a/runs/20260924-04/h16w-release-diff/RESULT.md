<!-- Materialized by the Team A spawner from the worker's structured final output (wf_31e553d7-4f8). -->

# Result — h16w-release-diff

## Summary

The Team A audit of H16W(21/20) TRANSFERS from b80738a to Team B's formal release cfe8ee4. All 65 common files are blob-identical, so the statement, lemma texts, checker code and certificate need no re-audit. One gap stays open for Team B: the unsafe rounding tau_3 > 2.9416 deg is still stated, now in three places. The full report text follows.

# Claim or experiment — h16w-release-diff (queue A-20260924-011)

(This is REPORT.txt; the harness refused the .md write.)

- Claim ID / approach family: transfer of the Team A cross-audit of TEAM-B-R02-H16W (H16W(21/20), Corollary M3, Corollary H16-1; family B-CM9X count extension) from the WIP preview b80738a to Team B's formal release cfe8ee4.
- Producer and commits: Team B, cfe8ee49b15e93d5b482805b389dea335dea3c2f (Team B HANDOFF d7cda02), compared with b80738a2. Our audit xaudit-b-h16w (committed 8603ff1f) found b80738a SOUND.
- Status: the release bytes were replayed exactly and diffed byte by byte against b80738a. This is a cross-audit transfer, not master acceptance.
- VERDICT: TRANSFERS. Theorem, lemma, checker and certificate bytes are identical. One item is open for Team B: the unsafe rounding "tau_3 > 2.9416 deg" (R1). Three presentation notes (R2 to R4) do not affect the proof.

## Domain and statement (unchanged)

The release claim.json is blob-identical to the one at b80738a. The statement:
- For every L <= V = 11689/2500, take fifteen closed unit squares of width |cos t|+|sin t| <= 21/20 and one closed unit square Z of arbitrary orientation, with pairwise disjoint interiors in [0,L]^2. Boundary contact is allowed.
- These sixteen squares leave no open disk of radius 1/2 inside [0,L]^2 that misses all their interiors.
- Corollary M3: at L <= V, every admissible 17-square packing has at least 3 squares of width > 21/20. So tau_3 > t(21/20) = arcsin(21/(20 sqrt2)) - pi/4.
- Corollary H16-1 is unchanged.

The only dependency is H16.tex at 370fcae (Lemmas A and B, the first half of C, and E), which master accepted with H16-R3. The proof does not use CM9, F15, RP3/RP4, MP6/MP7, WP147 or RC1.

E1 (L = U < V) is not excluded. It has 7 squares of width > 21/20, so H16W is vacuous on it and M3 holds; this was replayed.

## Task 1: classification of every changed file

Diff: `git diff b80738a cfe8ee4 -- teams/team-b/runs/20260923-01/h16w/`.

Replay: from the worktree root, run `/opt/homebrew/bin/python3 teams/team-a/runs/20260924-04/h16w-release-diff/manifest_vs_b80738a.py`. This is my own code; it reads blobs with `git show`. The last line of the log should be "DELETED FILES == MANIFEST BYTES (up to EOL on 1 file(s)): True".

File counts: b80738a has 178 files and cfe8ee4 has 68. There are 65 common files, all blob-identical. 113 files were deleted and 3 added.

**Unchanged (65 files).** There is no logic change and nothing to re-audit. These include:
- the six TeX files H16W.tex, _lemmas, _rules, _cert, _results and _limits;
- the checker code: h16w_certificate.py (470a117f...), h16w_exact.py, h16w_lemmas_check.py and h16w_residual.py;
- controls/, campaign/ and discovery/;
- every cert/*.json.gz, including cert_w1050.json.gz (sha256 f8f5c465de87acb48c1de8fa2024731e46e202509a9e29b7b8fd58c355a64df5) and partial_w1050.json.gz;
- claim.json and checkpoint.json.

**Added (3 files).**
- .gitignore: git housekeeping only.
- EXCLUDED_FILES_MANIFEST.json: a provenance record of 168 entries. Its total of 10085111 bytes equals the sum of the entries.
- REPORT.md: the spawner's transcription of the producer's final reply. I audited it. It is consistent with the unchanged TeX, apart from the rounding (R1) and the wording notes R3/R4.

**Deleted (113 files, all under cert/sub/).**
- 37 merged and 13 grafted subtree .json.gz files;
- the w1035_* pipeline-validation files;
- the .out files, the .sh scripts, fpaths_w1050_r1.txt and COORDINATION.txt.

No file outside cert/sub/ was deleted.

The deleted files are not proof inputs, for four reasons:
- (a) Both verifiers (ours and Team B's h16w_certificate.py) read only the single cert_w1050.json.gz. Each rebuilds the whole tree from the root box R0, and ours also checks that the exact leaf volumes sum to the root volume. Neither opens cert/sub/. The grafted/subtrees keys are untrusted metadata.
- (b) The final tree already contains the subtrees verbatim. Our earlier informational graft-provenance check (own_graft_provenance.log) is provenance, not proof.
- (c) The w1035 files are not needed. H16W(w') for w' <= 21/20 follows from H16W(21/20) because the hypothesis is weaker. The same argument covers REPORT.md's list of other certified widths.
- (d) The TeX refers to cert/sub/ only in provenance and discovery paragraphs.

Deleted bytes against the manifest:
- 112 of the 113 deleted files match the manifest's sha256 and byte count exactly.
- The exception, fpaths_w1050_r1.txt, is 1452 bytes (LF) against 1465 in the manifest. Converting LF to CRLF reproduces the manifest sha256 (8727db51...), so the difference is line endings only.
- The manifest also pins 55 files that never existed at b80738a, including cert_w1_full.json (w1 = 1, which is not used).

The external inputs the replays read have the same blob ids at both commits: candidate_data.json, e1_rational_at_V.json, e1v_certificate.json and the h16 exact_disk_*.json files.

## Task 2: our verdicts transfer

I extracted the release tree with `git show` into the scratchpad directory h16w_release_cfe8ee4/. The extracted cert_w1050.json.gz has sha256 f8f5c465...a64df5.

**Own verifier.** xaudit-b-h16w/own_h16w_verify.py (sha256 75f38250...; unchanged since 8603ff1f; no producer code) printed OWN H16W VERIFY PASS:
- 113,923 leaves, with the codes consumed exactly;
- the exact leaf volume sum equals the root volume;
- the witness counts are identical to the b80738a run: C 348212, E 58907, F 71360, G 14517, K 477, O 6975, OQ 940, S 1872, V1 33, V2 30202;
- it took 265 s with --jobs 1.

**Team B's replay** (informational; I ran producer code on the release copy):
- h16w_certificate.py: H16W CERTIFICATE PASS (113,923 leaves, 118 s).
- lemmas_check: PASS.
- residual listing: DONE (13 cells).
- e1_control: PASS (E1, E1V and squares_E1V each have 7 wide squares).
- random_control: PASS (the mutation was detected in 8 of 10 configurations).
- mutation_test: PASS (11/11 rejected).
- zdisk_control: PASS.
- soundness_targets: PASS (31 target descents, none certified).
- Every run exited 0, on node v26.0.0.

**Constants.** own_constants.py was re-run and passes.

**Conclusion.** Items 1 to 4 of xaudit-b-h16w transfer unchanged: the statement and lemmas are SOUND, the certificate is SOUND, M3 is REPAIRABLE (rounding only) and the controls are SOUND. Item 5 (release bytes unverified) is closed: the release is cfe8ee4.

## Task 3: rounding — the gap is still open (R1)

t(21/20) lies in [2.9415749365, 2.9415749365] deg (a rigorous bracket). w(t) = cos t + sin t is increasing on [0, 45 deg], and w(2.9416 deg) > 21/20. So "tau_3 > 2.9416 deg" is not certified.

It is still stated in three places:
1. H16W_results.tex line 104, unchanged since b80738a.
2. The new REPORT.md, line 11.
3. The cfe8ee4 commit subject.

Exact replacement: "tau_3 > t(21/20) = arcsin(21/(20 sqrt2)) - pi/4 (> 2.9415 deg, > 0.05134 rad)".

The approximate forms (≈ or ~ 2.9416) in H16W.tex line 27, H16W_results.tex lines 5, 45 and 70, REPORT.md line 7 and claim.json are acceptable as approximations. I recommend writing ≈ 2.94157° instead. claim.json contains no unsafe inequality, and its remaining-gap text "tau3 > 2.94 deg" is safe (note N1).

## Presentation notes (not objections)

- R2: claim.json and checkpoint.json cite cert/cert_w1050.verify.log. That file was never committed and is not in the manifest. The replay regenerates it; either drop the reference or commit the log.
- R3: the TeX cert/sub/ paths are now excluded. Add a note pointing to EXCLUDED_FILES_MANIFEST.json.
- R4: claim.json has producer_commit set to null. It should become cfe8ee4 at import.

## Controls and remaining gap

The E1 and E1V negative controls were replayed and are not excluded. The transfer brings no new argument and no new vulnerable steps.

This work adds no new coverage. The SOUND-with-rounding-repair verdict now attaches to cfe8ee4. Still open:
- the R1 fix, for Team B;
- H16W for w1 in (21/20, 1.0958768);
- master acceptance;
- G.

## Overall

TRANSFERS. The Team A cross-audit verdict on H16W(21/20) is SOUND with the rounding repair, and it now applies to the formal release cfe8ee4. No theorem, lemma, checker or certificate byte changed. The only deletions are unused cert/sub/ discovery pieces, which the manifest pins (one differs only in line endings). The own and producer replays on the release bytes pass. Open for Team B: the unsafe 'tau_3 > 2.9416 deg' in H16W_results.tex l.104, REPORT.md l.11 and the commit subject must become 'tau_3 > t(21/20) (> 2.9415 deg)'. This is not master acceptance.

### Task 1: classification of all changed files in h16w/ between b80738a and cfe8ee4 — SOUND

There are 65 common files and all are blob-identical: the six TeX files, the 4 checker files, the controls, the campaign files, every certificate, claim.json and checkpoint.json. The 3 added files are .gitignore, EXCLUDED_FILES_MANIFEST.json (provenance) and REPORT.md (a transcription consistent with the TeX apart from the rounding). The 113 deleted files all sit under cert/sub/ and are discovery pieces the proof does not use. Both verifiers read only cert_w1050.json.gz and rebuild the tree from the root, and w1035 follows from 21/20 by monotonicity. 112 of the 113 deleted files match the manifest hashes exactly; the remaining one, fpaths_w1050_r1.txt, differs only by EOL (CRLF reproduces its sha256). There is no logic change to audit.

Repair / gap: none

### Task 2: hash plus replay on the release bytes (own verifier and Team B replay) — SOUND

The release cert_w1050.json.gz has sha256 f8f5c465...a64df5, the same as the audited file. own_h16w_verify.py passes: 113,923 leaves, the exact volume sum equals the root, and the witness counts are identical to the b80738a run. Team B's own checks all pass: the certificate check (118 s), the lemma constants, the residual listing, and the E1, random, mutation (11/11), zdisk and soundness-target controls. own_constants passes. The verdicts of xaudit-b-h16w (items 1-4) transfer unchanged, and item 5 closes with the release at cfe8ee4.

Repair / gap: none

### Task 3: rounding of Corollary M3 at cfe8ee4 — REPAIRABLE

t(21/20) is in [2.9415749365, 2.9415749365] deg, which is below 2.9416 deg. The unsafe bound 'tau_3 > 2.9416 deg' is still stated in H16W_results.tex l.104 (unchanged), in the new REPORT.md l.11 and in the cfe8ee4 commit subject. The '~' and '≈' forms, including those in claim.json, are approximations and are acceptable.

Repair / gap: Replace with 'tau_3 > t(21/20) = arcsin(21/(20 sqrt2)) - pi/4 (> 2.9415 deg, > 0.05134 rad)'; GAP stays open for Team B.

### Presentation notes R2-R4 (dangling verify.log evidence, cert/sub/ TeX references, producer_commit null) — REPAIRABLE

R2: claim.json cites cert/cert_w1050.verify.log, which was never committed and is not in the manifest. R3: the TeX still names cert/sub/ paths that are now excluded. R4: claim.json has producer_commit set to null. None of these affects the proof.

Repair / gap: Drop or commit the log; annotate the excluded paths; set producer_commit to cfe8ee4 at import.

