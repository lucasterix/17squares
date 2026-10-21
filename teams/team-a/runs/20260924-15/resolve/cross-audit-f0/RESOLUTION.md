<!-- Materialized by the Team A spawner from the worker's structured final output (wf_d1110996-5e2). -->

# Objection resolution: resolve/cross-audit-f0

- resolution: **repair**
- severity_if_defect: statement

## Derivation

cross-audit-f0: resolution of cross-audit finding W3 (sac-decision identity, third bullet: "ATC implies the row")
Team A run 20260924-15, resolver for the cross-audit (A-20260924-015 rev 2). The harness refused a REPORT.md write, so the file is REPORT.txt. Plain-text mathematics; no TeX engine, no Lean. I am not an author of the sac-decision lemmas, Lemma ATC, SHARED-ANGLE or the cross-audit.

RESOLUTION: repair.
- The unsided reading is false. There are exact counterexamples, one of them inside the actual packing E1V.
- The added side condition <n0,z-a> >= 0 is proved sufficient. It is also necessary, so the repaired bullet is sharp.
- Every downstream use satisfies the condition.
- Severity: statement. No dependent result changes.

0. PINS, STATUS, INDEPENDENCE, CONVENTIONS
Status comes from control/claims.json at b90787a only:
- ATC: accepted-master-audited (ATC_ADMISSION.md scope, including the N1 horizontal sign). It is used in the ATC-route proof of R3. The direct proof uses only "z not in int A".
- SHARED-ANGLE: master-proof-audit-pending. Context only; R does not depend on it.
- ATC-CROSS: master-proof-audit-pending. Not used.
- E1: inherited-exact (control).
- EXT461: accepted-master-audited (bound context).
- G and OPT: unresolved.
- The object, TEAM-A-R14-SADEC (sac-decision, run 14): a Team A candidate, not in the registry at b90787a.

Sources:
- Producer: sac-decision REPORT.txt at 179d77b1 (sha256 75f7498a...dfb0c). The item is section 1.2 "Identity", third bullet.
- Uses of that bullet: section 1.3 E-C ("By the identity, signed ATC at a known centre also excludes VS3"), section 1.4, and section 2 (P-c).
- Finding: cross-audit REPORT.txt in teams/team-a/runs/20260924-15/cross-audit/. It is uncommitted; sha256 76f2e716...5d09e. Relevant parts: section 2 (Identity, third bullet) and section 4 (W3).

Independence:
- I read both reports.
- I read part of the producer's sd_check.py (the VS3 construction) and the four counterexample lines of the auditor's ca_sacdec.py.
- I neither imported nor ran either file. All checks use my own f0_check.py.

Conventions:
- Closed unit squares with disjoint interiors; boundary contact is allowed.
- Chords are OPEN intervals l cap int Q.
- J(x,y)=(-y,x) and R_tau=cos I+sin J.
- A=a+R_tau[-1/2,1/2]^2, with the representative angle |tau|<=eps=1/64.
- s=3937/4000 and n0 is in {+-e_x,+-e_y}.
- row(n0): <n0,z-a>cos tau+<Jn0,z-a>sin tau >= 1/2.
- z lies on a core line when |<Jn0,z-a>| < s/2 (strict).

1. THE OBJECTION IS CORRECT: THE UNSIDED READING IS FALSE
Unsided reading U. For every such A, every n0, every z on a core line and every closed unit square T with int T cap int A empty: if z is in cl(l cap int T), where l=z+R n0, then row(n0) holds.

C1 (the auditor's counterexample, verified exactly):
- A is the axis square at 0 and T is the axis square centred (-11/10,0).
- The gap between them is exactly 1/10. After the shift (2,1) both squares lie in [0,V]^2, so this is an actual packing.
- On y=0 the chords are (-8/5,-3/5) for T and (-1/2,1/2) for A. They are disjoint, so all ATC conclusions hold.
- z=(-3/5,0) lies in cl(T's chord).
- row(+e_x) = -3/5 < 1/2, so it FAILS. row(-e_x) holds.
- 28 tilted and rotated variants also fail: m in {0, +-1/400, +-1/200, +-1/128}, times all four n0.

Counterexample inside E1V (an actual exact packing at L=V). My own SAT check confirms admissibility: all 136 pairs are disjoint (minimum margin about 1.495e-5) and containment holds.
- Take A = square 2, T = square 6, n0=-e_y.
- z=(15456117/400000000, 100002243/100000000) is an endpoint of cl(T's chord) on the vertical line x=z_x.
- This is a core line: |<Jn0,z-a>| is about 0.4614 < s/2.
- <n0,z-a> = -10000299/20000000, and row minus 1/2 = -20000299/20000000 < 0.
- So U would exclude E1V at L=V > U.
- U fails at 4147 of 8294 exact E1V instances and at 2469 of 4938 E1 instances. In each case these are exactly the points on the -n0 side.

2. REPAIR: LEMMA R (PROVED)
Hypotheses: A has centre a and |tau| <= 1/64; y := <Jn0,z-a> satisfies |y| < s/2; r := <n0,z-a>; and z is not in int A.
Conclusions:
- (R1) Exactly one of row(n0) and row(-n0) holds.
- (R2) row(n0) <=> r >= 0 <=> r > 0.
- (R3, the repaired bullet) If z is in the closure of an obstacle's open chord on that line and <n0,z-a> >= 0, then row(n0) holds, with tau = alpha.
- Sharpness: if r < 0, row(n0) fails.
No hypothesis on the number of squares, L, the obstacle's angle, walls or contacts is needed.

Proof.
- Setup. Let c=cos tau > 0 and sig=sin tau. R commutes with J, so int A = {|<R n0,p-a>|<1/2, |<R Jn0,p-a>|<1/2}. Parametrise the line as p(r')=a+r'n0+yJn0. Then f1=r'c+y sig and f2=yc-r' sig. Also row(n0) <=> f1(r) >= 1/2 and row(-n0) <=> f1(r) <= -1/2.
- Constants. c-|sig| >= 1-eps-eps^2/2 = 8063/8192 = s+3/1024000.
- The n0-edge binds. Let r_+- = (+-1/2 - y sig)/c. Then |f2(r_+-)| = |y -+ sig/2|/c < (s+|sig|)/(2c) < 1/2. Since f2 is affine, l cap int A = (r_-,r_+) exactly (the ATC endpoint formula). Also r_- < 0 < r_+, because |y sig| < 1/2.
- R1. z is not in int A <=> r >= r_+ or r <= r_-, and these two cases exclude each other.
- R2. If r >= 0 then r > r_-, so r >= r_+. Conversely row(n0) gives r >= r_+ > 0. r=0 is impossible.
- R3. T cap int A is empty, and cl(l cap int T) lies in T. Via ATC: A's open chord misses the closure of T's chord. Either way z is not in int A.

Boundary cases:
- Contact on the boundary of A gives equality, and the row holds.
- tau=0 and tau=+-eps are included.
- The lines |y|=s/2 are excluded (ATC strict strips).
- Walls and axis-parallel obstacles need no special case.
- Robust form: <n0,z0-a0> >= rho+delta suffices.

3. THE DOWNSTREAM USES SATISFY THE SIDE CONDITION
U1 (E-C/VS3):
- T0: z0=(-1/2+1/1000,1/4), n0=-e_x, X=499/1000 > 0.
- T1: z1=(-1/4,1/2-1/1000), n0=+e_y, X=499/1000 > 0.
- Both points lie on core lines (|1/4| < s/2). Each is an endpoint of the closure of its obstacle's chord (checked exactly).
- R3 gives sig <= -1/250 from z0 and sig >= 1/250 from z1, a contradiction. The sentence therefore holds.
- The pair realizations (margin 59001/40001000) satisfy the rows that R demands.

U1' (VS3-R, uniform, rho=1e-5):
- z-a moves at most 3 rho per coordinate.
- So X is in (0,1/2), |Y| is in (0,s/2), and the sign of Y is fixed.
- Then Y sig >= 97/100000 gives opposite signs uniformly.
- Remark (PROVED): for points on core lines, this route needs neither (F-O)/(F-M) nor Lemma inner.

U2 (section 1.4):
- By R2, every moving-owned row holding at a core-line point has 0 < X, so it satisfies the side condition automatically.
- Conversely, 0 <= X < 1/2 gives the demand from ATC alone.
- Hence "coincide on core lines" is exact once the statement is sided.

U3 ((P-c)): uses only the equivalence (claim item 5, SOUND). No change.

Not affected: BS, VS, VS-R, signed TS2, E-A, MP-SI12.

4. REPLAY
Command: cd teams/team-a/runs/20260924-15/resolve/cross-audit-f0 && PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 f0_check.py
Expected last line: F0 EXACT CHECKS PASS 673660 (about 17 s).

What the checker covers:
- C1: the counterexamples.
- C2: R holds exactly on 48000 points and 22482 obstacle points, including r=r_+-, r_+- +-1e-12 and y=+-(s/2-1e-9). U fails at 10048 of the obstacle points.
- C3: the uses.
- C4: E1V admissibility, plus R on E1V and on E1 (0 points skipped).

Inputs: copied with git show and pinned by sha256.

Labels:
- R, U1 and U1': PROVED.
- C1, C3 and C4: COMPUTED_RIGOROUS.
- C2 and the sampling: COMPUTED (controls only).

5. RELEVANCE
Validity stage:
- TEAM-A-R14-SADEC is an independently audited Team A candidate, not in the registry.
- W3 is resolved by repair: the bullet becomes R3, with R2 as its sharp form.
- Nothing is master-accepted by this report.

Exact gain against ACCEPTED scopes: none. The bounds are unchanged: 461300/99853 < s_17 <= U. No residual, box, class or bound is closed. E1 and E1V satisfy R.

Remaining gap:
- master admission of TEAM-A-R14-SADEC (with W1-W4), SHARED-ANGLE and ATC-CROSS;
- token-centre premises (MP-SI12 P-a/P-b);
- universal coverage and the k>=4 complement.

Proposed decision:
- close W3 as a repair;
- replace the bullet by R3 and state R2 as its sharp form;
- keep claim item 5 and E-C as they are, adding the U1' remark;
- no new computation.
