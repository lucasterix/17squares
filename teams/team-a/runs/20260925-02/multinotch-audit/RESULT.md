<!-- Materialized by the Team A spawner from the worker's structured final output (wf_859dc37c-0d2). -->

# Result: multinotch-audit (non-author audit of the master's MULTI-NOTCH)

Overall: **SOUND with wording repairs R1-R4. This is an independently audited candidate and a proof ingredient. It adds zero 17-square coverage and changes no bound.**

## Relevance (spawner, per control/RESULT_REVIEW.md; master assigns the final category)

- **Validity stage:** non-author audit of the master candidate MULTI-NOTCH delivered. All 8 items are SOUND; repairs R1-R4 are wording and scope only.
- **Overlap:** m = 1 is exactly the admitted NOTCH. For m >= 2 the result is a short corollary of NOTCH's per-angle equivalence (V2 Theorem 1, eq. (2)) plus the nearest-point argument. SHARED-ANGLE is the same mechanism class, a necessary-only near-axis model, and neither result includes the other. FREE-SQUARE-Q4 and ROTATION-ARC already decide fixed square obstacles exactly, so MULTI-NOTCH adds no exclusion there (NX forward direction).
- **Gain against the ACCEPTED scopes:** an exact common-angle projection with a two-vector certificate. It adds zero 17-square coverage.
- **Proposed decision:** admit as an analytic proof ingredient after R1-R3. No campaign.

## Verdicts

- **1. Common frame under quarter turns**: SOUND. R(k pi/2) preserves orientation mod pi/2, so the same quadrant representative u serves every notch. Both axial representatives fail (1). No reflection is used. Cardinal table: W {(al,d),(d,be)}, E {(be,d),(d,al)}, S {(be,d),(d,al)}, N {(al,d),(d,be)}. An unswapped reflection gives wrong vectors (372 sample mismatches). Direct exact geometry matches (1) on 27720 sampled cases plus 4 equality-contact cases (COMPUTED sample). Repair: R3 (wording): define u as the world orientation mod pi/2, add the table, keep 'no reflections'. R4: tilted notches are out of scope.
- **2. Positivity**: SOUND. V lies in the closed quadrant with coordinate sum >= min d_j > 0. So conv V misses 0, and z/|z| is a nonnegative admissible frame.
- **3. Convex hull and nearest supporting face**: SOUND. Nearest-point variational inequality, then Cauchy-Schwarz, then NOTCH's per-angle equivalence (V2 Thm 1, proof eq. (2)) in both directions. Own face proof: the positive weights of z all lie on the supporting line, so z is in conv(V cap H), a segment. The registry's projected NOTCH statement alone would not suffice. Repair: R1: cite the per-angle equivalence explicitly as the lemma used.
- **4. Degenerate hulls**: SOUND. The averaging argument covers points, collinear sets and repeats. The clamp formula is exact. On 400 exact sample instances, the pair minimum equals the independent hull-edge minimum and the supporting inequality holds. Repair: R2: replace the terse 'degenerate hull follows directly' with the averaging argument.
- **5. Two-vector certificate, strict vs weak**: SOUND. Strict <1/4 certifies infeasibility. Equality =1/4 is not a certificate: u=2z is a rational contact frame (z=(3/10,2/5), u=(3/5,4/5)). Rational input gives a rational t.
- **6. Contacts**: SOUND. Condition (1) is closed. The S1 corner argument covers a=0 or b=0. Equality contacts are retained. Rectangles of different notches may overlap without harm.
- **7. Strict four-rectangle control**: SOUND. Recomputed exactly: a+b=25/48; margins 1/1250 and 3/5000 (reversed for the second notch); midpoint squared norm 4214809/18000000<1/4, which is the exact hull minimum. Second route: 2(a+d)^2<1. Interiors are disjoint and the printed rectangles match the W/E normal forms. Direct SAT geometry at the displayed frames agrees.
- **8. Overlap with admitted theorems**: SOUND. m=1 is exactly NOTCH. m>=2 is a short corollary of NOTCH's proof. SHARED-ANGLE is the same mechanism class but a relaxed near-axis model; neither includes the other. ROTATION-ARC/FREE-SQUARE-Q4 already decide fixed square obstacles exactly, so there is no exclusion gain there. ATC and WALL-ADAPTIVE-CORE only supply rectangles. No overlap with CENTRE-STARS. Repair: Needs a named consumer where only rectangles are guaranteed.

## Report

FULL REPORT (identical to /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260925-02/multinotch-audit/REPORT.txt; the harness refused REPORT.md)

MULTI-NOTCH: non-author adversarial analytic audit (Team A, run 20260925-02, A-018)

Worker: multinotch-audit, NON-AUTHOR. Object: research/master/notch-admission-20260925/MULTI_NOTCH.tex at origin/main 712d8a2 (blob sha256 325485bf5debaa4a50ebcbbb1622782dbc63a6c852775c9954434bc91934e2d7).
Also read: NOTCH_AND_CENTRES_V2.tex, REPORT.md, TEAM_A_NEXT.md, CHECKS.json, check.py (read only; not imported, copied or run), and SHARED_ANGLE.tex sections 1-3 for the overlap comparison.
Bounds: 461300/99853 < s_17 <= U (EXT461, accepted-master-audited). Outcome-open: E1 is not assumed optimal.

DEPENDENCIES (status from control/claims.json at 712d8a2)
- NOTCH: accepted-master-audited. What is used is the per-angle equivalence proved inside Theorem 1 of NOTCH_AND_CENTRES_V2.tex (its eq. (2), before c and s are eliminated), for positive-size rectangles.
- MULTI-NOTCH: master-proof-audit-pending.
- Compared for overlap only: SHARED-ANGLE, ROTATION-ARC, FREE-SQUARE-Q4, WALL-ADAPTIVE-CORE, ATC, CENTRE-STARS. All are accepted-master-audited.

CLAIM AUDITED
- Setting: m>=1 notches around one prescribed centre p. Each notch is brought to normal form by a rigid motion whose linear part is R(k_j pi/2).
- Normal form: rectangles [-w_j^-,0]x[-b_j-h_j^-,-b_j] and [-w_j^+,0]x[a_j,a_j+h_j^+], centre (d_j,0).
- Hypotheses: all sizes > 0; 0<d_j<1/2; a_j,b_j>=0; a_j+b_j<1.
- Conventions: closed objects; avoidance means disjoint interiors, so contact is allowed.
- Claim: a common orientation exists iff dist(0,conv V)>=1/2, where V={(a_j,d_j),(d_j,b_j)}.
- Certificate: any infeasible case has a rational two-vector certificate |tv+(1-t)w|^2<1/4.

VERDICTS
1. Quarter-turn frame: SOUND.
- R(k pi/2) maps the frame u to R(k pi/2)u. That is the same orientation modulo pi/2, so it has the same quadrant representative.
- Both axial representatives violate (1), because d<1/2.
- No reflection is used.
- Cardinal table, with alpha = the +y clearance (W/E) or +x clearance (S/N):
  - W: {(alpha,d),(d,beta)}
  - E: {(beta,d),(d,alpha)}
  - S: {(beta,d),(d,alpha)}
  - N: {(alpha,d),(d,beta)}
- A reflection maps theta to pi/2-theta, which swaps c and s. Applying it without the swap gives wrong vectors: 372 mismatches with direct geometry in the sample.
- Exact SAMPLE (COMPUTED): 27720 world configurations (4 directions, 21 rational frames including the axial ones, clearance 0, size 1/100). Direct exact separating-axis geometry equals (1) in every case.
- 4 exact equality-contact cases: contact is feasible, and shrinking one clearance by 1/1000 creates overlap.

2. Positivity: SOUND.
- V lies in the closed quadrant, with coordinate sum >= min d_j > 0.
- Hence the minimiser z is nonzero and nonnegative, and z/|z| is an admissible frame.

3. Hull and supporting face: SOUND.
- Variational inequality at the nearest point z; then Cauchy-Schwarz; then NOTCH's per-angle equivalence in both directions.
- Own face proof: write z = sum lambda_i v_i with lambda_i>0. Every v_i.z >= |z|^2 and the average equals |z|^2, so all v_i lie on H={x.z=|z|^2}. Hence z lies in conv(V cap H), which is a segment or a point.
- The projected single-notch statement alone does not suffice; the per-angle equivalence is load-bearing.

4. Degenerate hulls: SOUND.
- The averaging argument covers points, collinear sets and repeated vectors uniformly. The tex sentence on degenerate hulls is terse (repair R2).
- The clamp formula for t is exact.
- SAMPLE, 400 exact instances:
  - pair minimum = exact hull-edge minimum (independent monotone-chain hull);
  - the supporting inequality holds;
  - every feasible sampled frame implies dist^2>=1/4.

5. Certificate: SOUND.
- Strict <1/4 is a certificate.
- Equality |z|^2=1/4 is NOT a certificate: u=2z is a rational contact frame. Checked: z=(3/10,2/5), u=(3/5,4/5).

6. Contacts: SOUND.
- Condition (1) is closed. S1 covers a_j=0 or b_j=0.
- Rectangles of different notches may overlap. The claim is a conjunction at one angle.

7. Four-rectangle control: SOUND, recomputed exactly.
- a+b=25/48<1.
- The printed rectangles equal my W and E forms and have disjoint interiors.
- Margins: 1/1250 and 3/5000, reversed for the second notch.
- Midpoint squared norm 4214809/18000000<1/4, with margin 285191/18000000. It is the exact hull minimiser.
- Second route: (a+d)(c+s)>=1 is impossible, since 2(a+d)^2=4214809/4500000<1.
- Direct geometry at the displayed frames confirms each frame fails the other notch.
- Scope is rectangles only, not packed squares.

8. Overlap:
- NOTCH: m=1 is exactly NOTCH. The m>=2 case is a short corollary of NOTCH eq. (2) plus the nearest-point argument.
- SHARED-ANGLE: same mechanism class, but a near-axis relaxed sine model that is necessary-only. Neither result includes the other.
- ROTATION-ARC / FREE-SQUARE-Q4: they already decide fixed rational square obstacles exactly. On rectangles inside such squares, MULTI-NOTCH adds no exclusion, only a possibly cheaper evaluation (NX forward direction).
- ATC and WALL-ADAPTIVE-CORE are sources of rectangles, not overlapping claims.
- CENTRE-STARS: no overlap.
- The tex's scope paragraph is correct.

Optional corollary (PROVED, not load-bearing): uniform centre box.
- Hypotheses hold on the whole box. Use upper bounds of a, b and d, and one fixed t.
- A strict <1/4 then excludes every centre in the box, by componentwise monotonicity of the squared norm for nonnegative vectors.

REPAIRS (wording and scope only)
- R1: cite V2 Theorem 1, proof eq. (2), as the lemma being used.
- R2: replace the degenerate-hull sentence with the averaging argument.
- R3: define u as the world orientation mod pi/2, add the cardinal table, and keep "no reflections".
- R4: say that non-cardinal (tilted) notches are out of scope.

REPLAY
cd .../multinotch-audit; /opt/homebrew/bin/python3 audit_check.py (never with -O). Expected last line: PASS multinotch audit checks.
sha256:
- audit_check.py dc4d340f38d29204319cebfcab4211342da14d45b6414a71bae592a218a9547c
- audit_check.out 20823e6ac304921518ce5da91e97999b228c1bfd58254be4a73cf03bb44a8219
About 5 s CPU. No search, no LP.

NEGATIVE CONTROL
No exclusion at any L is claimed, so E1 is untouched.

RELEVANCE
- Validity stage: independently audited candidate. All 8 items are SOUND; master acceptance is pending.
- Gain against accepted scopes: for m>=2, a new exact common-angle projection and a two-vector certificate that is strictly stronger than separate NOTCH tests. It adds zero 17-square coverage, excludes no domain and changes no bound. It gives no gain over exact same-angle models or over FREE-SQUARE-Q4 on fixed squares.
- Remaining gap: a named unresolved input where only rectangles are guaranteed and the shared angle fails; this is multinotch-apply's task. Global notch availability is also open.
- Proposed decision: admit as an analytic proof ingredient after R1-R3. No campaign.
