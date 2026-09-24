<!-- Materialized by the Team A spawner from the worker's structured final output (wf_64c2f95b-a33). -->

# Result — si20-depmap-check

Overall: **REPAIRABLE**

## Report

REPORT: si20-depmap-check (Team A run 20260924-05; non-author check of si20-depmap/DEPMAP.md and depmap.json)

The harness refused my REPORT.md write (it asks subagents to return findings as text). I did not work around that, so this text is the full report. The spawner should write it to REPORT.md or REPORT.txt.

Overall: REPAIRABLE.
- Every hash, label, count and rank-cut statement I could check is correct.
- Section 5 (S2 wording) needs two wording repairs and one clarification.
- The tar-member claims are UNVERIFIED, because the tarball is outside the only area I may read.

Labels:
- The file-identity, count and S2-fact checks are COMPUTED_RIGOROUS (exact sha256, git blobs, structural counts, Fraction).
- I make no exclusion claim.
- SI20 stays CONDITIONAL on Lemma S2 (candidate) and on the certificate premise.
- Bounds: 461300/99853 < s_17 <= U. OPT and G are open.

Object: DEPMAP.md (22,842 bytes, uncommitted) and depmap.json. I recomputed the sha256 of depmap.json as ad0cb687d27d58fad040d122c3287c3e0259099362e12b656f2e6bdae76f22cb, which equals the value DEPMAP states.

Deliverables (my directory):
- check_depmap.py and check_depmap.json: an independent checker, written from scratch, with no imports from depmap_build.py or from producer/auditor code.
- s2_wording_check.py and s2_wording_check.json: exact S1/S2 evaluation.

CHECKS

H: file records.
- I checked all 121 records: sha256 and bytes recomputed; worktree bytes equal to the git blob at 431e83c or 62e782b7 (or taken from git show for the six f2ed548 records).
- Every claimed pin is present as a line with the same hash and a matching path suffix. The pin files are audited_inputs_sha256.txt, INPUTS_SHA256.txt, CODE_SHA256.txt, KERNEL_SHA256.txt and the two MANIFEST_SHA256.txt files.
- 0 mismatches.
- The historic COPIED_FROM pins differ for exactly the five disclosed files: c14x/o20_bnb.py, o20_strong.py and o20_tile.py, and certs_tile H1H1_pm and H1H1_pp.

J: jobs (structural tree count; no leaf arithmetic).
- Totals: 34 jobs, 4854 records, 7,732,624 leaves.
- Leaf-row uses: ta 3,750,148; tt 2,246,620; pk 1,576,960; tc 941,356; aa 816,240; ch 11,480. These equal the step table and RS C3.
- For each job, these match: cert and header sha256, equality with the 431e83c blob, header strong/cells/signs, si = 20, holes {(1,1),(2,2)}, and the row families.
- Every image has the same record and leaf count as its computed job.
- No header has rank_cut or s1_reduced, and no leaf has rk or rkclip.
- aa occurs only in pair jobs, and ch is absent from pm_tb.

X: cross-lineage identities. All of these hold:
- o20_verify.py (72f6a598) equals the f2ed548 frozen copy and 20260923-03/c14-orbit20/o20_verify.py.
- kernel/{xa_lib.py, kc_coupled.py, kc_strong.py, DERIVATION.md, DERIVATION_STRONG.md} equal their ece1cd5 blobs.
- kernel/DERIVATION.md equals f2ed548 DV.
- kc_strong.py (b34848de, recomputed) is imported only by sk_rowcmp.py, so "reference only" is correct.

T: hex tokens.
- All 56 hash tokens in DEPMAP.md match recomputed hashes.
- Five tokens sit on a wrapped line or use brace notation. I checked those by hand; they are correctly associated.

ML labels (f2ed548, sha256 6a0cf9e1...0765):
- The file has no \label.
- One shared counter numbers the items: Lemma 1 (No token moves in both directions), Corollary 2 (Moving patterns), Lemma 3 (Near-axis separation, tag (S1)) and Corollary 4 (Pair restriction).
- (W+) and (D) are in the section 'Valid additional separation and chord constraints'.
- 'Cores and tokens' contains everything S0 cites and the phrase '(c), (e), (g)', which confirms I6.
- The CX, DV and OR anchors all exist: CX sec. 1 W1/W2/W14; sec. 2 X14 and the Typing lemma; sec. 3 B1-B3/P/TT/TC/direction/Enclosures/Certificates; sec. 4 F-domains; DV sec. 2 ch, sec. 3 tc, sec. 4 Lemma LW; OR sec. 3 Lemma S2.
- The master citations exist as stated:
  - f2ed548 REPORT line 130: 'S2/ta ... not used for the accepted point result'.
  - e4cc84d: SI20 is candidate-master-integration-pending, and the S1-wording instruction is there.
  - KC NC6: 12/44 rejected.

m-range (own proof). m = tan(t/2) is increasing. t > 1/64 gives m > tan(1/128) > 1/128. t <= pi/4 gives m <= sqrt2 - 1 < 41422/100000, since 141422^2 = 20000182084 > 2e10.

R: rank cut.
- At 62e782b7 and c0389a65, the strings rankcut, rank_cut, s1_reduced and s1red occur only at:
  - sk_verify.py:48 (raises Unsupported);
  - sk_controls.py:155-156 and 168 (control NC9c);
  - sa_union.py:59 (reject list);
  - rc_check.py:124 (assert absent).
- There are no imports of the adapter and no committed path containing 'rank' in the SI20 directories.
- In teams/team-a, the .py files naming c14_rankcut are exactly DEPMAP's 8 (all in 20260924-01), plus the two depmap scripts, which name it only as a scan string.

S2 wording (s2_wording_check.py, Fraction).
- S2-NEEDED ((0101-,0102-), sigma = (-1,-1), m = (2/5,2/5)) satisfies S1 on the 11 listed pairs (minimum slack 9.22e-4).
- It violates S1 on exactly six unlisted pairs:
  - 00:01, slack -0.0106187;
  - 02:03, 23:33 and 32:33, slack -0.007875;
  - 21:31, slack -0.0073828;
  - 30:31, slack -1.63e-17.
- With the producer's convention u = (c, sigma*a), S2 fails at ta:1:12 (and at ta:0:10, ta:0:21 and ta:1:13).
- PT0101x0202 satisfies S1 on all 91 core pairs (minimum slack 0.1259) and S2 on all 28 T-core pairs (minimum 0.1375).
- All the quoted lines are accurate: W1-W8 and master a-wip lines 31, 85-87, 121 and 140.

Residuals I1-I8, checked against the sources:
- r2_closure_prelim gives AD moving open {4, 111, 120, 138, 185}; AC moving {4:10, 138:15}, AC constant {12, 20}; BD moving open exactly the 15 listed orbits (175 excluded).
- The kernelA-coupled REPORT gives si 30: 0 open and si 185: 0 open (coupled).
- PLAN.md:36 lists {8, 111, 112, 120, 123, 155, 186}.
- In the e4cc84d registry, C14-SI20-FULL.dependencies = ["C14-FOUND"], and the C14-O20-POINT gap contains 'si20 closure'.
- 147/32 occurs in all five SI20 reports.

OBJECTIONS AND REPAIRS

O1 (REPAIRABLE). The W3 proposal overclaims. It says the wl+aa(11) gap at that tilt point is closed by S2 'and so does S1 on unlisted core pairs'.
- The gap is the feasible set of the relaxation at m = (2/5,2/5).
- S2 excludes it: the ta point certificate is cited in RESULT.md:130.
- For S1, only the single witness point is shown to violate S1. No certificate shows that wl + S1 on all 91 pairs is infeasible there.
- Repair: '... keeps a gap at that tilt point (exact point S2-NEEDED). S2 excludes the whole tilt-point relaxation (point certificate with ta:1:12). The witness point itself also violates S1 on six unlisted core pairs, so it does not show that S2 is needed once S1 is imposed on all pairs.'

O2 (REPAIRABLE). A location is missing. c14-orbit20-2/RESULT.json line 2 (the 'summary' field) repeats the unqualified W4 sentence 'an exact point of the wl+aa relaxation without S2' (high risk). Add it as W4', with the W4 replacement.

O3 (cosmetic). In W2, 'S1 on unlisted pairs also excludes it' can be read as excluding the cross pair type. Write 'also excludes this point'.

O4 (cosmetic). '0.00787' is a truncation of 0.007875. That is harmless, since it understates a violation.

Q1 (UNVERIFIED, open query).
- DEPMAP states '609 regular-file members' with groups certs_tile 32, certs_derived 51, out 52, c14x 24 and kernel/ 7.
- The worktree has 31, 50, 51, 23 and 6 files there.
- All files of the five named SI20 directories plus the 3 kernelA files total 297, not 609.
- So either there are tar members outside the listed groups (the brief asks for the members to be listed), or the group counts include directory entries.
- The spawner (who may read the tarball) should print its member histogram and reconcile.
- Until then, these rest on the author's run alone: tar_member/tar_equal, the tar sha and size, and 'no tar path contains rankcut'.

NEGATIVE CONTROL
- E1 (legacy candidate_data.json, 60-digit decimals taken as exact rationals) has exactly 7 squares with min(|sin|,|cos|) > 1/64, hence tilt > 1/64.
- The other 10 have min(|sin|,|cos|) <= 1/64 - (1/64)^3/6 <= sin(1/64), hence tilt <= 1/64.
- So E1 lies outside the exactly-three class and is not excluded.

REPLAY (worktree root, never -O)
- PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 teams/team-a/runs/20260924-05/si20-depmap-check/check_depmap.py
  - About 30 s.
  - Expected: files 121, jobs 34, records 4854, leaves 7732624, 0 H/J/X/R failures.
  - Last line 'CHECK DEPMAP FAIL (2)'. Both failures are from the T heuristic only: the 5 wrap/brace associations and the kc_strong.py token, which is not in depmap.json. All were resolved by hand as correct.
- /opt/homebrew/bin/python3 teams/team-a/runs/20260924-05/si20-depmap-check/s2_wording_check.py
  - Expected: 'S2 WORDING CHECK PASS'.

DISCLOSURES
- I read nothing outside the worktree; in particular, not the tarball.
- I executed no producer, auditor, kernel or depmap_build code. I read some of it for information: the producer's tilt() sign convention and the author's tar code.
- I did not run depmap_build.py, because it would rewrite the author's depmap.json.
- I wrote only in my directory. My early REPORT.md stub was removed after the harness refused the full write.

REMAINING GAP
- Apply O1-O3 and resolve Q1.
- DEPMAP's own gaps stand: master acceptance of S2, integration of the premise and the union, the C14 residual, C13, G and Lean.
- SI20 remains CONDITIONAL and is not a bound for s_17.

## Verdicts

- **DEPMAP sec. 1: SI20 statement and quantifiers**: SOUND. The quote is verbatim from SI20_RELEASE.md; the sha256 prefix 29ef6003...7cb9 matches. I proved the m-range [1/128, 41422/100000] myself. The dependencies (C14-FOUND + Lemma S2 candidate + certificate premise) are consistent with RS sec. 6.
- **DEPMAP sec. 2: step map (ML labels, row types, audit citations) and job table**: SOUND. ML at f2ed548 has no \label. Lemma 1, Corollary 2, Lemma 3 (S1), Corollary 4, the tags (W+) and (D), the section 'Cores and tokens' and '(c),(e),(g)' all exist and say what the map uses them for. The CX, DV and OR anchors exist. Structural recount of the 34 jobs: 4854 records and 7,732,624 leaves. Row uses are ta 3,750,148, aa 816,240, ch 11,480, and so on, and the families match per job. Images equal their jobs. The master, KC NC6 and M9 citations were verified.
- **DEPMAP sec. 3a: sha256 of every listed file, pins, git blobs, cross identities**: SOUND. 121/121 records match in sha256 and bytes and equal their git blobs. All claimed pins are present. All 56 hex tokens in DEPMAP.md resolve to the named files; 5 wrap/brace cases were checked by hand, and kc_strong.py b34848de was recomputed. o20_verify equals the f2ed548 and 20260923-03 copies. The kernel copies equal ece1cd5. The historic copy-pin diffs are exactly the 5 disclosed files.
- **DEPMAP sec. 3b: release tar members, sha256 and size**: UNVERIFIED. The tarball lies outside the worktree, and my rules allow no read there. The release note gives only the sha and size, not a member list. Query Q1: DEPMAP says 609 members, but the named groups have 297 worktree files. Its group counts (32/51/52/24/7) are each one more than the worktree counts (31/50/51/23/6). Repair: The spawner should list the tar members (a tarfile histogram by directory) and reconcile them with the named groups in DEPMAP sec. 3.
- **DEPMAP sec. 4: rank-cut adapter not a dependency of SI20**: SOUND. I scanned the contents at 431e83c, 62e782b7 and c0389a65. rank_cut and s1_reduced occur only in the rejection guards: sk_verify.py:48, sk_controls.py:155-156 and 168, sa_union.py:59 and rc_check.py:124. There are no imports and no committed paths containing 'rank' in the SI20 directories. The teams/team-a files that name c14_rankcut are exactly the 8 listed files in 20260924-01, plus the two depmap scripts, which name it only as a scan string. The tar-path part rests on the git trees only (see 3b).
- **DEPMAP sec. 5: S2-wording proposals W1-W8**: REPAIRABLE. The facts were verified exactly. S2-NEEDED satisfies the 11 listed S1 pairs. It violates S1 on exactly 00:01 (-0.0106187), 02:03, 23:33 and 32:33 (-0.007875), 21:31 (-0.0073828) and 30:31 (-1.6e-17). It violates S2 at ta:1:12, and also at ta:0:10, ta:0:21 and ta:1:13. PT0101x0202 satisfies S1 on 91/91 pairs and S2 on 28/28. All quoted lines are accurate. Defects: O1, the W3 proposal claims that S1 on unlisted pairs 'closes' the tilt-point gap, but only the one witness point is shown to violate S1. O2, the high-risk location c14-orbit20-2/RESULT.json:2 (summary field, the same text as W4) is missing. O3, 'excludes it' in W2 is ambiguous. Repair: W3: '... S2 excludes the whole tilt-point relaxation (point certificate with ta:1:12). The witness point itself also violates S1 on six unlisted core pairs, so it does not show that S2 is needed once S1 is imposed on all pairs.' Add W4' = RESULT.json:2 with the W4 replacement. In W2, write 'also excludes this point'.
- **DEPMAP sec. 6: residual C14 list and inconsistencies I1-I8**: SOUND. r2_closure_prelim.json gives AD {4,111,120,138,185}, AC {4:10,138:15} and constant {12,20}, and BD exactly the 15 listed orbits. The kernelA-coupled REPORT gives si 30 and si 185 with 0 open. PLAN.md:36 was verified. The e4cc84d registry has C14-SI20-FULL deps ['C14-FOUND'] and the stale C14-O20-POINT gap. '(c),(e),(g)' vs '(a,b,c,d,e,g)' was confirmed, and 147/32 is present in all five SI20 reports.
- **DEPMAP sec. 7: negative control E1**: SOUND. E1 was recomputed exactly: 7 squares have tilt > 1/64 and 10 have tilt <= 1/64, so E1 lies outside the exactly-three class. No exclusion is claimed by the map or by this check.
