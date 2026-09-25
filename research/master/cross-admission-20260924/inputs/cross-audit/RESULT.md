<!-- Materialized by the Team A spawner from the worker's structured final output (wf_d1110996-5e2). -->

# Result: cross-audit (non-author)

Overall: **Both objects are SOUND, with no load-bearing objection.

ATC-CROSS (master-proof-audit-pending) is SOUND in all five aspects the brief listed. Its "yet excluded" half is conditional on SHARED-ANGLE, whose exclusion step I re-derived exactly. The audit also found two exact strengthenings: all-chord disjointness on every near-core line, and invariance under any guaranteed core size (bars up to 65/66). It also found one exact line outside the ATC strips, in the scope note, that sees the angle-0 conflict.

The sac-decision lemmas are SOUND: BS, consequence (b) as stated, VS, VS-R, signed TS2, the identity (as an equivalence), E-A and VS3-R. There are two wording repairs:
- W1: rows with a zero coordinate are not inert in Theorem 1. An exact wall instance shows it.
- W3: the unsided identity sentence needs the condition <n0,z-a> >= 0. A counterexample and a proved repair are given.

All controls pass. There is no gain against the accepted scopes. Bounds are unchanged: 461300/99853 < s_17 <= U.**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** non-author audit delivered.
  - ATC-CROSS (a master candidate) is SOUND in all five requested aspects. Its "yet excluded" half is conditional on SHARED-ANGLE, which is now master-accepted (5b7ff74).
  - The sac-decision lemmas (BS, VS, VS-R, signed TS2, the identity, E-A, VS3-R) are SOUND, with wording repairs W1-W4. W3 (the unsided identity) is REPAIRED by resolve/cross-audit-f0 at statement severity: the added side condition <n0,z-a> >= 0 is proved sufficient and necessary, and every downstream use satisfies it.
- **Exact gain against the ACCEPTED scopes:** none. The result is verification plus two exact strengthenings of ATC-CROSS:
  - A.6, all-chord disjointness on every near-core line;
  - A.7, invariance under any guaranteed core size up to 65/66.
  - Scope note N-X1: "guaranteed cores" means the ATC cores of the near squares. An exact line outside the strips sees the conflict at angle 0 (A.8).
- **Proposed contribution category (conditional):** verification (Absicherung) of a master candidate, plus audited Team A proof ingredients (BS/VS/VS-R/signed TS2).
- **Remaining gap:** the missing information lies in the corners, as ATC-CROSS says. For the si12 consumer, the premise named by the SAC decision (token centres plus forced branches, or a centre-free sandwich) remains the gap.
- **Proposed decision:** hand ATC-CROSS and the SAC lemmas to the master for admission review. The next design step is one named-consumer comparison with the master's new rotation-arc/quartic mechanism (queue revision 20; run 20260924-16). There will be no computation campaign.

## Verdicts

- **ATC-CROSS X1: quantifiers (every core line, every pose of the rho=1e-8 domain)**: SOUND. At angle 0 the chord on each strictly core-intersecting line is the full unit interval, and it lies in int V_i or int H_i. The union of these chords is exactly the open bars. All 320 own-SAT gaps are positive and equal the master's values exactly (minimum 299/20000000). The proved fixed-normal bound makes every gap uniform over the domain. Note: None.
- **ATC-CROSS X2: strict strip boundaries (open vs closed)**: SOUND. ATC needs only the open strips. Every separation is strictly positive, so even the closed bars (and the lines through core edges) are separated. Chord containment follows from the containment margin 187/25000000. Note: None.
- **ATC-CROSS X3: full geometry of the other squares**: SOUND. All 16 other squares, near squares included, are tested as FULL unit squares. The check is strengthened by E-X: on every near-core line, ALL squares' chords are pairwise disjoint, uniformly. At angle 0 the two overlaps lie in the lower-right and upper-right corners of Q_15, which no near core strip meets (gap 2.41e-5). The overlaps are (3,15) and (7,15), each with margin exactly -eta. Note: Suggest recording E-X in the ATC-CROSS statement.
- **ATC-CROSS X4: fixed-normal perturbation bound over the whole domain, genuine unit frames**: SOUND. Tilted vertices move at most 2 rho per coordinate, and bars or near squares at most rho. The loss along a fixed unit n is at most |n|_1 (delta_A+delta_B), with |n|_1^2 <= 2. That gives at most 4.5 rho, within the master's 6 rho. The uniform minimum gap is 1493e-8 (1489e-8 with the master's bound). Containment loses at most 2 rho. Genuine frames are needed only so that the objects are unit squares and for Lemma inner. A sampled exact control at 12 poses also passed (control only). Note: None.
- **ATC-CROSS X5: scope of the inferred method limitation**: SOUND. The limitation holds for the near-core-line model. It also holds in the all-chord reading and with bars of side 65/66, which exceeds every guaranteed axis core. It fails for lines outside the strips: an exact line through the tilted square 3's inner square sees the angle-0 conflict at the reference pose. This matches the stated 'no all-chord ceiling'. Note: Scope notes N-X1 ('guaranteed cores' means the near squares' ATC cores), N-X2 (record A.6 and A.7) and N-X3 (E1 and E1V lie outside the domain). CONDITIONAL on SHARED-ANGLE (master-proof-audit-pending); its exclusion step was re-derived exactly.
- **BS (b-sign lemma)**: SOUND. b is invariant under -1 and J when n_x n_y != 0. The formula checks exactly on 828 rational frames with all four normals. The demand sgn(alpha)=sgn(theta) agrees with SAC17 (F negative, H positive). The corner bound was also checked. Note: None.
- **BS consequence (b): one tilt sign gives no contradiction**: SOUND. This is correct for obstacles of nonzero signed tilt: there are no cross conditions, and t=-sgn(b)eps is feasible. Scope note W1 is a certified counterexample to the EXTENSION to zero-coordinate rows. A wall row plus one obstacle of one sign: each is feasible alone, the pair is empty, the cross term is -26061607476277/32078023385152000, and the geometry confirms it. Note: Reword the exception: zero-coordinate rows take both b signs and can combine in Theorem 1. MP-SI12 (P-c) holds only for the T0/T1 rows among themselves.
- **VS (vertex sign)**: SOUND. R_alpha n0 = cos n0 + sin Jn0, and 1/2 - X cos > 0 whenever X < 1/2. Hence sgn(alpha)=sgn(Y). The case alpha=0 is contradictory, and Y=0 is excluded. 2200 exact instances. Note: None.
- **VS-R (robust forcing, rho<1/6, inner square P0)**: SOUND. (F-O), (F-M) and (D) were each re-derived, including zero coordinates (|b|=1). They were recomputed on VS3-R: minimum about 0.169, deficit about 9.48e-4 at exactly one vertex. A sampled control of 298 disjoint poses showed the demanded sign every time. Note: None.
- **signed TS2**: SOUND. Vertical: gap >= sec + (t'-t) tan. Horizontal: gap >= sec - (t'-t) tan (N1 sign). So g<1 forces the stated sign. 2948 exact checks; the rule fired 182 times, always correctly. It rests on ATC, which is accepted at b90787a. Note: W4: the proof also uses ATC (i).
- **identity: moving-owned row = signed chord endpoint (claim item 5)**: SOUND. All four n0 were derived by hand with N1 signs. 600 exact instances. Note: None.
- **identity: REPORT 1.2 third bullet (ATC implies the row)**: REPAIRABLE. The unsided reading is false. Exact counterexample: A is the axis square at 0, T the axis square at (-11/10,0), and z=(-3/5,0) lies in the closure of T's chord. Row(+e_x) fails there. Note: Add the condition <n0,z-a> >= 0; then the row follows (proved). The VS3 use satisfies this condition.
- **E-A**: SOUND. Replayed exactly. The conflicts have margin -1e-6, the other pairs at least 1.4945e-5, and the four bar margins have closed forms. Uniform over the domain. Note: W2: the pair angles (+-phi) are decoupled from ATC's angle 0. CONDITIONAL on SHARED-ANGLE.
- **VS3/VS3-R fixture**: SOUND. The rebuilt centres equal the author's; the pair margins are 59001/40001000. The kernel is empty after one pass, with the unique branches M-x and M+y. No E1V frame lies within rho (the mirror image was also checked). Note: None.

## Report

cross-audit: non-author audit of master candidate ATC-CROSS and of the sac-decision lemmas
Team A run 20260924-15, task A-20260924-015 revision 2 (queue revision 19, origin/main b90787a). Worker: cross-audit.
The harness refused a REPORT.md write, so this report is REPORT.txt. It is plain-text mathematics; no TeX engine and no Lean were run.
I am NOT an author of ATC-CROSS, SHARED-ANGLE, Lemma ATC or any sac-decision lemma.

======================================================================
0. PINS, STATUS, CONVENTIONS, INDEPENDENCE
======================================================================
Status source: control/claims.json at b90787a ONLY.
- ATC-CROSS: master-proof-audit-pending (object 1). Its registry dependencies are ATC and SHARED-ANGLE.
- ATC: accepted-master-audited (the scope of ATC_ADMISSION.md, including the N1 horizontal sign).
- SHARED-ANGLE: master-proof-audit-pending. Its non-author audit sac-audit (run 14, commit 179d77b1) reports SOUND; the b90787a registry entry predates that delivery.
- S2, EXT461, C14-FOUND: accepted-master-audited. Context only; C14-FOUND is used only by MP-SI12, which is not audited here.
- E1: inherited-exact. G, OPT: unresolved.
- The sac-decision lemmas (Team A id TEAM-A-R14-SADEC, claim.json in run 14) are NOT in the registry at b90787a. They are a Team A candidate (object 2).

Inputs (copied with git show; each sha256 is pinned in the checkers):
- inputs/SAC17_POSES.json d8223b64...33834f (b90787a).
- inputs/e1v.json 80517f41...bddc70. It is byte-identical to Team B's 49d4f23 e1_rational_at_V.json.
- inputs/e1_candidate_data.json 3928c7e5...96f53 (b90787a archive/legacy_workspace/candidate_data.json).
- inputs/CROSS_MODEL_CHECKS.master.json 63cbc890...a81b, and inputs/sd_results.author.json 2c43c2a9...981e8f. Both are compared as DATA only.

Independence:
- I READ check_cross_model.py and sd_check.py; neither is imported or run.
- All checks use my own modules: ca_geom.py (vertex-projection separation, exact chords, polygon clipping), ca_kernel.py (my own eight-branch common-sine test, with walls), ca_cross.py and ca_sacdec.py.

Conventions:
- Closed unit squares, disjoint interiors, boundary contact allowed; chords are OPEN intervals.
- Constants: eps=1/64, c*=8191/8192, s=3937/4000, V=11689/2500, rho=1e-8, eta=1e-6.
- Sampled checks are labelled as such and are never used as proofs.

======================================================================
1. OBJECT 1: ATC-CROSS
======================================================================
Domain D0:
- all 17 SAC17 centres within rho per coordinate;
- the seven tilted squares (0,3,4,5,7,8,13) with genuine unit frames within rho of F or H;
- the ten near squares with angle 0.

Claim: on every axis line that meets a near square's OPEN core, at every point of D0, ATC's conclusions (i)-(v) hold at tau_i=0 against the FULL other squares; the tilted squares are pairwise disjoint and all squares are contained. SHARED-ANGLE nevertheless excludes D0 x [-eps,eps]^10.

A.1 (PROVED). At angle 0, the chord on x=t with |t-x_i|<s/2 is the full interval (y_i-1/2, y_i+1/2), which lies in int V_i. Horizontal lines give int H_i. The chord has length 1, has slope 0 in both directions and contains the core chord.

A.2 (PROVED). A positive gap_n(V_i,Q_j) makes the closed sets disjoint. So the chord of Q_i on a core line misses Q_j. Strictly positive gaps make the question of open versus closed strips moot, so even the core-edge lines are covered. Containment follows from Q_i being in [0,V]^2.

A.3 (COMPUTED_RIGOROUS). Own SAT on all 320 pairs, using the FULL other squares (near squares included):
- every gap is positive and equals the master's value exactly;
- the minimum is 299/20000000, at (V_2, Q_6);
- the four margins for i=15 are exactly S(1-s)/2-eta, C(1-s)/2-eta, P(1-s)/2-eta and Q(1-s)/2-eta, along n3=(S,-C) and n7=(P,Q);
- along those same normals the full-square margin is exactly -eta.

A.4 (PROVED). Vertex displacement on D0:
- tilted-square vertices move at most 2 rho per coordinate, since each coordinate of (a(u'-u)+b J(u'-u))/2 is at most rho;
- bars and near squares move at most rho per coordinate.
For a FIXED unit n the loss is at most |n|_1 (delta_A+delta_B), and |n|_1^2 <= 2 < 9/4. This gives at most 4.5 rho (bar vs tilted), 3 rho (bar vs near), and strictly less than 6 rho for tilted pairs.
- Uniform minimum gap: 1493/100000000 with my bound; 1489/100000000 with the master's 6 rho. Containment loses at most 2 rho < 187/25000000.
- Genuine frames are not needed for the vertex bound. They are needed so that the perturbed objects are unit squares, and for Lemma inner.
- Sampled control (not a proof): 12 exact rational poses pass.

A.5 (COMPUTED_RIGOROUS). At angle 0:
- exactly (3,15) and (7,15) overlap, each with margin exactly -eta;
- the other 134 pairs are uniformly disjoint (minimum 187271975535131/12530477884825000000);
- int(Q15 cap Q3) lies in the lower-right corner of Q_15, and int(Q15 cap Q7) in the upper-right corner. Each corner square has side 63/8000, and this holds uniformly.

A.6 (new, COMPUTED_RIGOROUS). On every near-core line and at every point of D0, ALL squares' chords are pairwise disjoint. No near core strip meets those two corners; the minimum distance is 2.41e-5 > 2 rho. So "all exact full chord information on lines through the guaranteed cores" holds in its strongest reading.

A.7 (new, COMPUTED_RIGOROUS).
- Any guaranteed axis core has side at most 1/(cos eps + sin eps) < 65/66.
- With bars of side 65/66, all 320 tests still pass uniformly.
- The four critical fixed-normal margins stay positive for sigma < 1-2eta/min(C,S,P,Q), about 0.99999665 (reference pose).

A.8 (COMPUTED_RIGOROUS, reference pose only). The lower-right vertex of Q_15 lies at depth eta in Q_3, so it lies in Q_3's fixed inner square P_3. On the line x=a_x+1/2-1e-7, which is outside every near core strip, the chords of Q_15 and Q_3 overlap (length about 1.44e-6). So "guaranteed cores" must mean the ATC cores of the near squares only.

A.9 (PROVED, given the checked bounds). Own exact recomputation of the six forcing/deficit quantities for obstacles 3 and 7:
- all six are at least the paper's rounded bounds, and all are positive;
- my derivation covers Lemma inner, the moving-axis exclusion via h_P(R_alpha e)=ell h_A(u_i), the tangent and wrong-normal exclusions, the forced deficit w/2-eta+(3+w)rho, and Theorem 2 monotonicity. Obstacle 3 forces alpha<0 and obstacle 7 forces alpha>0.
- My kernel: pass 1 gives exactly the audited interval; pass 2 is empty.
- All 136 pair realizations have margin > 1e-6 (minimum about 1.5616e-6) and exceed their uniform loss bounds.

Verdicts, object 1:
- X1 quantifiers (every line, every pose): SOUND.
- X2 strict strips: SOUND.
- X3 full geometry of the other squares: SOUND, strengthened by A.6.
- X4 perturbation bound: SOUND.
- X5 scope: SOUND with notes N-X1 to N-X3, and conditional on SHARED-ANGLE.
- Overall: SOUND.

Scope notes:
- N-X1: "guaranteed cores" means the near squares' ATC cores only (A.8).
- N-X2: record A.6 and A.7 in the ATC-CROSS statement.
- N-X3: SAC17 is E1V with square 15 shifted by (2.41e-5, -7.3e-7) into squares 3 and 7. E1V lies outside D0. E1 lies outside every isometric image of D0: in D0, centres 2 and 14 differ by more than L_E1-1 per coordinate, while every E1 centre lies in [1/2, L_E1-1/2]^2.

======================================================================
2. OBJECT 2: SAC-DECISION LEMMAS (commit 179d77b1)
======================================================================
BS: SOUND.
- Re-derivation: b(-n)=b(n) and b(Jn)=b(n) when n_x n_y != 0; then evaluate at (cos theta, sin theta). The demand is sgn(alpha)=sgn(theta).
- Boundaries: theta=0 is excluded; theta=+-pi/4 gives b=0.
- Checks: 828 rational frames with all four normals; SAC17 F and H agree with the audited demands; the corner bound holds, including both sign selections at zero coordinates.

Consequence (b): SOUND as stated. A one-sign family has |B|=sum lambda_i|b_i|, no cross conditions, and the sine system is feasible at t=-sgn(b) eps.
- W1 (a certified counterexample to the EXTENSION, not to (b)): rows with a zero coordinate are not inert in Theorem 1.
- Exact instance: A has centre (1/2,5/2) at the wall. P has frame F with <n,p-a>=(1+w)/2-1/2000.
- Each constraint alone leaves a nonempty set; together the set is empty. The cross term is -26061607476277/32078023385152000.
- Geometrically: angle 0 overlaps P, while alpha<0 leaves the container.
- Rewording of the exception: zero-coordinate rows take both b signs. They give no strict Theorem-2 deficit, but in Theorem 1 they can combine with a one-sign family into a contradiction.
- Consequence for MP-SI12 (P-c): the statement holds only for the T0/T1 rows among themselves.

VS: SOUND.
- R_alpha n0 = cos n0 + sin Jn0.
- For X<1/2: 1/2 - X cos > 0 when X>=0, and >= 1/2 when X<0.
- Hence sgn(alpha)=sgn(Y) and |sin alpha| >= (1/2-max(X,0))/|Y|. At alpha=0 the hypothesis is contradictory.
- 2200 exact instances.

VS-R: SOUND.
- (F-O) uses h_P0(n)=ell/2, the corner bound and the rho|n|_1 shift. It stays valid when n has a zero coordinate.
- (F-M) bounds the sup of X cos over cos in [c*,1] by A_hi or c* A_hi.
- (D) and VS with |Y-Y0| <= rho < |Y0| finish the proof.
- Own values on VS3-R: (F-O) min about 0.169; (F-M) about 0.969/0.906; deficit 89364485616771/94304717036050000.
- Sampled control: 138 and 160 disjoint poses, all with the demanded sign.

Signed TS2: SOUND.
- y_T(t')-y_B(t) = sec+(t'-t)tan, and x_R(t')-x_L(t) = sec-(t'-t)tan (N1).
- 2948 exact checks; the sign rule fired 99 times on vertical lines and 83 on horizontal ones, always correctly.
- Note W4: the proof also uses ATC (i).

Identity, the equivalence (claim.json item 5): SOUND. All four n0 were derived; 600 exact instances.

The unsided sentence in REPORT.txt 1.2 ("if z lies in the closure of the obstacle's chord on that line, then ATC with tau=alpha implies the row"): REPAIRABLE.
- Counterexample: A is the axis square at 0, T the axis square at (-11/10,0), and z=(-3/5,0) lies in the closure of T's chord. Then row(+e_x) fails.
- Repair (proved): add the condition <n0,z-a> >= 0.
- The actual use in VS3 satisfies this condition.

E-A: SOUND. Replayed exactly.
- Note W2: its pair realizations use angles +-phi, decoupled from ATC's angle 0.
- It is conditional on SHARED-ANGLE.

VS3/VS3-R: SOUND.
- The rebuilt centres equal the author's; the pair margins are 59001/40001000.
- The kernel is empty after one pass. The unique surviving branches are M-x for T0 and M+y for T1.
- No E1V frame, and no frame of its mirror image, lies within rho.

======================================================================
3. CONTROLS
======================================================================
All exact, all pass:
- E1V is an exact packing, and its ten near squares keep t=0 in my kernel with walls.
- E1 and E1V lie outside D0.
- The Prop. 3 fixture (rho=1/8192) is excluded: 9525391/327680000, 86875279/327680000 and 973/1024000 recomputed.
- SAC17 passes the 136 pair tests and fails the shared angle.

======================================================================
4. OBJECTIONS
======================================================================
There is no load-bearing objection. W1 to W5 are wording or scope notes; W1 and W3 are resolved by exact instances, and W3 also by a proved repair. The author's stale ATC status label should be updated: ATC is accepted at b90787a.

======================================================================
5. REPLAY
======================================================================
Run from the cross-audit directory, with PYTHONDONTWRITEBYTECODE=1 and /opt/homebrew/bin/python3:
- ca_cross.py: last line "CA-CROSS EXACT CHECKS PASS 6760" (about 6 s).
- ca_sacdec.py: last line "CA-SACDEC EXACT CHECKS PASS 29541" (about 15 s).

======================================================================
6. LABELS
======================================================================
- PROVED: A.1, A.2, A.4, the A.9 derivation, BS, (b), VS, VS-R, signed TS2, the identity and its repair.
- COMPUTED_RIGOROUS: A.3, A.5 to A.8, E-A, VS3-R and the controls.
- COMPUTED: the sampled checks.
- CONDITIONAL on SHARED-ANGLE: the exclusion half of ATC-CROSS, and E-A.

======================================================================
7. GAP
======================================================================
- Nothing audited here closes a residual, box, class or bound.
- Master admission of ATC-CROSS and SHARED-ANGLE is still needed.
- The corner information still needs a real residual consumer.

======================================================================
8. RELEVANCE
======================================================================
Validity stage:
- ATC-CROSS: a master candidate, audited SOUND by a non-author and conditional on SHARED-ANGLE. Not accepted.
- The sac-decision lemmas: independently audited candidates, with wording repairs.

Exact gain against the ACCEPTED scopes: none. Bounds are unchanged: 461300/99853 < s_17 <= U.

Proposed contributions (the master decides):
- ATC-CROSS: method obstruction (Nachgewiesene Grenze eines Ansatzes), now shown to hold for all chords and every core size.
- The lemmas: proof ingredients (P2).
- This audit: verification (Absicherung).

Remaining gap: SHARED-ANGLE and ATC-CROSS admission; a consumer that uses corner information; universal coverage; and the k>=4 complement, including k=7.

Proposed decision:
- Admit ATC-CROSS with notes N-X1 to N-X3 and the strengthenings A.6 and A.7.
- Record the lemmas with repairs W1 and W3.
- Run no new compute.
- Compare the corner information with the ATC pilot after the pilot's adversary.
