# SI20 dependency map for master integration (worker si20-depmap, Team A run 20260924-05)

- Task: A-20260923-007 revision 4 (queue revision 9, origin/main e4cc84d). Bounded, read-only consolidation.
  No new geometry, no repeated audit, no leaf replay. I authored none of the SI20 work.
- Object: release `team-a-si20-20260924` (tag, commit c0389a65), producer `20260923-04/c14-orbit20-2` and
  adversary `20260923-04/xaudit-c14-orbit20-2` (frozen at 431e83c), non-author kernel `20260924-04/si20-kernel-check`,
  closure audit `20260924-04/si20-closure-audit` and resolver `20260924-04/resolve/si20-closure-audit-f0` (62e782b7).
  Accepted reference: C14-FOUND, `f2ed548:research/master/h16-c14-review-20260923/MASTER_LEMMAS.tex`
  (sha256 6a0cf9e1...0765) with its frozen inputs C14X.md and DERIVATION.md.
- Status: DONE. Label COMPUTED_RIGOROUS for the file-identity facts (exact sha256 and git-blob comparisons by
  `depmap_build.py`). The map adds no mathematical claim. SI20 stays a CONDITIONAL candidate.
- Bounds: 461300/99853 < s_17 <= U is accepted (EXT461). OPT and G are open. E1 is untouched (section 7).
- Machine-readable: `depmap.json` (sha256 ad0cb687d27d58fad040d122c3287c3e0259099362e12b656f2e6bdae76f22cb):
  121 file records, 34 job rows, 19 step rows. Paths below are relative to `teams/team-a/runs/` unless they start
  with a commit.

## 1. SI20 statement, exactly as released (SI20_RELEASE.md, sha256 29ef6003...7cb9)

"no admissible packing of 17 closed unit squares in [0,L]^2 with L <= V = 11689/2500 has exactly three unsigned
tilts in (1/64, pi/4] with constant hole set in the orbit si 20 = {{(1,1),(2,2)},{(1,2),(2,1)}}."

Quantifiers and conventions, as fixed by the producer and audits:
- For all L <= V and all admissible packings. The squares are closed with pairwise disjoint interiors, and boundary
  contact is allowed. The packing is viewed in [0,V]^2.
- The class: exactly three tilts are > 1/64 (the T squares, with sign sigma in {+1,-1}). The fourteen A squares have
  tilt <= 1/64, and each has the centred open core of side s = 3937/4000.
- Generic phases a, b in (d,s) avoid core projection endpoints mod s. "Constant hole set" means the two missing token
  cells do not depend on the generic phases.
- Chords are open. The T tilt parameter is m = tan(t/2) in [1/128, 41422/100000], which contains every
  t in (1/64, pi/4].
- The release adds no restriction beyond "exactly three". In particular it has no t_max > 8.03 deg clause
  (resolver section 3: in scope of C14-FOUND).
- Dependencies (release): C14-FOUND (accepted) plus Lemma S2 (CANDIDATE), plus the computational premise that the
  4854 records are valid certificates for their own headers (checked by two non-author kernels). It is not a bound
  for s_17.

## 2. Step map (item 2)

About citing MASTER_LEMMAS.tex: the file has NO `\label` commands. Items are cited by printed number (one shared
counter: Lemma 1 "No token moves in both directions", Corollary 2 "Moving patterns", Lemma 3 "Near-axis
separation", Corollary 4 "Pair restriction"), by section heading, or by display tag ((S1), (W+), (D)).

Abbreviations:
- Documents: ML = MASTER_LEMMAS.tex; CX = f2ed548 C14X.md (sha256 9389db6e...3289); DV = f2ed548 coupled
  DERIVATION.md (a765c4f7...e424, byte-identical to si20-kernel-check/kernel/DERIVATION.md); OR = f2ed548
  ORBIT20.md (f90f4ae6...bf30).
- Kernels: P = producer kernel o20_verify.py (72f6a598...7bd); N = non-author kernel (xa_lib + kc_coupled +
  sk_strong); X = xaudit kernel (xk_core/xk_verify).
- Audits: XA2 = xaudit-c14-orbit20-2; KC = si20-kernel-check; CA = si20-closure-audit; RS = resolver f0;
  M = master REPORT at f2ed548; M9 = master progress-review-20260924 REPORT at e4cc84d.

| Step | Lemma used (status) | Certifying files | Row type in P / N / X | Audit verdicts |
|---|---|---|---|---|
| S0 cores, tokens, Fix | C14-FOUND: ML sec. "Cores and tokens" (l(eps)>s; token monotonicity; constant index iff p in [ks,ks+d]; constant K implies constant indices) | ML | W14/W+ core boxes (P: W14 boxes; N: xa_lib w14_bounds; X: own) | M accepted; RS item 1 |
| T1 typing: 9 cells {1,2,B}^2 x 2 signs, live J=[7937/8000,147339/40000] | C14-FOUND: CX sec. 1 W14 (W1, W2), sec. 2 Thm X14 + Typing lemma, sec. 3 (B1)-(B3); W2 is the ML Lemma 3 consequence. The H0 instance is SI20-internal arithmetic | CX; sa_struct.py | typed variable box (P, N, X) | XA2 1.4 SOUND; CA sec. 3 SOUND (90 kernel-box matches); RS items 2-3 |
| T2 direction packing => relaxation point | C14-FOUND: CX sec. 3 Proposition (direction); PROOF_SI20.txt sec. 2 | PROOF_SI20.txt e2c565cf...97f7 | - | XA2 1.5 SOUND |
| T3 S1 | C14-FOUND: ML Lemma 3, tag (S1) | ML | `aa` (pair jobs only; 816,240 uses) | M; XA2 1.2; KC sec. 2; RS item 9 |
| T4 S2 | **CANDIDATE**: OR sec. 3 "Lemma S2"; S2_REDERIVATION.txt (1f9ce8a9...1126); DERIVATION_STRONG.md (c0673c4f...fdb3) | same | `ta`, 12 options (3,750,148 uses; all 14 singles and the _ta/_tb pair jobs) | XA2 1.1 SOUND; KC sec. 2 PROVED; CA sec. 2 SOUND; M9 read it, NOT accepted; M's kernel review covers every family except S2/ta ("not used for the accepted point result") |
| T5 W+ | C14-FOUND: ML tag (W+) (constant holes) | ML | `wl` in `strong` of all 34 jobs (box tightening, not counted as rows); load-bearing: 12/44 S_0102_p records fail without it (KC NC6) | M; XA2 1.4; KC sec. 2; RS item 10 |
| T6 poke np/p/lo/hi | C14-FOUND: CX sec. 3 (P); M strict-poke paragraph | CX | `pk:np,p,lo,hi` | M; XA2 1.3; RS item 4 |
| T7 linked windows | C14-FOUND: DV sec. 4 Lemma LW | DV | `pk:lc,hc` (pair jobs; 24,752 each) | M; XA2 1.3; RS item 5 |
| T8 T-T separation | C14-FOUND: CX sec. 3 (TT) | CX | `tt` (pair jobs) | M; RS item 6 |
| T9 T vs core, coupled | C14-FOUND: CX sec. 3 (TC) coupled mode; DV sec. 3 | CX, DV | `tc` (all jobs) | M; XA2 1.3; RS item 7 |
| T10 W2 chain | C14-FOUND: DV sec. 2 (= ML Lemma 3 consequence) | DV | `ch` (pair jobs except pm_tb; 11,480) | M; XA2 1.3; RS item 8 |
| T11 enclosures, Farkas/branch/split logic | C14-FOUND: CX sec. 3 Enclosures/Certificates; M kernel paragraph | P bytes = f2ed548 frozen copy | all | M (all families but ta); RS items 11-12 |
| T12 renamings D, H, DH, DS, HDS | SI20-internal; every image verified from scratch under its own header | o20_symm.py, final_rename.sh, certs_derived/ | (P, N, X all verify images) | XA2 sec. 3; CA sec. 4 SOUND |
| T13 label exchange (same type) | SI20-internal | PROOF_SI20.txt sec. 3 | cover step only | XA2 1.6; KC sec. 4 PROVED; CA sec. 4 |
| T14 domain union (closed boxes cover the closed domain) | SI20-internal | cover_replay.json; CLOSURE.json; xk_cover.json; sa_union.json | o20_verify.covered / sk_closure / xk_cover / sa_union | XA2 sec. 3; KC sec. 4; CA sec. 5 SOUND |
| T15 14 single types | sub-claim SINGLES (candidate) | jobs S_* and images (table below) | tc, ta, pk + wl box | XA2; KC; CA |
| T16 6 same-cell pair types | sub-claim TILE2 (candidate) | jobs H1H1_* and images | tt, tc, ta, aa, pk, ch + wl | XA2; KC; CA |
| T17 pigeonhole over 1140 multisets | SI20-internal | closure20.py -> closure_replay.json; sk_closure -> CLOSURE.json; sa_closure.json | - | XA2; KC; CA sec. 6 SOUND; M9 rechecked 1140 |
| T18 transfer H1 -> H0 (x -> V-x) | SI20-internal | REPORT.txt sec. 2, last paragraph | - | XA2 1.6; CA sec. 4; RS R3 |

Not used by SI20: ML Lemma 1 and Corollary 2 (moving patterns); ML (D) / reduced S1 (no `s1_reduced` header, no
`ad` disjunction); ML Corollary 4 (H16-R3 rank cut); CX sec. 4 (F-domains); H16-R3, CM9, WP147, F15, RC1, RP3/RP4,
MP6/MP7, C13-TOK, RD-EXT and the const-0 certificates.

Jobs. Each computed job is listed with its checked images; every image has the same record and leaf count. Hashes
are the first 12 hex digits of the .jsonl.gz file. The 34 certificate files and 34 headers are all in depmap.json.

| Job (images) | Type(s) closed | strong | rec | leaves | row families | cert sha256 |
|---|---|---|---|---|---|---|
| S_0102_p (D, H, DH) | 0102+ (0201-, 0201+, 0102-) | wl,aa,ta | 44 | 1,535 | tc, ta, pk | 75bc44f9c4f8 |
| S_010B_p (D, H, DH) | 010B+ (0B01-, 020B+, 0B02-) | wl,aa,ta | 55 | 1,334 | tc, ta | 57b5fe28181c |
| S_010B_m (D, H, DH) | 010B- (0B01+, 020B-, 0B02+) | wl,aa,ta | 50 | 1,587 | tc, ta, pk | 5cbf6432b9db |
| S_0B0B_p (D) | 0B0B+ (0B0B-) | wl,aa,ta | 39 | 906 | tc, ta | 77538f7fe235 |
| H1H1_pp (D, H, DH) | (0101+)^2 with swap ((0101-)^2, (0202+)^2, (0202-)^2) | wl,aa | 192 | 181,688 | tt,tc,aa,pk,ch | 1b658bcf66ea |
| H1H1_pp_ta (D, H, DH) | same pair types | wl,aa,ta | 309 | 932,458 | tt,tc,aa,ta,pk,ch | 0618be37b981 |
| H1H1_pm (DS, H, HDS) | (0101+,0101-) (H, HDS: (0202+,0202-)) | wl,aa | 93 | 72,528 | tt,tc,aa,pk,ch | 588296e63f37 |
| H1H1_pm_ta (DS, H, HDS) | same | wl,aa,ta | 425 | 576,783 | tt,tc,aa,ta,pk,ch | 503a5e2e7c05 |
| H1H1_pm_tb (DS, H, HDS) | same | wl,aa,ta | 26 | 164,790 | tt,tc,aa,ta,pk | 8511961ea508 |

Totals: 34 jobs, 4854 records, 7,732,624 exact leaves. N: PASS 4854/4854 (VERDICTS.json; its per-job file hashes
equal the recomputed ones). P: replay summaries (verifier 72f6a598) ok for all 34 jobs with equal hashes, record and
leaf counts. X: all 34 jobs pass (XA2 sec. 2).

## 3. Kernel, union and closure files (item 3; sha256 recomputed by depmap_build.py)

All worktree files below equal their git blobs at the stated commit (431e83c or 62e782b7) and equal their pins in
INPUTS_SHA256.txt, CODE_SHA256.txt, kernel/KERNEL_SHA256.txt, MANIFEST_SHA256.txt and audited_inputs_sha256.txt.
depmap.json lists which pins apply to which file; there are 0 mismatches.

Cross-lineage identities (all true):
- P = f2ed548 frozen `inputs/c14/orbit20/o20_verify.py` = `20260923-03/c14-orbit20/o20_verify.py`.
- N's kernel/{xa_lib.py, kc_coupled.py, kc_strong.py, DERIVATION.md, DERIVATION_STRONG.md} = ece1cd5
  `20260923-03/c14r2-kernelA-coupled/*`.

| Kernel | Module (executed) | sha256 |
|---|---|---|
| P | c14-orbit20-2/o20_verify.py | 72f6a5986e5edd24e6f2cc4ebb140b30c21d511d6042c92e15831608a607b7bd |
| P | c14-orbit20-2/verify_jobs.py (imports o20_verify by name) | a400381596b9529e8ce6eafcd23e084b09d2fdd4a43babe9c0444343fd20a5df |
| P | c14-orbit20-2/cover_union.py (imports o20_verify by name) | 37f89e2e11d82a73dd0cb1ef68a3f133a90de448fb8f16ecd76298b870c58ac9 |
| P | c14-orbit20-2/closure20.py (stdlib only) | f15979ed8352e63b251283727fd13ef977d1889004fa78ec5e9e225c3d518cfd |
| P | c14-orbit20-2/o20_symm.py, final_rename.sh (image generation) | c3125af64bc17ee3...6f16, ffa36f4a087e65dd...2e38 |
| N | si20-kernel-check/kernel/xa_lib.py | 310460499e07bb528a489c9d316baf0ed386f41ee768a04204149e64f8e57f9b |
| N | si20-kernel-check/kernel/kc_coupled.py | 7d1d146aad8ef404e073ca4d19b006e17280f65bfaaf90235fcdc42f050ad112 |
| N | si20-kernel-check/sk_strong.py (own wl/aa/ta) | bf870c8c082f1f1a5f2922d5e4fdc1c29a858a7e0555294806505ed473ba20fe |
| N | si20-kernel-check/sk_verify.py | f277572b8f1656da5f8431952d8296d50f72167387606135f3af9c4e487b56dd |
| N | si20-kernel-check/sk_closure.py | 47b9694b255fe828009e8966ea325489cea00bfe0be90b7260885463725e6826 |
| X | xaudit-c14-orbit20-2/xk_core.py, xk_verify.py | bc6e1abd8b621472...1a3a, c3f73643dbce4a3a...a394 |
| X | xaudit-c14-orbit20-2/xk_cover.py, xk_symm.py | c8832cfd2b80e580...35e1, a52f90aef4476787...a430 |
| CA | sa_union.py, sa_closure.py, sa_s2.py, sa_struct.py, sa_symm.py | fa29d833..., a2edd854..., d896f784..., e2f542ef..., b5b34040... |

N's kc_strong.py (b34848de...) is reference only and is NOT executed by sk_verify/sk_closure.

Union and closure outputs:

| File | Content | sha256 |
|---|---|---|
| c14-orbit20-2/out/replay_main.json, replay_derived.json, replay_derived2.json | P verify summaries (34 jobs) | ad793225..., e9dbe613..., 43cc7b63... |
| c14-orbit20-2/out/cover_replay.json | P union: 20 types COMPLETE | 7cfa8d6603616bcee3069d2f477db1d0481a3e6be91b6d8772bec8f8545f142d |
| c14-orbit20-2/out/closure_replay.json | P closure: 0 of 1140 open | ab8c1c89af8a43d083a4e37778c9e6fe7826429503c01b094036aa70a044a50e |
| c14-orbit20-2/out/closure.json | first-run closure, cited by claim_si20.json; same content up to job-list order, 0 open | 0b86c65ad6d873f5deb1b876ab8ee0db41922af9e5942de903b31ac01df3e9e1 |
| si20-kernel-check/VERDICTS.json | N per-record verdicts | 945584988e2f29e425d9f5eb0233f09513617c27bff84414502a69b76a183c96 |
| si20-kernel-check/CLOSURE.json | N union + closure: 14 + 6 closed, 0 of 1140 open | 3fd691aa751da4d4948bd731147c91491d2c9f79967b6d2976a10ad5dde93138 |
| si20-kernel-check/out/verdicts_shard{0,1}.jsonl.gz | N raw verdicts | 199e88d5..., a1ac2b26... |
| xaudit-c14-orbit20-2/out/xk_replay_{A,B}.json, xk_cover.json | X replay, union, closure | 610f6226..., 51071029..., a607b96b... |
| si20-closure-audit/out/sa_union.json, sa_closure.json | CA union, closure | f93dc817..., e2889545... |

Release asset `team-a-si20-closure-20260924.tar.gz`:
- sha256 0652e0f6ff7512cace939dcab288549be9f27628512eccb7654d5729236593cf and 20,134,141 bytes, both equal to the
  release note. It has 609 regular-file members.
- I read the local copy in this session's scratchpad (`.../scratchpad/release/`) with `tarfile`. I did not upload it.
- Every worktree file in depmap.json except SI20_RELEASE.md is a member with identical bytes (tar_unequal = []).
  SI20_RELEASE.md is not a member, as expected: it is the tagged file.
- Member groups: `20260923-04/c14-orbit20-2/` (all files: certs_tile 32, certs_derived 51, out 52, c14x 24, the
  verifier modules), `20260923-04/xaudit-c14-orbit20-2/`, `20260924-04/si20-kernel-check/` (kernel/ 7),
  `20260924-04/si20-closure-audit/`, `20260924-04/resolve/si20-closure-audit-f0/`, and
  `20260923-03/c14r2-kernelA-coupled/{xa_lib.py, kc_coupled.py, DERIVATION_STRONG.md}`.
- Not in the tar, but frozen at master f2ed548: MASTER_LEMMAS.tex, C14X.md, ORBIT20.md and DERIVATION.md (the last
  is byte-equal to the tar's kernel/DERIVATION.md).

## 4. Rank-cut adapter: NOT a dependency of SI20 (item 4)

- The words `c14_rankcut` and `rankcut_s1red` occur in none of the executed modules of P, N, X, CA or RS
  (depmap_build.py scan).
- No tar member has "rankcut" in its path.
- In the SI20 directories `rank_cut`/`s1_reduced` occur only as rejection guards: sk_verify.py:48 (raises
  UNSUPPORTED), sk_controls.py:155 (control NC9c), sa_union.py:59 (rejects), rc_check.py:124 (asserts absence).
- No header has these fields and no record has rk/rkclip (KC sec. 1, CA sec. 5, RS C3).
- The only files in teams/team-a that import or contain the adapter are outside SI20:
  `20260924-01/c14-rev5-lemmas/{c14_rankcut_s1red.py, test_c14_rankcut_s1red.py, build_demo_tiles.py,
  exact_point_check.py}`, `20260924-01/resolve/adversary-rks1-f1/{c14_rankcut_s1red_repaired.py, test_repair.py}`,
  `20260924-01/adversary-rks1/{adv_mutations.py, adv_cover_diff.py}`.
- The low-low corner [1/128, r]^2 is covered by ordinary certified boxes (CA sec. 5).

## 5. S2-demonstration wording (item 5)

The issue:
- The S2-NEEDED point ((0101-,0102-), m = (2/5,2/5)) is an exact point only of the relaxation with wl and S1 on the
  11 listed diagonal pairs.
- It VIOLATES S1 on unlisted core pairs: 00:01 by 0.010619; 02:03, 23:33 and 32:33 by 0.00787; 21:31 by 0.00738;
  30:31 by 1.6e-17 (XA2 sec. 4, KC F1).
- Any wording that calls it a point of "the relaxation without S2" can be read as "the witness survives every S1
  row", which is false.
- I propose the replacements below. The frozen files are NOT edited; the proposals are for consolidated or master
  documents.

| # | Location (line) | Current text | Risk | Proposed wording |
|---|---|---|---|---|
| W1 | c14-orbit20-2/RESULT.json:103 | "Exact point of the relaxation without S2 ... S2 is the decisive strengthening for the non-hole cells." | high | "Exact point of the wl + aa(11 listed pairs) relaxation at m=(2/5,2/5). It is excluded by S2 (ta:1:12) and also by S1 on unlisted pairs (00:01, 02:03, 21:31, 23:33, 32:33, 30:31). The necessity of S2 is not established." (XA2 A1) |
| W2 | c14-orbit20-2/REPORT.txt:147 | "without S2 the cross pair (0101-,0102-) has an exact relaxation point." | high | "with wl and S1 on the 11 listed pairs only (no S2, no S1 on other pairs), the cross pair (0101-,0102-) has an exact relaxation point; S1 on unlisted pairs also excludes it" |
| W3 | c14-orbit20-2/REPORT.txt:85-87 | "against the core of side s alone (rows tc) the relaxation keeps a gap (exact point S2-NEEDED)" | high | "... the wl + aa(11) relaxation keeps a gap at that tilt point (S2-NEEDED); S2 closes it, and so does S1 on unlisted core pairs" |
| W4 | c14-orbit20-2/RESULT.md:35 | "an exact point of the wl+aa relaxation without S2" | high ("aa" unqualified) | "an exact point of the wl + aa(11 listed pairs) relaxation (S1 on other pairs fails at it)" |
| W5 | c14-orbit20-2/REPORT.txt:128 | "exact relaxation points PT0101x0202 and S2-NEEDED" | medium | "PT0101x0202 (satisfies S1 on all 91 pairs and S2 on all 28 T-core pairs) and S2-NEEDED (a point of wl + aa(11) only)" |
| W6 | c14-orbit20-2/REPORT.txt:31; RESULT.md:130; RESULT.json:52 | "exact point of the wl + aa(11) relaxation WITHOUT S2 ..." | low (qualified) | append "; it also violates S1 on six unlisted core pairs" |
| W7 | c14-orbit20-2/out/REPORT_interim_backup.txt:34-37 | "with only the core of side s (tc rows) the relaxation keeps a gap. Example ... wl + aa(11)" | low (its line 18 already states the S1 violations) | as W3 |
| W8 | resolve/si20-closure-audit-f0/REPORT.txt sec. 2 C8 | "S2 is load-bearing for all 20 closed types, and SI20 is genuinely conditional on S2" | low (about the certificate set, not a witness) | "the delivered certificate collection needs S2: the 1644 non-ta records close no type" |

- The master-side copy `e4cc84d:research/master/update-review-20260924/inputs/a-wip/si20-report.txt` repeats W2,
  W3, W5 and W6 (its lines 140, 85-87, 121 and 31).
- Correctly qualified already (no change): XA2 sec. 4 and A1; KC sec. 5 and F1 ("POINT of my wl + aa(11 listed
  pairs) relaxation without ta"); CA F3; the release note (no S2-NEEDED text).
- The opposite claim is TRUE for PT0101x0202: it satisfies S1 on all 91 core pairs and S2 on all 28 T-core pairs
  (XA2 A2; KC sec. 5). CA sec. 6 says it is superseded as the non-premise argument by nine actual 16-square
  configurations.

## 6. Residual C14 list after SI20 (item 6)

The release (and PLAN.md of this run) states: "si 12, si 111/120 (partial) and the moving orbits {30,138}, {4,136}
remain open."

I flag the following inconsistencies. None affects SI20 itself.

- I1. The release list is written per shard, not per orbit: {30,138} is shard mov-a and {4,136} is shard mov-d. The
  kernel-A evidence gives:
  - si 30: 0 open (c14r2-kernelA-coupled REPORT sec. 3);
  - si 136: closed under kernel A, both decoupled (AD) and coupled (AC), in the round-2 prelim
    (`20260923-03/c14r2-merge/r2_closure_prelim.json`, IN PROGRESS, no closure claimed).

  So the list over-lists (conservatively) under kernel A.
- I2. The list does not name its criterion. The candidate lists disagree:
  - Kernel A coupled (AC prelim): moving open {4:10, 138:15}; constant open {12, 20} (before SI20).
  - Kernel A decoupled (AD): moving open {4, 111, 120, 138, 185}. This matches "111/120 partial".
  - Kernel B and the two-kernel list (BD/BC; coverage-map-v3 COVERAGE_A3.md sec. 3; master's "175/190 moving"): 15 moving orbits
    open: 4, 8, 30, 111, 112, 120, 123, 136, 138, 155, 166, 168, 182, 185, 186.
- I3. si 185 is omitted from the release. It closes only with coupled mcpairs, which c14r2-kernelA-coupled verified
  (0 open). Master integration of the coupled moving certificates is pending.
- I4. The mov-coupled orbits {8, 112, 123, 155, 186} were listed open in run 20260923-04 PLAN.md:36 and are
  omitted from the release without a stated closure. Under AD/AC they are closed; under kernel B they are open.
- I5. Master registry (e4cc84d):
  - C14-SI20-FULL.dependencies = ["C14-FOUND"] omits Lemma S2 (CANDIDATE) and the computational premise. Proposed:
    add "S2 (candidate; load-bearing, ta rows)" and "certificate premise (4854 records; P and N kernel PASS)".
  - C14-O20-POINT.remaining_gap still lists "si20 closure". This becomes stale when SI20 is integrated.
- I6. ML says it proves parts "(c), (e), (g)" of C14-TOK. The registry and M say (a,b,c,d,e,g), and the release says
  "(a-e, g)". SI20 needs only Fix and its prerequisites (RS item 1): cosmetic.
- I7. The producer, XA2, KC, CA and RS quote the superseded interval "147/32 <= s_17 <= U". In consolidated text it
  should read "461300/99853 < s_17 <= U (EXT461 accepted)". This is wording only.
- I8. The stale candidate labels in claim_si20.json, claim_singles.json and claim_tile2.json
  (C14-TOK/coupled rows/W+/S1 as candidates; "C14X sections 1-4") are repaired by RS sec. 6 (exact replacement
  text). They still need applying in the consolidated registry.

Proposed exact residual statement for master: "After SI20, C14 constant orbits open: si 12. C14 moving orbits open:
per kernel A coupled {4, 138}; per the two-kernel criterion 15 orbits (list in I2). The round-2 merge
(c14r2-merge, in progress) fixes the final list." I do not decide which criterion master adopts.

## 7. Negative control, reproduction and disclosures

- E1 (U < V, an actual packing) has 7 unsigned tilts > 1/64 (XA2 sec. 5, KC C, CA sec. 9, RS sec. 7). It lies outside
  the exactly-three class, and nothing here excludes it. I made no exclusion claim.
- Replay, from the worktree root, about 1 s, never `-O`:
  `/opt/homebrew/bin/python3 teams/team-a/runs/20260924-05/si20-depmap/depmap_build.py <local copy of team-a-si20-closure-20260924.tar.gz>`
  - Expected last line: `DEPMAP BUILD PASS`. It regenerates depmap.json byte-identically (sha256 ad0cb687...22cb).
  - Without the tarball argument, the tar fields are null, and the file hash differs.
  - The script uses git read-only (show, ls-tree).
- Disclosures:
  - I read the SI20 release tarball in the session scratchpad; nothing else outside the worktree.
  - I executed no producer, auditor or kernel code.
  - I wrote only in this directory. No __pycache__ was created (PYTHONDONTWRITEBYTECODE=1).
  - `COPIED_FROM_c14-orbit20_SHA256.txt` records the e07cb9d originals. H1H1_pp/pm.jsonl.gz (appended records;
    exact prefix per XA2) and c14x/o20_bnb.py, o20_strong.py, o20_tile.py (producer-only search code, disclosed in
    CHANGES.txt) differ from it, as expected.

## 8. Remaining gap

The map closes the bookkeeping only. What is left:
- Master acceptance of Lemma S2 (the delivered certificates need it for all 20 closed types: RS C8).
- Master integration of the certificate premise and the union.
- Application of the wording fixes (W1-W8, I5-I8).
- The C14 residual (section 6), C13, larger-angle domains, G and the Lean objective.

SI20 remains CONDITIONAL; it is not a bound for s_17.

---

## Addendum (spawner, after the non-author check `../si20-depmap-check/`)

The check found every section SOUND except 3b (UNVERIFIED: the tarball lies outside the checker's readable area)
and 5 (REPAIRABLE wording). Both are settled here.

**3b, release tar reconciled (spawner, from the local asset, sha256 0652e0f6...93cf, equal to the release note).**
The archive has 624 members: 609 regular files and 15 directories.
- **297 content files.** Every one is byte-identical to the worktree file at the same path.
- **312 macOS AppleDouble metadata members** (`._*`, 50,856 bytes in total), written by macOS bsdtar from
  extended attributes. They are metadata, not evidence.

This resolves Q1: the DEPMAP figure of 609 counts all regular files, and each group count is one higher than the
worktree count because it includes the directory's own `._` entry. Consumers should ignore `._*`, or extract with
`--exclude='._*'`. The immutable asset is not replaced. Future Team A tarballs are built with `COPYFILE_DISABLE=1`
or with Python `tarfile`.

**Section 5, S2 wording, applying the check's repairs O1-O3.**
- **W3 now reads:** "... S2 excludes the whole tilt-point relaxation (point certificate with ta:1:12). The witness
  point itself also violates S1 on six unlisted core pairs, so it does not show that S2 is needed once S1 is
  imposed on all pairs."
- **W4′ added:** `c14-orbit20-2/RESULT.json:2` (summary field). It has the same text as W4 and gets the same
  replacement.
- **W2:** "excludes it" becomes "also excludes this point".

The checker verified the exact facts:
- S2-NEEDED satisfies the 11 listed S1 pairs.
- It violates S1 on 00:01 (-0.0106187), on 02:03, 23:33 and 32:33 (-0.007875), on 21:31 (-0.0073828) and on 30:31
  (-1.6e-17).
- It violates S2 at ta:1:12, ta:0:10, ta:0:21 and ta:1:13.
- PT0101x0202 satisfies S1 on 91/91 pairs and S2 on 28/28.

Frozen files stay unedited. These are the proposed corrections for master integration.
