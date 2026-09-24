<!-- Materialized by the Team A spawner from the worker's structured final output (wf_c863bfae-48e). -->

# Result — si20-kernel-check (non-author kernel)

- records: 4854 total, 4854 pass, 0 fail, 0 unsupported

## Closure recomputed

Recomputed from my kernel's verdicts only: 14 closed single types (0102+-, 0201+-, 010B+-, 0B01+-, 020B+-, 0B02+-, 0B0B+-) and 6 closed pair types ((0101+,0101+), (0101+,0101-), (0101-,0101-), (0202+,0202+), (0202+,0202-), (0202-,0202-)). Each is covered exactly over [1/128, 41422/100000]^N. Of the 1140 multisets of three (cell, sign) types, 0 are open; CLOSURE.json gives the reason each one is excluded. The pp and mm pairs close only with the swap of two same-type squares (proved in the report). The (+,-) pairs close only through their DS images, which my kernel checks directly under their own headers.

## Summary

My kernel checked all 4854 records of the SI20 collection. The object is c14-orbit20-2 at commit 431e83c (34 jobs, 68 files, bytes pinned). The kernel is a byte-identical copy of c14r2-kernelA-coupled from ece1cd5 (xa_lib.py and kc_coupled.py). I added my own implementation of the wl, aa and ta rows of DERIVATION_STRONG.md (sk_strong.py). I re-derived all three rows first and found no objection.

Results:
- **Records:** 4854 PASS, 0 FAIL, 0 UNSUPPORTED. That is 7,732,624 exact leaves, with 0 empty-box leaves. The minimum normalised margin is 1.331e-7.
- **Match with earlier replays:** every job has exactly the producer's record and leaf counts. The row-family totals equal those of the xaudit's separate kernel.
- **Rank cut and reduced S1:** the collection does not use them. There are no rk or rkclip records, no 'ad' disjunctions, and no rank_cut or s1_reduced headers. So the rank-cut module and its G4 repairs are not needed; my kernel reports them as UNSUPPORTED.
- **Closure,** recomputed only from my verdicts:
  - 14 single types are closed.
  - 6 same-cell pair types are closed.
  - 0 of the 1140 multisets are open. CLOSURE.json lists why each one is excluded.
- **What the closure relies on:**
  - The pp and mm pairs need the swap of two same-type squares (proved in the report).
  - The (+,-) pairs close only through their DS images, which my kernel checks directly under their own headers.
  - Without the wl rows, 12 of the 44 S_0102_p records fail.

Controls all pass:
- Tampered records and headers are rejected.
- Exact contact tests pass, and too-strong versions of S1 and S2 are caught.
- E1 has 7 tilts above 1/64, so it lies outside C14.
- My S1 and S2 rows hold on the actual exact E1 packing at V.
- The producer's two exact relaxation points behave as expected.
- My rows agree exactly with kc_strong.py's on 104,160 compared rows. This comparison is for information only.

One side finding: the producer's S2-NEEDED point is already excluded by S1 on core pairs outside its 11 listed pairs (aa:00:01 is violated by 0.0106). This supports the xaudit's wording objection A1. It does not affect SI20.

This is an arithmetic check, not an analytic audit. SI20 remains CONDITIONAL on C14-TOK (e),(g), C14X, the coupled rows, W+, S1 and S2. I did not re-audit kernel A or the coupled rows.

## Report

# si20-kernel-check: non-author coupled KERNEL check of the complete SI20 certificate collection (A-20260923-007 r3)
(The harness refused a REPORT.md write; this REPORT.txt is the report.)

- Claim ID / family: TEAM-A-R04-SI20KERNEL (claim.json); family A-14 (typed coupled relaxation R14 ^ X14 + W+ + S1 + S2,
  constant orbit si 20).
- Worker: si20-kernel-check, Team A run 20260924-04 (queue revision 8, 8aa475b). I authored neither the SI20 producer
  (c14-orbit20-2), its verifier (o20_verify.py, c14-orbit20), nor the kernel I copied (c14r2-kernelA-coupled).
- Object (immutable): teams/team-a/runs/20260923-04/c14-orbit20-2/ at commit 431e83c. 34 jobs (9 computed + 25
  renamed images), 4854 records. All 68 header/certificate files are byte-identical to 431e83c (INPUTS_SHA256.txt).
- Kernel (immutable copy): teams/team-a/runs/20260923-03/c14r2-kernelA-coupled/ at commit ece1cd5, copied into
  kernel/ (kernel/KERNEL_SHA256.txt), extended by my own sk_strong.py.
- Status: DONE. Label: COMPUTED_RIGOROUS for the certificate checks and the closure recomputation (exact Fractions).
  The geometric SI20 statement they support stays CONDITIONAL (dependencies below).
- Domain: admissible packings of 17 closed unit squares with pairwise disjoint interiors in [0,L]^2, L <= V =
  11689/2500, viewed in [0,V]^2. Boundary contact is allowed, chords are open, and generic phases are as in FOURTEEN.
  Class C14^c({(1,1),(2,2)}): exactly three unsigned tilts in (1/64, pi/4] (T squares); the other fourteen tilts are
  <= 1/64 (A squares); the hole set {(1,1),(2,2)} is constant. Tilt parameter m = tan(t/2) in
  [1/128, 41422/100000] (this contains every t in (1/64, pi/4]); both orientation signs.
- Statement checked (items 1-3 of BRIEF.md):
  1. My kernel accepts every one of the 4854 records: 4854 PASS, 0 FAIL, 0 UNSUPPORTED, 7,732,624 exact leaves,
     0 empty-box leaves.
  2. From these verified records alone, the following are CLOSED over the whole tilt domain:
     - the 14 single types 0102+-, 0201+-, 010B+-, 0B01+-, 020B+-, 0B02+-, 0B0B+-;
     - the 6 pair types (0101+,0101+), (0101+,0101-), (0101-,0101-), (0202+,0202+), (0202+,0202-), (0202-,0202-).
  3. Every one of the 1140 multisets of three (cell, sign) types contains a closed single or a closed pair:
     0 open (CLOSURE.json lists the witness for each multiset).
- Dependencies (named; none new):
  - TEAM-A-R02-C14-TOK (e),(g) (candidate: Fix bounds);
  - C14X.md sections 1-4 (candidate: typing B1-B3, labels, pk/tt/tc rows), as implemented by kernel A (xa_lib.py,
    audited by xaudit-c14-struct-decide);
  - the coupled rows ch, tc (coupled) and pk:lc/hc (DERIVATION.md of c14r2-kernelA-coupled; candidate);
  - Lemmas W+ (uses Fix), S1 and S2 (DERIVATION_STRONG.md; re-derived by me in section 2);
  - label exchange for equal-type pairs (proved in section 4).
  NOT used: WP147, CM9, F15, RC1, RP3/RP4, MP6/MP7, C13-TOK, RD-EXT, H16-R3, the rank cut, reduced S1, the const-0
  certificates, and any producer code. Nothing here proves G, changes 147/32 <= s_17 <= U, or touches E1.

## 1. Kernel copy and my extension (item 1)

Copied and used, all byte-identical to ece1cd5 (git show ece1cd5:<path>; cmp against the worktree is identical):
- kernel/xa_lib.py 310460499e07...: kernel A (typing, W14 bounds, tilt enclosures, pk/tt rows, Farkas test);
- kernel/kc_coupled.py 7d1d146aad8e...: coupled rows ch / tc / pk:lc,hc, and the tree checker check_tree_c.
Copied for reference only: kernel/kc_strong.py b34848def1aa..., DERIVATION.md, DERIVATION_STRONG.md.

Mine: sk_strong.py (sha256 bf870c8c082f...), a separate implementation of the three strengthening devices of
DERIVATION_STRONG.md, as a subclass of the copied coupled instance:
- wl (Lemma W+): my own one-pass longest-path computation per line on top of kernel A's W14 corner bounds.
  - Walls: x_{c_i} >= i and x_{c_i} + s <= V - (n-1-i).
  - Pairwise: x_{c_j} - x_{c_i} >= s + (j-i-1).
  - W2 chain: x_{c_{i+1}} - x_{c_i} >= sigma0.
  All constraints point from lower to higher index, so one forward pass (lower bounds) and one backward pass (upper
  bounds) reach the exact fixpoint. Only the core boxes change. X4, Y4, the live components, the T boxes and the
  poke ends stay W14, as derived.
- aa (Lemma S1): the 8 options A*D_pr + B*D_oth/64 >= 1 with D = C_b - C_a, built by a generic centred ">=" helper.
- ta (Lemma S2):
  - K = (1+W)/2 with W = w_lo(1 - eps^2/2) - |c-a|_hi * eps, where eps = 1/64. Here w_lo = kernel A's lower
    enclosure of w, and |c-a|_hi is taken from the interval enclosure [c_lo - a_hi, c_hi - a_lo].
  - 4 T-normal options +-u.(C-z) >= K and +-v.(C-z) >= K. Each coordinate group is enclosed by ONE interval
    product, because the same true normal multiplies the whole difference.
  - 8 axis options with right-hand side K.
- Devices outside this kernel return UNSUPPORTED: 'ad' disjunctions, rk/rkclip records, and rank_cut/s1_reduced
  headers.
Disclosure: I read kc_strong.py (same derivation, other author) but did not import it; it is used only in
sk_rowcmp.py for comparison. I read the producer's REPORT/RESULT files, the certificate headers and record format,
the two exact point files and the replay summaries (for comparison of counts only). I never read, imported or ran
o20_verify.py, c14x/ or the o20_*.py code.

Rank cut and reduced S1 (brief item 1): the collection does NOT use them. The evidence:
- 0 records with 'rk' or 'rkclip' (every record has exactly the keys {box, tree});
- 0 'ad' disjunctions;
- no 'rank_cut' or 's1_reduced' header field.
So the module of c14-rev5-lemmas and the G4-1..G4-3 repairs of resolve/adversary-rks1-f1 are not needed and are not
integrated. My kernel rejects these devices as UNSUPPORTED (negative controls NC9a-c).

## 2. Re-derivation of DERIVATION_STRONG.md (PROVED; my own check before implementing)

- S1. Two A squares have disjoint interiors, so by SAT some edge normal n of one of them (the owner) satisfies
  |n.D| >= 1/2 + h_oth(n) >= 1/2 + 1/2. The inequality h_oth(n) >= 1/2 holds because |x|+|y| >= (x^2+y^2)^(1/2).
  For the owner's normals, n = +-(cos psi, sin psi) or +-(-sin psi, cos psi) with |sin psi| <= |psi| <= 1/64. Hence
  |D_x| + |D_y|/64 >= 1 or |D_y| + |D_x|/64 >= 1, and a sign choice gives the 8 rows. The core centre is the A
  centre (DERIVATION.md s0: the core is centred and axis-parallel, of side s), so the core-centre variables are
  the right ones.
- S2.
  - Relative angle: w~(sigma t - tau) = w~(t - tau') with tau' = sigma*tau, because w~ is even and pi/2-periodic.
  - w~(alpha) >= cos(alpha) + sin(alpha) holds for EVERY alpha. So the range condition on alpha in the derivation is
    correct but not needed (I agree with xaudit-c14-orbit20-2).
  - cos(alpha) + sin(alpha) = (c+a) cos tau' + (a-c) sin tau' >= w_lo(1 - eps^2/2) - |c-a|_hi * eps = W.
  - SAT then gives |n.D| >= 1/2 + w~/2 >= K. For a T normal this gives the 4 options. For an A normal,
    |n.D| <= |D_x| + |D_y|/64 (or transposed) gives the 8 axis options.
- W+.
  - Fix gives ks <= p_kl <= ks + d. So a line x = x0 with x0 in (ks + d, (k+1)s), a nonempty band because s > d,
    crosses every open core of column k.
  - Each A chord is open, has length >= 1 (FOURTEEN Lemma core: |xi| < s/2 <= (cos psi - |sin psi|)/2), and
    contains the core chord.
  - The chords are pairwise disjoint and lie in (0,V). They are ordered like the cores, because disjoint open
    squares on a common line have disjoint y-ranges.
  - Counting unit chords gives q >= b, q + s <= V - a and q' - q >= s + n. Rows are the same with y = y0.
- Use with coupled rows. Every row needs only VALID bounds on the core positions. This covers the ch hypotheses on
  the tightened boxes and the covering sets of Lemma LW from the tightened P^+-. X4/Y4 from W14 are still
  guaranteed (a smaller valid set).
No objection to DERIVATION_STRONG.md. Kernel A and the coupled rows (DERIVATION.md) are inherited. They were audited
by xaudit-c14-struct-decide and re-derived in xaudit-c14-orbit20 s1.3 and xaudit-c14-orbit20-2 s1.3; I did not
re-audit them in this run.

Certificate semantics (the copied check_tree_c, unchanged):
- A branch must list exactly the options my kernel enumerates.
- A Farkas leaf may use rows of options chosen on its path, plus ch rows (whose (H1)/(H2) hypotheses are re-checked
  on my boxes).
- It needs sum_i y_i rho_i^hi + sum_j max|S_j| hw_j < 0, with y_i > 0.
- An empty-box leaf must be empty.
- Spatial splits on any T or core variable are exhaustive (closed halves).
A PASS record therefore excludes every point of its job's strengthened relaxation whose tilts lie in its box.

## 3. Per-record verdicts (item 2): 4854 / 4854 PASS

Run: sk_verify.py, 2 shards (records i mod 2), 03:44-04:03 CEST, 1118 s / 1100 s wall with load average 30-40.
Per-record verdicts are in VERDICTS.json as [index, verdict, exact leaves, min normalised margin, sha256(line)[:16]],
with per-job totals. The raw shards are out/verdicts_shard{0,1}.jsonl.gz. No FAIL or UNSUPPORTED record, so there
is no failing leaf to report.

| job (and checked images) | type | records | exact leaves | min normalised margin |
|---|---|---|---|---|
| S_0102_p (+ __D, __H, __DH) | 0102+ (0201-, 0201+, 0102-) | 44 each | 1,535 each | 1.3439e-4 |
| S_010B_p (+ __D, __H, __DH) | 010B+ (0B01-, 020B+, 0B02-) | 55 each | 1,334 each | 3.4878e-4 |
| S_010B_m (+ __D, __H, __DH) | 010B- (0B01+, 020B-, 0B02+) | 50 each | 1,587 each | 1.0099e-4 |
| S_0B0B_p (+ __D) | 0B0B+ (0B0B-) | 39 each | 906 each | 5.5789e-4 |
| H1H1_pp (+ __D, __H, __DH) | (0101+)^2 ((0101-)^2, (0202+)^2, (0202-)^2) | 192 each | 181,688 each | 3.7830e-6 |
| H1H1_pp_ta (+ __D, __H, __DH) | as above | 309 each | 932,458 each | 1.0840e-5 |
| H1H1_pm (+ __DS, __H, __HDS) | (0101+,0101-) ((0202+,0202-) for H, HDS) | 93 each | 72,528 each | 1.3309e-7 |
| H1H1_pm_ta (+ images) | as above | 425 each | 576,783 each | 6.1931e-6 |
| H1H1_pm_tb (+ images) | as above | 26 each | 164,790 each | 4.4338e-6 |

- Totals: 4854 records, 7,732,624 leaves, overall minimum 1.33087e-7 (H1H1_pm).
- Rows used, by family: ta 3,750,148; tt 2,246,620; tc 941,356; aa 816,240; pk 1,576,960 (np 181,644, lo 616,522,
  hi 616,522, p 112,768, lc 24,752, hc 24,752); ch 11,480.
- For information: every job has exactly the producer's record and leaf count (out/replay_*.json of c14-orbit20-2).
  The row totals equal those of the independent xk kernel of xaudit-c14-orbit20-2.
- Every image file is checked FROM SCRATCH under its own header (cells, signs, strong). No symmetry of the
  relaxation is assumed.

## 4. Coverage and closure recomputed from my verdicts only (item 3)

Rules (sk_closure.py; exact Fractions):
- A record counts only if my kernel returned PASS for the pinned bytes of its line (sha re-checked).
- Types tau = (cell, sign). The 9 cells {1,2,B}^2 are enumerated from kernel A's live component
  J = [7937/8000, 147339/40000], which meets bands 1 and 2 on each axis. This gives 18 types and C(20,3) = 1140
  multisets. Exhaustive typing is C14X B3, a named dependency.
- A pair job's boxes are stored in a canonical order of its two types. This is exact: the two T squares are told
  apart by their types.
- Label exchange (PROVED): if both T squares of a pair job have the same type, a packing gives relaxation points
  for both orderings (T_i, T_j) and (T_j, T_i) of the same job. So a certified box B also excludes swap(B). I use
  this only for equal types; the header flag plays no role.
- A type or pair is CLOSED iff the union of its certified closed boxes, clipped to the domain, equals
  [1/128, 41422/100000]^N. The test is an exact interval sweep (N = 1) or strip sweep (N = 2).
- Pigeonhole: each T square of a packing is assigned one valid type. A multiset is excluded iff one of its types is
  a closed single or one of its three sub-pairs is a closed pair.

Result (CLOSURE.json):
- All 20 claimed types are COMPLETE, each with covered fraction exactly 1:
  - the 14 singles, each from exactly one job;
  - (0101+,0101+) from H1H1_pp + H1H1_pp_ta with label exchange (1002 boxes);
  - (0101-,0101-), (0202+,0202+) and (0202-,0202-) from the corresponding D, H and DH images;
  - (0101+,0101-) from H1H1_pm, _ta, _tb and their DS images (1088 boxes);
  - (0202+,0202-) from the H and HDS images.
- 1140 multisets, 0 open. Every multiset outside {0101+-, 0202+-}^3 contains a closed single. The 20 multisets
  inside it have two squares in one cell, and all three sign pairs of both cells are closed.

Which parts are load-bearing (logs/swap_analysis.log):
- Label exchange is essential for pp/mm: without it the covered fraction is 0.553711.
- Neither the aa-only job nor the ta job suffices alone (0.5078 and 0.4922 with swaps).
- The (+,-) closure needs the DS images (0.541504 without them). Those images are verified directly as records of
  the (0101+,0101-) job, and no swap is applied to (+,-) pairs.
- W+ is load-bearing: 12 of 44 S_0102_p records fail without 'wl' (NC6).
- S2 is used in 3.75M row uses.

## 5. Adversarial checks and controls (all exact)

- sk_rowcmp.py (informational). My W+ boxes are identical to kc_strong.py's. 104,160 aa/ta rows at 105 sampled
  instances have identical coefficient intervals and right-hand sides. The instances are record roots plus random
  split paths in 7 jobs, including pm_tb near 45 degrees and images.
- sk_controls.py 300 -> SK_CONTROLS PASS (out/controls.json).
  - A. Tampered inputs are rejected:
    - NC1: ta removed from strong: FAIL.
    - NC2: a ta option deleted: FAIL.
    - NC3: a multiplier divided by 1000 in a multi-row leaf: FAIL.
    - NC4: record moved to cell 0101: FAIL.
    - NC5: D image read under its source header: 12/12 rejected.
    - NC6: S_0102_p without wl: 12/44 rejected.
    - NC7: tilt box doubled near 45 degrees: 8/8 rejected.
    - NC8: off-path row: FAIL.
    - NC9: rk record, 'ad' disjunction and rank_cut header: all UNSUPPORTED.
    - NC10: pm records read as (+,+): 27/30 rejected (3 are also valid for (+,+); harmless).
    - NC11: holes {(1,2),(2,1)} in the header: FAIL.
  - B. Exact contact tests of MY rows. Rational frames (tilt 2 atan(m); A tilt <= 1/64) were put in exact SAT
    contact along random rational directions, half of them near-axis:
    - 300 S1 pairs and 300 S2 pairs all satisfy some option. The minimum best right-hand sides are 1.41e-4 (S1)
      and 7.1e-6 (S2). One eighth of the S2 draws are at m = 1/128 and one eighth at m = 41422/100000.
    - Too-strong mutants are DETECTED: S1 with right-hand side 1 + 1/2000 in 6 draws, and S2 without the eps
      correction in 108.
  - C. E1 (rule 7):
    - E1 (60-digit data read as exact rationals) and Team B's exact rational E1 at V (git show 49d4f23:...) each
      have 7 certified tilts > 1/64 (sin t > 1/64). They lie outside C14, which needs exactly three, so no SI20
      statement excludes them.
    - On the actual packing at V, my S1 rows hold on all 45 near-axis pairs (minimum 1.50e-5). My S2 rows hold on
      all 70 (tilted, near-axis) pairs (minimum 1.10e-3).
- sk_points.py -> SK_POINTS PASS (out/points.json). These are the producer's exact relaxation points, evaluated with
  my rows:
  - S2-NEEDED ((0101-,0102-), m = (2/5,2/5)) is a POINT of my wl + aa(11 listed pairs) relaxation without ta, as a
    pair and as the single 0102-. My unstrengthened rows are therefore not stronger than the producer's relaxation.
    The minimum slack is 9.22e-4, the same as the producer's.
  - With ta, it is EXCLUDED: ta:0:12 and ta:0:13 are violated by 9.86e-3. This is consistent with the closed
    single 0102-.
  - PT0101x0202 ((0101+,0202+), m = 1/128) is a POINT even with S1 on all 91 core pairs and S2 on all 28 T-core
    pairs (minimum slack 0.1259). So that pair type is not closable in this relaxation, and the same holds for the
    single 0101+. This is consistent with 0101/0202 not being closed singles.
- Relaxation witnesses: the const-0 si-20 coupled witnesses are points of the UNstrengthened relaxation. They
  violate S1 on 12:21 and lie outside the W+ boxes (kc_strong_witness.py, xaudit-c14-orbit20-2 (i)). That is
  consistent with the closed types; I did not re-run them.

## 6. Reproduction (from teams/team-a/runs/20260924-04/si20-kernel-check/; /opt/homebrew/bin/python3; never -O)

- `python3 sk_verify.py 0 2 out/r_shard0.jsonl` and `python3 sk_verify.py 1 2 out/r_shard1.jsonl`, run as two
  processes. About 19 min wall on the loaded machine. The runs are resumable and check the input sha256 against
  INPUTS_SHA256.txt. Expected: "SK_VERIFY shard 0 finished: {'PASS': 2436}" and "... shard 1 ...
  {'PASS': 2418}".
- `python3 sk_closure.py out/r_VERDICTS.json out/r_CLOSURE.json out/r_shard0.jsonl out/r_shard1.jsonl`. Expected:
  records PASS 4854, leaves 7732624; closed singles 14; closed pairs 6; "open multisets of three (cell, sign)
  types: 0 of 1140". Run without arguments it reads out/verdicts_shard*.jsonl.gz and reproduces VERDICTS.json and
  CLOSURE.json byte for byte.
- `python3 sk_controls.py 300` -> SK_CONTROLS PASS.
- `python3 sk_points.py` -> SK_POINTS PASS.
- `python3 sk_rowcmp.py 3` -> ROWCMP IDENTICAL.
- Hashes of code and outputs: CODE_SHA256.txt. Hashes of the kernel copies: kernel/KERNEL_SHA256.txt. Hashes of the
  inputs: INPUTS_SHA256.txt.

## 7. Findings (none against SI20)

- F1 (COMPUTED_RIGOROUS, informational). The S2-NEEDED point is excluded by S1 on core pairs outside the producer's
  11 listed pairs. For example aa:00:01 is violated by 0.010619, and aa:02:03 and aa:23:33 by 0.007875. S1 on
  vertically adjacent cores forces |dY| >= 1 - |dX|/64, which is stronger than W2's sigma0.
  - So "S2 is needed" holds only relative to the aa(11) relaxation. This concretely supports the wording objection
    A1 of xaudit-c14-orbit20-2.
  - It is not load-bearing for SI20: the certificates use whatever aa disjunctions they name, and S1 is valid for
    every pair.
  - It suggests a cheaper route for future tilings: S1 on adjacent core pairs.
- F2 (method). The SI20 closure is not symmetry-free:
  - pp/mm rely on label exchange (proved above);
  - the (+,-) and all images rely only on records verified directly under their own headers.
- F3 (scope). This is an arithmetic, non-author kernel check. It adds an independent implementation of wl/aa/ta.
  It is not an analytic audit of kernel A or of the coupled rows, which are inherited.

## 8. Coverage gained and exact remaining gap

- Gained: the non-author coupled kernel lineage (c14r2-kernelA-coupled + my wl/aa/ta implementation) has now checked
  ALL 4854 records of the SI20 collection, about 7.7 million leaves. The si-20 closure (0 open of 1140) is
  recomputed from that kernel's verdicts alone. This removes the open item "no non-author coupled kernel implementing
  wl, aa and ta has checked the 4854 records".
- Remaining:
  - SI20 stays CONDITIONAL on C14-TOK (e),(g), C14X ss1-4, the coupled rows, W+, S1 and S2, all candidates awaiting
    master acceptance. The non-author analytic audit of S2, the typing and ordering, the domain union and the closure
    is a separate task (si20-closure-audit).
  - Also still open: si 12 and the moving orbits of C14, every other class of G, and the Lean objective.
  - The recorded interval 147/32 <= s_17 <= U is unchanged. E1 is outside C14 and untouched.

