# STATE g4a-atlas-m2
start: 2026-09-26 18:39:49 CEST; wall-clock 600 min -> deliver by 04:39; no new computations after 02:09.
CPU cap 8 CPU-h. CPU used so far (19:03): ~0.05 CPU-h (collect 46 s, m2_exact 1 s, word analysis running).

## done
- read GLOBALPROGRAMM, G1_BERICHT, PLAN 0a, S4.1 template, B2/B3/B4 results, forcing_v2 (Cantrell/L3 word bounds)
- data/atlas_configs.jsonl: 1831 raw configs from basins_all, C catalogue snapshot (419), B4 runs, B2 archcheck/extra;
  799 after pre-dedup, 222 distinct (level, stressed-graph key) with L <= U+0.0205, 67 levels (FLOAT)
- M2 h-word (forked chain, 8 squares 15|3,3-8-0-14 (u), 12-13-3 (v), 12|11): L >= F(b) = (2+3c+2s+2cs+s^2)/(1+cs)
  (human proof, derivation in notes) ; F(b) = h_Burns(pi/2-b) (sympy identity) ; F(b) >= 4.67565684 > V > U for all b
  VERIFIZIERT-EXAKT (runs/m2_exact.log: sympy Sturm 0 roots + arb adaptive 85 boxes; NC 4.6756569 fails both) ;
  F(b_M2) = L_M2 to 4e-17 (FLOAT)
- h-word tight (F(b)=L at a group angle, 1e-7) at 15 atlas levels: Burns, M2, 4.681690, 4.683028, 4.683484, 4.683831,
  4.686381, 4.688103, 4.688111, 4.688437, 4.688469, 4.688648, 4.688954, 4.689288, 4.692759 (FLOAT)
- M2 cell margins: h-word binding K1 0.129 (ball r<0.0644); pocket P2 0.00028, P3 0.0033 in single-normal form;
  disjunctive form: P2 0.989, P3 0.967, P8 0.560, binding P1 0.0165 (runs/m2_margins*.json)

## running / queued
- code/atlas_words.py (per-level structures, exact-pattern word minima) -> data/atlas_words.jsonl
- code/run_batch1.sh (after atlas_words): m2_profile, m2_scan hfix/full/h36/hb, barriers, m2_nlp D/A/B/R

## next
- atlas table + theorem status; barrier summary; M2 windows + NLP evaluation; tex note; RESULT.md

## 19:15 update
- sym_check.py: M2 h-word LP == Burns pocket sub-LP (S4 word.py, L1,L6-L11) under sigma(x,y)=(L-y,L-x), 240 samples,
  max diff 7.1e-15, exit 0 (FLOAT cross-check of a BEWIESEN symmetry lemma).
- => Corollary: open M2 h-word type, window 0.1 deg, hub phi_13 in [39.5, 80] deg: L >= U+1e-5 (EXTERN S4.2 certificate,
  BEWIESEN mod VERIFIZIERT-EXAKT there). M2 (40.50 deg) is 1.0 deg inside. Open: hub in [~30, 39.5] (h margin down to 1.27e-4).
- m2_pocket.py: F2(b,a) closed form (pocket through square 4) == LP of S2 to 1e-15; dF/db=+0.0945, dF2/db=-0.1048, dF2/da=-0.358.
- atlas_words: common arch word (Cantrell, 4.681980, 4.681990, 4.682716): min 4.6785735 at (+-32.94 deg) (FLOAT, box).
- tex drafts: tex/m2_word.tex (+ sec_m2a.tex, sec_m2b.tex)

## 19:35 update
- hword_ident.py: 15 levels (<= U+0.0205) contain a TIGHT h-word with hub in [39.63, 45.68] deg, cell margins >= 0.07 -> all inside
  the S4.2-certified open type (via sigma). Tier 1: Burns, M2, 4.681690, 4.683028, 4.683484, 4.683831; tier 2: 4.686381,
  4.688103, 4.688111, 4.688437, 4.688469, 4.688648, 4.688954, 4.689288, 4.692759.
- arch_scan.py: Cantrell double-arch sub-word (also in 4.681980, 4.681990, 4.682716) min 4.6785735 at +-32.94 deg in its chirality
  quadrant (FLOAT) == g4b's exact H_C min; L3 12-square structure min 4.6784072 == g4b's H_L3 (independent code paths).
- E1 status: pocket theorem non-tight window closed by S1.5 (VERIFIZIERT-EXAKT there); SEMI-E1 conditional (STRUT-4/SLIDE-4).
- New tier-2 level from S5 path polish: 4.6931575 (catalogue entry 424) -> add at the end (atlas_collect + atlas_words --only-missing).
- Machine load ~25-50 (oversubscribed); batch queue code/run_batch.sh (barriers, m2_relax, m2_profile, m2_scan hfix, m2_nlp D, B,
  m2_box, m2_scan h36, m2_nlp A, m2_scan full), then code/run_regionB.sh (FLOAT pocket B&B samples, Burns frame [50.5,57]).
- CPU so far ~0.4 CPU-h (atlas_words ~20 CPU-min so far).
- 19:40 m2_pocket3.py: F3(b,a,a7) closed form (pocket through 4 and 7, S3) == LP to 1e-15 (4 points). min over 40 NM starts (+-6 deg)
  of max(F,F2,F3) = L_M2 (diff 2e-15) at M2's angles; KKT weights (0.847, 0.038, 0.115) == B2's alpha shares (FLOAT).
  -> complete B3-type closed word bound for M2 (tex Prop F2, Prop F3, Prop crossing).
- 19:45 m2_pocket_profile.py: exact-pattern pocket min_{a,a7} max(F2,F3) - U = 1.25e-2 (39.5), 2.6e-2 (38), 3.8e-2 (b*), 5.2e-2 (35),
  6.9e-2 (33 deg) -> region B (hub <= 39.5) closable by the pocket with large margins; plan updated (handover 39.5 deg).
- 19:47 atlas_words done (1694 CPU-s). atlas_table: 67 levels; statuses: h-word open-certified 15 (incl. Burns), kinked h-word 3
  (4.683014, 4.690080, 4.693154), arch family 4 (Cantrell + 4.681980, 4.681990, 4.682716), L3 1, E1 1, none 43.
  Full-word box minima: all non-E1 levels >= L_Burns (FLOAT); 31/67 closed by a single structure. tex compiles.
- batch started 19:43 (barriers first). regionB queued after batch. h_complete (pinned completion search) too weak (control failed) -> dropped.
- 19:55 barriers2.py (loose tilt labels, validated 705/768 = 92% vs S5's polished records): kick-adjacency funnel
  h-family (M2, 4.683831, 4.683028, 4.688103, 4.681690, 4.686381, ...) -> Burns (726, 634, 406, 185, 22, 14 transitions; kicks from
  the basin bottom, h-L_A min 4e-7..2e-6) -> E1 (2442, from Burns's bottom, min 4.4e-7); M2 -> E1 190, M2 -> L3 52 (min 1.7e-7);
  L3 -> E1 140; Cantrell -> E1 47, -> M2 32; X000 -> L3 13; B012 -> M2 17, -> L3 15.
- 19:47 m2_relax: h-word minus any link -> min_b 3.34..4.26 < U (all 7 links load-bearing); full word minus any K-link < U;
  minus any P-link -> 4.6758..4.6778 (> U, < L_M2): pocket links carry only the margin 1.27e-4 -> 3.4e-3. One freed angle:
  only square 0 can push the full-word bound below U, at >= 26.5 deg deviation.
- m2_profile (joint full-word LP, cells off): Hfull(b) = 4.6880 (39.5), 4.7014 (38), 4.7140 (b*), 4.7277 (35), 4.7706 (30) == closed-form
  pocket profile; chain+4-branch alone and chain+7-branch alone give only F(b) (pocket needs S2 and S3 jointly).
- m2_scan hfix (h-word, b = b_M2): smallest per-direction windows 0.627 deg (sq 0 -), 0.657 (sq 3 -), 0.889 (3 +), 1.016 (0 +);
  squares 15, 8, 13, 12+, 11+: 5.8-8.9 deg; 14+-, 12-, 11-: bound increases. Rates 0.20-0.31 /rad.
- 19:52 NLP D (block frozen at b, M2 arrangement, 3 starts): b>=b_M2: L = F(b) exactly (chain tight, pocket slack);
  b<b_M2: 40.0 -> 4.6834, 39.5 -> 4.6789410 (one start ends Burns-like; others 4.6878), 38.5 -> 4.6966, 37.5 -> 4.7009,
  36.57 -> 4.7105, 35.5 -> 4.7213, 34 -> 4.7321. All feasible, all > U. CPU 220 s.
- completeness: path records with Lsq <= U+0.01: 109402 labelled, 349 unlabelled (0.3%); tier 2: 2658 / 529. polish_other.py
  (40 sampled unlabelled tier-1 records, C's polish) queued in code/run_post.sh before regionB.
- 19:58 NLP B partial: 15_rot20/40 -> Cantrell (4.680125); 12_rot25, 11_rot25 -> M2; 12_blockangle -> 4.70845; 14_blockangle ->
  4.7223/4.7239; 14_rot20 -> M2 / Burns (4.677648); 13_axis -> 4.8191 / M2. CPU total so far 0.61 CPU-h (code/cpu_total.py).
- result assembly scripts ready: code/fill_tex.py, code/build_result.py, code/result_writer.py, code/make_manifest.py.
- 20:04 NLP B done (30 runs, 391 CPU-s): -> M2 (12_rot25, 11_rot25, 13_axis/1, 13_rot20, 13_off, 7_blockangle, 4_axis, 6_blockangle);
  -> Cantrell (15_rot20, 15_rot40: tilting the left-wall feeder X); -> Burns (14_rot20/1, 4_blockangle/0); higher: 12_blockangle 4.70845,
  14_blockangle 4.7223/4.7239, 4_blockangle/1 4.7196, 7_axis 4.7678, 13_axis/0 4.8191. No E1 endpoint, nothing below U.
- s42copy/: S4.2 bb.py/geom/flp/rig + check.cpp copied; FAR['pocketfar2'] = Burns hub [57,80] (= M2 hub [10,33]) added; checker
  copy compiled with DOM_POCKETFAR2 + --domain mode; validated on S4.2's pocketfar certificate (151 nodes, VERIFIED, 3.8e-3).
  Queued in code/run_post.sh (after batch): polish_other -> bb pocketfar2 -> checks + 2 NCs -> regionB float samples.
- 20:09 m2_box: h-word common box (worst of 2^8 vertices, cells on): b_M2 window 0.803 deg (no cells 0.0435); V-U at w=0.1: +3.04e-3;
  b* window 0.0259 deg (no cells 0.0015); V-U at w=0.1: -3.6e-4.
- s42copy: far domains pocketfar3 (Burns [50.5,51.5] = M2 [38.5,39.5]) and pocketfar4 (Burns [56,57] = M2 [33,34]) added (bb.py copy +
  checker copy, rebuilt, re-validated on S4.2 pocketfar); run_post.sh restarted (polish_other, far2, checks, NCs, far3, far4, regionB).
- 20:11 m2_box done (242 CPU-s): h-word common window 0.803 (b_M2), 0.136 (38 deg), 0.0259 (b*) deg; full word at worst h-vertex
  w=0.1: U+5.4e-3 (b_M2), U+4.8e-2 (b*). m2_scan h36: per-direction windows at b*: squares 3/0: 0.024-0.030 deg, others >= 1.1 deg.
  NLP A running; then scan full; then post queue.
- tex fill script fixed (double backslashes, underscores); preview compiles (tex_preview/).
- 20:15 build_result.py now computes the certified hub set from s42copy check logs (merged intervals) and the remaining region-B gaps;
  compact gate report. Waiting: NLP A (7/28), scan full, then post queue (polish_other, far2, checks, NCs, far3/4/5, regionB).
- 20:24 NLP A done (28 runs, 316 CPU-s): all frozen +-1 deg endpoints >= L_M2 except square 3 at -1 deg: L = 4.6780908 (L_M2 - 8.4e-4,
  U + 2.56e-3; the configuration leaves M2 towards the Burns basin, block angle ~39.5 deg). Square 7: +1.1e-5 only (dF3/da7 ~ 0).
  Nothing below U. Now: m2_scan full, then post queue.
- 20:28 regB_probe (FLOAT worst-vertex V-U): 38.5/w.1 +5.4e-4; 38/w.05 +3.6e-4; 37.5/w.05 +9.4e-5, w.02 +2.3e-4; 37/w.02 +7.4e-5, w.01 +1.2e-4;
  b*/w.01 +7.8e-5; 36/w.02 +9.5e-5, w.01 +1.5e-4; 35.5/w.05 +1.0e-4, w.02 +2.7e-4; 35/w.1 +8.4e-5.
- queued code/run_regB.sh (after run_post): rigorous pieces b1 M2[37.5,38.5] w=1/25, b3 M2[35,35.5] w=1/25, b2 M2[35.5,37.5] w=1/100
  (S4.2 primary copy bb_far.py with window/domain env; checker copy check_w.cpp compiled per piece; NC raised target).
- 20:34 m2_scan full (full word, a4/a7 fixed, b free +-1.5): all 28 per-direction rates <= 0 (windows >= 6.2 deg).
  polish_other running (12/40 polished, all on catalogued levels so far). run_regB.sh (b1, b3, b4 [34,35] w=1/20, b2) queued after post.
  Tex: fill hooks for PLANC/REGIONC/REGB/PO/FULLRATES ready.
