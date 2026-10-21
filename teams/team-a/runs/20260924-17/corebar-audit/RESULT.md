<!-- Materialized by the Team A spawner from the worker's structured final output (wf_7947573d-526). -->

# Result: corebar-audit (non-author audit of the master's COREBAR-CEILING)

Overall: **SOUND. There is no load-bearing objection; D1-D4 are bookkeeping, evidence and wording repairs. Every exact claim of COREBAR-CEILING was recomputed independently, and every stated limitation was confirmed exactly. The pair/wall failure is now backed by a proved lemma covering all ten overlaps. There is no bound change: 461300/99853 < s_17 <= U. G and OPT remain open.**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** non-author audit delivered for the master candidate COREBAR-CEILING (RR-033). See the verdicts below. Findings resolved by proof are in resolve/corebar-audit-f*.
- **Exact meaning.** Any exclusion method that uses only the core-bar model's constraints cannot exclude L = 2337/500 < U. Those constraints are: containment, owned closed bars against full squares, tilted-pair disjointness, S1, S2 and the rank/width screens. By monotonicity, it also cannot exclude any L' in [2337/500, V].
- **What it does not mean.** Nothing about actual packings (ten full-square pairs overlap), nothing about the all-chord or contained-pair models (they fail), and nothing about G or OPT.
- **Gain against the ACCEPTED scopes:** none. This is verification of a method obstruction (Nachgewiesene Grenze eines Ansatzes, candidate).
- **Proposed decision:** hand it to the master for admission. The same adversary role next audits JOINT_CEILING and ADAPTIVE_CORE (queue revision 22).

## Verdicts

- **V1 reconstruction of 17 rational centres and frames**: SOUND. The TeX table (integers/10^9) is identical to WITNESS_SIMPLE.json. Frames A, F and H have c^2+s^2=1 exactly. Near-axis indices are {1,2,6,9,10,11,12,14,15,16}; tilted are {0,3,4,5,8,13} (F) and {7} (H). L=2337/500 and sigma=3937/4000. The package MANIFEST hashes match.
- **V2 the 320 bar-versus-full tests**: SOUND. 10 near squares x 2 closed bars x 16 full squares. All margins are strictly positive; the minimum is 337/125000000. A support-function formula agrees with an explicit-vertex formula on every test.
- **V3 the 21 T-pair tests**: SOUND. Exact full disjointness of the seven tilted squares. The minimum margin is 337657428568897/125304778848250000000.
- **V4 the 45 S1 and 70 S2 tests**: SOUND. S1 minimum 337/125000000. S2 minimum 9690073188110319/3001342794656000000000, attained at pair (1,7). The forms match the accepted S1 (C14-FOUND/MASTER_LEMMAS) and S2; K=(1+W)/2 with W=w(1-eps^2/2)-|c-s|eps and c*=1-eps^2/2 exactly.
- **V5 width screens CM9, H16-R3, H16W105 and FC1-RANK**: SOUND. The top three widths are all wF=705919163033/501219115393. The FC1 right-hand side 2915495672245/705919163033 is < L. Seven unsigned tilts are > 1/64 exactly. The screens apply at L<=V.
- **V6 overlap of the full squares**: SOUND. Exactly ten near-tilted pairs overlap, with the same exact margins as EXACT_CHECK.json. g(Q0,Q10) < -1/1000. All near-near pairs are disjoint at angle 0.
- **V7 uniform perturbation bounds at rho=1e-8**: SOUND. The Lipschitz argument was re-derived: sqrt2 rho per projection, 2 sqrt2 rho < 3 rho per gap, rho per wall, and < 3 rho per S1/S2 option (l1 coefficient norm). All margins exceed their losses and the overlaps stay below -3 rho. A sampled exact control of 24 poses (control only) moved no minimum by more than 2.82e-8.
- **V8 exact comparison L < U**: SOUND. 2337/500 < 9351/2000. My own Sturm count finds exactly one root of the reference polynomial in (9351/2000, 11689/2500], with a sign change. Also 461300/99853 < L. Identifying this root with E1's side is inherited (E1 inherited-exact).
- **V9 model definition and boundary conventions**: SOUND. The rows are M1-M6 (containment, closed bars vs closed full squares, T-T, S1, S2, rank). Closed bars with positive margins are stronger than ATC's open-chord requirement. The model is feasible for every L' in [2337/500, V]. New exact fact: every overlap equals the S2 slack Delta_j minus that pair's S2 margin, lies along the tilted normal, and sits in a near-square corner.
- **V10 the stronger all-chord model fails**: SOUND. The author's point and my second point lie strictly in int Q0 and int Q10, on a vertical line through square 12's open core (open-chord convention). The strip hits (0,10)->12, (7,10)->9, (9,13)->10 and (12,13)->10 are identical to the author's.
- **V11 the exact pair/wall tests fail**: SOUND. Confirmed without the unaudited exact_rotation tool. Lemma PW (proved) uses the containment tilt bound t <= (50/13)delta. PW1 certifies 9 of 10 overlapping pairs and PW2 certifies all 10, with the near angle free (any theta). The E1V negative control fires no certificate. Note: D2: cite Lemma PW instead of, or alongside, exact_rotation (master-proof-audit-pending). D3: the rejection holds at the witness's tilted frames; with the frame of 3 freed to angle 0, pair (6,3) is feasible (gap 18454257/125000000).
- **V12 no ceiling for stronger models; stronger LP is a stopped null**: SOUND. The stronger LP has 658 rows (all pairs except (3,15) and (7,15)) with fixed branches, so it is not a lower bound. Its rational L exceeds U exactly. Every text checked (TeX, REPORT, gates, STATUS, checkpoint, RESULT_REVIEWS, claims, dispatch) calls it a stopped no-gain result and infers no stronger ceiling. W1/W3 and BS/VS are not used.
- **V13 statement of what the witness implies**: SOUND. For the typing (10 near, 7 tilted with frame domains containing F and H), rows M1-M6 alone cannot exclude any L' in [2337/500, V]. Nothing follows about packings, the all-chord, pair, shared-angle or corner models, G, or OPT.
- **V14 registry dependency list and review bookkeeping**: REPAIRABLE. The dependencies {E1,S2,FC1-RANK} omit the row sources ATC, C14-FOUND (S1), CM9, H16-R3 and H16W105, all accepted-master-audited. RR-033 records its category as final at validity 'reported'. Neither issue is load-bearing. Note: D1: list the row sources, or mark the rows as explicit hypotheses. D4: record method_obstruction as a conditional potential_category until admission.

## Report

corebar-audit: non-author audit of master candidate COREBAR-CEILING (RR-033)
Team A run 20260924-17, task A-20260924-015 revision 4 (queue revision 21, origin/main 10e8a54).
The harness refused a REPORT.md write, so this report is REPORT.txt. It is plain-text mathematics. No TeX engine and no Lean were run. The TeX was checked structurally (balanced environments, braces and math delimiters). The PDF text streams contain all 37 integers of six or more digits that appear in the TeX. This is a light consistency check, not a rendering check.
I am NOT an author of COREBAR-CEILING, ATC, S1, S2 or any row source. I read the author's check.py, check_scope.py, discover.py and simplify.py. I did not import or execute them.

0. PINS, STATUS, CONVENTIONS, INDEPENDENCE
Object: research/master/coreline-ceiling-20260924/ at 10e8a54. The 20 files match the package MANIFEST sha256 values (checked by audit_check.py).
Dependency status comes only from control/claims.json at 10e8a54:
- COREBAR-CEILING: master-proof-audit-pending (the object).
- E1: inherited-exact. It gives U as the unique root of the reference polynomial in (9351/2000, 11689/2500).
- ATC: accepted-master-audited. It is the source of the owned core-chord rows.
- C14-FOUND: accepted-master-audited. It is the source of S1 (MASTER_LEMMAS.tex, h16-c14-review).
- S2, CM9, H16-R3, H16W105, FC1-RANK, EXT461, WP147: accepted-master-audited.
- ROTATION-ARC / FREE-SQUARE-Q4 (the exact_rotation tooling): master-proof-audit-pending. I did NOT use them; see V11.
- G, OPT: unresolved.
Bounds: 461300/99853 < s_17 <= U. Outcome-open: E1 is never assumed to be optimal.
Conventions: squares are closed and admissible means interiors disjoint (boundary contact allowed). "Gap" g(R,S) is the largest separating-axis margin over the four edge normals: g >= 0 iff the interiors are disjoint, and g > 0 means the closed sets are disjoint. Core lines are lines that meet the OPEN axis core of side s = 3937/4000. eps = 1/64 and c* = 8191/8192 = 1 - eps^2/2 (checked exactly).
Independence: audit_check.py is my own Fraction code. It reads inputs with `git show` only. Margins use a support-function formula, and every pair is cross-checked against an explicit vertex formula. The TeX table is parsed separately from the JSON, and the two must agree.

1. RECOMPUTATION (brief item 1). All exact, all asserted.
1.1 Centres and frames. The TeX table (integers/10^9) is identical to WITNESS_SIMPLE.json for all 17 squares. The frames satisfy c^2+s^2=1 exactly. A=(1,0); F and H have c,s>0. Near-axis indices (A) = {1,2,6,9,10,11,12,14,15,16}. Tilted indices = {0,3,4,5,8,13} (F) and {7} (H). L = 2337/500, sigma = 3937/4000.
1.2 Containment. There are 68 vertices. The minimum wall margin is 337/250000000 (> 1/10^6).
1.3 Bars against full squares. There are 10 near squares x 2 closed bars x 16 other full squares = 320 tests. The minimum is 337/125000000 (> 2/10^6).
1.4 Tilted pairs. There are 21 full-square tests. The minimum is 337657428568897/125304778848250000000 (> 2/10^6).
1.5 S1. There are 45 near pairs, and max(|dx|+eps|dy|, |dy|+eps|dx|) - 1 has minimum 337/125000000. This is exactly the accepted S1 of MASTER_LEMMAS (8 signed options).
S2. There are 70 near-tilted pairs, with K = (1 + w c* - ||c|-|s|| eps)/2. The minimum is 9690073188110319/3001342794656000000000 (> 3/10^6), attained at pair (1,7). K equals the registry S2 constant (1+W)/2 with W = w(1-eps^2/2) - b eps. Here b = |c-s| = ||c|-|s||, because c,s>0 and the frames are exact, so w_lo = w. The four S2 option values |u.d|, |Ju.d|, |dx|+eps|dy| and |dy|+eps|dx| are the maxima of the registry's 12 signed options.
1.6 Width screens. The widths are wF = 705919163033/501219115393 (~1.4084, six squares), wH = 656134801807/468959811665 (~1.3991, one square), and 1 for the ten near squares. w(1) > 2289/2000 (CM9), w(2) > 5479/5000 (H16-R3), w(3) > 21/20 (H16W105). FC1-RANK: 2 + 3/wF = 2915495672245/705919163033 < L, with L - rhs = 191985247885621/352959581516500. Seven unsigned tilts exceed 1/64 exactly (sin t = min(c,s) > 1/64 > sin(1/64)). These screens are necessary conditions stated at L <= V, and L < V.
1.7 Overlap. Exactly ten full-square pairs overlap: (0,10) (0,14) (1,7) (3,6) (3,15) (4,16) (7,10) (7,15) (9,13) (12,13). The margins are identical to EXACT_CHECK.json. g(Q0,Q10) = -54288271390191753/50121911539300000000 < -1/1000. Every overlap is a near-tilted pair. All 45 near-near full pairs are exactly disjoint at angle 0 (minimum gap 337/125000000).
1.8 Uniform perturbation (rho = 1e-8, each centre coordinate independently, frames and L fixed). The TeX argument is correct:
- A vertex projection on a unit normal moves at most (|nx|+|ny|) rho <= sqrt2 rho.
- Two-body gaps move at most 2 sqrt2 rho < 3 rho (since 8 < 9).
- Walls move at most rho.
- The S1/S2 options move at most 2rho(1+eps) or 2 sqrt2 rho, both < 3 rho. "Coefficient norm" here means the l1 norm.
- Widths and K are fixed.
Every minimum exceeds its loss, and every overlap stays below -3 rho, so the conclusions hold on the whole closed box. Sampled exact control (control only, NOT proof): 24 perturbed poses (16 at box corners). The largest change of any minimum was 705919163033/25060955769650000000 (about 2.82e-8, which is <= 3e-8). All ten overlaps persist.
1.9 L < U. 2337/500 < 9351/2000. For the reference polynomial (reference_U.json), the signs at 9351/2000 and 11689/2500 differ, and my own Sturm sequence counts exactly one root in (9351/2000, 11689/2500]. Hence 2337/500 < 9351/2000 < U. Also 461300/99853 < 2337/500, so the witness side lies inside the accepted open interval. Nothing accepted is contradicted. That this root is E1's side is inherited (E1: inherited-exact).

2. MODEL DEFINITION (brief item 2)
Exactly the rows of TeX Theorem items 1-6 (the discovery LP has the same 524 rows: 68 wall, 320 bar, 21 T-pair, 45 S1, 70 S2):
(M1) every full square Q_i is in [0,L]^2;
(M2) for each near i at angle 0, the closed bars V_i and H_i are disjoint from every full Q_j, j != i;
(M3) exact full disjointness among the seven tilted squares at their fixed frames;
(M4) S1 on all 45 near pairs;
(M5) S2 on all 70 near-tilted pairs, with the eps-uniform constant K;
(M6) the CM9, H16-R3, H16W105 and FC1-RANK width screens.
NOT in the model:
- full near-tilted disjointness (only the bars and S2);
- full near-near disjointness (only the bars and S1). The witness satisfies it anyway;
- chords of OTHER squares on near-core lines (the all-chord model);
- any link between the near angle used in the bars (0) and the angle range in S2 (|tau|<=eps).
Boundary conventions. ATC (as admitted) requires the OPEN owned chord on each line through the OPEN core to miss the other squares' open chords. At tau=0 the union of those chords is the open bar (x0-s/2, x0+s/2) x (y0-1/2, y0+1/2). The model uses CLOSED bars against CLOSED full squares with strictly positive margins. That is stronger than necessary, so open-versus-closed boundaries cannot matter. Chord containment follows from M1. At tau=0 the lines through the core edges are covered as well. "Densifying owned core lines cannot remove the witness" is correct: every such line, in the continuum, is covered by M2.
Monotonicity (proved here): the same data satisfy M1-M6 in [0,L']^2 for every L' >= 2337/500. M1 only relaxes, and FC1-RANK is monotone in L. So the model excludes no L' in [2337/500, V].
Mechanism (new exact fact). For each of the ten overlaps, the S2 option that passes is a normal of the tilted square, and the exact full margin is attained along that same normal:
g = (S2 value) - Delta_j, Delta_j = (w_j eps^2/2 + ||c|-|s|| eps)/2 (asserted exactly).
The values are Delta_F = 8921224545817/8211973986598912 (~1.086e-3) and Delta_H = 13022373572879/7683437554319360 (~1.695e-3). Since the bar margins are positive, each overlap lies in a corner of the near square, outside both bars. The witness therefore lives exactly in the eps-slack of S2, inside the uncovered corners.

3. LIMITATIONS (brief item 3), checked just as aggressively
3.1 The all-chord model FAILS. Confirmed exactly. The author's point (543598670930722078873/192525309084000000000, 117905156220784549449/32086854486500000000) lies strictly inside int Q0 and int Q10, and |x - x12| < s/2. My own clipping produces the same vertex average, and a second, differently weighted point also verifies strictly. Under the OPEN-chord convention (correction 9), the open chords of Q0 and Q10 on the vertical line x = z_x overlap, and that line meets square 12's open core. Over all ten overlap regions, the strip hits are (0,10)->12, (7,10)->9, (9,13)->10 and (12,13)->10 (vertical in every case). This is identical to ALL_CHORD_STRIP_CHECK.json. The other six overlap regions miss every near core strip.
3.2 The pair/wall tests FAIL. Confirmed independently of the unaudited exact_rotation tool, and extended from the author's three pairs to all ten.
Lemma PW (proved). Fix p_i, p_j and u_j. Let delta = min(x_i, y_i, L-x_i, L-y_i) - 1/2. If Q_i(theta) is contained in [0,L]^2, its unsigned tilt t satisfies w(t) = cos t + sin t <= 1 + 2 delta. By concavity, w(t) >= 1 + (sqrt2-1)(4/pi) t >= 1 + (13/25) t, so t <= e' := (50/13) delta.
PW1: if some z in int Q_j has |z-p_i|_inf + e' < 1/2, then z lies in int Q_i(theta) for every contained theta, because |R_{-tau} v - v| <= |tau||v| and |v|_2 < 1.
PW2: along a normal of j, |n.d| >= K'. Along a normal of i, |dx| + e'|dy| (or |dy| + e'|dx|) must reach K'. Here K' = (1 + w(1-e'^2/2) - ||c|-|s|| e')/2, using cos(t_j - tau) + sin(t_j - tau) = w cos tau + (s-c) sin tau. If all four option values are < K', no angle of i works.
Result: PW1 certifies 9/10 overlapping pairs (all except 16-4), with e' = 337/65000000. PW2 certifies all 10, including 16-4 (e' ~ 4.806e-3, option excess ~ -7.67e-4). This covers the author's (6,3), (10,0) and (15,7).
Negative control: neither certificate fires on any of the 70 near-tilted pairs of E1V, an actual packing at V. Consequently the witness fails every model that contains exact pair-plus-wall feasibility for any one of these ten pairs, with the near angle free (any theta).
SCOPE NOTE N1: the rejection holds at the witness's tilted frames (the tilted orientation domain here is a single point). With the tilted frame freed, pair (6,3) is feasible at the same centres: Q3 at angle 0 has gap 18454257/125000000 to Q6, and both squares are contained. The TeX sentence "exact contained pairwise orientation feasibility ... rejects it" should say "at its tilted frames".
3.3 No ceiling is inferred for the stronger models. The TeX, REPORT.md, STRONGER_GATE.md, STATUS.md, the checkpoint REPORT/TEAM_A_NEXT/TEAM_B_NEXT, RESULT_REVIEWS RR-033, claims.json and both dispatch queues all state that the stronger models REJECT the witness and are not capped. None asserts an all-chord, contained-pair or corner ceiling.
3.4 The stronger LP is a stopped null. stronger/SELECTED_ROWS has 658 rows: the 524 above plus 134 full pairs, with exactly (3,15) and (7,15) omitted. It fixes one reference branch per disjunction, so its optimum is not a lower bound for that model. Its rationalized L exceeds 9351/2000 and also exceeds U (exact sign test against the reference polynomial). Every text calls it a no-gain or stopped result, "NOT a dual bound or impossibility theorem". No text says otherwise.
3.5 W1/W3 and the BS/VS package are NOT used anywhere in COREBAR-CEILING. The only SAC17 link is the choice of the two omitted pairs in the stopped stronger LP, which is labelling, not a lemma use. Their scope therefore stays exactly as in our run-15 cross-audit (W3 side condition <n0,z-a> >= 0; W1 zero-coordinate rows are not inert).

4. WHAT THE WITNESS IMPLIES / DOES NOT IMPLY (brief item 4)
IMPLIES (proved). Fix the typing: ten near squares with |tau| <= 1/64 (the witness uses tau = 0) and seven tilted squares whose frame domains contain F (six) and H (one), with centres anywhere in the witness's 1e-8 box. Any argument whose only inputs are the rows M1-M6 cannot exclude any side L' in [2337/500, V]. In particular it cannot exclude L = 4.674 < U, and it cannot prove L >= U on a case containing this typing. Adding any accepted scalar bound (EXT461, WP147) or any C14/F15/SI20/ATCBOX77 hypothesis changes nothing: those are either satisfied or vacuous (the witness has seven tilts).
DOES NOT IMPLY:
- anything about actual packings (ten overlaps) or about construction below U;
- anything about the all-chord model (3.1) or exact pair/wall models (3.2);
- anything about models with shared near angles, or with full corner or full-square rows;
- anything about other typings or frames;
- anything about SHARED-ANGLE or ROTATION-ARC rows;
- anything about G or OPT.
The stopped stronger LP proves nothing.

5. DEFECTS (none load-bearing)
D1 (REPAIRABLE, bookkeeping). The registry dependencies are {E1, S2, FC1-RANK}. The truth of the ceiling needs only E1's root enclosure. Its relevance (that the rows are valid necessary conditions) also rests on ATC, C14-FOUND (S1), CM9, H16-R3 and H16W105. All are accepted-master-audited. Repair: list them, or state that the rows are explicit hypotheses.
D2 (REPAIRABLE, evidence). The three pair/wall failures were produced with the unaudited exact_rotation tool (master-proof-audit-pending). Replace or supplement them with Lemma PW (section 3.2), which is proved here and covers all ten pairs.
D3 (REPAIRABLE, wording). Scope note N1: the pair/wall rejection holds at the witness's tilted frames.
D4 (minor, bookkeeping). RESULT_REVIEWS RR-033 sets contribution_category=method_obstruction at validity "reported". By RESULT_REVIEW.md this should be a conditional potential_category until admission.

6. VERDICTS
V1 reconstruction: SOUND. V2 320 bar tests: SOUND. V3 21 T-pair tests: SOUND. V4 45 S1 + 70 S2 tests: SOUND. V5 width screens: SOUND. V6 overlap: SOUND. V7 perturbation: SOUND. V8 L<U: SOUND. V9 model definition and boundaries: SOUND. V10 all-chord failure: SOUND. V11 pair/wall failure: SOUND (evidence repaired, D2/D3). V12 no stronger ceiling / LP null: SOUND. V13 implication statement: SOUND. V14 registry dependencies: REPAIRABLE (D1).
Overall: SOUND, with no load-bearing objection.

7. REPLAY
From the worktree root:
/opt/homebrew/bin/python3 teams/team-a/runs/20260924-17/corebar-audit/audit_check.py
Expected last line: "AUDIT PASS: 17 centres, 320 bar, 21 T-pair, 45 S1, 70 S2, rank screens, 10 overlaps, perturbation, L<U, all-chord failure, pair/wall failures, E1V control, 5 mutations".
The run takes about 2 s on one process and writes AUDIT_RESULT.json. The output is deterministic: sha256 7fc89368df3a1690cb24f67eef3d80a0b35dffc5ddf43b8356e6ea6cdf7a1758.
Controls:
- E1V (Team B 49d4f23 e1_rational_at_V.json, whose L and squares fields are identical to master e1v.json) is an actual packing at V. All 136 gaps are >= 0, it passes M1-M6, and neither PW certificate fires.
- Five mutations are detected.
Never use python -O.

8. RELEVANCE
Validity stage: non-author audit delivered. The result is SOUND, with the bookkeeping, evidence and wording repairs D1-D4. Master admission is pending.
Exact gain against ACCEPTED scopes: none. There is no bound, class or coverage change, and 461300/99853 < s_17 <= U is unchanged.
The new exact facts are verification plus:
- (a) the S2-slack/corner mechanism of all ten overlaps;
- (b) all ten pairs fail exact pair+wall with the near angle free (Lemma PW);
- (c) the model admits every L' in [2337/500, V].
Proposed category (conditional): method_obstruction / "Nachgewiesene Grenze eines Ansatzes", a candidate pending admission.
Remaining gap: no all-chord, pair, shared-angle or corner model is capped. G and OPT are open. The unrestricted mixed-angle complement remains.
Proposed decision:
- admit in the stated scope after D1-D3;
- no LP rerun and no optimisation;
- any K7 reopening must add a genuinely new row. PW2 (wall-pinned tilt bound feeding S2) is one exact candidate, but no below-U test of it was run or is claimed.
