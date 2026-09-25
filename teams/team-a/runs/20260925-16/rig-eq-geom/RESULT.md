# rig-eq-geom: materialized result (spawner)

The harness refused the worker's REPORT.md write. The worker's REPORT.txt is primary. This file is the spawner's verbatim materialization of the structured output (workflow wf_652fffac-50b).

## Summary

REPORT rig-eq-geom (Team A run 20260925-16, queue A-20260925-028 rev 1, lens 1a). Worker: rig-eq-geom, NON-AUTHOR, first reader. No computation run (analysis only).
Start: date -u = Fri Sep 25 04:45:31 UTC 2026. End: Fri Sep 25 04:49:38 UTC 2026 (about 4.5 min; no CPU use beyond shell reads).
Source: git show 2a892cb:research/master/boundary-transfer-admission-20260925/ALIGNMENT_RIGIDITY.tex
Registry (control/claims.json @ 2a892cb): TRIANGLE-AREA accepted-master-audited; BOUNDARY-TRANSFER accepted-master-audited; BOUNDARY-APEX accepted-master-audited; SHORT-NEIGHBOUR accepted-master-audited; EXT46198 accepted-master-audited; ALIGNMENT-RIGIDITY master-proof-audit-pending (the object of this audit).

=== PHASE A (written BEFORE I opened lines >= 862) ===
Read: the admitted base, lines 1-861 (thm:main, lem:ports, lem:two, thm:reduction, prop:owner, the sign proposition, lem:clip, prop:localq). Of the new material I read only the statement of thm:rigidity as quoted in the BRIEF.
Conventions: squares are closed, interiors disjoint, boundary contact allowed. T is the nondegenerate centre triangle of three packed unit squares. a<=b<=c are the squared side lengths. All sides are >= 1 (centre disks).

A0. Unit-distance pair.
Suppose |OP|=1. In O's frame, lem:ports gives x>=1 and |y|<1/2. Together with x^2+y^2=1 this gives P=O+-e_i.
The SAT bound gives centre distance >= (1+cos d+sin d)/2. Distance 1 therefore forces d=0.
Result: a common frame and full face-to-face contact (a 2x1 domino). PROVED.

A1. Third square above a domino.
Let K=[-1/2,3/2]x[-1/2,1/2] be the union of the domino. Take a third square with centre (w,1), 0<=w<=1, and rotation phi in (0,pi/2).
Its lowest vertex is (w+(sin phi-cos phi)/2, 1-(sin phi+cos phi)/2). This point lies in int K.
Points of the third square's interior near that vertex then meet int O or int P, because int K minus the segment x=1/2 is the union of those two interiors. Contradiction.
So phi = 0 mod pi/2. PROVED.

A2. Case c>=2.
lem:clip gives equality only for (1,1,2). This is two unit edges meeting at a right angle. By A0 the configuration is u=0 or u=1. The correction term on the sqrt2 edge is 0, so q=1/2. CLOSED.

A3. Case c<2, so q=Delta=1/2.
(ii-a) b>=5/4. Both steps of the lem:two chain are strictly monotone: d/dc = 2(a+b-c) >= 1/2 and d/da = 4b-2a >= 2b. Equality therefore forces exactly (1,5/4,5/4); b=5/4 is included. A0 and A1 with w=1/2 then give u=1/2. CLOSED.
(ii-b) b<5/4. Use the ports as in thm:reduction. Then D=xt-yz=1, so yz>=0.
- yz=0: x=t=1. If y=0, then P is a domino with O and z lies in (0,1/2) because PR^2<2. A1 then gives u=z. The case z=0 is symmetric. CLOSED.
- y,z<0: PR^2>2. CLOSED.
- y,z>0 at D=1: NOT CLOSED by my own derivation. prop:owner still gives D>1 strictly, and "C_q forces q<0" survives. But the base step (*), U_R<0, fails verbatim when U_R=0, and eq:budget becomes weak. This case must be empty; it is exactly the job of lem:closedbranches (lens 1b).
Converse (own): aligned squares at (0,0),(1,0),(u,1) with 0<=u<=1 pack, have area 1/2 and squared sides <=2, so q=1/2.

=== PHASE B ===
Setup: I read lines 862-1029. ALIGNMENT_SECTION.tex equals lines 862 to the end, apart from the trailing \end{document}. I did NOT open check_alignment.py or ALIGNMENT_CHECKS.json.

B1. lem:unitdistance (lines 872-884): PROVED -> SOUND.
My derivation matches A0.
- A tilted pair needs distance >= (1+cos d+sin d)/2 > 1, so it cannot sit at distance exactly 1.
- Vertex-to-face contact with d=0 and an offset s != 0 gives distance sqrt(1+s^2) > 1.
No gap.

B2. lem:unittriangle (lines 885-915): PROVED -> SOUND.
- The bounds u^2<=1 and (u-1)^2<=1 give u in [0,1].
- The lowest vertex has height in [1-sqrt2/2, 1/2) and horizontal offset |.| = (cos theta-|sin theta|)/2 < 1/2. It is therefore inside K for all u in [0,1], including u=0 and u=1.
- Contact at the rectangle boundary is allowed.
- The family is closed under u -> 1-u, so a proper rigid motion suffices.
No gap.

B3. thm:rigidity (lines 990-1029).
(a) Long case: SOUND.
(b) b>=5/4: SOUND. Editorial note N1: "Equality throughout" (line 1013) uses strict monotonicity in c and in a without saying so. Both facts are true (derivatives >= 1/2 and >= 2b). This is not load-bearing.
(c) b<5/4: SOUND, given lem:closedbranches.
   Interface used from lem:closedbranches: there is no packed configuration with x,t>=1, 0<y,z<1/2, x^2+y^2<5/4, z^2+t^2<5/4, (x-z)^2+(t-y)^2<=2 and D<=1.
   The theorem supplies all of these hypotheses: D=1, y,z>0, b<5/4, c<2.
(d) The cases partition everything. u=0 and u=1 arise only in (a), u=1/2 only in (b), and all other u in (0,1) only in (c).
(e) Converse: SOUND.
Phase A flag on (*): resolved by proof for B1C_r. There V_R >= (1+c+s)/2 > 1 strictly, because r<0 gives c+s>1; hence U_R>=0 implies D>1. B0C_r uses a separate estimate, which belongs to lens 1b.

B4. Continuity: NOT used anywhere in lines 862-1029. Every equality step is a direct weak-inequality derivation:
- lines 878-883, 897-914, 1011-1013;
- line 929 (weak budget), line 955 (including D=1), line 966.
Continuity and compactness first appear at lines 1066-1080 (thm:uniform, lens 2). SOUND.

Counterexample attempts: all failed, with the exact reasons given above. No exact counterexample to any geometric statement.

=== RELEVANCE ===
Validity stage: ALIGNMENT-RIGIDITY is master-proof-audit-pending. This lens finds:
- lem:unitdistance SOUND;
- lem:unittriangle SOUND;
- the thm:rigidity exhaustion and converse SOUND, conditional only on lem:closedbranches (lens 1b);
- one editorial note, N1.
Exact gain against ACCEPTED scopes (23099/5000 < s_17 <= U, EXT46198 accepted-master-audited): none. This is a conditional proof ingredient. No bound changes and no exclusion domain is added. E1 is untouched.
Remaining gap: lem:closedbranches at D=1 (lens 1b), E=0 propagation and eta>0 (lens 2), and the cap lemma (lens 3). No quantitative eta.
Proposed decision: accept the geometric part of item 1 after inserting N1. Promotion of thm:rigidity waits for the lens 1b verdict on lem:closedbranches.

## Verdicts

### Phase A: first-reader equality derivation from the admitted base: **SOUND**

Own derivation closes three cases: c>=2 (u=0 or 1), b>=5/4 (exactly (1,5/4,5/4), u=1/2) and b<5/4 with yz=0 (u in (0,1/2), and (1/2,1) by symmetry). It also excludes y,z<0 and proves the converse. It could NOT close y,z>0 at D=1: base step (*) fails when U_R=0, and eq:budget becomes weak. That case is delegated to lem:closedbranches.

Repair or gap: The y,z>0, D=1 case is covered only by lem:closedbranches (lens 1b).

### lem:unitdistance (lines 872-884): **SOUND**

PROVED. Weak SAT gives 1 >= (1+cos d+sin d)/2, so d=0. Equality |d.n|=|d| then puts the centre difference on a shared edge normal. Tilted pairs at distance 1 and vertex-to-face unit contact are both impossible.

### lem:unittriangle (lines 885-915): **SOUND**

PROVED. u is in [0,1]. A tilted third square's lowest vertex has height in [1-sqrt2/2, 1/2) and horizontal offset < 1/2, so it lies strictly inside the rectangle filled by the pair for all u in [0,1], endpoints included. The interior overlap follows. Contact at the rectangle boundary is allowed.

### thm:rigidity exhaustion and converse (lines 990-1029): **SOUND**

PROVED, conditional on lem:closedbranches. c>=2 gives (1,1,2), so u=0 or 1. b>=5/4 gives exactly (1,5/4,5/4): the chain is strict everywhere else and b=5/4 is included. For b<5/4: D=1 gives yz>=0; y,z<0 is impossible; yz>0 goes to lem:closedbranches; yz=0 gives x=t=1 and a unit edge. The cases partition everything, endpoints included. The converse holds for every u in [0,1]. Interface used: no packed configuration with x,t>=1, 0<y,z<1/2, x^2+y^2<5/4, z^2+t^2<5/4, (x-z)^2+(t-y)^2<=2 and D<=1.

Repair or gap: Editorial N1: state that both monotonicity steps behind 'Equality throughout' (line 1013) are strict (d/dc>=1/2, d/da>=2b). Not load-bearing. Validity of lem:closedbranches is left to lens 1b.

### Continuity misuse in the equality classification: **SOUND**

None in lines 862-1029. Every equality step is a direct weak-inequality derivation (lines 878-883, 897-914, 929, 955, 966, 1011-1013). Continuity and compactness appear only at lines 1066-1080 (thm:uniform, lens 2).

### lem:closedbranches (lens 1b; not audited here): **UNVERIFIED**

Taken as given, and only through the interface named above. My Phase A flag on step (*) is resolved by proof for B1C_r: V_R>1 strictly because r<0. The B0C_r and C_q weak-budget estimates were not audited by this lens.

Repair or gap: Lens 1b verdict required.

## Overall

The geometric parts of item 1 are SOUND. lem:unitdistance, lem:unittriangle, and the thm:rigidity case exhaustion and converse are PROVED, with one non-load-bearing editorial note (N1). thm:rigidity as a whole is conditional on lem:closedbranches (lens 1b). No continuity misuse was found. There is no gain against accepted scopes: the interval stays 23099/5000 < s_17 <= U, and E1 is untouched.

## Adversary should attack

1. lem:closedbranches at D=1: the B0C_r estimates with the weak budget substituted, the step 'as calculated earlier' giving q>r (line 958), and the endpoint y=21/50, f=0.
2. Whether the port and SAT normal-elimination steps before thm:reduction really avoid D<1 (bounds 1/2<x-z, t-y<9/8 and 191/200).

## Files written

- rig-eq-geom/REPORT.txt
