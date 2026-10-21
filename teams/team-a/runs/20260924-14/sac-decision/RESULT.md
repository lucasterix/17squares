<!-- Materialized by the Team A spawner from the worker's structured final output (wf_5b101f3c-16d). -->

# Result: sac-decision

Status: **partial**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** reported. The new lemmas BS, VS, VS-R, signed TS2 and the identity are PROVED or CONDITIONAL by their author, but a non-author audit is PENDING (this is the decision's own item F2). The exact examples E-A and the VS3-R fixture are COMPUTED_RIGOROUS.
- **Comparison with ATC:**
  - SHARED-ANGLE uses the common signed angle and corner or vertex rows. ATC uses rigid chords on core lines.
  - Example E-A: SAC17 with all near-axis angles 0 satisfies ATC plus exact pairwise feasibility, yet SHARED-ANGLE excludes it. So ATC does not imply SHARED-ANGLE. This matches the master candidate ATC-CROSS, computed independently of it.
  - Signed TS2 adds sign information to ATC without centres.
- **Consumer result (si12 (0102,0102)):** MP-SI12, a precise MISSING PREMISE. A SHARED-ANGLE gain for si12 needs token centres plus forced branches, or a proved centre-free sandwich. It closes no box.
- **Gain against the ACCEPTED scopes:** none. No residual, box or bound is closed.
- **Proposed contribution category (conditional):** proof ingredients (BS, VS, VS-R, signed TS2), candidate, audit pending. The consumer result is a method obstruction / missing premise.
- **Proposed decision:**
  1. Non-author audit of BS/VS/VS-R/signed TS2 (F2), together with the master-requested ATC-CROSS audit, as one worker in the existing audit role (run 20260924-15).
  2. No consumer computation now.
  3. Revisit the si12 consumer only after the ATC pilot's adversary returns and F2 is audited.

## Report

sac-decision: one measured integration decision after the SHARED-ANGLE audit
Run 20260924-14, task A-20260924-015 revision 1 (queue revision 18, origin/main 7e38957). Worker: sac-decision (Team A).
(The harness refused a REPORT.md write, so the report is REPORT.txt. The file holds the full text; everything below is that text, condensed only in wording.)
I am not an author of SHARED-ANGLE, of Lemma ATC or of the ATC pilot. The mathematics is plain text; no TeX engine and no Lean were run.

0. PINS, DEPENDENCIES AND STATUS (registry control/claims.json at 7e38957 only)
- SHARED-ANGLE: master-proof-audit-pending.
  - The non-author audit is delivered in this run (sac-audit/REPORT.txt): nine load-bearing items SOUND, no load-bearing objection, wording notes N1-N5.
  - Stage: independently audited candidate. Not accepted.
- Lemma ATC (Team A id TEAM-A-R08-ATC): NOT in the registry at 7e38957.
  - It is a Team A candidate. Its non-author audit (xaudit-interaction) is SOUND. Its N1: horizontal chord endpoints have slope -tan(tau).
  - ATC-TP (the si12 tilt-point exclusion) is also a Team A candidate.
- Accepted-master-audited at 7e38957, each used only as named: C14-FOUND (typing box, Fix), S2 (scope only), H16W105 (r3 cut, scope only), EXT461 (the bound). E1 is inherited-exact and serves as a control.
- Information only, not a status source. After my computations, git log showed later main commits d8fb686/b90787a and a Team A HANDOFF (94b26ba).
  - They report a scoped master admission of ATC, and a master candidate ATC-CROSS whose conclusion coincides with my example E-A.
  - I read only the registry sentence, the HANDOFF note and TEAM_A_NEXT.md, and only after E-A was computed.
  - The ATC-CROSS audit belongs to the next boundary. It is NOT performed here.
- Inputs are pinned by sha256: SAC17_POSES.json d8223b64...; e1v.json 80517f41..., byte-identical to Team B's E1 file at 49d4f23.
- The pilot (run 13) was read only and not touched. I use two facts from its logs:
  - it recorded a STOP at tilt box (7,8) because the per-box CPU cap was exceeded (box (7,7) was refuted);
  - its feasible-point search in (7,8) found 25 of 25 exact point exclusions and no feasible point.
- Conventions: closed unit squares, disjoint interiors, contact allowed, open chords; eps=1/64, c*=8191/8192, s=3937/4000, V=11689/2500, d=3693/5000.

1. COMPARISON
1.1 What each uses.
- SHARED-ANGLE: the signed angle alpha of ONE near-axis square A, shared by all of A's neighbour constraints.
  - It needs A's centre (fixed or in a rho-box), fixed or boxed neighbour frames, and a valid branch.
  - Theorems 1-2 use corner rows: a corner of A against an obstacle edge.
  - The kernel also has moving-owned rows: an obstacle vertex against an edge of A.
- ATC: the rigid unit chord of a near-axis square on every axis line meeting its open core.
  - The chord is anchored, has length sec(tau) >= 1, has slope tan(tau) on vertical lines and -tan(tau) on horizontal lines, and is disjoint from all other chords.
  - ATC(a) and TS2 need only anchors, not centres. They use the slope only as |tan tau| <= 1/63.

1.2 New lemmas (proved by me; not yet audited).
- BS (b-sign). For a frame of signed tilt theta in (-pi/4,pi/4), theta != 0, all four edge normals have w = cos|theta| + sin|theta| and b = -sgn(theta)(cos|theta| - sin|theta|).
  - Proof: b(Jn) = b(n) and b(-n) = b(n).
  - (a) The Theorem 2 demand is sgn(alpha) = sgn(theta): rotate toward the obstacle.
  - (b) If all fixed-frame obstacles have signed tilts of one sign, the weighted inequality is the sum of single rows, and eq:sine is feasible iff each row is. Theorem 2 then yields no contradiction.
  - Exception: walls and axis-parallel neighbours, where no strict deficit is possible.
- VS (vertex sign). Suppose the moving-owned normal R_alpha n0 separates A from P, and z in P has X = <n0,z-a> < 1/2. Then Y sin(alpha) >= 1/2 - X cos(alpha) > 0, where Y = <Jn0,z-a>. So sgn(alpha) = sgn(Y). No monotonicity hypothesis is needed.
- VS-R (robust forcing). Let 0 < rho < 1/6 and use the inner square P0 = Q(q,u,1-6rho).
  - Hypotheses (F-O), (F-M) and (D) exclude the other seven branches and give a uniform strict deficit.
  - Conclusion: sgn(alpha) = sgn<Jn0,z-a0>.
- Signed TS2. On vertical lines, gap g < 1 forces sgn(tau) = -sgn(t'-t) and |tan tau| >= (1-g)/|t'-t|. On horizontal lines it forces sgn(tau) = +sgn(t'-t). No centre is needed.
- Identity. At a known centre, the moving-owned row at a point on a core line is equivalent to the signed ATC chord-endpoint inequality on that line.

1.3 Exact examples (sd_check.py).
- E-A: ATC plus exact pairwise feasibility does not imply SHARED-ANGLE.
  - Setting: SAC17 with all ten near-axis angles set to 0.
  - Only (3,15) and (7,15) overlap, each with margin -1/10^6.
  - Every other pair has margin >= 1.49e-5, which exceeds 6 rho. The wall margin is 187/25000000.
  - The core-line bars of square 15 miss square 3 by 0.006049 and 0.005040 (exactly S(1-s)/2 - eta and C(1-s)/2 - eta). They miss square 7 by 0.006319 and 0.004697.
  - So every ATC conclusion holds on the whole rho-domain, yet SHARED-ANGLE excludes it. The conflict is in the corner squares of side 63/8000.
  - This is independent of ATC-CROSS and agrees with it.
- E-B: SHARED-ANGLE does not imply ATC (a scope statement). Every SHARED-ANGLE row contains the moving centre. The T-only model, where ATC-TP excludes the si12 point, has no such centre.
- E-C (VS3-R): a fixture at the pilot tilt m0 in the pilot's sign class (-,-), with rho = 1/100000.
  - Each pair is realizable (margins 59001/40001000 and about 0.35).
  - VS-R forces alpha < 0 from T0 and alpha > 0 from T1. The other branches fail by >= 0.169.
  - Theorems 1-2 are silent, because both frames have the same b > 0.
  - The kernel is empty after one pass. Signed ATC at a known centre also excludes it.
- Verdict:
  - Neither statement implies the other.
  - They coincide on moving-owned contacts at points on core lines, when the centre is known.
  - They combine through a per-token sign ledger of corner (Theorem 2), vertex (VS) and sandwich (signed TS2) demands.

2. CONSUMER: si12 (0102,0102), the pilot's model.
- Old necessary model: coupled R14^X14 (committed witness at m0, signs (-,-)).
- Route-A strengthening (S1/S2/W+) kills the witness point. Its tilings are incomplete, and nothing over tilt boxes is admitted.
- Current consumer: the T-only ATC model (T centres only).
- RESULT (exactly one): PRECISE MISSING PREMISE MP-SI12.
  - (P-a) A token centre variable a_tau is needed (Fix domain, width d).
  - (P-b) A branch forced uniformly over the boxes is needed.
  - (P-c) In (-,-) and (+,+), BS makes the T corner rows redundant. So the needed information is centred signed ATC (vertex demands), and ATC-CROSS's corner information cannot produce opposite demands there.
  - (P-d) In the opposite classes, corner demands require m < m_crit, about 0.4050896.
  - (P-e) Any gain lies in intersections of slabs: |b| eps is 9.66e-4 at m0; eta_max is 5.69e-4; the vertex slab is < (s/2)eps, about 7.7e-3.
  - (P-f) The only centre-free rows are signed-TS2 sandwiches, and no sandwich is established.
- The pilot has no survivor (STOP, 25/25). SHARED-ANGLE rows cannot repair its T tilt-box failure. No duplication.

3. PROPOSALS (not run)
- How rows would be added (proposal only): add a_tau, the signed t_tau, signed chord rows, eight-branch unions, corner rows only in opposite classes below m_crit, and signed TS2. Decision: do not integrate now.
- F2 (proof-only audit of BS, VS, VS-R, signed TS2 and the identity):
  - Target: that audit, for any number of squares and any L.
  - Purpose: a P2 ingredient; it applies to every class k, and E1 satisfies it.
  - Added information: VS-R, the robust moving-owned forcing that Section 4 lacks.
  - Cheap rejection: the sd_check controls.
  - Pilot limit: none.
  - Success: SOUND, or an exact counterexample.
- F1 (conditional; one exact survivor point):
  - When: only if a future model carries token centres, or the pilot shows a survivor.
  - Target: the sign ledger at that point.
  - Purpose: k=3 only.
  - Added information: token centres plus a signed tau.
  - Cheap rejection: cross-pair packings, E1V, fixtures.
  - Pilot limit: one point, boxes down to d/1024, <= 20 CPU-minutes, 1 process.
  - Success: a point exclusion or an exact survivor.
  - Scale decision: a separately gated box only.
  - Reopening condition: a sandwich proof, or an opposite class with m < m_crit.
- Stop: integration is stopped for si12 (-,-).

4. CONTROLS
- My kernel reproduces the audited values: Prop. 3 is empty at pass 1; SAC17 pass 1 gives exactly [-2026410513289627/2473247754214400000, 10901674828850017/8215305382784000000] and pass 2 is empty.
- In E1V, all ten near-axis squares keep t = 0.
- E1 is never excluded. No E1V frame is within rho of the VS3-R frame.
- Not used: the 14 decoupled witnesses (no centres manufactured) and the 9 coupled witnesses (not re-rejected). The 339-point comparison was not redone.

5. REPLAY: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 sd_check.py, expected last line SAC-DECISION EXACT CHECKS PASS 302.

8. RELEVANCE
- Validity stage: new lemmas and fixtures are reported, candidate, not audited. SHARED-ANGLE is an independently audited candidate (registry: master-proof-audit-pending).
- Exact gain against ACCEPTED scopes: none. Bounds are unchanged: 461300/99853 < s_17 <= U. No residual coverage.
- Contribution (conditional):
  - a proof ingredient for P2 (BS, VS, VS-R, signed TS2, identity);
  - a method obstruction: corner rows cannot help a same-sign T pair, and ATC core lines miss corners;
  - for si12: no demonstrated gain (Kein belegter zusaetzlicher Gewinn).
- Remaining gap: token centres and forced branches; the universal coverage bridge; the k>=4 complement.
- Proposed decision: no rows in the pilot; record MP-SI12; F2 proof audit; F1 dormant; the next-boundary ATC-CROSS audit may reuse E-A and P-c.

## Exact statements

- **BS** [PROVED] (All unit frames not at a multiple of pi/4; any number of squares; walls and zero-coordinate normals excepted.): Every edge normal of a unit frame with signed tilt theta in (-pi/4,pi/4)\{0} has w=cos|theta|+sin|theta| and b=-sgn(theta)(cos|theta|-sin|theta|). Hence the Theorem 2 demand is sgn(alpha)=sgn(theta). For obstacle families of one signed-tilt sign, (eq:weighted) is the sum of single rows and (eq:sine) is feasible iff each row is.
  Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 sd_check.py (P1)
- **VS and VS-R** [PROVED] (A unit square with |alpha|<=eps, 0<rho<1/6, genuine unit frames; closed squares, disjoint interiors, boundary contact allowed.): VS: if the moving-owned normal R_alpha n0 of A separates A from P, and z in P has <n0,z-a> < 1/2, then <Jn0,z-a> sin(alpha) > 0. VS-R: under (F-O), (F-M) and (D) with the inner square Q(q,u,1-6rho), that branch is forced uniformly over the rho-box, and sgn(alpha)=sgn<Jn0,z-a0>.
  Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 sd_check.py (P6)
- **Signed TS2 and identity** [CONDITIONAL] (Near-axis squares (|tau|<=1/64), lines meeting the open core. Uses Lemma ATC, which is TEAM-A-R08-ATC, not registered at 7e38957 (Team A candidate, xaudit SOUND).): Signed TS2: on vertical lines a gap g<1 forces sgn(tau)=-sgn(t'-t) and |tan tau|>=(1-g)/|t'-t|; on horizontal lines it forces sgn(tau)=+sgn(t'-t). Identity: at a known centre, the moving-owned kernel row at a point on a core line is equivalent to the signed ATC chord-endpoint inequality on that line.
  Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 sd_check.py (P5)
- **E-A SAC17 versus ATC** [COMPUTED_RIGOROUS] (The SAC17 domain of SHARED_ANGLE.tex at L=V=11689/2500 (not a packing).): Throughout the SAC17 rho=1e-8 domain, the assignment 'all ten near-axis angles 0' satisfies every conclusion (i)-(v) of Lemma ATC on every core line. Only pairs (3,15) and (7,15) overlap. The bars of square 15 miss squares 3 and 7 by at least 0.0046, and all other margins exceed 6 rho. SHARED-ANGLE excludes every point, so ATC together with separate pairwise feasibility does not imply SHARED-ANGLE.
  Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 sd_check.py (P2)
- **VS3-R fixture** [COMPUTED_RIGOROUS] (Translation-invariant three-square fixture; not a packing, not a residual region; E1V has no frame within rho.): Three unit squares at the si12 tilt m0=497689/1280000 with signs (-,-) and rho=1/100000. Every pair is exactly realizable throughout the domain (margins 59001/40001000, 59001/40001000 and about 0.3518). No common angle exists anywhere: T0 forces alpha<0 and T1 forces alpha>0 via moving-owned branches. Theorems 1-2 are silent (same b>0). The fixed-pose kernel is empty after one pass.
  Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 sd_check.py (P4, P6)
- **MP-SI12 (the chosen consumer result)** [PROVED] (C14 si12 class, holes {(0,1),(1,2)}, same-cell pair (0102,0102), L<=V.): For si12 (0102,0102) in the pilot's T-only ATC model, no SHARED-ANGLE row is expressible without two premises: a token centre variable, and a uniformly forced branch. In (-,-) and (+,+), T corner rows are redundant (BS), so the needed information is centred signed ATC. In opposite classes, corner demands need m < m_crit, with m_crit in [11135018629819/27487790694400, 44540074519277/109951162777600]. Gains lie in slabs of thickness <= |b| eps (9.66e-4 at m0), with strict part <= eta_max (5.69e-4 at m0), or < (s/2) eps for vertex demands.
  Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 sd_check.py (P3)

## Remaining gap

No residual, class, box or bound is closed; bounds remain 461300/99853 < s_17 <= U. si12 (0102,0102) stays open: the ATC pilot stopped at box (7,8) on its CPU cap with no survivor, and the old strengthened tilings are incomplete. Any SHARED-ANGLE gain for si12 needs token centres plus forced branches (P-a, P-b), or a proved centre-free sandwich (P-f). The new lemmas BS, VS, VS-R, signed TS2 and the identity need a non-author audit (F2). The ATC-CROSS audit is next-boundary work. The universal coverage bridge and the k>=4 complement (including k=7) remain.
