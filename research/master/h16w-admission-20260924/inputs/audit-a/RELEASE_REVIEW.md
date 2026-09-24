<!-- Materialized by the Team A spawner from the worker's structured final output (wf_3f011623-a15). -->

# Result — h16w-f1-review

Overall: **The SOUND verdict transfers to c49fc63. The certificate and verifier are byte-identical, every change is wording or correct precision, and there is no proof change. The correction is closed in the .tex sources and in remaining_gap_as_repaired. F1 is still open in REPORT.md:11 (a one-line fix); the N1 wording and the '= 2.941575' display also remain.**

## Verdicts

- **1. Byte identity cfe8ee4 -> c49fc63 (certificate, verifier, all non-.tex proof/checker files)**: SOUND. There are 62 unchanged files; for all 62 the blob and sha256 are equal. 6 files changed (4 .tex, checkpoint.json, claim.json), 1 was added (WORDING_FIX_F1.md) and none were deleted. The load-bearing files are unchanged: cert_w1050.json.gz f8f5c465...a64df5, h16w_certificate.py 470a117f..., h16w_exact.py, h16w_lemmas_check.py, h16w_residual.py, H16W.tex and H16W_lemmas.tex. claim.json at fa952bce is the same blob as at c49fc63, and fa952bce itself adds only remaining_gap_as_repaired.
- **2. Classification of every changed line**: SOUND. cert.tex 80-81 is wording. rules.tex 114-119 re-quantifies RS+(E) to the true orientation only, which is exactly what the byte-unchanged proof proves, so it is not a proof change. results.tex 93 correctly sharpens tau_2 > t(5479/5000), using the accepted H16-R3. results.tex 104-107 is the F1 correction. limits.tex 72-79 gives the exact sets. checkpoint.json and claim.json are metadata.
- **2'. t(21/20) = 2 atan((20 - sqrt359)/41) in (2.94157493, 2.94157494) deg**: SOUND. This is my own exact check using Fraction/isqrt, by two routes: atan series with Machin pi, and Taylor bounds for cos + sin with monotonicity. It shows t < 2.9416, t > 2.9415, t > 2.94 and t(5479/5000) > 5.79 deg. The branch m* in (0, sqrt2-1) is verified.
- **3. N1 covered/uncovered sets and N2 RS+(E) at the true h_N**: SOUND. 'Covered: exactly tau_3 <= t(21/20)' is equivalent to M3, because width is strictly increasing in tilt. The part not excluded by the accepted results is the unchanged set N. The uncovered set is exactly the complement of CM9, H16-R3 and M3 within L <= V. Nothing is claimed beyond the unchanged certificate. As a negative control, E1 lies in the uncovered set (7 widths > 21/20).
- **4. No remaining flat 'tau_3 > 2.9416'**: REPAIRABLE. The only remaining asserted unsafe instance in the release scope is h16w/REPORT.md:11. There is also a historical prompt, rev8-notes.md:15, and the immutable subject of commit cfe8ee4. A related low-severity issue: HANDOFF.md:23 and registry.json:155 write 't(21/20) = 2.941575 deg' (2.941575 > t), and claim.json:50 writes '2.941575...'. N1 leftovers remain in REPORT.md:111 and claim.json remaining_gap; they understate coverage, which is safe. Repair: REPORT.md:11 should read 'tau_3 > t(21/20)' or 'tau_3 > 2.9415 deg'. Replace '= 2.941575' with '~ 2.941575' or 'in (2.94157, 2.94158)'. In REPORT.md:111 and claim.json remaining_gap, use the limits.tex sets or mark the old text superseded.
- **5. Overall transfer of Team A SOUND verdict to c49fc63**: SOUND. The verdict transfers. The correction is closed in the .tex sources and in claim.json remaining_gap_as_repaired. F1 is still open only in REPORT.md:11, which is not a theorem source and not load-bearing. Repair: Team B needs to make the one-line fix to REPORT.md:11 and clean up the N1 wording. M3 remains a candidate pending master review.

## Report

FULL REPORT TEXT (identical to teams/team-a/runs/20260924-05/h16w-f1-review/REPORT.txt; the harness refused REPORT.md, and REPORT.md in that directory is only an early "IN PROGRESS" stub that REPORT.txt supersedes).

# h16w-f1-review: bounded diff review of Team B's H16W correction

- Object: Team B's TEAM-B-R02-H16W correction.
  - c49fc63359ef6f96a8a57465da52f40120679358 changes the .tex sources, adds WORDING_FIX_F1.md and updates checkpoint.json.
  - fa952bce adds remaining_gap_as_repaired to claim.json.
  - Both are compared with the audited release cfe8ee49b15e93d5b482805b389dea335dea3c2f.
- Read access: git show, diff and ls-tree only.
- Team B's own check (teams/team-b/runs/20260924-03/h16w-f1-check/): read, not relied on.
- Reviewer: I am not an author of H16W. This was a bounded review: no repeat of the full audit and no certificate replay, as the brief says.
- Prior audits: xaudit-b-h16w (8603ff1) found it SOUND; h16w-release-diff found that it TRANSFERS to cfe8ee4, with R1/F1 left open.
- Domain (unchanged): L <= V = 11689/2500. Squares are closed with disjoint interiors, boundary contact is allowed, and the disk is open.
  - Tilts are sorted, tau_1 >= ... >= tau_17, each in [0, 45 deg].
  - t(w) = arcsin(w/sqrt2) - pi/4 = 2 atan((1 - sqrt(2 - w^2))/(1 + w)).
- Dependencies:
  - H16W and M3 rely only on the H16.tex foundations that the master accepted with H16-R3.
  - The coverage bookkeeping cites the master-accepted CM9, F15, H16-R3 (at least two widths > 5479/5000, from claims.json at e4cc84d) and the C14 pair-rank corollary.
  - RP3/RP4, MP6/MP7, WP147 and RC1 are not used.

## Verdict
Our SOUND verdict transfers to c49fc63.
- The certificate, the verifier and every checker, control and campaign file are byte-identical to cfe8ee4.
- Every changed line is either wording or a correct increase in precision.
- Prop. RS+(E) is re-quantified to exactly what its unchanged proof proves. That is not a proof change.

The correction is closed in the .tex sources and in claim.json remaining_gap_as_repaired. It is NOT closed everywhere:
- REPORT.md:11 still asserts the unsafe "tau_3 > 2.9416 deg" (F1). This is a one-line fix and is not load-bearing.
- Stale N1 wording remains in REPORT.md:111 and in claim.json remaining_gap.

## Task 1: byte identity
Replay: `/opt/homebrew/bin/python3 teams/team-a/runs/20260924-05/h16w-f1-review/sha_compare.py` (last line: SHA COMPARE: PASS).

- cfe8ee4 has 68 files; c49fc63 has 69.
- 62 files are unchanged, with equal blob and equal sha256 at both commits (62/62).
- 6 files changed: the four .tex files cert, limits, results and rules, plus checkpoint.json and claim.json.
- 1 file was added: WORDING_FIX_F1.md. No files were deleted.

The load-bearing files are unchanged:

| File | sha256 |
|---|---|
| h16w_certificate.py | 470a117f..d1ac4e |
| h16w_exact.py | a1f149aa..d4d7dd |
| h16w_lemmas_check.py | 0e91fb9b..6e19d1 |
| h16w_residual.py | 97e77950..1e0888 |
| cert_w1050.json.gz | f8f5c465de87acb4..a64df5 (the hash our verifier used) |
| H16W.tex | dafaaa52.. |
| H16W_lemmas.tex | e3928843.. |

claim.json:
- Its blob at fa952bce is the same blob as at c49fc63.
- fa952bce itself only adds remaining_gap_as_repaired.
- The other claim.json deltas come from spawner commits a8a2e15c and 165bda57: producer_commit, independent_audit and internal_adversary.

The sha256 values of the four changed .tex files match the table in WORDING_FIX_F1.md.

## Task 2: each change classified
1. **cert.tex 80-81 (N2): WORDING.** Rule E is uniform in h over H_nu, and the cover of [-h1, h1] contains the true h_N. The justification now rests on the main (E) statement, which also covers leaves with mixed targets.
2. **rules.tex 114-119, RS+(E) (N2): STATEMENT CLARIFICATION.** q is evaluated at the true theta_N only, and |h_N| <= h1 by Lemma EN. The unchanged proof proves exactly this:
   - the rectangles lie in one N;
   - Lemma EN applies at the true orientation;
   - closed N misses the open D and int Z;
   - the last step picks the H_nu that contains h_N.

   The "in particular" sentence and the proof are byte-unchanged.
3. **results.tex 93 (N1): CORRECT PRECISION.** The condition tau_2 > t(5479/5000) comes from the accepted H16-R3. Part (ii) is now exactly N intersected with {tau_4 > 1/64}.
4. **results.tex 104-107 (F1): CORRECTION.** It now reads tau_3 > t(21/20) = 2 atan((20 - sqrt359)/41), in (2.94157, 2.94158) deg, with the safe form 2.9415 deg.
5. **limits.tex 72-79 (N1): CORRECT PRECISION.** Presentation note on an unchanged line: "147/32 <= s_17 <= U" is stale, because 461300/99853 < s_17 is now accepted.
6. **checkpoint.json:** bookkeeping, consistent with the rest.
7. **claim.json:** metadata.
   - remaining_gap_as_repaired matches limits.tex and is correct.
   - The old remaining_gap still has the N1 understatement: "tau2>5.79, tau3>2.94 untouched". It contradicts the new field, but in the safe direction.
   - internal_adversary quotes "2.941575...", but the true value is 2.9415749...
   - independent_audit summarises our audit accurately; its audited_bytes note is stale.
8. **WORDING_FIX_F1.md:** documentation.

Own exact check. Replay: `/opt/homebrew/bin/python3 teams/team-a/runs/20260924-05/h16w-f1-review/f1_bounds.py` (last line: F1 BOUNDS PASS). It uses Fraction and isqrt only.
- At w = 21/20, the quadratic (1+w)m^2 - 2m + (w-1) = 0 becomes 41m^2 - 40m + 1 = 0, so m* = (20 - sqrt359)/41, and m* lies in (0, sqrt2 - 1). That is the correct branch.
- Route 1 (isqrt, alternating atan series, Machin pi, with the monotone directions stated) gives t(21/20) in (2.94157493, 2.94157494) deg.
- Route 2 (Taylor bounds for cos + sin) gives w(2.94157493 deg) < 21/20 < w(2.94157494 deg), and w(2.9416 deg) > 21/20.
- Consequences:
  - t < 2.9416, so the flat bound 2.9416 is unsafe.
  - t > 2.9415, so 2.9415 is safe.
  - t > 2.94.
  - t(5479/5000) is about 5.7912185 deg, which is > 5.79 deg.

## Task 3: N1 and N2 against the certificate
- M3 comes from Theorem PR(b) together with H16W(21/20): at least three widths > 21/20. Width is strictly increasing in tilt, so this is equivalent to tau_3 > t(21/20).
- "Covered: exactly tau_3 <= t(21/20)" therefore restates M3, and nothing beyond the certified cover is claimed.
- "The part not already excluded by the accepted results is N" is correct:
  - F15 is implied, since 21/20 > cos(1/64) + sin(1/64);
  - pair-rank equals H16-R3 inside C14.
- The uncovered set {tau_1 > 9, tau_2 > t(5479/5000), tau_3 > t(21/20)} is exactly the complement of CM9, H16-R3 and M3 within L <= V. It is scoped to those tilt conditions, so L-bounds such as EXT461 are outside it.
- E1 control: E1 lies in the uncovered set. It has 7 widths > 21/20, each with margin >= 0.349, and tau_1 > 9 and tau_2 > t(5479/5000). So it is not excluded.
- N2 adds no claim, and the certificate bytes are unchanged.

## Task 4: remaining occurrences of 2.9416
- **UNSAFE flat assertion in the release scope:** only h16w/REPORT.md:11 ("i.e. tau_3 > 2.9416 deg").
- **Outside the release scope:** prompts/rev8-notes.md:15 (historical) and the immutable subject line of cfe8ee4.
- **Acceptable** (quoted, negated or approximate):
  - results.tex:106-107 (counter-form);
  - WORDING_FIX_F1.md;
  - claim.json:29;
  - checkpoint.json:50;
  - HANDOFF:37 ("not 2.9416");
  - the "approx 2.9416/2.942" forms in H16W.tex:27 and :33, results.tex:5, :45 and :70, REPORT.md:7, and claim.json statement/coverage_gain;
  - the h16w-adv and h16w-f1-check files.
- **Related, low severity:** HANDOFF.md:23 and registry.json:155 say "t(21/20) = 2.941575 deg". But 2.941575 > t, so read literally this gives an unsafe decimal (the safe 2.9415 is printed next to it). claim.json:50 says "2.941575...". Fix: use "approx" or the bracket.
- **N1 leftovers:** REPORT.md:111 and claim.json remaining_gap. They understate what is covered, which is safe, but they are inaccurate.

## Task 5: verdicts
| Item | Verdict |
|---|---|
| Byte identity | SOUND |
| Classification | SOUND (no proof change) |
| t(21/20) bracket | SOUND |
| N1/N2 | SOUND |
| Flat 2.9416 removed | REPAIRABLE (REPORT.md:11) |

Overall: the SOUND verdict transfers to c49fc63. The correction is closed in the .tex sources and in remaining_gap_as_repaired. F1 is still open in REPORT.md:11.

## Disclosures and gap
- No producer code was imported or run.
- The certificate was not replayed, per the brief.
- E1 is not excluded.
- No new coverage. M3 remains a CONDITIONAL candidate pending master review.
- G and OPT are open. The accepted interval is 461300/99853 < s_17 <= U.
