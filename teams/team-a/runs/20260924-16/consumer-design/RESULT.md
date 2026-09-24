<!-- Materialized by the Team A spawner from the worker's structured final output (wf_e6a4e3cf-27d). -->

# Result: consumer-design

Status: **exact-witness**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** non-author checked (consumer-design-check: SOUND, with statement repairs V5 and V10, a hypothesis addition in V8, and the heuristic diagnosis V4 marked UNVERIFIED). No wrong refutation of an actual packing was found.
- **New proof ingredients (candidates, non-author checked):**
  - **Lemma XR** (token anchors force exact forbidden rectangles for every non-token square; 28 rectangles for si12).
  - **Lemma TE** (fixed-angle extension feasibility decided at edge-line intersections). The check adds the hypothesis int(O_j) nonempty.
  - **INNER-SOUND:** the inner-obstacle extension test is sound in the relaxation direction.
- **Method obstruction (exact):** INNERWIT78. Any test whose token obstacles use only Fix, tilt <= 1/64 and the container is feasible on I_7 x I_8. So it cannot refute that box without refining the token domains.
- **Exact gain against the ACCEPTED scopes:** none. Nothing is excluded.
- **Decision:** DEFER, endorsed by the check. The proposed follow-up XR1B-78 would need two things first: a master amendment to the stopped pilot's reopening condition, and the gate-field repairs of V10. It is not launched.
- **Queue revision 22 addendum:** the master's filter sequence, and the audit-pending inputs ORIENTATION-PATH and FREE-SQUARE-Q4, are added in `runs/20260924-18/consumer-design-v2` (design only).

## Report

REPORT: consumer-design (Team A run 20260924-16; A-20260924-015 revision 3; queue revision 20 at 5b7ff74)
The harness refused REPORT.md, so REPORT.txt is the report file. This text reproduces its content in full.

SCOPE: design only. The consumer is si12 box I_7 x I_8, compared with ROTATION-ARC / FREE-SQUARE-Q4.
- Master inputs: git show 5b7ff74:research/master/spatial-structure-20260924/{REPORT.md,TEAM_A_NEXT.md,ROTATION_ARCS.tex}.
  - I read the ROTATION_ARCS proofs only to extract their hypotheses. I did NOT audit them: Team B audits them under B-010.
  - The worktree HEAD a1bedb9d records a later queue receipt. I did not use it for any status.
- Bounds are unchanged: 461300/99853 < s_17 <= U. OPT and G are unresolved.
  - E1 is an actual packing at U < V. It has k=7 and lies outside C14, so it is outside every domain here. Nothing below excludes it.
- Tools:
  - Python 3.14 standard library, Fraction. Floats appear only in the disc_*.py files, which are labelled DISCOVERY.
  - At most one compute process ran at a time, about 25 CPU-min in total.
  - No web access and no MCP tools. Git was used read-only.
  - Producer code (tp_point.py, sha256 c9fc5f86...) was read, not imported.

DEPENDENCY STATUS (control/claims.json at 5b7ff74 only)
- C14-FOUND: accepted-master-audited. Used for the Fix token ranges and the C14X typing rows B2/B3.
- ATC: accepted-master-audited. Used for exact chords and the anchored line intervals.
- SHARED-ANGLE: accepted-master-audited. Comparison only.
- ATC-CROSS: master-proof-audit-pending. Comparison only.
- ROTATION-ARC, SPATIAL-ELIM, FREE-SQUARE-Q4: master-proof-audit-pending (B-010). Nothing below depends on them.
- TEAM-A-R13-ATCBOX77: NOT registered. Team A candidate; its non-author xaudit found it SOUND.
- Pilot lemmas OCT, TY, CH, SL, PR: not registered; xaudit found them SOUND.

1. CONSUMER AND ITS PROVED DOMAIN

The consumer:
- Class: si12 = C14^c(H), H={(0,1),(1,2)}, at L<=V. Fourteen squares have unsigned tilt <=1/64 and constant holes H; three squares are exceptional.
- Pair type (0102,0102;-,-): two exceptional squares T0 and T1, both typed in cell 0102, both of sign -1.
- Tilt grid: m=tan(t/2), I_j=[M0-1/32+j/256,...], M0=497689/1280000.

Old necessary model: the T-only ATC model of the atc-pilot (run 13).
- (a) The typing box Z(I), with f_lb.
- (b) Single-square ATC(a) slot rows on the 328 band lines. They use the Fix tokens: the core corner of token (k,l) lies in [ks,ks+d]x[ls,ls+d], and the anchors are G_k=[ks+d,(k+1)s].
- (c) T0 and T1 have disjoint interiors, tested with OCT octagons.
- T2 and the token-token rows are dropped.

Proved domain:
- The closed box I_7 x I_7 with all centres in Z(I_7) (ATCBOX77). It is conditional on ATC and on admission of the box method.
- Measure-zero point statements: the 25 grid points of I_7 x I_8, and the tilt point (M0,M0).
- STOPPED: I_7 x I_8 was not refuted within 1412 CPU-s at depth 18. The rest of the strip is uncovered.

Premises that hold:
- C14-FOUND typing and Fix ranges (accepted).
- ATC's anchored intervals. The admission requires the consumer to prove its ranges, and Fix supplies them.
- Lemma SL greedy stacking.

Premises that do not hold:
- The token centres are known only to width d=3693/5000.
- There are no forced branches (MP-SI12).
- There is no premise on T2.

2. WHAT FREE-SQUARE-Q4 / ROTATION-ARC NEED; WHAT IS MISSING

FREE-SQUARE-Q4 as stated needs:
- fixed rational square obstacles;
- a rational container;
- one body that is free in both translations and its full rotation.
It decides existence over all centres and all angles.

The six-probe corollary uses fixed inner squares of side 1-9rho over rho=1e-8 boxes, with the moving centre fixed.

Free body: T1 (T0 and T1 are symmetric). Its extra constraints are:
- the typing box, as fixed half-planes on the centre;
- the tilt box I_8, as a sub-chart;
- the container [0,V]^2, which is sound for L<=V.

MH1, moving obstacles. There are two kinds: the tokens (width d, tilt <=1/64) and T0 (Z(I_7) is about 0.971x0.975; tilt width 1/256 in m).
- For the tokens, a uniform fixed contract EXISTS: Lemma XR (section 3.2). Each rectangle is a union of two squares, so Q4 applies as stated.
- T0 over Z(I_7) has no usable inner body: it has EMPTY interior (IB3: projection widths 1.3742 and 1.3745 are >1). T0 must be branched.

MH2, token ranges much wider than rho.
- Every set contained in all Fix token squares of (k,l) lies in H*_k x H*_l, with widths 1307/5000 (interior tokens) and 10771/40000 (wall tokens).
- The anchor square GxG has side 4913/20000 and is contained in every token square.
- The sound OCT inner octagon lies between the two (IB1, IB2).
- At most 63/8000 lies beyond the band on the interior side, and at most 63/4000 on the wall side.

MH3, T frames over tilt boxes.
- The OCT octagon over I_7 has loss 1.154e-5, but it is not a square.
- The best inner square over I_7 has side^2=(1+mu^2)/(1+mu)^2 with mu=(m1-m0)/(1+m0m1), a loss of about 3.38e-3.
- That exceeds the one-body margin 1.2e-3. It is harmless after the factorisation in section 3.5.

MH4, typing rows and sub-charts.
- f(theta) contains sin 2theta, so it is not of the form (2) in ROTATION_ARCS. Use f_lb per box: fixed half-planes, which is sound.
- Centre windows and tilt sub-charts are handled by the Q4 proof, but they are not in its statement.

MH5: T2 is dropped (sound). All data are rational.

3. THE INNER-OBSTACLE EXTENSION TEST

3.1 SOUNDNESS [PROVED]
Suppose a packing has its poses in a box B. Then:
- The actual T1 misses int(O), and so it misses int(Inn(O)) for every obstacle O. This needs Inn(O) inside O for every pose allowed on B.
- T1 lies in [0,L]^2, which is a subset of [0,V]^2.
- Typing gives centre in Z(I_8).
So "infeasible on B" implies "no packing on B".
- The argument survives dropping obstacles and replacing T1 by z+K(I_8).
- Inner bodies with empty interior are vacuous.
- Only closed containment is needed.

3.2 LEMMA XR [PROVED; candidate TEAM-A-R16-XR]
Setting: band k, meaning vertical lines x=t with t in (ks+d,(k+1)s). The tokens (k,l), l not in H, are ordered by their anchors [g_j,h_j].
- E_0=0 and E_j=max(E_{j-1}+1,h_j).
- S_n=V and S_{j-1}=min(S_j-1,g_j).

Statement.
- Every non-token square T of an admissible packing at L<=V has int(T) disjoint from int([ks+d,(k+1)s]x[S_{j-1},E_j]).
- Horizontal bands are transposed.
- Conversely, a square inside [0,V]^2 that avoids all band-k rectangles passes the slot row on every band line.

Proof.
1. The windows [E_i,S_i] are ordered and pairwise disjoint, because S_{j-1}<=g_j<h_j<=E_j and both sequences are monotone.
2. Every open token core in column k meets the line: p<=ks+d<t<(k+1)s<=p+s.
3. By ATC, each token chord has length >=1, contains its anchor G, lies in [0,V], and its interior misses T's open chord (a,b).
4. By anchor order and greedy stacking, there is an i with E_i<=a and b<=S_i.
5. So (a,b) misses every gap [S_{j-1},E_j]. Take the union over t.
6. Converse: a connected open chord that misses the closed gaps lies in a single window.
7. Using V is sound, since S_j(L)<=S_j(V).
8. Every aspect ratio is <2, so each rectangle is a union of two squares whose interiors cover its interior.

For si12 there are 28 rectangles. They reach up to 0.0315 beyond the anchors.

Checks (xr_check.py 1500 20260924: PASS).
- X2, the positive control: the nine actual si20 16-square packings avoid all si20 rectangles (minimum gap 4.56e-2).
- X3: all 1363 failures on the 328 lines overlap a rectangle.
  - For all 1364 overlaps an exact failing line was constructed.
  - One pose overlaps a rectangle but passes all 328 lines, so the continuum model is strictly stronger.
- X4: the si12 coupled witness overlaps rectangles.

3.3 STRENGTH OF THE LITERAL TEST [COMPUTED_RIGOROUS; TEAM-A-R16-INNERWIT78]
The witness pair, both of sign -1:
- T0: m0=388093/1000000 in I_7, centre z0=(2143266,3105171)/10^6.
- T1: m1=502689/1280000 in I_8, centre z1=(1408515,2392746)/10^6.
Exact facts:
- Both satisfy the typing rows with their own f.
- Both lie in [0,V]^2.
- Their interiors are disjoint (gap 0.018).
- Each is disjoint from all 14 boxes H*_k x H*_l (gap 0.0079).
- Both overlap XR rectangles, so this is not a witness for the ATC model.

Corollary [PROVED].
- Take any test whose token obstacles use only Fix, tilt<=1/64 and the container.
- On any refinement of the T boxes that contains the witness, that test is feasible.
- So it cannot refute I_7 x I_8 without refining the token domains.

Exact sizes:
- Token inner bodies: width <=1307/5000 (<=10771/40000 at a wall).
- T0 over Z: empty.
- T0 over I_7: square loss 3.38e-3, octagon loss 1.15e-5, plus delta(|c|+|s|) per leaf.

3.4 LEMMA TE [PROVED; candidate TEAM-A-R16-TE]
Statement. Let K, O_j and W be compact convex polygons. Then F={z in W: int(z+K) and int(O_j) are disjoint for all j} is nonempty iff an intersection of two non-parallel edge lines of W and of O_j+(-K) lies in F.

Proof. F is a finite union of compact convex polygons. A nonempty one has an extreme point with two independent active lines.

- This is the fixed-angle case of Q4's line-pair device, proved independently.
- With K=K(I), F encloses every centre over the whole tilt box.

Checks.
- te_check.py: PASS, 0.8 CPU-s.
  - TE1: at both endpoint tilts of I_8, the window x>=21/10 of the typing box has NO XR-feasible centre.
  - TE2: the full box has feasible centres.
  - TE4 (mutation): without the (2,2) rectangles the window opens at (2.3253,2.3510).
  - TE3: 18/18 actual si20 T centres are feasible.
- te_top_probe.py: the windows x>=21/10 and x>=2 are EMPTY at m=2061/5000, 413/1000, 2069/5000, 41421/100000 and 41422/100000.
All of these are point statements only.

3.5 DIAGNOSIS [HEURISTIC; disc_*.py, out/*.log]

Maximal pair margin F* at (7,8), by model:

| Model | F* |
|---|---|
| XR | -1.169e-3 (binding rows: the single-body (1,1)v and (2,2)v at the lower-right end of the channel x+y≈4.67) |
| L328 | -1.6e-3 |
| XR + sound token inner bodies | -1.169e-3 (unchanged) |
| XR + H* bound (not sound) | -2.41e-3 |
| inner bodies only | +1.89e-2 |
| H* only | +7.9e-3 |

Among individually feasible pairs, the best T-T separation is -0.1203 (XR) and -0.1196 (L328). This matches xaudit's -0.1214.
- The pair overlap is therefore robust. The STOP is a one-body window problem.

F* depends only on the larger tilt:

| Box | F* |
|---|---|
| (6,6) | -1.77e-3 |
| (7,7) | -1.46e-3 |
| (7,8) | -1.17e-3 |
| (7,9) | -9.1e-4 |
| (10,10) | -6.7e-4 |
| (12,12) | -2.5e-4 |
| (13,13) | -8e-5 |
| (14,14) | -5e-6 |

- At (14,14) the lower-right T is T-T separated by more than 0.011. So emptiness there rests on the single-body margin alone.

Exact supporting fact (IB5):
- The rectangle corners (2s,2) and (2s+d,V-2) differ by (d,gamma), with (d+gamma)^2=49999041/25000000<2.
- At 45 degrees the diagonal gap is 1-9.6e-6.
- The squeeze opens iff L>=(4s+4+sqrt2)/2≈4.6756068, and V lies only 6.8e-6 below that.

Consequences:
- Single-line refutation needs leaves smaller than the overlap margin: about 1e-3 at (7,8) and about 1e-5 near 45 degrees. Quadtree depth therefore explodes.
- Exact one-body elimination (TE or Q4) removes that depth.
- Q4's exact rotation is needed only where the OCT loss (about 1.15e-5, scaling as Delta^2) exceeds the margin, i.e. at I_14. Otherwise the tilt box can be split instead.

4. RELATION TO ATC, ATC-CROSS AND SHARED-ANGLE
- ATC: XR is the continuum closure of ATC(a). It adds no information beyond ATC(a), and it supplies the token contract that Q4 needs.
- ATC-CROSS: the XR model is exactly the core-line model for the tokens. For si12 the new mechanism does NOT add the missing token corners.
  - Only the free body and the T-T interaction are treated as full squares.
  - Token inner bodies reach at most 63/8000 (63/4000 at a wall) beyond the band.
  - XR plus sound inner bodies equals XR; even the H* bound only moves F* to -2.4e-3.
  - Corners need narrow token ranges, like rho in the six-probe corollary. That is the token-centre contract MP-SI12 lacks.
- SHARED-ANGLE: XR is uniform in tau, so it discards the signs, and Q4 does not restore them.
  - Q4 removes the need for enumerated forced branches, but only for one free body.

5. GATE AND DECISION
Proposed decision: DEFER the launch. XR1B-78 is ready to gate, but it needs two things first.
- P1: master must amend the stopped pilot's reopening condition. This follow-up adds only the continuum closure and an exact mechanism, and PLAN says no ATC-pilot restart.
- P2: a non-author audit of Lemmas XR and TE.
- FREE-SQUARE-Q4 is not needed for this box. It is needed only for the optional exact-rotation variant at I_14, which is conditional on B-010 plus master admission.

Gate fields:
- Target: si12 (0102,0102;-,-) on the closed box I_7xI_8, in the continuum T-only ATC model (XR, typing, [0,V]^2, T-T). The conclusion would be conditional on ATC, C14-FOUND, OCT, PR, XR and TE.
- Purpose: test the one-body-window diagnosis. Scope is k=3 only; E1 is outside it.
- Added information: continuum lines, which are strictly stronger (X3), plus exact elimination. No accepted scope covers this box.
- Cheap rejection: already done (TE1, X2, TE3, TE4, X4).
- Pilot limit: one box, with I_7 and I_8 not split. At most 900 CPU-s under a perl alarm, at most 2 processes, with an independent checker. The steps are:
  1. Use TE with K(I_j) to show F ∩ {x>=21/10} is empty.
  2. Build a dyadic cover to depth <=8, keeping only boxes that meet F.
  3. Run the PR pair test (heuristic margin 0.12).
- Stop:
  - (a) A candidate appears in the window. Test the actual square exactly; if it is feasible, that is an exact model point, which obstructs the model on this box.
  - (b) The pair test fails at depth 8.
  - (c) The cap is reached.
  - No escalation.
- Success: an exact certificate with an independent replay, the positive controls, and mutations.
- Scale: after success only, propose 118 boxes. I_14 needs a split or Q4. Other types need their own XR geometry. The strip is 14.7% of one job's open area.
- Reopening: needs new information, such as joint two-T chord rows, a token-centre contract, or sign rows.

REPLAY: zsh replay.sh takes about 9 CPU-s and prints INNER BOUNDS / XR CHECK / WITNESS CHECK / TE CHECK / TOP PROBE PASS. Input hashes are in out/INPUT_SHA256.txt; file hashes are in SHA256SUMS.txt.

RELEVANCE
- Validity stage: reported.
  - XR and TE are PROVED, with exact controls.
  - INNERWIT78 is COMPUTED_RIGOROUS.
  - The diagnosis is HEURISTIC plus exact point checks.
  - There is no non-author audit.
- Exact gain against the ACCEPTED scopes: none. There is no new exclusion, and the bounds are unchanged.
- Potential category (conditional):
  - proof ingredient: XR, TE and the one-body factorisation;
  - method obstruction: INNERWIT78.
- Remaining gap: si12 outside I_7^2, si138, C13 and k>=4. Near 45 degrees, emptiness rests on V being 6.8e-6 below the squeeze threshold.
- Proposed decision: DEFER the launch; XR1B-78 is gate-ready under P1 and P2. Do not apply Q4 to si12 before B-010 and admission.

## Exact statements

- **TEAM-A-R16-XR (Lemma XR)** [PROVED] (C14 classes with constant holes H and Fix ranges (C14-FOUND); any non-token square; closed squares, disjoint interiors, contact allowed, open chords; L<=V=11689/2500. Depends on ATC and C14-FOUND (both accepted-master-audited at 5b7ff74) and Lemma SL (xaudit SOUND, unregistered).): For hole set H with Fix tokens and band k (lines x=t, t in (ks+d,(k+1)s)), with E_0=0, E_j=max(E_{j-1}+1,h_j), S_n=V, S_{j-1}=min(S_j-1,g_j) over the column-k tokens ordered by anchors [g_j,h_j]: every non-token unit square T of an admissible packing at L<=V has int(T) disjoint from int([ks+d,(k+1)s]x[S_{j-1},E_j]) (horizontal bands transposed). Conversely avoiding all band-k rectangles (T in [0,V]^2) gives the ATC(a) slot row on every band-k line. Each rectangle is a union of two squares covering its interior.
  Replay: cd teams/team-a/runs/20260924-16/consumer-design && /opt/homebrew/bin/python3 xr_check.py 1500 20260924
- **TEAM-A-R16-TE (Lemma TE)** [PROVED] (Planar convex polygons; exact rational data. The fixed-angle case of the FREE-SQUARE-Q4 line-pair device, proved independently (not an audit of Q4).): For compact convex polygons K (fixed orientation), O_j, W: F={z in W: int(z+K) and int(O_j) are disjoint for all j} is nonempty iff an intersection point of two non-parallel edge lines of W and of O_j+(-K) lies in F. With K the OCT octagon of a tilt box I, F contains every feasible centre for tilts in I.
  Replay: cd teams/team-a/runs/20260924-16/consumer-design && /opt/homebrew/bin/python3 te_check.py
- **INNER-SOUND** [PROVED] (si12 (0102,0102;-,-) boxes at L<=V; any sub-family of obstacles; contacts allowed.): The inner-obstacle extension test is sound (packing implies feasible). Replace each obstacle by a closed set contained in it for every pose allowed on the box, keep the typing box (f_lb), the tilt box and [0,V]^2, and decide one-square extension. If a packing of the class has its poses in the box, the actual free square is feasible for the test. This remains true after dropping obstacles or shrinking the free square to z+K(I).
  Replay: analytic (REPORT.txt section 3.1)
- **TEAM-A-R16-INNERWIT78** [COMPUTED_RIGOROUS] (si12 pair type (0102,0102;-,-), tilt box I_7 x I_8, L<=V. Not a packing and not a T-only-ATC witness.): Take T0 with m0=388093/1000000 in I_7 and T1 with m1=502689/1280000 in I_8, both of sign -1, with centres (2143266,3105171)/10^6 and (1408515,2392746)/10^6. They satisfy the cell-0102 typing rows, lie in [0,V]^2, have disjoint interiors, and are each interior-disjoint from all 14 boxes H*_k x H*_l. Those boxes contain every inner body of a Fix token. Hence every inner-obstacle extension test whose token obstacles use only Fix ranges, tilt<=1/64 and the container is feasible on every refinement of the T boxes that contains these poses. It cannot refute I_7 x I_8 without refining the token domains. Both squares violate ATC(a).
  Replay: cd teams/team-a/runs/20260924-16/consumer-design && /opt/homebrew/bin/python3 witness_check.py
- **INNER-BOUNDS IB1-IB5** [COMPUTED_RIGOROUS] (Fix ranges with tilt<=1/64 and container at V; atc-pilot tilt boxes I_7 and I_8.): Inner bodies of Fix tokens: GxG (side 4913/20000) is contained in every token square. Every inner body lies in H*xH*, with widths 1307/5000 (interior) and 10771/40000 (wall). The sound OCT inner octagon lies between the two. T over Z(I_7) or Z(I_8): the projection widths exceed 1.374, so the inner body has empty interior. Tilt-box losses over I_7: OCT 1-kappa=1.154e-5; best inner square side^2=(1+mu^2)/(1+mu)^2, a loss of about 3.38e-3. Squeeze: (d+gamma)^2=49999041/25000000<2, so the 45-degree diagonal gap is 1-9.6e-6. It opens iff L>=(4s+4+sqrt2)/2≈4.6756068.
  Replay: cd teams/team-a/runs/20260924-16/consumer-design && /opt/homebrew/bin/python3 inner_bounds.py
- **TE-POINTS** [COMPUTED_RIGOROUS] (Measure-zero tilt points only; no interval certificate.): Consider a sign -1 unit square at exact point tilts: both endpoints of I_8, and m=2061/5000, 413/1000, 2069/5000, 41421/100000, 41422/100000. At each of these tilts, no centre in the window x>=21/10 of its cell-0102 typing box avoids all 28 si12 XR rectangles (also for x>=2 at the top tilts). The full box does contain feasible centres. The mutation that removes token (2,2) opens the window. All 18 actual si20 T centres pass.
  Replay: cd teams/team-a/runs/20260924-16/consumer-design && /opt/homebrew/bin/python3 te_check.py && /opt/homebrew/bin/python3 te_top_probe.py
- **STOP-DIAGNOSIS** [HEURISTIC] (Labelled float discovery; not evidence.): Float discovery gives the following at box (7,8). The pair margin F* is -1.169e-3 (XR), -1.6e-3 (L328), -1.169e-3 (XR plus sound token inner bodies), +1.89e-2 (inner bodies only), and +7.9e-3 (H* only). Among individually feasible pairs, the best T-T separation is -0.120. So the STOP is a one-body window problem. Its margin depends only on the larger tilt and falls from -1.77e-3 at (6,6) to about -5e-6 at (14,14).
  Replay: cd teams/team-a/runs/20260924-16/consumer-design && /opt/homebrew/bin/python3 disc_pair_margin.py XR 7 8 200 2 tt

## Remaining gap

Nothing is excluded. si12 remains open outside I_7^2: 119 strip boxes plus mirrors, the other types and signs, and the 28 multisets. si138, C13 and k>=4 are untouched, and the bounds are unchanged.

Lemmas XR and TE and INNER-WIT-78 have no non-author audit. The one-body diagnosis is heuristic apart from exact point checks.

FREE-SQUARE-Q4 is still pending under B-010 and is not applied here. Near 45 degrees, the T-only ATC emptiness rests on a margin of about 1e-5, because V is 6.8e-6 below (4s+4+sqrt2)/2.

The token-corner and sign information (ATC-CROSS, SHARED-ANGLE) needs a token-centre contract, which is missing.

Launching XR1B-78 requires two things first: master amending the stopped pilot's reopening condition, and an audit of XR and TE.
