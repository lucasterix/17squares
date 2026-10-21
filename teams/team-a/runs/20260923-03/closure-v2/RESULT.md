<!-- Materialized by the Team A spawner from the worker's structured final output (workflow run wf_3a606e0d-7ea). -->

# Result — closure-v2

## Summary

The repaired write-up FIFTEEN_CORE_CLOSURE_v2.tex (sha256 c6eac1a3...61bc8), claim_v2.json and CHANGES.md are written in teams/team-a/runs/20260923-03/closure-v2/. They were produced by 25 scripted replacements on the pinned original, each asserted to match exactly once. The original (7bac6d4, c3809c47...) and its claim.json are untouched; their hashes were re-checked.

Every item in the brief is applied:
- D1: the lemma's optional argument is braced. No other nested bracket was found.
- T1-T4: the false continuity sentences are removed, the psum limit is corrected, the Lemma 7 inclusion is corrected, and the list of pairs of failures that break every route now has eight entries.
- CONSTANTS: the resolver's replacement text is in, and rs_constants.py (228 checks) is added to the reproduction steps.
- CERT-PROVENANCE: pin-route2 and pin-route3 are cited, plus Team B's regeneration of Route I and a per-set table of pins and replays.
- D4: the "separate code" wording is replaced.
- F1: recorded as a remark for the master to decide. It is not adopted and no label changes.
- There is a new audit-record section.
- D3: claim_v2.json has producer_commit 7bac6d4 and an 11-entry independent_audit array. The status stays candidate.

New provenance fact (COMPUTED): Team A's local certs_R files are record-for-record identical (canonical digest, 36/36) to Team B's regeneration.

The structural check passes, and it flags the D1 defect on the original as expected. It is not a compile: no TeX engine exists here. The E1 control passes: E1 has 10 near-axis squares, so it lies outside the class. Nothing is upgraded, and G remains unresolved.

## Report

closure-v2 (Team A run 20260923-03): repaired write-up of the fifteen-core closure
(The harness refused a REPORT.md write, so REPORT.txt is the report. REPORT.md in this directory is only a superseded stub.)

# Claim or experiment
- Claim ID and family: TEAM-A-R02-FIFTEEN (fifteen-core closure synthesis), write-up version 2. Documentary repairs only; no new mathematical claim.
- Producer and immutable base commit: version 1 is teams/team-a/runs/20260923-01/closure-writeup/FIFTEEN_CORE_CLOSURE.tex and claim.json at 7bac6d4 (sha256 c3809c47c0e6132703a7ef85ad97545e11f6d33435f47eea7eb64e686ef89b68 and 9288aa382753771d...b20). Both were re-hashed (the working tree equals the git blob) and left untouched. The author of version 2, closure-v2, wrote neither any route nor version 1.
- Status: candidate, unchanged. No label or status is upgraded. Route I-X stays CONDITIONAL on TEAM-A-R01-STRUCT. The claim is not master-accepted. No non-author has checked version 2 yet.
- Domain and quantifiers (unchanged):
  - For every L <= V = 11689/2500, no admissible packing of 17 closed unit squares in [0,L]^2 has 15 or more unsigned tilts <= 1/64 rad.
  - Interiors are disjoint, boundary contact is allowed, and rotations are unrestricted.
  - Chords are open, so a supporting line has an empty chord. The bands C_k are open, the windows H_m are closed, and the kappa-pieces are open. Generic phases exclude probes at core endpoints.
  - Nothing is claimed for L > V, and this is not a lower bound for s_17.
- Dependencies (unchanged):
  - TKPG and the TA1 steps (inherited-audited; shared by all routes).
  - SC1 (inherited-audited; used by I-R, II and III).
  - packing => R and T1 (archived PROVED).
  - STRUCT (candidate; used by I-X only).
  - AH1 and CF1 (used by III only).
  - Not used: RP3/RP4, MP6/MP7 and CM9 (Team-A-audited SOUND, not master-accepted); WP147, RC1 and the admission prototype; RP4O1; M1.

# Proof or certified construction (what was done)
1. make_v2.py builds FIFTEEN_CORE_CLOSURE_v2.tex (sha256 c6eac1a3ce861d96f7f53d264e2bc4562794fc0a70ab84e0c254394d8e461bc8) from the pinned version 1 by 25 replacements. Each replacement is asserted to match exactly once, and none overlap. CHANGES.md gives one line per change: its id, the version 1 line numbers, the reason and the source finding.
   - D1 (line 184): the argument is now {$E\subset[0,L]$}. A scripted scan of every \begin{..}[ and \item[ optional argument found no other bracket at brace depth 0, and no \\[, \item [ or \section[ pitfall.
   - D2, applying T1-T4:
     - T1: the false continuity sentence is removed from convention (C2) (lines 93-94) and from the Prop. R sketch (lines 274-277). It is replaced by: chord length is lower semicontinuous; the exact example Q=[0,1]^2 at x=1 shows it is not continuous; continuity is used only near a strict poke. Line 497 is qualified in the same sense.
     - T2: the list of failure pairs that break every route now has all eight pairs. I re-derived it from the dependency table, and it agrees with xc_robustness.json.
     - T3: the psum bound now takes the limit from lines just outside the end.
     - T4: the Lemma 7 sentence is corrected.
   - CONSTANTS: lines 80-85 now carry the resolver's replacement text, keeping the true caveat about cited margins. Replay item 2 adds rs_constants.py.
   - CERT-PROVENANCE:
     - Route II cites closeout/pin-route2: 24 files, COMPLETE 6/6, 3,086,627 leaves (061367e).
     - Route III cites closeout/pin-route3: 41 files, B0 and B1 VALID (061367e).
     - Route I cites Team B's regeneration and replay.
     - A per-set table of pins and replays was added, and the appendix wording was narrowed.
   - D4: the wording is now "with separate producers and non-author verifiers".
   - F1: new Remark rem:F1, stated as the cross-auditor's finding for the master's decision and not adopted.
   - New section "Audit record":
     - Team A's adversaries: xaudit-joint-x-decide, xaudit-joint-lp-decide, xaudit-core-plus-x, xaudit-closure-writeup and audit-shared-deps.
     - The resolvers and the pinned replays.
     - Team B's cross-audit: Route I SOUND; the document SOUND-WITH-REPAIR; Routes II and III not audited by Team B; SC1 not re-audited by Team B.
     - A table of the findings and how each was handled.
   - Consequential status updates:
     - The items pending in version 1 have all reported.
     - MP6/MP7, marked unaudited in version 1, now read: audited SOUND by Team A (mp-audit-analytic, 8a8f82d), not master-accepted.
2. make_claim_v2.py writes claim_v2.json (D3).
   - producer_commit is 7bac6d4 and the status stays candidate.
   - independent_audit is an array of 11 entries, each with its verdict. The last entry, a non-author check of version 2, is pending.
   - The T2 and D4 wording is repaired, the pin of the superseded version is recorded, and F1 is recorded.
3. New provenance result, from canonical_compare.py (COMPUTED; information, not a proof).
   - Team A's 38 local certs_R files match LARGE_CERT_MANIFEST.
   - For all 36 R-mode certificate files, the canonical digest equals that of Team B's regeneration (git show ac19a81:.../regen_R_hashes.json). The digest is computed with the timing field secs removed and records serialised by json.dumps(sort_keys=True).
   - The digest convention was first calibrated against the 36 committed sha256_canonical values in certs/verify_X.json: 36/36 match.
   - Consequence: Team B's non-author replay covers Team A's pinned certs_R record for record, assuming SHA-256 collision resistance.

# Reproduction
Run everything from the worktree root with /opt/homebrew/bin/python3, never with -O.
- teams/team-a/runs/20260923-03/closure-v2/make_v2.py -> MAKE V2: OK (25 replacements).
- .../check_v2.py -> CHECK V2: ALL PASS. This is a structural check only; no TeX engine exists here.
  - Structure: braces, environments, optional arguments, 38 unique labels with all 29 refs defined, $ parity and \path arguments.
  - Invariance: the 24 theorem-like environments are byte-identical (lem:gaps up to the D1 braces), and so are the constants block, the 31 fractions and the appendix verbatim block. The only new environment is rem:F1.
  - Negative control: run on version 1, the checker flags exactly line 184 and nothing else.
- .../make_claim_v2.py writes claim_v2.json.
- .../canonical_compare.py -> CANONICAL COMPARE: PASS (about 30 s).
- .../e1_control.py -> E1 CONTROL: near=10 far=7 unclear=0 L<V True -> outside the class.
- Disclosure: for information only, I ran an unmodified copy of rs_constants.py (in info_copies/, same sha256 as the blob at 061367e); it printed RS-CONSTANTS PASS (228 checks).
- I did not rerun pin-route2 or pin-route3. I read their committed outputs at 061367e and re-summed them: 3,086,627 + 2,756,014 + 1,774,752 = 7,617,393 leaves, with 24/24 manifest matches.

# Adversarial checks
- E1 negative control, in exact Fractions: 10 squares with tilt <= 1/64, 7 larger, none unclear, and L_E1 < V. E1 is an actual packing at U < V; it lies outside the class, and nothing here excludes it.
- The version 1 files are untouched; their hashes were re-checked after the build.
- There is no mathematical change, by construction and as confirmed by check_v2.py.

# Coverage gained and exact remaining gap
- No new exclusion: this is documentation and provenance work. Ledger items R2-25 and R2-26 are now cited as closed by committed evidence.
- Remaining:
  - a non-author check of version 2;
  - master review, including the decision on F1;
  - an actual TeX compile of version 2.
- Regimes R-B to R-E remain on [4.5625, U), and R-E contains E1. G is unresolved, the recorded lower bound stays 73/16, and the Lean objective is untouched.

# Files
FIFTEEN_CORE_CLOSURE_v2.tex, claim_v2.json, CHANGES.md, REPORT.txt, make_v2.py, check_v2.py, make_claim_v2.py, canonical_compare.py, e1_control.py, out/check_v2.json, out/canonical_compare.json, info_copies/rs_constants.copy.py, info_copies/out/rs_constants.json.

## Changes

- V0 (v1 lines 17-19): author/date identify version 2 (run 20260923-03, closure-v2)
- D4 (25-26): 'with separate code' -> 'with separate producers and non-author verifiers' [Team B D4]
- V1 (38-39 + new paragraph): note that Team B compiled v1 with only D1 applied; new Version-2 paragraph (pin, scope, no upgrade)
- CONSTANTS-a (80-85): resolver's replacement text (52 checks in closure_constants.py; series bounds, monotonicity of l, chord profile and threshold, poke and G_{k+-1} identities, X-mode orderings proved and checked by rs_constants.py, 228 checks); caveat on cited margins kept [xaudit-closure-writeup CONSTANTS; resolver fw5f0]
- T1-a (93-94): (C2) continuity sentence replaced by lower semicontinuity, exact example Q=[0,1]^2 at x=1, continuity only near strict pokes [T1; Team B D2]
- D1 (184): optional argument braced {$E\subset[0,L]$}; no other nested bracket found [Team B D1]
- T1-b (274-277): Prop. R sketch uses openness of gap-atom violations and lower semicontinuity of chord sums, not continuity [T1]
- AUD-a (290-292): audit-shared-deps verdict (SOUND) replaces 'still running'
- F1-a (437-438): STRUCT audit record points to Remark rem:F1, no label change [Team B F1]
- T1-c (496-497): side-disjunction continuity qualified to strict pokes (affine endpoints) [T1, consequential]
- T3 (499-501): psum limit from lines just outside the end [T3]
- PROV-I (575 + new paragraph): certs_R manifest pin; Team B cross-audit of Route I; canonical digests of certs_R equal Team B's regeneration 36/36 [brief item 4; Team B F2]
- AUD-b (658-659): C2 near-miss resolver result (wording repaired, Theorem J unaffected)
- PROV-II (671-672): pin-route2 (24 files; certs/ COMPLETE 6/6, 3,086,627; certs_full 5/5, 2,756,014; patch INCOMPLETE as stated) [CERT-PROVENANCE]
- T4 (746-748): Lemma 7 inclusion corrected [T4]
- PROV-III (830-831): pin-route3 (41 files; B1 VALID 1,236 tasks/3,206,184 leaves; B0 VALID 7,267/16,750,399) [CERT-PROVENANCE]
- T2 (881-884): breaking pairs completed to eight; R is a single-survivor dependency [T2]
- F1-b (after 906): new Remark rem:F1 (Team B finding for master's decision; not adopted)
- STAT (954): MP6/MP7 status updated to Team-A-audited SOUND (mp-audit-analytic, 8a8f82d), not master-accepted
- AUD-c (956-959): formerly pending items reported (audit-shared-deps, fifteen-core-sanity, C2 resolver, xaudit-closure-writeup)
- AUD-d (before 962): new Section 'Audit record' (Team A adversaries, pinned replays table, Team B cross-audit verdicts, findings disposition, what v2 does not change) [brief item 7]
- CONSTANTS-b (975-976): replay item 2 adds rs_constants.py (228 checks)
- PROV-R (986-988): reproduction item 6 (pin-route2, pin-route3, canonical_compare.py, Team B replay commands)
- PROV-III-b (1002-1004): r=0 replay note cites pin-route3
- PROV-A (1014): appendix wording narrowed (full adversary pins exist for Route I only); hash tables unchanged
- D3: claim_v2.json with producer_commit 7bac6d4, independent_audit array of 11 entries, status candidate, T2/D4 wording repaired

## Structural check

No TeX engine is available, so the file was checked structurally rather than compiled. The checker is check_v2.py, run as `/opt/homebrew/bin/python3 teams/team-a/runs/20260923-03/closure-v2/check_v2.py`, and it ends with CHECK V2: ALL PASS.

On FIFTEEN_CORE_CLOSURE_v2.tex it confirms:
- Braces are balanced and never go negative.
- Every \begin has a matching, properly nested \end (verbatim content skipped).
- No optional argument of \begin{env}[..] or \item[..] contains a [ or ] at brace depth 0 or is left unclosed.
- The 38 labels are unique and all 29 \ref targets are defined.
- Every paragraph has an even number of $ signs.
- All \path arguments are balanced and contain no % or #.

It also checks that v2 still matches the pinned original (sha256 c3809c47...):
- All 24 theorem, lemma, corollary, proposition, definition and remark environments are byte-identical. The one exception is lem:gaps, which differs only by the D1 braces.
- The constants block, all 31 printed fractions and the hash-appendix verbatim block are unchanged.
- The only new environment is Remark rem:F1.

Negative control: the same checker run on the original flags exactly the optional argument at line 184 (D1) and nothing else.

A separate scan found no \\[, \item [ or \section[ bracket pitfalls. Team B compiled the original with only D1 applied; v2 itself has never been compiled.
