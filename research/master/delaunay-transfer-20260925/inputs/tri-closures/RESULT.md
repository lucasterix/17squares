# tri-closures: materialized result (spawner)

The harness refused the worker's REPORT.md write. The worker's REPORT.txt is primary. This file is the spawner's verbatim materialization of the structured output (workflow wf_7a8c1347-e3a).

## Summary

Lens 2 (tri-closures), non-author audit of TRIANGLE_PORTS.tex at 36ab10e. I read the proof and re-derived every step before running anything. I did not read, run or use the author's check_formulas.py or CHECKS.json. Registry statuses at 36ab10e: TRIANGLE-AREA is master-proof-audit-pending (the object of this audit); SHORT-NEIGHBOUR is accepted-master-audited; EXT46198 is accepted-master-audited, giving 23099/5000 < s_17 <= U. All seven items check out as PROVED. I found no wrong sign, reversed bound or false constant. Every weak and strict boundary lies in an explicit branch, and each contradiction ends strictly: the strictness comes from D<1, the strict short edges, z>0, t-y>0 or r<0. One fresh exact process (Fraction, 0.04 CPU-s) passed all 60 checks: 20 polynomial identities, all constants, and an E1 control in which the 12 short centre triples all have area >= 1/2, with minimum exactly 1/2. The harness refused the REPORT.md write, so the report is in REPORT.txt. Start 03:36:43Z, end 03:42:05Z.

## Verdicts

### 1. prop:owner (repeated owner A_1 with C_q): **SOUND**

PROVED. Case sin>=0: 1<=h<=x-z, so D>=t+z(t-y)>1. Case sin=-s<0: A_1 in trig form gives (y+1/2)s<=x-1. Then C_q gives z(2y+1)<=(x-1)(2t+1) (exact identity), so D>=t+z(t-y)/(2t+1)>t>=1. The only support-sum bound used is h>=1. Its hypotheses hold on the domain. A_1B_0C_q and A_1B_1C_q are excluded.

### 2. Additional necessary signs (q<0 under C_q, r<0 under C_r, and (*)): **SOUND**

PROVED. From D<1: x-z<1-z(1-y)<1, so a nonnegative owner sine contradicts h>=1, and q=0 is included in that case. The frame (c,-s),(s,c) is positively oriented, so D=U_P V_R-U_R V_P. V_R>=1 under both central separators: the B_0 cubic u(1-3u-u^2-u^3) is positive and equals 7661/15625 at u=4/25. V_R-V_P>159/1282. If U_R>=0 then D>=1, so U_R<0, which is (*).

### 3. eq:budget, eq:constants, eq:relative (3/5, 4/5, 50/21): **SOUND**

PROVED. The budget identity D-1=e+f+ef-yz is exact. (1-v)/(1+v^2) is decreasing and equals 525/641>=4/5 at 4/25. 2/(1-v) equals 50/21 at 4/25. The ratio |s|/(h0-1)=2/(1-v) is exact. In h-1=|q-r|(1+qr-|q-r|)/((1+q^2)(1+r^2)), the coefficient is >=255625/410881>3/5. Every inequality points the right way.

### 4. The two remaining C_q closures (eq:roughq): **SOUND**

PROVED. For y<=21/50, the identity z-e{1+K(t-y)}=(1-Ky)(z-e)+K(t-D) holds exactly as a polynomial identity and is >0. For y>21/50: z<33/100 and f>=(17/50)|r| under both B_0 and B_1. The brace term lies in (2/5,4/5), which gives z<=2(e+f)<z. Both B_j cases are covered.

### 5. B_0-C_r closures (projection monotonicity): **SOUND**

PROVED. p'(theta)<-159/1282. Because h is symmetric in q and r, q<=r implies C_q, which is already excluded, with no circularity. Remaining case q>r: for y<=1/3, z<(14/15)z. For y>1/3, both A_0 and A_1 give -(3/5)q<=(3/4)e; then 73/75 and 73/60 give z<(7/8)z.

### 6. B_1-C_r rotated-coordinate corner (125/168): **SOUND**

PROVED. The rotation is orientation-preserving. x=(G-a)c+(b-H)s holds exactly, with U_P>0 and V_P>0, and s<=K(b-1). D=Gb-aH holds exactly. Together these give g(1-H+d)+d<KH(b-H)d, with LHS>=d because H<=1. The right side is <=K(b^2/4)d<(125/168)d, which contradicts d>0. The sign of every term was checked.

### 7. Coverage of all systems, sub-cases and weak/strict boundaries: **SOUND**

PROVED. A_1B_jC_q is closed by item 1, A_0B_jC_q by item 4, A_iB_0C_r by item 5 and A_iB_1C_r by item 6. The splits y=21/50, y=1/3, q=r and q=0 all lie inside explicit branches, and every contradiction ends strictly. The equality configuration has D=1, outside the strict domain. This verdict is conditional on thm:reduction (lens 1), which the brief lets me take as given.

Repair or gap: Wording notes that do not affect any verdict: N1, item 6 says 'less than K b^2/4 d' where it should say 'at most'; N2, h_{r,0}>=1 and h>=1 on the enlarged box are used but not displayed; N3, the monotonicity of (1-v)/(1+v^2) is asserted without derivation.

## Overall

SOUND for lens 2. All eight branch closures and every constant are PROVED by independent derivation, with no repair needed; this is conditional on the lens-1 audit of thm:reduction. Relevance: validity stage is an independent non-author analytic audit of the closures. The exact gain against the accepted scope 23099/5000 < s_17 <= U (EXT46198, accepted-master-audited) is none. TRIANGLE-AREA stays master-proof-audit-pending; it is a local three-body proof ingredient. Its Euler consequence still needs an unproved global short-edge triangulation and a small b. Proposed decision: accept the closures as audited, admit TRIANGLE-AREA only if lens 1 is SOUND, and do no further compute on the closures.

## Excluded domains if sound

If lens 1 is also SOUND: every configuration of three interior-disjoint unit squares, with any orientations and any contacts, whose three centre distances are all <= sqrt(2) and whose centre triangle has area < 1/2. This excludes no packing of 17 squares by itself, and the accepted interval does not change.

## Adversary should attack

thm:reduction (lens 1), which this lens took as given. Specifically: the reflection (X,Y)->(Y,X) that turns a negative-vertical outer separator into C_q or C_r must preserve the domain and swap A with B correctly. The sufficiency direction on the enlarged box |q|,|r|<=4/25 also needs checking.

## Files written

- tri-closures/REPORT.txt
- tri-closures/check_closures.py
