# RESULT rv-semi-e1 (plan item S1.4): adversarial review of the SEMI-E1 composition (p2-s13-semi)

Dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-semi-e1 (own/, s13copy/, logs/, STATE.md, MANIFEST.json).
Reviewer model: Claude Fable 5.1 (different from the authors). No packing below U was found or computed (no ALERT).
Wall clock 06:36-08:42 CEST (27 Sep 2026); CPU about 1.9 CPU-h (6737 s logged in MANIFEST.json + ~200 s interactive tests) of the 4 CPU-h cap.

## Gate report
verdict=accept (with minor documentation repairs), fatal=0, serious=0, minor=2, doc=7;
key findings = the composition (Prop. 2.4 reduction, Lemma 3.2 node lemma, hull rule, Thm 4.1/4.2/Prop. 4.3, proofs of
C/D, Cor. 1.1, Sec. 6 extension to 17/500) is logically sound with every hypothesis, domain and handover checked
against [LE1], [TF], [S4], [SL4]; all 61 checker re-runs (A/B/C on every node certificate, s12a check1/check2 and the
new check3 on D034 and D03, 11 negative controls) reproduce the expected exit codes and the tex's integer counts; an
independent fourth checker written for this review (own E1 root, sympy symbolic derivatives, mpmath.iv enclosures,
exact-Fraction replay, own chart transcription and tiling) confirms the central boxes, all 83 + 111 leaves of main0 and g0275h and 30 sampled leaves of the other runs incl. the tightest,
the minimiser leaves, and rejects the controls (TD, forced d = 1e-3, TA leaf 25), with closure margins equal to the
producer's to ~1e-8; (M1) 'three independent checkers' is overstated (A shares chart.py/kfield.py with the producer,
one author and one specification for A/B/C); (M2) the tightest closures have exact margins of 1e-8..1e-7 against
second-order terms ~1e-4, i.e. the certificates are valid but not robust to a materially wider (valid) enclosure
beyond the 5 % reserve (the tightest leaves fail at a 10 % reserve and pass without reserve); Theorem x's inputs at 17/500 verified (D034 code counts/volume, hash chain of the bins,
[SL4] Prop. 7 6/6 + 10/10, [TF] stage 5b at 0.034).

## 1. Object
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s13-semi: tex/semi_e1.tex (Theorems C, D, Corollary 1.1, Theorem x
= Thm 6.3; Def. 2.1, Thm 2.2 (inputs T1-T6), Hyp. 2.3 (SLIDE-4), Prop. 2.4 (reduction), Def. 3.1, Lemma 3.2 (node
lemma), Rem. 3.4 (hulls), Thm 4.1 (fixed side), Thm 4.2 (growth levels), Prop. 4.3 (node side at 1/20), Thm 6.1
(STRUT-4 at 17/500 = D034), Prop. 6.2 (reduction at 17/500)); certificates data/main0, cert/central_main0,
data/g0100..g030 + g0275h, data/main05, cert/central05_main05, data/g05_030, g05_030h; checkers code/checkA.py,
checkB.py, checkC.mjs; s4x/ (D034 certificate, s12a's check1/check2 with three added domain lines, new check3.mjs);
inputs [LE1], [TF], [S4], [SL4], review rv-strut4. SHA-256 of all 414 certificate/code files of the object verified
against its MANIFEST.json (414/414, 0 mismatches, 0 missing).

## 2. Method
1. Line-by-line reading of the composition against the cited statements of [LE1] (Def. 4.1, Def. 5.1, Def. 6.1, Prop.
   6.2, Prop. 3.3, Lemma 12.1, Lemma 12.3, STRUT lemma + Cor. 7.2, Thm A/B and the proof step (8)), [TF] (Thm 1.1,
   Def. 1.3, Thm 1.4, Thm 1.6, Cor. 1.7, Prop. 1.8, Thm 1.9), [S4] (Def. 1, Thm 2, Cor. 3, Rem. 4, Lemma 6, Sec. 7),
   [SL4] (P1-P3, Thm 4, Cor. 6, Prop. 7).
2. Reading of checkA.py, checkB.py, checkC.mjs, check3.mjs (replay formulas vs Lemma 3.2, strictness of the inner
   criterion, hull rule, tilings, hard-coded domains/profiles, file and code dependencies).
3. Re-run of all checkers on the stored certificates from a working copy (the checkers write JSON summaries into
   HERE/../logs, which is read-only in the original): own/rerun_queue.sh, nice -n 5, strictly one process at a time,
   CPU per run via /usr/bin/time -p (logs/rerun_exit_codes.txt, logs/rerun_summary.txt).
4. Own independent checker own/spot.py (no code shared with the object; written from the tex and the [LE1] tables):
   exact-Fraction bisection of P_t inside the JSON's isolating interval to 2^-300 (+ own uniqueness check via the
   sign-definite derivative), mpmath.iv (60 digits) interval Horner for the K-elements (intervals built from exactly
   representable 190-bit integers; cos^2 + sin^2 = 1 checked), U from the closed form intersected with the JSON
   interval; rows built symbolically in sympy and differentiated SYMBOLICALLY (A: closed forms; B, C: forward AD);
   values/gradients at the node centre and Hessian bounds over B(r) by natural interval extension, endpoints rounded
   outward to 2^-120; own transcription of chart B' from the [LE1] tables (63 rows, all vanish at E1 to 7.5e-37 =
   grid; the alternative rows reproduce [TF]'s E1 values -0.05580, -0.05580, -0.07071 with exactly one negative
   vertex each); own validation of systems.json as a partition of the own 128 branches and 3 x 128 relaxations; own
   first-order-class check (exactly the (11,12) and (11,16) options coincide at E1, giving the 32 classes of [LE1]
   Prop. 6.2); replay of Lemma 3.2 in exact Fraction arithmetic from my own transcription (beta rounded up to 2^-40
   as the lemma requires; strict inner tests); own tiling (path decoder, containment, exact volume, pairwise disjoint
   interiors, central box) of all 14 runs (own/tiling_all.py).
5. Theorem x: own per-code counts and exact volume of cert_D034.npz; re-run of check1, check2 (s12a code + 3 domain
   lines) and check3 (new) with two check3 controls; hash chain s12b final_bins_r0.034 -> s12c inputs; diff of s12c's
   r034 checker variants; s12b's 0.034 checker summaries incl. stage 5b; own bounding boxes of the label-4 bins.

## 3. The composition, line by line (all items checked; nothing refuted)
- Conventions: closed unit squares, disjoint interiors, contact allowed, D4 on the container, anchored chart, signed
  angle of the representative closest to theta_i^{E1} in the one labelled E1 frame: identical in [LE1] Def. 4.1,
  [TF] Sec. 1.1, [S4] (H1), [SL4] (P2); no folding per square anywhere. OK.
- Prop. 2.4 (reduction): walls (23 rows at E1-zero vertices with d_L = L - U: 13 rows x <= L / y <= L with a_L = 1,
  10 rows x >= 0 / y >= 0; valid for every L incl. L < U); pair rows by (T1) [TF 1.1] + (T2) [TF 1.4] (a separating
  line satisfies all four vertex inequalities; the chart rows are among them; the single-line pairs (3,6), (3,15),
  (7,8) are exactly the rows of TIGHT3; the relaxation drops all three TIGHT3 rows and adds the four rows R_a of ONE
  alternative line, a valid relaxation of every (b, A) with a in A); S_13 and the shelf row by (T3) [TF 1.6 + Cor.
  1.7] (needs L <= U + 1e-3, no lower bound on L); S_4 by [SL4] Thm 4 ((H3) with u_min = -4/25 incl. the centre box,
  (H4)) + [S4] Thm 2 / Cor. 3 for D03 ((H1) from the chart distance, (H2) from the packing, no container, conclusion
  h - 3/2 >= 0 with h = n_{8,3}.(P_{16,1} - a_8) = row strut:8:3:16:1). The non-core labelling is T3's capacity
  labelling in all three inputs. OK.
- Lemma 3.2 (node lemma): Taylor with integral remainder along [z0, z] subset N subset B(r) (N convex), the bound
  v^T H v <= sum max(H_aa, 0) v_a^2 + 2 sum |H_ab||v_a||v_b|, the sigma-trick for the target bound, E_k as the maximum
  of the absolute endpoint values, Jacobi sweeps with rounding up, closure: correct; monotonicity (c) correct.
  Hull rule of Rem. 3.4 (max of gamma, hull of gradients, max of weights over the member rows at a position, equal
  a_L asserted) makes one certificate valid for every member. OK.
- Thm 4.1 / Thm 4.2 / Prop. 4.3 match what the checkers verify: leaves mode = every one of the 128 node systems closed
  at the recorded d (= 0); level mode = per system closed at d = G_k or (box strictly inside (-delta_k, delta_k)^4
  and max fibre beta * D strictly < delta_k); central mode = all 96 relaxations closed, all 32 class systems open
  with fibre bound <= target. Strictness of both inner inequalities verified in A, B, C (and in my checker).
  Tilings: A by tree reconstruction + exact volume; B, C by containment + pairwise disjoint interiors + exact volume
  (a closed set of full measure in the domain is the domain). Certificates at d = 0 cover d <= 0 by monotonicity of
  the systems in d. OK.
- Proof of Thm C: p in the closed central box or in an annulus leaf (closed boxes, union = domain); relaxations and
  leaves have no solution; central class bound gives ||z|| <= max(9/1000, 0.0091044) < 1/100; [LE1] Thm A with the
  same minimising pair; smaller containers as in [LE1] step (8) via Prop. 3.3 (core squares 1,6,15 / 5,11,14,16 /
  11,12 / 1,10,14 touch the four sides). OK.
- Proof of Thm D: L - U > 1e-3 trivial (max G_k = 3e-4 < 1e-3); else reduction with d_L = L - U, monotonicity to
  d = G_k, leaf of level k (tiling incl. the central box, ||w|| <= 3/100), not closed => inner => ||z|| < delta_k <=
  delta = ||z||, contradiction; strict. g_cert(delta) = max{G_k : delta_k <= delta} correct as a step function. OK.
- Cor. 1.1: c_k = G_k / g_fit(delta_{k+1}) recomputed: minimum 112/225 = 0.49778 (g0200) >= 0.497; 0.497 * 0.0135 =
  0.00671 > 0.0067; delta = 3/100 handled; [LE1] Thm B for delta <= 1/100. OK.
- Extension (Sec. 6): Prop. 6.2 uses [TF] Thm 1.9 ((T1), (T2) at 7/100 by monotone boxes; (T3) at 17/500 with the same
  container bound 1e-3 and the r0.034 bins), [SL4] Prop. 7 (u4 >= -4/25, window, centre box [383/128, 415/128] x
  [251/128, 285/128] subset (H3) box), Thm 6.1 (D034 with u_min = -4/25 and the window, (H1) at delta = 17/500).
  Thm 6.3 (i): Prop. 4.3 covers ||z|| <= 1/20 > 17/500 at d = 0 (302 annulus leaves closed, central fibre bound
  0.0092081 < 1/100) => [LE1] Thm A. (ii): level g05_030h (delta_k = 3/100, G = 3/10000, leaves tile [-1/20, 1/20]^4,
  fibre radius 1/20 >= 17/500) => L - U > 3/10000; 3e-4 > 0.006 * 0.034. OK.
- Own checks of the 17/500 inputs: D034 code counts = tex (1: 106850, 2: 416138, 3: 582482, 10: 178678, 11: 268207,
  12: 498, 13: 1), exact volume 2^360, all leaves inside the root; check1/check2 differ from s12a's originals only by
  the three domain lines (search.py, negctl.py, tamper.py byte-identical); the bins r0.034 are byte-identical s12b ->
  s12c; the label-4 bin bounding boxes at 0.03 and 0.034 reproduce the [SL4] centre boxes exactly and lie in the (H3)
  box; s12c's r034 checker variants differ from production only in bins path/hash/domain table, 6/6 exit 0, 10/10
  controls exit 1; s12b r0.034: stages 1-4 pass (A, B), stage 5 passes except the level-4 STRUT-13 test (A: 73
  bins, B: 36), which stage 5b closes (impl A2 slack >= 0.02003, impl B slack >= 0.02001, both exit 0).

## 4. Re-runs of the checkers (this review; logs/rerun_exit_codes.txt, logs/rerun_summary.txt; VERIFIZIERT-EXAKT)
61 runs, 61 with the expected exit code, 4108 CPU-s = 1.14 CPU-h (nice -n 5, one at a time):
- checker C (24 runs, 541 s): inventory (23 wall zeros, 15 contact pairs, 23 tight lines, 7 non-contact tight lines),
  main0 83/83, central_main0 (worst fibre 0.0091042), all 10 D03 levels (leaves/inner systems identical to the tex:
  98/128, 120/96, 110/352, 122/384, 95/176, 95/192, 97/223, 107/304, 111/464, 106/272), main05 302/302, central05
  (0.0092077), g05_030h 413/413 (400 inner), g05_030 397/397 (368 inner); controls TA, TC, TD, forgeE1, main0 at
  d = 1e-3, main05 as D03, g0275h at d = 1e-3: all exit 1.
- checker A (16 runs, 1791 s) and checker B (15 runs, 1293 s): main0, central_main0 (A 0.0091044, B 0.0091042), all 10
  D03 levels, central05 (A 0.0092080, B 0.0092077), main05, g05_030h: all exit 0; A's multiplier counts equal the tex
  on every level (426358, 522816, 562640, 633798, 469856, 484854, 536789, 637912, 718430, 625152); B (like C)
  counts 61/61/57/86 fewer on g0150/g0175/g0250/g0275h, i.e. one borderline target bound closes one step earlier
  under the other arithmetic, with identical acceptance; A on TD: 38/83 leaves accepted (= the tex's 45 not closed).
- s4x (6 runs, 482 s): check3 D034 1,552,854/1,552,854 (3,105,707 tree nodes, 0 bisections, 65 s), check3 D03
  578,403/578,403 (1,156,805 nodes, 24 s), check1 D034 (174 s) and check2 D034 (202 s, 0 bisections) exit 0 with the
  tex's code counts; controls XTE-as-D034u20 (20 failing leaves) and D034-as-D035 (parameter mismatch) exit 1.

## 5. Own independent checker (own/spot.py; logs/spot_exit_codes.txt, own/spot_*.json)
- central_main0: 128 systems, 46768 multipliers (= A), 96 relaxations closed, worst fibre bound 1001017655343/
  109951162777600 = 0.0091042 (B, C 0.0091042; A 0.0091044); exit 0. central05 (D05): 48854 multipliers, worst
  0.0092076 (A 0.0092080, B/C 0.0092077); exit 0.
- Sampled leaves (random + tightest by the producer's closure value + tightest inner by fibre bound), all 128 systems
  each, plus the full tiling of the run:
  main0 (7/83: 6, 19, 28, 31, 41, 50, 66): all closed; exact minimal closure margins 1.6e-7 (66), 1.6e-7 (28), 2.1e-7
  (31) (producer floats -6.4e-8, -1.3e-7, -1.9e-7);
  g0275h (8/111): closed/inner as certified; tightest margins 4.65e-8 (67/3+/0-/1-; producer -4.49e-8), 5.69e-8
  (67/3+/0+/1-/2-/3-; -5.6e-8), 7.92e-8 (58/2+/3-); inner fibre bounds 0.02674 (40/0-/1-) and 0.02070 (31/2+/0-) =
  journal to five digits, all < 11/400;
  g0100 (6/98): tightest 9.66e-9 (67/3-/0+/1+/2-; producer -8.3e-9), inner 0.00948 < 1/100;
  g05_030h (6/413, profile D05): tightest 8.95e-9 (67/3-/3+/0-/1-; producer -2.4e-9), inner 0.02746 < 3/100;
  main05 (4/302): all closed, tightest 5.1e-7.
- Minimiser leaves (leaves containing the scout's genuine delta = 0.03 growth minimisers, g = 5.4e-4, 8.0e-4, 7.5e-3):
  g0275h leaves 67/3+/0+/1+/2+/3+, 30/0-, 70 and g05_030h leaves 67/3+/3-/0+/1+/2+/3-, 30/0-/2-/0+, 70: all closed at
  the recorded d = 3/10000 (margins 1.3e-6 .. 2.2e-4); replayed at d = 1e-3 (must fail: the packings are feasible
  there) exactly the 32 class systems of the two minimiser leaves with g < 1e-3 stay open (leaf 70 with g = 7.5e-3
  stays closed in D03) -> exit 1 as required.
- Controls: TD (all d forged to 1e-3) rejected (leaves 28, 31, 66: 32 open systems each; 7, 11: 8 each; 10 closed);
  forced d = 1e-3 on g0275h/g05_030h rejected; TA (one multiplier record halved in leaf 25, system 0): my first sample
  of 6 leaves did not contain leaf 25 and accepted (sampling artefact); the replay of leaf 25 itself rejects TA (system 0 not closed, 127/128 closed; exit 1) while the genuine leaf 25 of main0 passes (128/128, margin 4.2e-4).
- Full runs: main0 ALL 83 leaves: 10624 systems, 234996 multipliers (= A, B, C), all closed, own tiling, smallest exact margin 1.57e-7 (leaf 28), 357 CPU-s, exit 0; g0275h ALL 111 leaves: 14208 systems, 718344 multipliers (= B, C), 464 inner systems in 17 leaves (= A, B, C), all others closed, own tiling of the full pose box, smallest margin 4.65e-8 (67/3+/0-/1-), largest inner fibre bound 0.02674 (40/0-/1-) < 11/400, 1075 CPU-s, exit 0.
- Hessian-reserve robustness of the tightest closures: with NO reserve (hinf = 1) the three tightest main0 leaves 28/31/66 close with margins 2.6e-5/1.0e-5/3.1e-5, i.e. the certified 5 % reserve consumes about 99 % of the raw margin (leaving 1.6e-7..2.1e-7); with a 10 % reserve (11/10) 14/21/31 of their 128 systems no longer close, and in g0275h leaf 67/3+/0-/1- (32 systems) and g05_030h leaves 27/0+/1+/2- (32) and 67/3-/3+/0-/1- (21) likewise; with 20 % all 32 class systems of 28/31/66 stay open. The certificates are therefore valid exactly as certified (21/20) and cannot absorb a materially wider enclosure (FLOAT-type robustness statement; no soundness impact).

## 6. Findings (severity: fatal / serious / minor / doc)
- M1 (minor, methodology): the abstract and Sec. 8 speak of 'three independent exact checkers'. Checker A imports
  chart.py and kfield.py (chart definition and E1 evaluation) that the producer also uses through common.py; A, B, C
  have one author and one specification (node lemma, hull rule, certificate format), and their enclosure methods are
  near-identical (arb closed forms vs interval AD over the same box). B and C are independent of the producer's code
  and of each other's arithmetic/language. Mitigation by this review: the independent fourth checker of Sec. 5
  reproduces every sampled decision and the margins to ~1e-8. Repair: reword to 'three separately implemented
  checkers (B and C independent of the producer's code)'.
- M2 (minor, robustness, not soundness): the producer accepts closures at float value < -1e-9 and the tightest
  certified closures have exact margins of 1e-8..1e-7 (Sec. 5) while the second-order term (D^2/2) sum lambda q is
  ~1e-4. Lemma 3.2 holds for any valid enclosure, so the certificates are sound, but they cannot be re-verified with a
  materially wider valid enclosure; the 5 % reserve of Def. 3.1 consumes about 99 % of the raw margin on the tightest leaves; a 10 % reserve would already break 14-32 systems per tight leaf (Sec. 5). Repair:
  state this in Sec. 8 (Remark) and record the minimal exact margins per run.
- D1 (doc): '102 of 102 checker runs' (Sec. 8) mixes 90 genuine replay controls with 12 header-consistency
  rejections (main0/g0275h presented at d = 1e-3, main05 as D03, D02_box30 as D03: 0.2 s each, no replay). Separate
  the counts.
- D2 (doc): Table 1 prints 0.500 for the g0100 ratio 0.4995; c_min = 112/225 = 0.4978 is correct.
- D3 (doc, inputs): [S4] Sec. 7 still states the SLIDE-4 target with L <= U + 1e-4 (rv-strut4 S1); [SL4] cites [S4]'s
  theorem as 'Theorem 1' (it is Thm 2). Both noted in the tex; the citations in s13 are correct.
- D4 (doc, traceability of Sec. 6): the dependency table lists '[TF] Thm 1.9 VERIFIZIERT-EXAKT' and '[SL4] Prop. 7'
  without saying that at 0.034 checker A's level-4 STRUT-13 test fails on 73 bins and the claim is discharged by the
  stage-5b refinement (implementations A2 and B), and that Prop. 7 uses r034 variants of the s12c checkers. Add one
  sentence each.
- D5 (doc): Lemma 3.2(c) is cited for 'certificates at d = 0 cover every d <= 0'; the direct argument is the
  monotonicity of Sigma_b in d (as used in the proof of Thm D). Harmless.
- D6 (doc): the N2 minimiser poses (negctl_minimisers.json) overshoot the domain face by 2.7e-17 (float); the harness
  clips them (fixed 26 Sep 23:02). Mention in Sec. 8.
- D7 (doc, inputs): s12c's logs/exit_codes.txt contains an early 'check2 SA_d03_c14 exit 1' (bisection limitation of
  check2, fixed before the final run; final re-verification exit 0). Not a defect of s13; worth a footnote in the
  discharge paragraph.

## 7. Verdict
ACCEPT with minor documentation repairs (M1, M2 as remarks; D1-D7). Theorems C, D, Corollary 1.1 and Theorem x are
BEWIESEN modulo VERIFIZIERT-EXAKT as stated, with SLIDE-4 discharged by [SL4] Thm 4 / Prop. 7 and STRUT-4 by [S4] Thm 2
(D03) / Thm 6.1 (D034). Nothing was refuted.

## 8. Files
- own/spot.py (independent checker), own/tiling_all.py, own/rerun_queue.sh, own/spot_batch.sh .. spot_batch5.sh,
  own/minimiser_leaves.json, own/spot_*.json (results), own/make_manifest.py; s13copy/ (working copy of the object's
  checkers + systems.json, SHA-256 identical to the originals; s13copy/logs and s13copy/s4x/logs = checker JSON
  summaries of the re-runs); logs/rerun_*.log, logs/rerun_exit_codes.txt, logs/rerun_summary.txt, logs/spot_*.log,
  logs/spot_exit_codes.txt; STATE.md; MANIFEST.json (SHA-256 of every file here and of the read-only inputs).
