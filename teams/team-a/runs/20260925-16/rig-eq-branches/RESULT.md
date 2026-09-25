# rig-eq-branches: materialized result (spawner)

The harness refused the worker's REPORT.md write. The worker's REPORT.txt is primary. This file is the spawner's verbatim materialization of the structured output (workflow wf_652fffac-50b).

## Summary

rig-eq-branches (A-20260925-028 rev 1, lens 1b, NON-AUTHOR). Start Fri Sep 25 04:45:32 UTC 2026, end 04:50:17 UTC 2026. One exact process, 0.04 s user CPU. The full report is in teams/team-a/runs/20260925-16/rig-eq-branches/REPORT.txt and is reproduced below.

Source: git show 2a892cb:research/master/boundary-transfer-admission-20260925/ALIGNMENT_RIGIDITY.tex.
Dependencies, with status from control/claims.json at 2a892cb:
- TRIANGLE-AREA: accepted-master-audited
- BOUNDARY-TRANSFER: accepted-master-audited
- BOUNDARY-APEX: accepted-master-audited
- ALIGNMENT-RIGIDITY: master-proof-audit-pending. This is the object of the audit and is not cited as evidence.

Conventions: closed unit squares with disjoint interiors; all boundary contacts are allowed. D = xt - yz = 2*area.

PHASE A (written before reading the lemma)
A.0 With D<=1 the reduction gives only yz >= xt-1 >= 0. Mixed signs are excluded, and so are the negative/zero cases, because each gives |P-R|^2 > 2. The closed domain is therefore 0<=y,z<1/2, and the faces y=0 and z=0 are not empty. E_y = (x,y,z,t,q,r) = (1,y,0,1,0,0), with 0<=y<1/2, satisfies all eight closed systems with D=1. The mirror point (1,0,z,1,0,0) with z>0 fails C_q and C_r, and the reflection maps it into E_y. A closed-branch lemma must therefore either exclude z=0 by hypothesis or allow E_y.
A.1 prop:owner: D >= t + z(t-y)/(2t+1) >= 1, with equality only when t=1, z=0, x=1 and q=0. That point is in E_y.
A.2 Sign proposition: x-z <= 1 - z(1-y) <= 1. The step "C_q => q<0" becomes "q<0 or E_y". (*) stays strict once r<0, because then V_R > 1.
A.3 Budget: e+f+ef <= yz, and e+f <= yz <= z/2.
A.4 A0Cq, where a=-q>0 and e >= 4a/5 > 0, so z > 0. For y <= 21/50 the identity (1-Ky)(z-e) + K(t-D) >= 0 is strictly positive except when y=21/50, t=1 and D=1. This is the only degenerate point. At that point, strictness comes from c_q < 1: the slack is (x-z)(1-c_q) = 2a^2(x-z)/(1+a^2) > 0. An alternative repair moves the endpoint into the y >= 21/50 subcase, which needs only t < 28/25 (strict). For y > 21/50 the chain ends z <= 2(e+f) <= 2yz < z, which is strict.
A.5 B0Cr: r<0 (otherwise E_y), f >= 4a/5 > 0, so z > 0. The bounds (14/15)z < z and (7/8)z < z are strict.
A.6 B1Cr: d = b-1 > 0 gives d <= (125/168)d < d, which is strict.
Summary of Phase A: D=1 survives only at E_y (face z=0). Away from E_y the only degenerate step is the Cq endpoint y=21/50, f=0.

PHASE B (lem:closedbranches, lines 916-988). Verdict: PROVED.
B.1 Weak budget: every step checked.
- The reduction uses D<1 only to get yz>0.
- x-z < 1 - z/2 < 1 is strict.
- prop:owner gives D > 1 because z > 0.
- A0Cq: eq:roughq becomes strict through c_q < 1 and x-z > 1/2. The identity then gives the contradiction.
- The y > 21/50 subcase and the B0Cr and B1Cr branches all end in strict contradictions, because z > 0 and d > 0.
No branch forces equality on the lemma's domain.
B.2 The endpoint y=21/50, f=0 is closed exactly as in A.4. The constants K = 50/21 and 1/K = 21/50 are exact.
B.3 Domain: 0<y,z is necessary (see E_y) and is correctly supplied by the proof of thm:rigidity:
- yz=0 gives xt=1, so x=t=1, which gives a unit edge and lem:unittriangle applies.
- yz>0 gives y,z>0, and the lemma applies.
The zero-product case with a negative factor is not stated in the text but is harmless (|P-R|^2 > 2). There is no gap.
B.4 No step infers equality from continuity.
B.5 Interface: on the strict domain (y,z>0, short edges < sqrt5/2, all edges <= sqrt2) the lemma gives D > 1. thm:rigidity uses this only at D=1 to force yz=0. The orientation claim comes from lem:unitdistance and lem:unittriangle, which are other lenses.

Exact control, run after the written analysis
Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-16/rig-eq-branches/check_closed.py. The run printed ALL CHECKS PASS; the output is in check_closed.out.
It checks:
- the identity at sample points (the proof itself is the hand expansion)
- that E_y satisfies all eight systems on z=0
- that the mirror point fails C_q and C_r
- all constants
- the endpoint slack
- the E1 negative control: E1 has 12 centre triangles with all edges <= sqrt2, with minimum 2*area = 1 to 12 decimals. The exact assertion >= 1 passes, which is consistent with aligned equality.
I did not open check_alignment.py or ALIGNMENT_CHECKS.json.

Claims
- C1 (PROVED): for all real x,y,z,t,q,r with x,t >= 1, 0<y,z<1/2, x^2+y^2 < 5/4, z^2+t^2 < 5/4, (x-z)^2+(t-y)^2 <= 2, |q|,|r| <= 4/25 and D <= 1, no system A_iB_jC_k holds. It depends on the admitted base, lines 91-413.
- C2 (PROVED): the closed systems at D=1 have the solution family E_y on the face z=0, so the strict hypothesis y,z>0 is necessary.

RELEVANCE
- Validity stage: non-author audit of one sub-lemma of ALIGNMENT-RIGIDITY (registry status master-proof-audit-pending). Verdict: PROVED, which maps to SOUND.
- Exact gain against accepted scopes: none on 23099/5000 < s_17 <= U. This closes one audit item on the way to admitting thm:rigidity, which is a candidate ingredient.
- Remaining gap: the rest of thm:rigidity (lem:unitdistance, lem:unittriangle, the lem:clip equality case and b >= 5/4) and A-028 items 2-5 belong to other lenses.
- Proposed decision: accept lem:closedbranches as SOUND. Optionally add one sentence saying that the face yz=0 is deliberately left out of the lemma and handled in thm:rigidity.

## Verdicts

### 1. Weak budget per branch (repeated owner, eq:budget, eq:relative, Cq closures eq:roughq, B0-Cr, B1-Cr) under D<=1: **SOUND**

PROVED. Every branch ends in a strict contradiction on the lemma's domain 0<y,z<1/2. Where the strictness comes from: x-z<1-z/2<1; prop:owner gives D>1 because z>0; eq:roughq is strict because c_q<1 and x-z>1/2; the Cq y>21/50 subcase ends 2yz<z with z>0; B0Cr ends (14/15)z<z and (7/8)z<z; B1Cr has d>0, so d<=(125/168)d<d. No branch forces the equality configuration on this domain. My Phase A, written before reading the lemma, reaches the same conclusion independently.

Repair or gap: none

### 2. Endpoint y=21/50, f=0 (t=1, D=1) and the strict cosine inequality: **SOUND**

This is the only point where the identity (1-Ky)(z-e)+K(t-D) degenerates to 0. The strict cosine inequality c_q<1 together with x-z>0 gives an exact slack of (x-z)(1-c_q)=2a^2(x-z)/(1+a^2)>0, where a=-q>0 (itself strict). K=50/21 and 1/K=21/50 are exact. There is an independent alternative repair: move the endpoint into the y>=21/50 subcase, which needs only t<28/25 (strict).

Repair or gap: none needed

### 3. Domain eq:domain with D<=1; boundary faces y=0, z=0: **SOUND**

D<=1 alone gives only 0<=y,z. The face z=0 carries the actual equality family E_y=(1,y,0,1,0,0), 0<=y<1/2, which satisfies all eight closed systems with D=1 (exact control). The lemma correctly assumes y,z>0 strictly. The proof of thm:rigidity handles yz=0 separately: xt=1 gives x=t=1, which gives a unit edge and lem:unittriangle applies. The zero-product case with a negative factor is not written out but is excluded because |P-R|^2>2. The other domain rows come from lem:ports and |P-R|<=sqrt2 and do not change.

Repair or gap: Optional editorial sentence: the face yz=0 (the equality family) is deliberately excluded from the lemma and handled in thm:rigidity.

### 4. Continuity (no equality inferred from continuity of a strict contradiction): **SOUND**

Every contradiction in lem:closedbranches is derived directly from the weak inequalities. The one degenerate point is closed by an explicit strict inequality. thm:rigidity uses the lemma through a finite case split, not a limit.

Repair or gap: none

### 5. Interface with thm:rigidity: **SOUND**

The lemma delivers D>1 for a packed port-normalised triple with y,z>0, both short edges <sqrt5/2 and all edges <=sqrt2. thm:rigidity uses this only at D=1, in the case b<5/4, to force yz=0 and hence x=t=1 and a unit edge. The orientation and sliding form come from lem:unitdistance and lem:unittriangle, which are outside this lens. The lem:clip equality case and the b>=5/4 case were not audited here.

Repair or gap: The rest of thm:rigidity is left to the rig-eq-geom and rig-cap lenses.

## Overall

SOUND: lem:closedbranches is PROVED. All eight branches close strictly with D<=1 on the strict domain 0<y,z<1/2. The y=21/50, f=0 endpoint is closed by c_q<1 (exact slack 2a^2(x-z)/(1+a^2)>0). The equality family E_y=(1,y,0,1,0,0) lies on the excluded face z=0, and thm:rigidity handles that face correctly. Scalar gain: none; the accepted interval stays 23099/5000 < s_17 <= U.

## Adversary should attack

Attack the face yz=0 in the proof of thm:rigidity: whether every zero-product case, including one coordinate negative, really yields x=t=1 and a unit edge. Also attack whether the reduction still applies unchanged at D=1 exactly: the port lemma's strict bounds, and the reflection normalisation that maps the mirror (1,0,z,1,0,0) into E_y.

## Files written

- rig-eq-branches/REPORT.txt
- rig-eq-branches/check_closed.py
- rig-eq-branches/check_closed.out
