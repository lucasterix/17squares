# RESULT le4-atlas-exact (wave E, item h4: exact basin membership of the U+0.02 atlas)

## label
le4-atlas-exact

## dir
/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le4-atlas-exact

## gate_report
atlas-exact: levels=68, exactly assigned=26 (tier 1: 12 = E1, Burns, L3, M2, Cantrell, 4.681690, 4.681980, 4.681990, 4.682716, 4.683028, 4.683484, 4.683831; tier 2: 14 = 4.686381, 4.688090*, 4.688103, 4.688111, 4.688437, 4.688469, 4.688648, 4.688954, 4.689288, 4.692759, 4.693320*, 4.693322*, 4.693327*, 4.693328*; * = not claimed before; every stored variant of these levels, 158 of 235, lies with a certified chart box in a certified open type; primary arb + independent mpmath.iv checker 946/946 claims, 233/233 negative controls), FLOAT only=0 (all 21 previously claimed memberships are now exact) + 1 partial (X000 4.682461: variant C425 exactly in S1.6 T_E1, far_pocket, W*=1/10; variant local_w0_284 in no type), no theorem=41, outside every certified window=41 levels + X000/local_w0_284: 4.682975 (B012), 4.683014, 4.683018, 4.683507, 4.685293, 4.685860, 4.687236, 4.687707, 4.688328, 4.688559, 4.688649, 4.689622, 4.689857, 4.689876, 4.690080, 4.690414, 4.691026, 4.691336, 4.691475, 4.691476, 4.691853, 4.692051, 4.692197, 4.692253, 4.692442, 4.692491, 4.692645, 4.692956, 4.693113, 4.693121, 4.693154, 4.693157, 4.693240, 4.693989, 4.694315, 4.694408, 4.694499, 4.694553, 4.694610, 4.694819, 4.695013 (FLOAT search; 38 of these 42 variants sit on the boundary of an existing type: degenerate forcing cells). Interval polish: Krawczyk 229/229 (two codes), exact feasibility 235/235 stored + 229/229 polished (two codes). Slack (min over variants): h-word hub Burns 0.132 deg (M2 1.001, others 2.4-6.2), S4.2 hub 5.37 deg, arch A 1.954 / A-ext 0.146-0.242 / A-far 0.016-0.149 deg, L3 Thm B 0.094 / B-bis 0.361 deg; chart radius r_cert 1.2e-3 (h-word w=0.15), 8.6e-4 (w=0.1 types), 2.7e-4 (4.693328); SEMI-E1: E1 delta <= 8.2e-41, L3 delta = 0.010495 -> radius 0.0195 (0.0235 at 17/500).

## summary
Task h4: turn the FLOAT basin memberships of the g4a atlas (68 KKT levels <= U+0.02, 235 stored stressed-graph variants) into exact statements.

Method. (i) Interval polish of every variant. Build the active contact system (vertex on face, vertex on wall) and run a 60-digit simplified Newton: 229/235 converge (residual < 1e-45; E1 gives U to 40 digits). A Krawczyk test encloses an exact contact configuration within 1e-40 of each converged polish (229/229). Every stored variant (centres scaled by 1+1e-9) and every polish (1+1e-30) is exactly feasible. Each of these steps was re-done by an independent mpmath.iv code, with negative controls. (ii) A FLOAT search of all word embeddings (8 D4 images) into the five certified open types: the S4.2 Burns word, the S4.2 pocket (= g4a h-word), the g4b arch type, the g4b L3 type and the S1.6 E1 word. Also the LOCAL-E1/SEMI-E1 chart distance. (iii) Exact evaluation of the type conditions on chart boxes around the polished data: T1 (hub/tilt domain, including listed one-degree family cells and S1.6's certified cell windows), T2/T3 (windows) and T4 (open octagon forcing cells). The boxes are r0, which covers the polish, the stored data and the feasible packing, and the largest certified radius r_cert. The primary uses python-flint arb. The independent checker uses mpmath.iv, parses the link tables from the certified sources, and checks the h-word also in g4a's M2 frame. Result: 946/946 claims, 233/233 negative controls.

Results. All 21 claimed memberships, FLOAT until now, are VERIFIZIERT-EXAKT for every stored variant. Five tier-2 levels not claimed before lie exactly in certified types: 4.688090 (h-word) and 4.693320/22/27/28 (g4b A-far/A-far-bis cells). X000 is half covered: variant C425 lies in S1.6's T_E1. So 26 of 68 levels (158 of 235 variants) are exactly assigned, 12 of them in tier 1. 41 levels and X000's second variant lie in no certified type. Only E1 and L3 lie inside SEMI-E1. L3 sits at chart distance 0.010495 from E1, just outside LOCAL-E1 and inside 3/100, so SEMI-E1 covers a chart ball of radius 0.0195 around L3, about 20x larger than its 0.1-deg word types. The tightest assignments are Burns and the A-far levels. Burns sits in the h-word type 0.132 deg from the hub-domain end; only 26 of its 57 variants lie in the full S4.2 type, and the other 31 fail link L2. The A-far levels sit 0.016-0.149 deg from their cell edges. For every word type the certified radius is half the angle window (8.6e-4 rad at 0.1 deg, 1.2e-3 at 0.15 deg).

Near misses (FLOAT). 38 of the 42 uncovered variants contain the word of an existing type (h-word 28, arch 7, S4.2 3) with hub domain and windows satisfied. In each, 1-4 forcing cells are degenerate: the margin is 0 to 60 digits, mostly a transverse axis with |m.D| = rho (a corner contact across the link). These basins lie on the boundary of the certified types. Two violate a window: 4.683014 (kinked block, 0.97 deg) and 4.694819. Two violate an arch cell. For the solver path this is the concrete list of missing local theorems. A boundary-branch (degenerate-link) extension of the h-word, S4.2 and arch certificates would reach almost all of the remaining atlas. Window-limited radii of 0.05-0.075 deg remain the K6 bottleneck.

## milestones
- (1) Interval polish -- reached. 229/235 converge to residual < 1e-45 (60 digits). Krawczyk (radius 1e-40): 229/229 in arb and 229/229 in the independent mpmath.iv checker; its own active-set detection agrees 229/229, and 46/46 controls are rejected. Exact feasibility: 235/235 stored (x(1+1e-9)) and 229/229 polished (x(1+1e-30)) in both codes; 235/235 squeezed controls are rejected.
- (2) Theorem conditions evaluated exactly at the basin data -- reached. 473 primary claims (embedding x certified domain) are verified at r0 and at r_cert. The checker verifies 946/946 (r0 and r_cert), including g4a's M2-frame h-word formulation and S1.6's certified cell windows.
- (3) Window slack in the theorems' own coordinates -- reached. runs/level_table.md|json, runs/level_slacks.txt and tex table: T1 distance to the domain [deg], T2/T3 window minus angle [deg], smallest cell margin [length] with the binding link, and the certified chart radius r_cert.
- (4) Scan of all 68 levels against every certified window -- reached. 5 new exact assignments, X000 partial, and 41 levels plus 1 variant in no type.
- (5) Negative controls -- reached. 233 membership controls (window, radius, roles, domain, delta, squeezed feasibility, tampered link tables) plus 235 squeezed and 46 Krawczyk controls: all behave.
- (6) KKT (multiplier) certificate of the enclosed contact configurations -- not reached. Not attempted; stationarity is FLOAT from the source optimisers.

## claims
- [VERIFIZIERT-EXAKT] Feasibility. For all 235 stored atlas variants, the float representative with centres scaled by 1+1e-9 is a packing of 17 closed unit squares in [0,(1+1e-9)L]^2. For the 229 variants whose polish converged, the polished rational data scaled by 1+1e-30 is a packing in [0,(1+1e-30)L_pol]^2. Evidence: code/polish.py (arb, octagon criterion) and code/feas_iv.py (mpmath.iv, explicit vertices, separating-axis projections): 235/235 and 229/229 in both; squeezed (1-1e-6) controls 235/235 rejected in both. Files: runs/polish_0_235.json, runs/feas_iv.json, data/polished_0_235.jsonl.
- [VERIFIZIERT-EXAKT] Krawczyk. For each of the 229 converged polishes, r independent active contact equations (r = rank, 29-52; other coordinates pinned at the polished rationals) have a unique exact zero in the box of radius 1e-40 around the polished point. Evidence: code/krawczyk.py (arb, 320 bit) 229/229; code/krawczyk_iv.py (mpmath.iv, own equations/Jacobian/active-set detection, agreeing 229/229) 229/229; controls (shifted centre, shifted equation) 46/46 rejected. Files: runs/krawczyk.json, runs/krawczyk_iv.json.
- [FLOAT] Polish. The dependent active contact rows also vanish at the Krawczyk zero: they are <= 4.4e-40 on the box, but exact vanishing is not proven. E1's polished side is 4.675530093604550951634111270483146648767 (= U to 40 digits). Six variants have float active sets inconsistent at tolerance 1e-7: L3 idx 64, Cantrell idx 78, and four of 4.688111. They are used unpolished (still exactly feasible, and exactly in their types at r0 = 1e-8).
- [VERIFIZIERT-EXAKT] Membership table. For each of the 26 levels E1, Burns, L3, M2, Cantrell, 4.681690, 4.681980, 4.681990, 4.682716, 4.683028, 4.683484, 4.683831, 4.686381, 4.688090, 4.688103, 4.688111, 4.688437, 4.688469, 4.688648, 4.688954, 4.689288, 4.692759, 4.693320, 4.693322, 4.693327 and 4.693328: every stored variant has a word embedding (D4 element, labelling) whose chart box of radius r_cert lies in a certified open type. The box bounds positions (length) and angles (radians) around the polished data. The types are S4.2 Def. def:type, the S4.2 pocket = g4a h-word, g4b Def. typeA (A, A-ext, A-far/A-far-bis cells), the g4b L3 type (B, B-bis) and S1.6 T_E1 with its certified cell windows. For E1 and L3 the certificate is instead a SEMI-E1 chart ball. r_cert >= 8.6e-4 except 4.693328 (2.7e-4), and is 0.034 for E1 and 0.0235 for L3. By Lemma 1 (tex) and the EXTERN type theorems, every packing whose word squares lie in such a box has L >= U+1e-5. For S1.6 the conclusion is L >= U+5e-6, or handover to SEMI-E1 in N_H. Evidence: primary code/member_arb.py (473 claims at r0 and r_cert); independent code/member_iv.py 946/946; code/nc.py 233/233. Files: runs/level_table.md, runs/level_table.json, runs/member_arb.json, runs/member_iv.json, runs/nc.json, tex/le4_atlas_exact.pdf.
- [VERIFIZIERT-EXAKT] Previously claimed memberships, now exact, with slack as minimum over variants (T1 deg / window deg / cell / r_cert):
  - E1 6/6: LOCAL-E1, SEMI-E1 (delta <= 8.2e-41) and S1.6 (handover cells 390/392/393/395, W* = 1/50).
  - Burns 57/57 in the h-word type: w=0.15, hub slack 0.132, cells >= 0.0295, r 1.2e-3. Burns 26/57 in S4.2 Thm 5.1: hub slack 5.37, cells >= 0.0023.
  - L3 3/3: g4b Thm B (0.094 / 0.1 / 0.0486 at link 11->0) and B-bis (0.361).
  - M2 10/10 in the h-word type: 1.001 / 0.15 / 0.1288.
  - Cantrell 4/4 in g4b Thm A: 1.954 / 0.1 / 0.2976.
  - 4.681690: h-word 2.428 / 0.0758.
  - 4.681980 / 4.681990 / 4.682716 in g4b A-ext: 0.159 / 0.146 / 0.242, cells >= 0.258.
  - 4.683028 / 4.683484 / 4.683831: h-word 3.00 / 3.18 / 3.32.
  - Tier-2 h-word levels 4.686381, 4.688103, 4.688111, 4.688437, 4.688469, 4.688648, 4.688954, 4.689288, 4.692759: hub slack 4.2-6.2, cells >= 0.017, r 1.2e-3.
- [VERIFIZIERT-EXAKT] New assignments.
  - 4.688090, 3/3 variants, in the h-word type: w=0.15, Burns-frame hub 45.69, T1 slack 4.81 deg, cells >= 0.105.
  - 4.693320, 4.693322, 4.693327 and 4.693328 lie in g4b's listed A-far/A-far-bis one-degree cells. Sorted tilts: (38.15, 50.66), (38.06, 50.68), (38.07, 50.68), (37.98, 50.69) deg. T1 slack 0.149 / 0.059 / 0.066 / 0.016 deg; cells >= 0.143.
  - X000 variant C425 lies in S1.6's T_E1: theta 46.868, phi7 36.148, far_pocket, window 1/10 (EXTERN, S1.6 RESULT table). T3 slack 0.092 deg, cell 0.0588, r_cert 8.7e-4.
- [VERIFIZIERT-EXAKT] Chart distance to E1 (LE1 Def. 4.1). E1 variants: delta <= 8.2e-41. L3 variants: delta = 0.010495 (upper and lower bounds agree in both codes). So L3 is inside SEMI-E1 (3/100, and 17/500) and outside LOCAL-E1 (1/100). All other 66 levels have delta >= 0.0580 (X000), next 0.107 (B012), by certified lower bounds min_g max_i min_j. Evidence: member_arb.e1_delta and member_iv.e1_delta_iv on exact E1 (K-elements at the isolating t0 interval); NC5 controls 5/5.
- [BEWIESEN] Lemmas 1-4 of tex/le4_atlas_exact.tex: membership transfer, octagon criterion (cited from B4/S4.2), scaled polish, chart radius. These are the human glue between the interval computations and the EXTERN type theorems.
- [FLOAT] The 31 Burns variants outside the full S4.2 type all fail link L2 (14->1). 11 fail only L2 (degenerate); the others also fail the chain links L4/L5 or the tilt windows. They are covered only through the pocket (h-word) type. Evidence: code/diag_burns.py, runs/diag_burns.json.
- [FLOAT] Near misses. The 41 uncovered levels plus X000/local_w0_284 are in no certified type; this is a search-based negative, not proven.
  - 38 of these 42 variants (28 h-word, 7 arch, 3 S4.2) embed with hub domain and windows satisfied, but 1-4 forcing cells are degenerate: the margin is 0 to 60 digits at the polished data, mostly transverse (corner contact).
  - 2 violate a window (4.683014: relative block angle 0.97 deg; 4.694819).
  - 2 violate an arch cell by 0.006-0.035 (4.691476, 4.692491).
  - Evidence: code/near_miss.py, code/summ_near.py, code/degen_axes.py; runs/near_miss_summary.txt, runs/degen_axes.json.

## key_numbers
- 68 levels / 235 stored variants. Exactly assigned: 26 levels / 158 variants (tier 1: 12 of 18; tier 2: 14 of 50). Partial: X000 (1 of 2 variants). None: 41 levels (76 variants incl. X000/local_w0_284).
- Previously claimed open-theorem memberships: 21. Exactly confirmed: 21. Refuted: 0. New: 5 levels (4.688090, 4.693320, 4.693322, 4.693327, 4.693328) + X000 C425.
- Polish: 229/235 converge (residual < 1e-45).
  - Polished sides: E1 4.675530093604550951634111270483146648767, Burns 4.677648294965133020, L3 4.678574827119890342, M2 4.678926432077856798, Cantrell 4.680125311319996641.
  - Active systems have 36-94 equations of rank 29-52.
  - Krawczyk 229/229 (both codes); contraction <= 4.4e-11; dependent rows <= 4.4e-40.
- Membership claims: primary 473 (embedding x domain), checker 946/946 (r0 and r_cert). Negative controls: 233 + 235 (squeezed) + 46 (Krawczyk), all rejected.
- Hub/tilt slack (deg, minimum over variants):
  - h-word: Burns 0.132, M2 1.001, 4.681690 2.43, 4.683028 3.00, 4.683484 3.18, 4.683831 3.32, tier 2 4.2-6.2.
  - S4.2 full: Burns 5.37.
  - Arch: A Cantrell 1.954; A-ext 0.159 / 0.146 / 0.242; A-far 4.693320 0.149, 4.693322 0.059, 4.693327 0.066, 4.693328 0.016.
  - L3: B 0.094, B-bis 0.361.
  - X000 in S1.6: 5.72.
- Certified chart radius r_cert (rad / length units): h-word w=0.15 1.2e-3; w=0.1 types 8.6e-4; S1.6 at E1 1.7e-4 (W*=1/50); 4.693328 2.7e-4. SEMI-E1: E1 0.034, L3 0.0235 (0.0195 at 3/100).
- Cell margins (minimum over variants): Burns h-word 0.0295 (S4.2 full 0.0023), M2 0.1288, L3 0.0486, Cantrell 0.2976, arch basins >= 0.258, 4.688103 0.017.
- Chart distance to E1: E1 <= 8.2e-41, L3 0.010495, X000 0.0580, B012 0.107; all other levels > 0.12.
- Near misses: DEGEN 38 (h-word 28, arch 7, S4.2 3), WINDOW 2, CELL 2.
- CPU: about 0.6 CPU-h of 3.

## open_issues
- The enclosed contact configurations are not certified as KKT points. Multiplier signs are FLOAT, from the source optimisers, and the exact vanishing of the dependent contact rows is FLOAT. "Basin" here means the stored variant together with its exactly checked neighbourhood and a nearby exact feasible packing.
- All negative statements ("outside every certified window", the near-miss categories) are search-based FLOAT. The float search is exhaustive over labellings for the relaxed float conditions, but it is not an exact exclusion.
- The certified types are used as stated by their strands (S4.2, g4a, g4b, S1.6, LOCAL-E1/SEMI-E1: all EXTERN).
  - S1.6's far_pocket window 1/10 for X000 C425 is taken from the S1.6 RESULT table, not re-derived from cert/far_pocket_final.jsonl.
  - The LE1 labelled frame is taken to be the frame of e1_exact.json. This is consistent, since E1 variants reach delta = 8.2e-41.
- Six variants with inconsistent float active sets were not polished: L3 idx 64, Cantrell idx 78, and four of 4.688111. Their float data are exactly feasible after 1+1e-9 and exactly inside their types at r0 = 1e-8.
- Burns's coverage for 31 of 57 variants rests on the pocket type, with only 0.132 deg hub slack. The A-far levels have 0.016-0.149 deg slack.
- Level status is per stored variant. Variants not stored in the atlas (other stressed graphs at the same level) are not covered by this check.

## cpu_hours_used
0.6

## next_steps
- Boundary-branch extension of link forcing. At a degenerate transverse axis, add the separation along that axis as an extra branch of the word LP. This would reach 38 of the 42 uncovered variants: 28 h-word, 7 arch and 3 S4.2 (4.682975 B012, 4.692442, 4.694553). Start with the tier-1 levels 4.683018, 4.683507, 4.685293, X000/local_w0_284 and B012.
- Extend the S4.2 pocket (h-word) certificate beyond Burns-frame hub 50.5 deg, for example to 51-52 deg (the [50.5, 50.625] strip is already listed as missing for w=0.15). This gives all 57 Burns variants real slack. Alternatively, cover the 31 L2-degenerate Burns variants with the boundary branch.
- Wider windows (K6). For 23 of 26 levels r_cert is window-limited (w/2). The top layer needs 0.8-3.8 deg of reach; hand the exact embeddings (runs/member_arb.json: type, D4 element, roles, r_cert) to N2/N4 as certified exclusion regions.
- Use SEMI-E1 (chart radius 0.0195) for L3 in the endgame table instead of the 0.1-deg word types.
- Optional: a KKT multiplier certificate (exact LP duals on the Krawczyk-enclosed contact configurations) to make "basin = local minimiser" exact.

## corrections_to_prior_work
- g4a atlas_table lists 4.688090 as "none". All 3 of its variants lie in the certified h-word type (w=0.15, T1 slack 4.81 deg, cells >= 0.105), VERIFIZIERT-EXAKT. g4a's h-word census (15 levels) missed it because the h-word is not tight there.
- g4a lists 4.693320, 4.693322, 4.693327 and 4.693328 as "none". They lie in g4b's certified A-far/A-far-bis cells (VERIFIZIERT-EXAKT).
- g4a says open types are missing for X000. One of its two variants (C425) lies in S1.6's E1 open type (far_pocket, W* = 1/10), VERIFIZIERT-EXAKT; the other variant does not.
- g4b "Basin membership: ... FLOAT" and g4a's FLOAT assignments are now VERIFIZIERT-EXAKT for all stored variants. The arch basins 4.681980 / 4.681990 / 4.682716 are also inside A-far/A-far-bis.
- "Burns: open type certified by S4.2" holds for 26 of the 57 stored Burns variants. All 57 are covered only via the pocket (h-word) type, whose hub domain ends 0.132 deg beyond Burns's hub (50.368 vs 50.5 deg, Burns frame).
- L3 is also covered by SEMI-E1: delta(L3) = 0.010495 < 3/100 (just above LOCAL-E1's 1/100). One L3 variant also lies in S1.6's T_E1 (cell 84, W* = 1/20, non-handover). Neither fact was recorded before.

## files
- code/lib.py (type definitions, float embedding search), code/scan_float.py, code/polish.py, code/krawczyk.py, code/member_arb.py (primary), code/member_iv.py, code/feas_iv.py, code/krawczyk_iv.py (independent checkers), code/nc.py (negative controls), code/make_table.py, code/near_miss.py, code/summ_near.py, code/degen_axes.py, code/diag_burns.py (FLOAT diagnostics), code/make_tex.py, code/make_manifest.py
- runs/level_table.md|json (the table), runs/level_slacks.txt, runs/member_arb.json, runs/member_iv.json, runs/feas_iv.json, runs/krawczyk.json, runs/krawczyk_iv.json, runs/nc.json, runs/polish_0_235.json, data/polished_0_235.jsonl, runs/scan_float.json, runs/near_miss_summary.txt, runs/degen_axes.json, runs/diag_burns.json
- tex/le4_atlas_exact.tex|pdf (English note: conventions, Lemmas 1-4, protocol, full table, near misses)
- MANIFEST.json (SHA-256 of every file)
