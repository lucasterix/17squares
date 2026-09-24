<!-- Materialized by the Team A spawner from the worker's structured final output (wf_6ee56d0d-3ff). -->

# Result: joint-audit (non-author; JOINT_CEILING and ADAPTIVE_CORE)

Overall: **SOUND: no load-bearing objection. JOINT_CEILING and ADAPTIVE_CORE are correct in their stated scopes. Only bookkeeping and wording repairs remain (R1-R4, W1). No bound change: 461300/99853 < s_17 <= U. G and OPT are open.**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** non-author audit delivered for two master candidates: COREBAR-CEILING, now carrying the JOINT_CEILING witness, and WALL-ADAPTIVE-CORE. Both are SOUND, with bookkeeping and wording repairs only (see the verdicts). Findings are resolved in resolve/joint-audit-f*.
- **JOINT_CEILING meaning.** For its typing (10 near-axis squares at tau = 0, 6 squares at frame F, 1 at frame H), no argument using only M1-M7 can exclude any L' in [2337/500, V]:
  - M1-M6 are containment, the bars, T-T disjointness, S1, S2 and the width/FC1 screens;
  - M7 is the 136 orientation-distance inequalities.
  - The stronger all-chord model fails on the witness. Nothing is implied about actual packings, the corner/all-chord models, full pair geometry, or G and OPT.
- **New exact facts (audit):**
  - The wall-adaptive filter rejects 9 of the 10 full-square overlaps of the joint witness at L = 4.674, and 6 of them independently of L.
  - It fires on no ordered pair of E1V (at V) or of E1 (at U). So it discriminates the joint model without touching the known packing.
- **Gain against the ACCEPTED scopes:** none. This is verification of a method obstruction (joint model) plus an audited candidate filter (wall-adaptive cores).
- **Proposed decision:** hand both to the master for admission. The wall-adaptive filter is already part of the consumer-design-v2 filter sequence (running).

## Verdicts

- **A1 Recompute JOINT_CEILING: 17 centres and frames, 68 containment vertices, 320 bar, 21 T-pair, 45 S1, 70 S2, width/rank screens, 136 orientation-distance inequalities, 10 overlaps, L<U**: SOUND. All values are exact and match the TeX and EXACT_CHECK.json. Minima: wall 337/250000000, bar 337/125000000, T 135100872222447/50121911539300000000, S1 337/125000000, S2 48448594047063051/15006713973280000000000, (7) 84250113569/15625000000000000. FC1 rhs 2915495672245/705919163033 < L. g(Q0,Q10) = -18260789087272867/125304778848250000000. Sturm finds exactly one root of the reference polynomial in (9351/2000,11689/2500], so 2337/500 < U.
- **A2 Perturbation margins (rho=1e-8), model definition, new rows, old-witness rejections**: SOUND. Lipschitz losses re-derived: sqrt2 rho per projection, less than 3rho per gap or S1/S2 option, rho per wall margin; for (7), r-b > 6.74e-7 > 3rho. 660 rows = 524 identical c73df17a rows + 136 new orientation_distance rows, each exact unit and each a sufficient realization of (7). The witness satisfies all 660. (7) is re-derived by SAT. The old witness fails (7) exactly at (0,10) and (7,15). E1V passes M1-M7. 5 mutations are detected.
- **A3 Stronger all-chord model fails at the emitted point; no ceiling is claimed for it**: SOUND. P lies strictly in int Q0 and int Q10, with |P_x-x12| < sigma/2; my own second point also verifies. Exact strip-hit enumeration gives (0,10)->12, (7,10)->9, (9,13)->10 and (12,13)->10, with no self-hits. No text claims a stronger-model ceiling, and no stronger LP is shipped.
- **A4 Statement of what the witness implies and does not imply**: SOUND. For the stated typing, no argument using only M1-M7 can exclude any L' in [2337/500,V], by monotonicity. All ORIENTATION-PATH consequences hold at the witness (rank through FC1 M6). Nothing follows about actual packings, all-chord, corner or full-pair geometry, the wall-adaptive filter, G or OPT. Note: W1: the prose '(1+cos delta+sin delta)/2' should state that delta is reduced to [0,pi/2]. The displayed (7) is correct.
- **B1 Top-wall width bound**: SOUND. The vertical extent is |cos|+|sin| for every angle. Containment and the closed bound a'_y >= a_y-rho give w/2 <= H. The hypothesis H>=1/2 is harmless.
- **B2 Interior inclusion of the axis core**: SOUND. On each unit edge normal, the axis square of side 1/w has support 1/2, and beta <= 1/w. The 116-sample exact control (control only) passes.
- **B3 Translated obstacle inner-square proof with genuine unit frames**: SOUND. The centre error projects to at most 2sqrt2 rho, and |u'.Ju| <= sqrt2 rho because u and u' are exact units. 3rho+kappa(1+3rho)/2 = 1/2-27rho^2/2 < 1/2 is checked exactly. F is exactly unit. The 80-sample control passes.
- **B4 All-angle, closed-box scope**: SOUND. Square 10's angle is free. Closed l_inf boxes of rho=1e-6 cover centres 0 and 10 and frame 0 (any quarter-turn representative) for container sides L<=4.674. Square 0's frame is not free, and square 0 need not be contained.
- **B5 Exact rectangle SAT computation; only centres 0 and 10 and frame 0 used**: SOUND. beta=125000000/125000587 and kappa=999991/1000000. The margin -1080164133655021138260277/7831585454968216961375000000 < 0 is confirmed by two formulas. Only p10, p0, F, L and rho enter; the other 15 poses are unused. E1 controls pass: E1V 160 (author's, reproduced) and 272x2 (mine), and E1 at U 272. Extension: at L=4.674 the filter fires on 9 of 10 overlaps, and 6 pairs fire at every container side (e.g. 1<-7 with margin about -1.68e-3).
- **B6 Role as a discriminator, not a si12 consumer**: SOUND. REPORT.md, TEAM_A_NEXT, the claims file, the TeX, STATUS and checkpoint-08 all deny a si12 consumer or a global bound. The lemma rejects the joint witness, which M1-M7 admits.
- **Registry, review and provenance bookkeeping**: REPAIRABLE. R1: the COREBAR-CEILING dependency list omits ATC, C14-FOUND, CM9, H16-R3, H16W105 and the source of (7). R2: RR-036 records its category as final at validity 'reported'. R3: the WALL-ADAPTIVE-CORE statement should say 'whose centre is at distance at most H'. R4: no simplification script is shipped; the rule was reproduced exactly here. Note: Edit the claims.json and RESULT_REVIEWS entries and add the simplify rule. None of this is load-bearing.

## Report

joint-audit: non-author audit of JOINT_CEILING (versioned COREBAR-CEILING) and ADAPTIVE_CORE (WALL-ADAPTIVE-CORE)
Team A run 20260924-18, task A-20260924-015 revision 5 (queue revision 22, origin/main 7acccd2).
This is a versioned addendum by the existing corebar adversary. The run-17 corebar-audit verdict on the ORIGINAL witness (SOUND, D1-D4) is separate and unchanged. The harness refused a REPORT.md write, so this report is REPORT.txt.
No TeX engine and no Lean were run. The TeX was checked structurally only: environments, braces, $ and \[ \] balance. All 39 (JOINT_CEILING) and 13 (ADAPTIVE_CORE) integers with six or more digits in the TeX also occur in the decompressed PDF streams. This is a light consistency check, not a rendering check.

OVERALL: SOUND. There is no load-bearing objection. Every exact claim was recomputed with my own Fraction code, and every stated limitation was confirmed. The repairs are bookkeeping and wording only (R1-R5 below).
New exact facts:
(i) the wall-adaptive filter rejects 9 of the 10 full-square overlaps of the joint witness at L=4.674, and 6 of them independently of L, through the left and bottom walls;
(ii) the lemma fires on no ordered pair of E1V (at V) or of E1 at U.
No bound change: 461300/99853 < s_17 <= U. G and OPT stay open.

0. PINS, STATUS, CONVENTIONS, INDEPENDENCE
Object: research/master/joint-model-20260924/ at 7acccd2. All 21 files match MANIFEST sha256, and every file is byte-identical at the producer commit 1a66aa9b. PROVENANCE is confirmed: discover.py differs from the c73df17a coreline discover.py (sha256 a0adac46..., verified) only by the 136-row block.
Dependency status is taken only from control/claims.json at 7acccd2:
- COREBAR-CEILING: master-proof-audit-pending. Object of Part A; the registry id now carries the joint witness.
- WALL-ADAPTIVE-CORE: master-proof-audit-pending. Object of Part B.
- E1: inherited-exact. U is the unique root of the reference polynomial in (9351/2000, 11689/2500).
- ATC: accepted-master-audited. Source of the bars (owned core chords).
- C14-FOUND: accepted-master-audited (source of S1).
- S2: accepted-master-audited.
- CM9, H16-R3, H16W105, FC1-RANK, F15, EXT461, WP147: all accepted-master-audited.
- SHARED-ANGLE, ATC-CROSS, ATCBOX77: accepted-master-audited. Used for scope comparison only.
- ORIENTATION-PATH: master-proof-audit-pending. NOT used as a dependency. I re-derive (7) myself and check its consequences directly on the data.
- G, OPT: unresolved.
Conventions:
- Squares are closed. Admissible means disjoint interiors; boundary contact is allowed.
- g(R,S) = max over the 4 edge normals n of R and S of |n.(c_S-c_R)| - h_R(n) - h_S(n). This is the SAT margin: g>=0 iff the interiors are disjoint, g>0 iff the closed sets are disjoint, and g<0 iff the interiors intersect.
- Core lines are lines that meet the open axis core of side sigma=3937/4000.
- eps=1/64 and c*=8191/8192=1-eps^2/2.
- rho is always an l_inf bound per coordinate.
Independence: joint_audit_check.py is my own code, and it reads its inputs only with `git show`. Every SAT margin is computed two ways, by a support-function formula and by an explicit-vertex formula, and the two must agree exactly. I READ the author's check.py, check_adaptive.py, check_stronger.py and discover.py. I did not import or execute them. I reran no LP or optimisation.

PART A: JOINT_CEILING
A1 Recomputation (all exact, all asserted)
- Centres and frames. The TeX table (integers/10^9) equals WITNESS_SIMPLE.json for all 17 squares. The frames A, F=(320868544865,385050618168)/501219115393 and H=(376373021103,279761780704)/468959811665 are exactly unit. The frames also equal the E1V frames.
- Near set A={1,2,6,9,10,11,12,14,15,16}. Tilted set T={0,3,4,5,8,13} (F) and {7} (H). L=2337/500.
- Containment: 68 vertices. Min wall margin 337/250000000.
- 320 bar/full tests: min 337/125000000.
- 21 T-pair tests: min 135100872222447/50121911539300000000.
- 45 S1 tests: min 337/125000000.
- 70 S2 tests: min 48448594047063051/15006713973280000000000, at pair (1,7). K equals the registry S2 constant exactly, and the 4-term max equals the max of the 12 signed options.
- Widths: the top three are all 705919163033/501219115393. They exceed the CM9, H16-R3 and H16W105 thresholds. FC1 rhs = 2915495672245/705919163033 < L. Exactly 7 tilts exceed 1/64.
- 136 orientation-distance inequalities (7): all hold. Min squared margin 84250113569/15625000000000000, at pair (2,6). r^2 < 36 and b < 2.
- Overlaps: exactly ten full-square pairs overlap, (0,10) (0,14) (1,7) (3,6) (3,15) (4,16) (7,10) (7,15) (9,13) (12,13). All are near-tilted pairs. g(Q0,Q10) = -18260789087272867/125304778848250000000 < -1/10000.
- Every minimum stated in the TeX and in EXACT_CHECK (including all 136 rows) equals mine.
- L<U exactly: 2337/500 < 9351/2000. My own Sturm sequence counts exactly one root of the reference polynomial in (9351/2000, 11689/2500], with a sign change. Also 461300/99853 < L. That this root is E1's side is inherited.

A2 Perturbation and model
- Perturbation at rho=1e-8 (re-derived):
  - a projection moves at most sqrt2 rho;
  - a gap moves less than 3rho;
  - a wall margin moves at most rho;
  - an S1/S2 option moves less than 3rho;
  - for (7), r-b > min(r^2-b^2)/8 = 6.74e-7 > 3rho;
  - all overlaps stay below -3rho.
- A 16-pattern exact corner control (control only) moved no minimum by more than 2.81e-8.
- Model:
  - M1 containment;
  - M2 closed bars against full squares;
  - M3 T-T disjointness;
  - M4 S1;
  - M5 S2;
  - M6 width and FC1 screens;
  - M7 (NEW) the 136 inequalities (7).
- Rows. SELECTED_ROWS has 660 rows. 524 are identical in row, rhs, tag and order to the c73df17a rows. The 136 new orientation_distance rows are +n at j and -n at i, with n an exact unit vector and rhs=(1+|ui.uj|+|Jui.uj|)/2. Each is a sufficient realization of (7), and the witness satisfies all 660.
- I re-derived (7) by SAT and support functions. E1V passes M1-M7 as a consistency control.
- The old witness fails (7) exactly at (0,10) and (7,15), matching OLD_WITNESS_REJECTIONS. The new witness changes centres 0,4,5,7,8,10,16.
- WITNESS_SIMPLE is reproduced exactly from WITNESS.json by the coreline simplify rule. No script for this is shipped (R4).
- All 5 mutations are detected.

A3 The stronger all-chord model FAILS
- The author's point lies strictly in int Q0 and int Q10, and |P_x-x12| < sigma/2.
- My own second point also verifies.
- Full exact enumeration of the strip hits gives (0,10)->12, (7,10)->9, (9,13)->10 and (12,13)->10, with no self-hits.
- No text claims a ceiling for the stronger models, and no stronger LP is shipped.

A4 What the witness implies
IMPLIES (proved). For this typing (10 near squares at tau=0, 6 at F, 1 at H, centres in the 1e-8 box), no argument using only M1-M7 can exclude any L' in [2337/500, V], by monotonicity. Hence it cannot prove L>=U.
All ORIENTATION-PATH consequences hold at the witness:
- the wall bound;
- (7);
- the shortest-path bounds, by the triangle inequality;
- rank (1), through FC1 M6 (its k=5 case);
- the lens corollary.
The accepted scalar bounds, F15, CM9, H16-R3 and H16W105 are satisfied. The C14 and ATCBOX77 results are vacuous at 7 tilts.
DOES NOT IMPLY anything about:
- actual packings;
- the all-chord or corner models;
- models with full pair geometry or the wall-adaptive filter;
- other typings;
- construction below U;
- G or OPT;
- whether the joint+adaptive model has a below-U witness (not searched).
W1 (minor wording): the prose "(1+cos delta+sin delta)/2" needs delta in [0,pi/2]. The displayed (7) is correct.

PART B: ADAPTIVE_CORE
- B1 Top-wall width bound: SOUND. w/2 <= L-a'_y <= H. The hypothesis H>=1/2 is harmless.
- B2 Interior inclusion: SOUND. The axis square of side 1/w has support 1/2 on each unit edge normal, and beta <= 1/w. A 116-sample exact control passes.
- B3 Translated obstacle inner square: SOUND. The frames are genuine units, |u'.Ju| <= sqrt2 rho, and 3rho+kappa(1+3rho)/2 = 1/2-27rho^2/2 < 1/2 (checked exactly). F is exactly unit, and kappa=1-8rho would fail. An 80-sample control passes.
- B4 Scope: SOUND. All angles of square 10 and closed rho boxes. The frame of square 0 is fixed to within rho. The container side is L<=4.674.
- B5 SAT: SOUND.
  - beta=125000000/125000587 and kappa=999991/1000000.
  - The margin is -1080164133655021138260277/7831585454968216961375000000 < 0 (two formulas agree).
  - Only p10, p0, F, L and rho are used; the other 15 poses are unused.
  - E1 negative controls: the author's 160 are reproduced; my 272 ordered pairs pass at E1V for rho=1e-6 and 1e-12; 272 pairs pass for E1 at U (legacy centres, E1V frames within 3.3e-13).
  - Extension, using wall symmetries: at L=4.674 the filter rejects 9 of 10 overlaps (all except (4,16)). Six of them (1<-7, 6<-3, 9<-13, 12<-13, 15<-3, 15<-7) do so at EVERY container side. Example 1<-7 has margin -98707672375312654270379209/58620251737534447355000000000. The author's (10,0) is the weakest pair.
- B6 Role: SOUND. It is a discriminator. No text claims it is a si12 consumer; REPORT.md, TEAM_A_NEXT and the claims file all deny it.

REPAIRS (none load-bearing)
- R1: the COREBAR-CEILING dependencies should list ATC, C14-FOUND, CM9, H16-R3 and H16W105, and the source of (7). This is carried over from run-17 D1.
- R2: RR-036 sets its category at 'reported' with potential_category null. This is carried over from run-17 D4.
- R3: the registry WALL-ADAPTIVE-CORE statement should say "whose CENTRE is at distance at most H".
- R4: ship the simplification rule.
- R5 (optional): record the L-independent pairs.

PROCESS DISCLOSURE: I once ran the checker with python -O to test its guard, which violated the worker rule. That run showed the `assert __debug__` guard is stripped under -O. I replaced it with `if not __debug__: raise SystemExit`, never ran that version with -O, and regenerated all outputs with normal runs.

REPLAY: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-18/joint-audit/joint_audit_check.py
- Runtime: about 6 s, one process.
- Expected last line starts: "AUDIT PASS: package integrity, 17 centres, ...".
- AUDIT_RESULT.json sha256 3cae923f6ef27c1d1770ca74aaf213edfc03be9539368ecce3f46dc2fe65c86c.
- Checker sha256 392c5bee4b85d751b959041b283576a4f2581a9a4c7acbaa655f071b18cb158b.

VERDICTS: A1-A4 SOUND (W1 is wording); B1-B6 SOUND; bookkeeping R1-R4 REPAIRABLE.

RELEVANCE
Validity stage: a non-author audit is delivered for two master candidates, COREBAR-CEILING (joint version) and WALL-ADAPTIVE-CORE, both master-proof-audit-pending. Both are SOUND in scope. Master admission is pending.
Exact gain against the ACCEPTED scopes: none. There is no bound, class or coverage change, and 461300/99853 < s_17 <= U is unchanged.
Conditional categories:
- JOINT_CEILING: method_obstruction (Nachgewiesene Grenze eines Ansatzes, candidate).
- WALL-ADAPTIVE-CORE: proof_ingredient (candidate).
Remaining gap:
- no all-chord, corner, pair or joint+adaptive ceiling;
- no si12 token-centre premise and no residual centre domains;
- no global coverage;
- G and OPT remain open.
Proposed decision:
- admit both in scope after R1-R3;
- hand the filter, with the L-independent pairs, to the run-16 consumer design, keeping the missing centre-domain hypothesis explicit;
- no LP rerun, no joint+adaptive search, no campaign.
