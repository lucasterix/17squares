<!-- Materialized by the Team A spawner from the worker's structured final output (wf_8e2f0dc2-769). -->

# Result: notch-consumer

Status: **blocked**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** reported, with exact premise checks; no non-author check yet. Per the A25/A26 guards it was STOPPED at a precise failed premise. No NOTCH criterion was evaluated on the XR bodies, and no search was run.
- **Result:** the existing consumer (si12 (0102,0102;-,-), box I_7 x I_8) has **no NOTCH application that adds information**.
  - Author form: the size premise fails for the XR rectangles, anchors, H* and walls. The S1J cores have no common edge.
  - Under the candidate S1: the edge premise holds within each band. It fails on the 4 hole windows, on uniform H-pos (the typing boxes are about 0.97 wide; it holds only on 12 named sub-boxes), and on H-agg.
  - **Lemma NX (proved):** if the necessary model already contains the rows int T cap int O = empty for the obstacles used, NOTCH on those obstacles adds nothing. A useful NOTCH consumer therefore needs a proved forced body that is NOT already in the model.
- **Gain against the ACCEPTED scopes:** none. This is a method obstruction with a named missing premise.
- **Missing premise:** a proved forced body outside the XR rectangles and the container exterior, on a genuinely unresolved domain, with overlapping transverse projections (S1 form) or a common edge with sides >= 1/sqrt2 (author form). An example would be a proved token-centre contraction to width <= 937/4000.
- **Proposed decision:** stop this consumer. I_7 x I_8 stays unresolved, and DEFER stays. Reopen only with such a forced body. No contraction campaign.

## Report

notch-consumer: one forced-rectangle application of NOTCH on consumer-v2, si12 (0102,0102;-,-), box I_7 x I_8
Team A run 20260924-20, task A-20260924-017 item 5 (queue revision 24, origin/main ea72fa9). Master guards A25 (e59d37e) and A26 (7779d0f) were read as BRIEF.md instructs. The harness refused REPORT.md, so the report file is REPORT.txt. The worker notch-consumer did not author NOTCH, XR, S1J or the notch audit.

VERDICT: I found the precise failed premise, so the consumer is STOPPED as the guard prescribes.
- The existing consumer has no NOTCH application that adds information.
- I produced no new inequality.
- I evaluated no NOTCH criterion ((1), (2), (3) or M) on any XR body.

0. STATUS, INPUTS, CONVENTIONS
Status comes only from control/claims.json at ea72fa9:
- NOTCH: master-proof-audit-pending. The run-20 non-author notch-audit found it SOUND.
- Accepted-master-audited: C14-FOUND, ATC, ATCBOX77 (closed box I_7 x I_7) and EXT461.
- E1: inherited-exact. G and OPT: unresolved.
- Not registered at ea72fa9: TEAM-A-R16-XR, TEAM-A-R16-TE, TEAM-A-R16-INNERWIT78, S1J-78, S1J-WIT78, and TEAM-A-R20-NOTCH-CORNER (S1/S2, candidate).
- For information only: at 7779d0f, S1J-78 is accepted in its radius-1/1000 neighbourhood of INNERWIT78.

Inputs (pinned):
- The master's XR_DIMENSIONS.json at e59d37e. Its sha256 matches the MANIFEST. It holds the 28 exact XR boxes from 94723286.
- The consumer reports. The local copies are byte-identical to 94723286.
- EX=172481/64000, EY=147339/40000 and Lemma TY, from the admitted ATCBOX77 PROOF.txt at ea72fa9.
- E1V at ea72fa9, and legacy E1.

Conventions:
- Squares and rectangles are closed. Disjoint means disjoint interiors; contact is allowed.
- L<=V=11689/2500, s=3937/4000, d=3693/5000, gamma=1689/2500.

1. PREMISE TABLE (tested square T0 or T1)
H-size: the author statement requires w,h>=1/sqrt2.
- XR rectangles and same-owner hulls have sides <=811/2500. FAILS. This is cited from A25 and not recomputed.
- Anchors have side 4913/20000. FAILS.
- H* has side 1307/5000. FAILS.
- S1J cores have disjoint projections, so there is no common edge. That domain is already excluded (A26, cited).
- Container walls:
  - A notch with its edge on or behind a wall is vacuous: a contained square has its centre at depth >=1/2, which contradicts d<1/2.
  - Parallel walls are L>1 apart, so a+b<1 fails.
  - A wall plus an XR rectangle fails size through the XR member.
- RESULT, author form: NO justified pair exists. The failed premise is H-size.

Under S1, positive sizes suffice. S1 is CONDITIONAL on the candidate NOTCH-CORNER, whose argument I re-derived. The remaining premises then stand as follows (all exact):
- H-edge HOLDS within each band.
  - The transverse projections are exactly G_k.
  - Truncation keeps the full width 4913/20000.
  - Each anchor lies in both XR rectangles of its owner.
- H-gap:
  - 32 of the 36 windows have length in [1689/2500, 3693/5000], which is <1.
  - The 4 hole windows have length 1+gamma. They FAIL.
- H-pos FAILS uniformly.
  - Z(I_7) and Z(I_8) are about 0.971 x 0.975, both wider than 1/2.
  - H-pos holds only on 12 named sub-boxes. Example: the T1 centre in [Zx_lo(I_8), 5937/4000) x [11811/4000, Zy_hi(I_8)], facing (0,2)v/(0,3)v.
- H-agg FAILS: every band has G>=1689/500 > sqrt3/2.
- H-new FAILS: the obstacles would have to carry information the model lacks (Lemma NX).

2. LEMMA NX [PROVED]
Setting: a necessary model M for T contains the rows int T cap int O = empty for each listed O, and T in [0,V]^2. Each of R_+ and R_- satisfies one of:
- int R lies in int O for some listed O; or
- int R misses (0,V)^2.

Claim:
- Every M-feasible pose satisfies every sound consequence of avoiding R_+ and R_-.
- In particular it satisfies NOTCH (2), in the author form or the S1 form.
- So such an instance rejects only poses that M already rejects.
- On the notch domain the instance is equivalent to the two rows.

Proof:
1. The rows give the avoidance.
2. NOTCH necessity then gives (2).
3. Conversely, (2) makes the cap triangular, and its extreme points (the cut endpoints) lie in [Y_-,Y_+].

Application:
- All forced bodies of the consumer (XR rectangles, anchors inside XR, walls) satisfy the setting.
- So no NOTCH application, in either form and on any sub-box, trims what the XR model keeps.
- Whether that model excludes I_7 x I_8 is the deferred XR1B-78 question.

3. CONTROLS (exact SAT; no NOTCH criterion evaluated)
INNERWIT78:
- Its T centres face only hole windows, so no notch instance applies.
- XR violations are reproduced: (2,2)v,h for T0; (1,1)v,h for T1.

S1J-WIT78:
- T0 faces two short windows: (2,1)v/(2,2)v, and (1,1)h/(2,1)h.
- T0 misses all four rectangles, so both notch inequalities hold there (CONDITIONAL on S1).
- T1 faces none.
- The pair violates XR only through (1,1)v for T0, and (0,2)v and (0,2)h for T1.
- So the notch instances are strictly weaker than the XR rows: they reject neither witness.

Nine si20 packings:
- Not applicable, because the rectangles are specific to the type.
- By NX, any si20 notch inequality holds for them (run-16 X2, cited).

E1:
- It has 7 tilted squares in E1V and legacy E1, by a proved test: ratio>=1/63 implies tilt>1/64. The |m|<=1/127 implication is not used.
- It lies outside C14, and it is never excluded.

4. REPLAY
/opt/homebrew/bin/python3 teams/team-a/runs/20260924-20/notch-consumer/premise_check.py
- The first line must be "PASS notch-consumer premise checks".
- It is deterministic and takes about 1 s.
- Script sha256 c3678f3b...; output sha256 cf3b6ea3....

5. RELEVANCE
Validity stage: reported by the author; no non-author check yet.
- NX: PROVED.
- The premise map and the controls: COMPUTED_RIGOROUS.

Exact gain against ACCEPTED scopes: NONE.
- The bounds are unchanged: 461300/99853 < s_17 <= U.
- I_7 x I_8 remains open.

New information:
- (a) Once S1 is admitted, the A25 size guard is no longer binding.
- (b) The binding premise is informational (NX).
- (c) The exact premise map above.

Remaining gap: a PROVED forced body outside XR and the container exterior, on an unresolved domain.

Proposed decision:
- STOP. Keep DEFER: no XR1B-78, no strip, no campaign.
- Candidate TEAM-A-R20-NOTCH-XR-VOID.
- Reopen only with either:
  - (i) a proved token-centre contraction or another outside body; or
  - (ii) master authorisation of XR1B-78. There, S1-NOTCH would only be an angle-uniform two-row evaluator on the 12 sub-boxes.

## Exact statements

- **NX** [PROVED] (General lemma; applied to the si12 C14 class, H={(0,1),(1,2)}, L<=V, tilt box I_7 x I_8, centres in Z(I_7) x Z(I_8); closed squares, disjoint interiors, contact allowed.): If a necessary model M for a tested closed unit square T contains the rows int T cap int O = empty for listed obstacles O and T in [0,V]^2, then any NOTCH instance (author form, or S1 form) whose rectangles R_+/- have int R inside int O for a listed O, or int R missing (0,V)^2, rejects only poses M already rejects, and on the notch-position domain it is equivalent to the two rows. Hence on the si12 (0102,0102;-,-) I_7 x I_8 consumer (XR + typing + [0,V]^2 + T0-T1), no NOTCH application built from XR rectangles, anchors or walls adds information.
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-20/notch-consumer/premise_check.py
- **AUTHOR-FORM-FAILED-PREMISE** [COMPUTED_RIGOROUS] (si12 consumer, I_7 x I_8, T0/T1 as the tested square): Under the audited author NOTCH statement (w,h>=1/sqrt2), the existing consumer has no justified notch pair. XR rectangles and hulls are <=811/2500 (master A25, cited, not recomputed). Anchors are 4913/20000 and H* is 1307/5000, both below 1/sqrt2. Wall-edge notches force a centre depth >=1/2, which contradicts d<1/2. Parallel walls give a gap L>461300/99853>1. A wall plus an XR rectangle fails through its XR member.
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-20/notch-consumer/premise_check.py
- **S1-PREMISE-MAP** [CONDITIONAL] (si12 consumer XR geometry (28 rows from 94723286 via e59d37e)): Under S1, the size premise is removed. The facts below are exact: 1) same-band XR rectangles have identical transverse projections G_k, so truncation keeps width 4913/20000. 2) 32 of 36 windows have length in [1689/2500,3693/5000]; the 4 hole windows have length 1+gamma. 3) Z(I_7) and Z(I_8) have widths >1/2, and the centre premise holds only on 12 named sub-boxes. 4) Every band has G>=1689/500>sqrt3/2, so Theorem 2 aggregation fails.
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-20/notch-consumer/premise_check.py
- **CONTROLS** [COMPUTED_RIGOROUS] (exact witness poses of consumer-v2; E1V at ea72fa9; legacy E1): INNERWIT78: no T centre faces a window <1, so no notch instance applies. S1J-WIT78: T0 faces two short windows and its interior misses all four bounding XR rectangles (exact SAT), so both notch inequalities hold there (via NOTCH necessity, conditional on S1). T1 faces none. Both witnesses violate XR rows only outside the notch instances. E1V and legacy E1 have 7 tilted squares (proved angular test), so E1 lies outside C14.
  Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260924-20/notch-consumer/premise_check.py

## Remaining gap

What is missing is a PROVED forced body lying outside the XR rectangles and the container exterior, on a genuinely unresolved domain. It also needs overlapping transverse projections (S1 form), or a common edge with sides >=1/sqrt2 (author form). Examples are a proved token-centre contraction (width <=937/4000 gives cores >=3/4), or the OCT per-token inner slivers (at most 63/8000 beyond a band; the run-16 heuristic shows no F* gain). I_7 x I_8 remains unresolved. The bounds are unchanged: 461300/99853 < s_17 <= U. No domain is excluded.
