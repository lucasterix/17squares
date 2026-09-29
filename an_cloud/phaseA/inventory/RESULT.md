# RESULT a1-inventory (29 Sep 2026, 19:04-20:00 CEST) — structured answer

## label
a1-inventory

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/A/a1-inventory

## gate_report
inventory: strands consolidated=13/13, proven items=38, primary-only=17, open=30, basins with E1 pattern (L-U<=0.01)=18/18
(all tier-1 levels; 137/137 stored variants f=11, 4 corners, sides {1,2,2,2}; min margin 0.029 Burns), window gap per basin
(angle/position = residual half-widths 1 deg / 0.025 divided by the best certificate; <=1 fits a centred box): E1 0.58/1.05
(SEMI-E1 C; 0.51/0.90 with Thm x), Burns 0.52/0.57, L3 0.87/0.57 (g10; 0.89/1.87 via SEMI-E1), M2 0.52/0.57, Cantrell 0.52/0.57,
S007 0.52/0.57, 4.681980 0.35/0.57, 4.681990 10/- (type window only), X000 10 (1 of 2 variants)/-, 4.682716 0.35/0.57, B012 inf,
4.683014 0.87/0.57, 4.683018 10/0.62, 4.683028 0.52/0.57, 4.683484 6.7 (type) or 14.3 (LOCAL-h)/0.77, 4.683507 0.87/0.57,
4.683831 6.7 or 14.3/0.77, 4.685293 0.87/0.57 (g10; le3b T293 2/0.62). All gaps below 1 rest on SEMI-E1 or on g10 reach boxes,
and the g10 boxes need ALL 17 squares localised, rattlers included.

## summary
a1-inventory consolidates the interrupted wave E (le1-le7), the review rv-bisector and the N-programme remnants (n4, n5-gs, n5-gp) into
13 labelled result files and one basin inventory for Step 3. Sources were the strands' STATE files, logs and outputs, plus Astra's 27 Sep
forensic reports. Where a checker existed and its result was missing, a1 ran the strand's own checker on copies (each run <= 5 CPU-min,
nice 15). Several statuses changed as a result.

Main upgrades.
(1) le1: the 72 unchecked Cantrell valley pairs pass le1's independent checker (282,960 node certificates, exit 0, three negative
controls rejected). le1's coverage script then accounts for all 2485 one-degree pairs of [10,80]^2 (g4b A 10, A-far 2172, A-far-bis 223,
valley 80). The double-arch family theorem (window 0.1 deg, open cells) is now BEWIESEN modulo VERIFIZIERT-EXAKT.
(2) le2: H2 (h-word alone, M2 hub [33,34]) and the slab-20 upgrade to 1/16 deg both verify. The region-B full-word theorem was already
fully checked (1408/1408); Astra's "only slab 21" is outdated. The open non-pocket case shrinks to hub (34,38.5).
(3) le3b: the local theorems for 4.683014 and 4.683018 (all 17 absolute angles +-0.1 deg, positions +-1/20, open cells) and the
4.685293 ladder (to +-0.5 deg) verify.
(4) le3a: the X000 family cells were re-checked with exit codes (1070 + 100 cells, 95.5 % of [10,80]^2); the basin valley stays open.
(5) le5b: the chain and core_ii theorems re-verify. core_i reaches only 520/533 and end_i 61/63, because the checker's verified solve
fails on some cells the primary marked ok. The far/end domains exceed the CPU cap.

Frame patterns. a1 scaled every stored variant of the 18 tier-1 levels to side T and counted centres within 4/5 of a wall. All 137
variants give f = 11, four corners and side counts {1,2,2,2}: E1's pattern. This was computed in exact rationals, re-checked by
independent code, with negative controls. Every tier-1 basin therefore survives Step 2b and needs a Step 3 treatment, not only E1.

Step 3 gap. Residual boxes of about 2 deg x 0.02-0.05 are 7-20x wider in angle than every word-type window (0.05-0.15 deg) and 14x wider
than LOCAL-h (0.07 deg). Only two kinds of certificate match that size:
- SEMI-E1, for E1 and, via delta(L3) = 0.0105, for L3;
- g10's reach boxes (all 17 squares +-1/20, angles +-1/50 to 1/20 rad), available for 11 levels.
The g10 boxes need all 17 squares localised and labelled, rattlers included, but the 2c branch-and-bound is told not to localise
rattlers. Six levels (4.681990, X000, B012, 4.683018, 4.683484, 4.683831) have no box of residual size, and B012 has no open-type
theorem at all. le4's near misses show that several basins sit on degenerate cell boundaries, which open-cell types cannot cover.

Still open: the le5b far/end checks; g10 reach runs for the six levels; a handover lemma for g10 boxes (translation, scaling,
labelling, rattlers); boundary-branch types; le5a's 43 tiles; TeX completion.

## milestones
- (1) 13/13 strand files results/<label>.md — reached: le1, le2, le3a, le3b, le4, le5a, le5b, le6, le7, rv-bisector, n4, n5-gs, n5-gp;
  each lists PROVEN (statement, domain, windows, status, checker, exit, NCs), PRIMARY-ONLY and OPEN with files, last log lines, DONE markers.
- (2) INVENTORY.md — reached: overview of 18 tier-1 levels + per-basin tables (E1; Burns; L3; M2/h-word; Cantrell/arch; X000, B012,
  4.683014, 4.683018, 4.683507, 4.685293) with L-U, exact scopes, status/checker, gaps, frame pattern.
- (3) Frame patterns — reached: 137/137 variants E1 pattern, VERIFIZIERT-EXAKT (two code paths, 4 NCs).
- (4) Step-3 section — reached: per-basin certificate vs residual box (res_pos 0.02-0.05, res_deg 2), gap factors and caveats.
- (5) Quick missing checks — reached for le1 (72 pairs + coverage), le2 (H2, F_up20), le3a (exit codes), le3b (T293, T014t, T018t, T293t),
  le5b (chain, core_ii, core_i partial, end_i partial); NOT reached for le5b far_i/end_ii/far_ii (killed at the 300-CPU-s cap).

## claims
- [VERIFIZIERT-EXAKT] Every stored variant (137 = 117 le4 atlas + 20 basins_all) of the 18 tier-1 levels, scaled to side T about the
  origin, has f = 11 with all 4 corners occupied and side counts {1,2,2,2} (E1's frame pattern); min |d_T - 4/5| = 0.0290 (Burns), others
  >= 0.0573. Evidence: frame/frame_patterns.py (exact Fractions) + frame/check_frame.mjs (independent double), 137/137 agree, exit 0,
  4 NCs behave. Files: frame/frame_patterns.json|txt, frame/check_frame.out.
- [BEWIESEN modulo VERIFIZIERT-EXAKT] le1 double-arch family theorem: any packing containing the nine arch squares with tilts in [10,80]^2,
  windows 0.1 deg and the eight open cells has L >= U + 1e-5. Evidence: chunk A (8 pairs, le1 checker, exit 0, 16 NCs) + chunk B
  (72 pairs, a1 re-run of le1's checker copy: 282,960 node certs, 0 failed, min margin 5.713e-4, exit 0; NCs target/pair list/truncation
  exit 1) + coverage.py copy 2485/2485, exit 0. Files: rerun/le1/*, results/le1-arch.md.
- [VERIFIZIERT-EXAKT] le2 open M2 region-B theorem: F (hub [33,38.5], 1408/1408, exit 0, 6 NCs) + H1a/H1b (h-word alone [38.5,39.5]);
  a1 added H2 (h-word alone, M2 hub [33,34], w 0.1: 218,883 node certs, margin 3.804e-5, exit 0; 2 NCs) and F_up20 (slab 20 at w 1/16:
  64/64, exit 0; 2 NCs). Files: rerun/le2/*, results/le2-m2b.md.
- [VERIFIZIERT-EXAKT] le3b local theorems: 4.685293 T293 (17 absolute angles +-1/2 deg, positions +-1/20, 22 open cells; re-run exit 0,
  NC exit 1) and T293t ladder (4 roots, exit 0); 4.683014 T014t and 4.683018 T018t (angles +-1/10 deg, positions +-1/20; exit 0; NC exit 1).
  Files: rerun/le3b/*, results/le3b-types.md.
- [VERIFIZIERT-EXAKT] le3a X000 open type T_X000(D, 0.1 deg) on 1070 far + 100 diagonal 2-deg cells of [10,80]^2 (a1 re-run exit 0, lists
  identical to le3a's; coverage 4680/4900 deg^2; valley incl. basin uncovered). Files: rerun/le3a/*, results/le3a-types.md.
- [VERIFIZIERT-EXAKT] le5b Thm A (chain, theta in [0,10] u [80,90]) and Thm B (pocket-frame face-to-face, abs(phi7) <= 6): a1 re-run
  "ALL VERIFIED" exit 0 (34 + 126 cells), NCs exit 1. Files: rerun/le5b/*, results/le5b-e1-outside.md.
- [OFFEN] le5b Thm C (abs(phi7 - theta) <= 6): core_i 520/533 cells verified; 5 primary-ok cells rejected by the checker ("box solve
  failed"), 8 primary failures, 9 theta-slabs with phi7 gaps; end_i 61/63; far_i, end_ii, far_ii unchecked.
- [VERIFIZIERT-EXAKT] le5a: 74 of 117 E1 angular tiles (44 EMPTY + 30 LOCAL) under the 19-cell hypothesis (Astra full replay, 12 NCs);
  43 tiles open. [VERIFIZIERT-EXAKT] le7: 110/110 g10 box certificates around transit records + 12/12 NCs.
- [VERIFIZIERT-EXAKT] le4: exact membership of 26 atlas levels (946/946 claims, 233 NCs), feasibility 235/235, Krawczyk 229/229;
  X000 partial; B012, 4.683014, 4.683018, 4.683507, 4.685293 in no certified type (FLOAT near misses: degenerate cells).
- [BEWIESEN] rv-bisector: bisector lemma correct, sharp form cos(r/2) proved (needs a second reader); all 9 recompiled-variant controls
  had finished with the expected RCs (v0/v4/a0 accepted, v1/v2/v3/v6/a1/a2 rejected); verdict accept with minor repairs.
- [FLOAT] le6: cluster cuts lower the n2 dive floor 29 -> 27 at 4.645 (Knuth estimates only); no theorem.
- [VERIFIZIERT-EXAKT] n4: SAFE rounding 49/49 + 58 cells (10 NCs); 4 n17 cells UNSAT with cvc5 CPC proofs checked by ethos (0 trust steps).
  [FLOAT] n4 big cells / hull pilot (single solver); positive SAT controls timed out.
- [VERMUTUNG] n5-gp: E1 class node killed at 4.642 by a PB bundle (primary only, LBsum 1000912735913 > M 999999999376); n5-gs cal462 = LIMIT, no UNSAT.
- [BEWIESEN] (elementary bookkeeping) Step-3 gap factors: with residual half-widths 1 deg / 0.01-0.025 and transfer term <= 0.0061
  (side-U references) or <= 0.0099 (basin-frame references), a centred residual box fits the g10 reach box of 11 levels and the SEMI-E1
  ball for E1 (and L3); word-type windows are 7-20x too narrow. The translation step for g10 boxes (a translate of a packing of side
  L < U is a packing in [0,U]^2) is a1's remark and needs to be written into a handover lemma.

## open_issues
- le5b: far_i, end_ii, far_ii never checked (> 5 CPU-min); 5 core_i + 2 end_i primary-ok cells rejected by the checker (box solve);
  74 primary-failed cells; Thm C and far/end theorems not established.
- Six tier-1 levels have no certificate of residual size: 4.681990, X000, B012, 4.683018, 4.683484, 4.683831 (g10 reach runs missing).
- g10 reach boxes require all 17 squares (incl. rattlers/sliders) localised and labelled; the 2c interface says not to localise E1's 2,4,9,13.
- Degenerate forcing cells (le4 near misses, le3b dropped links) are outside every open-cell type: boundary-branch extensions needed
  (B012, 4.683018, 4.683507, 4.685293, X000/local_w0_284).
- le1 owner files (cert/arch_loc.jsonl, runs/pairs_loc.txt) and TeX placeholders; le2/le3a/le3b/le5b TeX placeholders; le4 MANIFEST missing.
- M2 non-pocket h-word with hub in (34,38.5) OFFEN; le2 H1c has 2 capped roots.
- le5a: 43 unresolved tiles; the R034 attempt at 17/500 failed (E1-relative hull 0.0555).
- NC design flaws: le2 'basis' swap, le3a NC2/NC5, le3b NC6 accept by construction (uninformative, not unsound).
- rv-bisector repairs M1-M3/D1-D4 not applied; the sharp bisector lemma needs a second reader.
- n5-gs cal462 certificates (16 MB) unchecked; n5-gp 4.642 E1 kill unchecked.

## cpu_hours_used
0.40

## key_numbers
- strands 13/13; proven 38; primary-only 17; open 30; tier-1 levels with E1 frame pattern 18/18 (137/137 variants).
- le1 chunk B: 72/72 pairs, 529,824 nodes, 282,960 node certs, margin 5.713e-4, 287.4 CPU-s; coverage 2485/2485.
- le2 H2: 73,974 nodes, 218,883 node certs, margin 3.804e-5; F_up20: 64/64 roots, 17,446 certs, margin 1.653e-3; F: 1408/1408.
- le3b: T293 20,523 nodes margin 1.989e-4; T293t 13,994 nodes margin 2.393e-4; T014t margin 1.730e-3; T018t margin 3.370e-3.
- le3a X000: 1070 far + 100 diag cells, 4680/4900 deg^2 of [10,80]^2.
- le5b: chain 34/34 (19,019 certs), core_ii 126/126 (6,994 certs), core_i 520/533, end_i 61/63.
- le5a 74/117 tiles (44 EMPTY, 30 LOCAL); le7 110/110 + 12 NCs; le4 26 levels exact, 946/946 claims.
- g10 reach half-angles (r = 1/20): Burns, M2, Cantrell, S007, 4.683028 1/30 rad; 4.681980, 4.682716 1/20; L3, 4.683014, 4.683507, 4.685293 1/50.
- SEMI-E1 via 2c: 0.02389 / 0.02789 uniform position, 1.72 / 1.95 deg; delta(L3) = 0.010495.
- CPU 0.40 CPU-h of 0.5.

## next_steps
- Run g10 reach (r = 1/20) for 4.681990, X000 (both variants), B012, 4.683018, 4.683484, 4.683831; then a rattler-free variant (rattlers any
  angle, as g10 did for E1) for all 17 levels outside E1.
- Write and review the g10-box handover lemma for Step 3 (translation, scaling to side T, D4, labelling, Pythagorean references).
- Finish le5b: check far_i, end_ii, far_ii (about 10 CPU-min), re-certify the 7 checker-rejected cells with smaller roots, close the 74 failed cells.
- Boundary-branch (closed-cell) extensions of the h-word, S4.2 and arch types for the degenerate near misses.
- le1 owner: create cert/arch_loc.jsonl (= arch_loc_raw.jsonl, SHA-256 a29ceb4b...) and runs/pairs_loc.txt, fill the TeX.

## corrections_to_prior_work
- Astra WORKFLOW_REKONSTRUKTION: le2 "only slab 21 explicitly checked" is outdated; the full F check ran 17:25-17:30 (1408/1408, exit 0),
  and H1a/H1b were checked 18:19-18:26.
- Astra: le3a "1036 accepted, 34 rejected" refers to the 17:04 checker build; the 17:11 build verified 1070/1070 far + 100/103 diag, confirmed by a1 with exit codes.
- le1 STATE/Astra: 72 of 80 pairs were primary-only; now verified (a1), and the family coverage holds.
- le5b: the pattern "checker ALL VERIFIED" of chain/core_ii does not extend to the later domains; the checker rejects 5 core_i and 2-3 end_i primary-ok cells.
- le2's 'basis' NC, le3a's NC2/NC5 and le3b's NC6 accept by construction; they are uninformative controls, not evidence of unsoundness.
- le4 RESULT lists MANIFEST.json, which does not exist.
- le1 runs/prod.time (real 659 s < user 4133 s) is corrupted by the wrapper kill; the log's CPU total 4170.7 s is reliable.
