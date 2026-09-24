<!-- Materialized by the Team A spawner from the worker's structured final output (wf_75cf8215-447). -->

# Result: consumer-design-v2

Status: **exact-witness**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** non-author checked (consumer-design-v2-check SOUND with minor repairs W1-W5 and N1). V8 is closed by an exact mutation certificate (k_mut.py), and V12 (Lemma UH for the non-convex union T0 u T1) is restated. The heuristic F* claims are UNVERIFIED.
- **Status update since writing:** the master has now ADMITTED ORIENTATION-PATH and the FREE-SQUARE-Q4 implementation (ee1c7a9), and WALL-ADAPTIVE-CORE (RR-041). The "audit pending" labels in the report are superseded. The design never depended on them; Lemma E re-proves the needed ORIENTATION-PATH step.
- **New information (candidate):** **S1J-78**, the joint stage 1.
  - With the token centres as simultaneous unknowns, the joint distance-angle rows reject INNERWIT78 exactly. Every per-token form of stages 1-4 lets it survive.
  - **S1J-NBHD78** extends this uniformly to centres within 1/1000 of INNERWIT78, for all tilts in I_7 x I_8 and above, and any signs. It is conditional only on accepted C14-FOUND and the proved Lemma E, and it overlaps ATCBOX77 only in a measure-zero slice.
  - **S1J-WIT78** is an exact point satisfying typing, containment, T-T and all S1J rows. So S1J alone cannot close I_7 x I_8.
- **Exact gain against the ACCEPTED scopes:** one tiny uniform si12 neighbourhood, if admitted. No box, orbit or class closes.
- **Proposed contribution category (conditional):** a proof ingredient, joint token-centre propagation (candidate).
- **Proposed decision:** keep DEFER. The single gated proposal XR1B-78 v2 has complete gate fields (per V10, with the W5 addition: compare with the union of accepted scopes). It launches only after the master amends the stopped pilot's reopening condition. No campaign.

## Report

REPORT: consumer-design-v2 (Team A run 20260924-18; A-20260924-014 rev 7 / A-20260924-015 rev 5; queue revision 22 at origin/main 7acccd2)
The harness refused REPORT.md, so the report file is REPORT.txt. This text reproduces it in condensed but complete form.

DESIGN ONLY. This addendum applies the master's filter sequence to the run-16 consumer: si12 (0102,0102;-,-), box I_7 x I_8.
- It decides, stage by stage, whether INNERWIT78 survives.
- It repairs V5, V8 and the V10 gate fields, and keeps DEFER with one gated proposal. No campaign was run.
- Bounds are unchanged: 461300/99853 < s_17 <= U. OPT and G are open.
- E1 (k=7) lies outside C14 and is never excluded. As a control, E1 at V passes Lemma E on all 136 pairs.
- Tools: Python 3.14, Fraction only. Floats appear only in the disc_*.py files, labelled DISCOVERY. At most 2 processes, about 25 CPU-min. No web, no MCP, Git read-only, no imports from other worker directories, no bytecode written.

0. DEPENDENCY STATUS (claims.json at 7acccd2)
- Accepted-master-audited:
  - C14-FOUND, ATC, SHARED-ANGLE, ATC-CROSS (comparison only);
  - ATCBOX77 (new since run 16): closed box I_7 x I_7, all centres.
- master-proof-audit-pending:
  - ORIENTATION-PATH: Team B audit pending. Its Lemma 1 is re-proved here as Lemma E, so nothing depends on it.
  - WALL-ADAPTIVE-CORE: our in-run joint-audit reports SOUND, uncommitted; not a registry status.
  - FREE-SQUARE-Q4: author validation only. CENTRE_BOX.md is unaudited.
  - ROTATION-ARC: Team B audit delivered (b4c1bb59 / ca2dd00): items 1-6 and 8 SOUND, item 7 SOUND-WITH-REPAIR (wording), no load-bearing objection. Not duplicated, not a dependency.
- Unregistered Team A candidates, each non-author-checked SOUND: XR, TE, INNERWIT78, and the pilot lemmas TY, SL, OCT, PR.

1. INPUTS
- T0: m in I_7, centre in Z(I_7) (width about 0.97). T1: m in I_8, centre in Z(I_8). Both move; both have sign -1.
- 14 tokens move: |tau| <= 1/64, centres in the Fix boxes X_k x X_l, width d = 0.7386.
- T2 is dropped. The container used is [0,V]^2.
- Proved joint token information: XR (28 fixed rectangles).
- INNERWIT78 re-verified with my own code (A1-A6):
  - valid for L in [4675/1000, V];
  - T0 overlaps the (2,2) XR rectangles and T1 the (1,1) rectangles, with depths 0.0128 and 0.0156.

2. LEMMAS
- Lemma E [PROVED; same content as ORIENTATION-PATH L1, no novelty]:
  - disjoint unit squares satisfy r >= (1+w(delta))/2;
  - a token vs a square of unsigned tilt t has delta >= t - 1/64, so w >= (c+a)(1-e^2/2) - (c-a)e.
- Lemma UH [PROVED]: for tilt-0 token translates over a centre box, "T overlaps every allowed pose" is exactly "T meets int(H*)". Proof: Minkowski cancellation.
  So per-token tests can reject only T poses that meet some int(H*).
- Lemma MONO [PROVED]: an ADAPTIVE_CORE certificate is an overlap of subsets of the two squares, so it never fires on interior-disjoint squares.
- TE repaired per V8: the hypotheses now include int K nonempty and every int O_j nonempty.
- V5 repaired: the XR rectangles reach up to 63/1000 = 4 - 4s beyond their anchors (checked exactly, A7).

3. STAGES
Stage 1 (ORIENTATION-PATH)
- (a) Uniform on the consumer boxes: VACUOUS (B0, B3, B4).
  - All R_ij >= (1+sqrt2)/2 and wall H >= sqrt2/2, so every bound is pi/4.
  - The rank right side is <= 4.4154 < 461300/99853.
- (b) Per token: INNERWIT78 SURVIVES (B1, B2). One tilt-0 Fix corner per token satisfies Lemma E against both T.
- (c) JOINT, with the token centres as simultaneous unknowns: INNERWIT78 is REJECTED. This is new information.
  - Lemma S1J-78 [PROVED by hand, s1j_analytic.py; cross-checked by the exact propagation s1j_prop.py, REFUTED at level 7].
    - Uses only Fix for tokens (0,2), (0,3), (1,3), token disjointness, and Lemma E for T1-(0,2) and T0-(1,3).
    - T1 pins (0,2) into [1/2, 0.511665] x [3.186061, 3.199225].
    - T0 pins (1,3) into [1.476375, 1.588150] x [4.109775, V-1/2].
    - Token (0,3) then has no position (two cases; concavity).
  - S1J-NBHD78 [COMPUTED_RIGOROUS]: the same holds for centres within ±1/1000 of INNERWIT78, all tilts in I_7 x I_8 and above, and any signs.
  - Mutations: dropping T0 or T1 gives NOT REFUTED, so the mechanism needs both T.
  - si20 control: 0 of 9 actual packings wrongly refuted.
  - S1J cannot close the box: S1J-WIT78 [COMPUTED_RIGOROUS] is an exact point with typing, containment, T-T disjointness and all S1J inequalities, for L in [L0, V]. It violates XR.
  - Run-16 XR maximiser Pstar16: REFUTED by S1J, with token (2,3) squeezed.
  - HEURISTIC: F*(XR + S1J) = -1.169e-3 = F*(XR). There is no margin gain at the one-body bottleneck.

Stage 2 (ADAPTIVE_CORE)
- Its hypotheses fail for Fix tokens: d/2 > 1/9.
- Wall cores are vacuous for T (0.318 and 0.355 < 0.708) and for tokens (<= 0.406 < s).
- INNERWIT78 SURVIVES (MONO + C1). It removes nothing beyond the stage-3 inner bodies.

Stage 3 (full pair and shared-angle geometry)
- Per token: SURVIVES (C1). Explicit tilt-0 Fix poses miss both T. With tau = 0 there is no sign conflict.
- Joint: REJECTED by XR (known) and by S1J.
- XR is heuristically empty on (7,8), with margin 1.17e-3.

Stage 4 (Q4 / ROTATION-ARC / TE)
- The fixed-obstacle hypotheses hold with the XR rectangles, the inner bodies, the container and the typing box.
- The other T must be branched: its inner body over Z is empty. Tilt sub-charts are not in Q4's statement.
- INNERWIT78 is a feasible point of the inner-body instance, so it SURVIVES (D1, D2).
- The XR variant rejects only through XR.
- The bottleneck is the one-body window. TE with the OCT body over I_8 suffices there, since the loss 1.15e-5 is much smaller than the margin 1.17e-3.

Conclusion on INNERWIT78:
- The obstruction extends to every per-token form of stages 1-4.
- Only joint token information rejects it: XR, and now S1J.

4. GATE: XR1B-78 v2 (V10 repairs)
- Target: si12 (0102,0102;-,-), closed box I_7 x I_8, all centres, any T2, L <= V. Model: XR, typing, [0,V]^2, T-T.
  - Dependencies: ATC and C14-FOUND (accepted); (a) TY and SL; OCT, PR, XR, TE (candidates).
  - No dependency on Q4, ROTATION-ARC, ORIENTATION-PATH or ADAPTIVE_CORE.
- Purpose: exact one-body elimination against the depth explosion. k = 3 only; E1 is outside.
- Added information: the continuum closure (X3) plus exact elimination. The box is not covered by accepted ATCBOX77. S1J is excluded (no margin gain).
- Cheap rejection: (b) NO same-model si12 feasible control exists. INNERWIT78 and S1J-WIT78 both violate XR. Controls X2, TE3, K3, TE1, TE4 and the si20 S1J control all passed.
- Limit: 900 CPU-s, at most 2 processes, depth <= 8. Steps: TE feasible sets F_i, then a dyadic cover of F_0 x F_1, then PR.
- Stop: a candidate is found (test it exactly), the pair test fails at depth 8, or the cap is reached. No escalation.
- Success (c): either (i) a conditional exclusion of I_7 x I_8, or (ii) an exact XR+PR-feasible pair reported as an obstruction.
- Scale: after (i), the 118 strip boxes (I_14 needs a split or Q4). After (ii), stop the XR model for this type.
- Reopening: joint two-T chord rows, a token-centre contract, sign rows, or a propagation shown to raise the one-body margin.
- P1: the master must amend the stopped pilot's reopening condition first.

5. DECISION
KEEP DEFER. XR1B-78 v2 is the one gated proposal, launched only after a master amendment.

REPLAY
zsh replay.sh takes about 38 CPU-s and prints:
- V2 CHECK PASS
- S1J ANALYTIC PASS
- S1J WIT CHECK PASS
- the three REFUTED lines (witness, nbhd1000, pstar16).

RELEVANCE
- Validity stage: reported, author only. A non-author check follows.
- Exact gain against ACCEPTED scopes: one tiny uniform si12 neighbourhood (S1J-NBHD78).
  - It lies outside ATCBOX77, apart from a measure-zero slice. XR likely covers it already; not compared exactly.
  - No box, orbit or class closed; bounds unchanged.
- Potential category: proof ingredient (S1J, joint token-centre propagation) and method obstruction (INNERWIT78 extended to every per-token form; S1J-WIT78).
- Remaining gap: I_7 x I_8; si12 outside I_7^2; si138; C13; k >= 4; the squeeze near 45 degrees; the pending audits.
- Proposed decision: DEFER; register S1J78, S1JWIT78 and STAGE78 after the non-author check.

## Exact statements

- **LEMMA-E** [PROVED] (Any two unit squares; closed, contact allowed. Same statement as ORIENTATION-PATH Lemma 1 (master-proof-audit-pending); independent derivation, no novelty.): Two closed unit squares with disjoint interiors, centre distance r and orientation distance delta=d_T(alpha,beta) in [0,pi/4] satisfy r >= (1+cos delta+sin delta)/2. For a token (|tau|<=1/64) and a square of unsigned tilt t in [0,pi/4] with frame (c,a) of m=tan(t/2): delta >= t-1/64 and w(delta) >= (c+a)(1-e^2/2)-(c-a)e, e=1/64.
  Replay: analytic (REPORT section 2); control: /opt/homebrew/bin/python3 v2_check.py out/e1_rational_at_V.json (E1 passes all 136 pairs)
- **LEMMA-UH** [PROVED] (Planar convex bodies; tilt-0 token translates (tilts only enlarge the pose family).): For compact convex K with interior, a centre box C=c0+[-a,a]x[-b,b] with a,b<1/2 and Q=[-1/2,1/2]^2: {z: (z+K) meets int(c+Q) for all c in C} = {z: (z+K) meets int(H)}, H = intersection of c+Q over C (the H* box). Per-token tests (token only via its own pose domain) can reject only T poses meeting some int(H*).
  Replay: analytic (REPORT section 2)
- **LEMMA-MONO** [PROVED] (Any pair satisfying the ADAPTIVE_CORE hypotheses.): An ADAPTIVE_CORE rejection (interior overlap of the wall core a+betaQ, beta=1/(2H)<=1/w, and the kappa-inner square of the obstacle) never occurs for two interior-disjoint unit squares, since each set lies in its square.
  Replay: analytic
- **TE-REPAIRED-V8** [PROVED] (Planar convex polygons; hypothesis added per check V8 (degenerate obstacles break the representation F = W minus union int(O_j+(-K))).): For compact convex polygons K, W, O_1..O_r with int K and every int O_j nonempty: F={z in W: int(z+K), int(O_j) disjoint for all j} is nonempty iff an intersection point of two non-parallel edge lines of W and of the O_j+(-K) lies in F.
  Replay: analytic
- **V5-REACH** [COMPUTED_RIGOROUS] (si12 XR rectangles at V.): The 28 si12 XR rectangles reach at most 63/1000 = 4-4s beyond their anchors (e.g. (2,3)v, y-range [V-1,4]); not 0.0315.
  Replay: cd teams/team-a/runs/20260924-18/consumer-design-v2 && /opt/homebrew/bin/python3 v2_check.py out/e1_rational_at_V.json
- **STAGE1-UNIFORM-VACUOUS** [COMPUTED_RIGOROUS] (si12 (0102,0102;-,-), I_7 x I_8, L<=V.): On the consumer boxes (Z(I_7), Z(I_8), 14 Fix boxes at V) every ORIENTATION-PATH pair bound has R_ij >= (1+sqrt2)/2 and the wall bound H >= sqrt2/2, so all path/box-corollary angle bounds equal pi/4; the rank right side is <= 2+1/w0+1/w1+1 = 4.4154 < 461300/99853 for every T2 width.
  Replay: /opt/homebrew/bin/python3 v2_check.py out/e1_rational_at_V.json -> B0,B3,B4 PASS
- **INNERWIT78-PER-TOKEN-SURVIVAL** [COMPUTED_RIGOROUS] (si12 (0102,0102;-,-), exact poses of INNERWIT78.): At INNERWIT78 (valid for L in [4675/1000,V]): each of the 14 tokens has a tilt-0 Fix pose satisfying Lemma E against both T0 and T1 (B1), and a tilt-0 Fix pose in [0,L0]^2 whose interior misses both T0 and T1 (C1); T0-T1 satisfies Lemma E; ADAPTIVE_CORE hypotheses fail for Fix tokens (d/2=0.3693>1/9) and wall cores are vacuous (C2,C3); the witness pose is a feasible point of the fixed-inner-body one-square instance (D1,D2). Hence INNERWIT78 survives every per-token form of stages 1-4; it is rejected only by joint token information (XR: T0 vs (2,2), T1 vs (1,1); and S1J).
  Replay: cd teams/team-a/runs/20260924-18/consumer-design-v2 && /opt/homebrew/bin/python3 v2_check.py out/e1_rational_at_V.json -> V2 CHECK PASS
- **S1J-78** [PROVED] (si12 class at L<=V; closed squares, contact allowed; typing, XR, T2, signs unused.): No admissible si12 packing at any L<=V contains a square with centre (1408515,2392746)/10^6 and unsigned tilt 2atan(502689/1280000) together with a square with centre (2143266,3105171)/10^6 and unsigned tilt 2atan(388093/1000000). Proof uses only Fix for tokens (0,2),(0,3),(1,3), token disjointness |p-p'|>=1, Lemma E (T1 vs (0,2), T0 vs (1,3)), |tau|<=1/64: (0,2) pinned to [1/2,0.511665]x[3.186061,3.199225], (1,3) to [1.476375,1.588150]x[4.109775,V-1/2], (0,3) then impossible.
  Replay: cd teams/team-a/runs/20260924-18/consumer-design-v2 && /opt/homebrew/bin/python3 s1j_analytic.py && /opt/homebrew/bin/python3 s1j_prop.py witness 7
- **S1J-NBHD78** [COMPUTED_RIGOROUS] (si12 at L<=V; 4D centre box x tilt ranges.): Same conclusion uniformly for centres in z1+[-1/1000,1/1000]^2 and z0+[-1/1000,1/1000]^2 and unsigned tilts >= 2atan(497689/1280000) and >= 2atan(492689/1280000) respectively (in particular all of I_8 x I_7), any signs. Exact sound arc-consistency propagation empties the cover of token (0,2) at level 7. Mutations dropping T0 or T1: NOT REFUTED at depth 7; 0 of 9 actual si20 packings refuted (depth 6).
  Replay: cd teams/team-a/runs/20260924-18/consumer-design-v2 && /opt/homebrew/bin/python3 s1j_prop.py nbhd1000 7
- **S1J-WIT78** [COMPUTED_RIGOROUS] (si12 (0102,0102;-,-), I_7 x I_8. Not a packing; not an XR witness.): T0 (m=492689/1280000, sign -1, centre (2324500,2344500)/10^6), T1 (m=497689/1280000, sign -1, centre (1576533,3028953)/10^6) and 14 tilt-0 token centres in the L0 Fix boxes satisfy typing, containment in [0,L0]^2, T-T interior disjointness, token distances >=1 and T-token distances >= (1+w(t_i))/2 (min squared slack 0.0176); so S1J (+typing, containment, T-T SAT) is feasible on I_7 x I_8 for every L in [4675/1000,V]. The pair violates XR.
  Replay: cd teams/team-a/runs/20260924-18/consumer-design-v2 && /opt/homebrew/bin/python3 s1j_wit.py
- **S1J-PSTAR16** [COMPUTED_RIGOROUS] (Named points only.): At the rationalised run-16 XR maximiser (m at the tops of I_7, I_8; centres (1482496,3188498)/10^6 and (2318315,2355896)/10^6) S1J is infeasible (token (2,3) cover empty at level 7). At this run's XR+S1J maximiser Pstar18 the propagation is NOT REFUTED at depth 6 (inconclusive).
  Replay: cd teams/team-a/runs/20260924-18/consumer-design-v2 && /opt/homebrew/bin/python3 s1j_prop.py pstar16 7
- **FSTAR-S1J** [HEURISTIC] (Labelled discovery; not evidence.): Float discovery: F*(S1J + typing + T-T SAT) >= +0.008 on (7,8); F*(XR + S1J) = -1.169e-3 = F*(XR) (run 16). S1J adds no margin at the one-body XR bottleneck.
  Replay: /opt/homebrew/bin/python3 disc_s1j_box.py 7 8 40 2 xr

## Remaining gap

- Nothing new is closed at box level. The consumer box I_7 x I_8 remains open. The exact gain is only S1J-NBHD78, a tiny uniform neighbourhood, and XR likely covers it already (not compared exactly).
- S1J alone cannot refute the box (S1J-WIT78). Heuristically it adds no margin to XR at the (7,8) one-body bottleneck, which is the IB5 squeeze near 45 degrees.
- Also open: si12 outside I_7^2, si138, C13, k>=4.
- Pending audits: ORIENTATION-PATH, WALL-ADAPTIVE-CORE, FREE-SQUARE-Q4 (and its CENTRE_BOX and sub-chart extensions).
- Pending registration: XR, TE, TY, SL, OCT, PR, and the new S1J candidates.
- XR1B-78 v2 needs a master amendment of the stopped pilot's reopening condition before launch.
- No non-author check of this addendum yet.
