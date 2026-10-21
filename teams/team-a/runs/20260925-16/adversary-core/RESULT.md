# adversary-core: materialized result (spawner)

The worker's REPORT.txt is primary. This file is the spawner's verbatim materialization (workflow wf_6727b5e6-10f).

## Summary

ADVERSARY-CORE REPORT -- run 20260925-16, task A-20260925-028 rev 1 (file: /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260925-16/adversary-core/REPORT.txt)
Role: non-author adversary on the material conclusions of the four A-028 lenses (rig-eq-geom, rig-eq-branches, rig-compact, rig-cap). I am none of those auditors and not the master author.
Start: date -u = Fri Sep 25 04:52:17 UTC 2026. End: date -u = Fri Sep 25 04:55:57 UTC 2026.
Computation: none. Exact hand arithmetic only; no process was run. I did not open check_alignment.py, ALIGNMENT_CHECKS.json or any lens checker.

HEAD / pinned commit: origin/main 2a892cb (queue revision 42).
Object: 2a892cb:research/master/boundary-transfer-admission-20260925/ALIGNMENT_SECTION.tex (= ALIGNMENT_RIGIDITY.tex from line 862). The base up to about line 861 is admitted under the WORKER_RULES amendment for run 20260925-16; I cite it and do not re-audit it.

Dependency status, from control/claims.json at 2a892cb:
- EXT46198: accepted-master-audited (23099/5000 < s_17 <= U)
- TRIANGLE-AREA: accepted-master-audited
- BOUNDARY-TRANSFER: accepted-master-audited
- BOUNDARY-APEX: accepted-master-audited
- ALIGNMENT-RIGIDITY: master-proof-audit-pending (the object under attack)

Conventions:
- Squares are closed unit squares. A packing has pairwise disjoint interiors; boundary contact is allowed.
- Orientation is taken mod pi/2, and d_o takes values in [0, pi/4].
- Triangulation (base l.558-561): straight and edge-to-edge, triangulating conv P, with vertex set exactly P; no edge passes through another point of P.
- q(T) = Delta - sum_e (l_e^2 - 2)_+ cot(alpha_e)/4 (base l.483-484).

ITEM 1. rig-eq-branches, lem:closedbranches. SURVIVES.
Domain: x, t >= 1; 0 < y, z < 1/2; x^2+y^2 < 5/4 and z^2+t^2 < 5/4; (x-z)^2+(t-y)^2 <= 2; D = xt - yz <= 1.

(a) Is x - z > 0 available at the endpoint? Yes, from the hypotheses alone: x >= 1 > 1/2 > z, so x - z > 1/2 on the whole domain.

(b) Is a = -q > 0 strict in every branch that reaches the endpoint? Yes.
- Put e = x - 1 and f = t - 1. Then D <= 1 is equivalent to e + f + ef <= yz.
- Hence e <= yz < z/2, so x - z < 1 - z/2 < 1, strictly because z > 0.
- A nonnegative owner sine would give outer projection <= (x-z)c <= x - z < 1 <= h. So C_q forces q < 0 strictly.
- At the endpoint, x = 1 + (21/50)z, so x - z = 1 - (29/50)z < 1.
- Only A_0C_q has the y = 21/50 split. The C_r branches have no such split.

Tightness check at the endpoint:
- K = 50/21, t - y = 29/50, so K(t-y) = 29/21.
- Then e{1 + K(t-y)} = (21/50)z * (50/21) = z.
- The identity (1-Ky)(z-e) + K(t-D) is therefore exactly 0 there, so strictness must come from somewhere else.

It comes from c_q < 1:
- Outer separation gives (x-z)c_q + (t-y)|s_q| >= h >= 1.
- The slack (x-z)(1 - c_q) = 2a^2(x-z)/(1+a^2) is > 0, because a > 0 and x - z > 1/2.
- With |s_q| <= Ke this gives z < e{1 + K(t-y)} strictly. That contradicts the value 0 above.

(c) Did any branch get its strictness only from D < 1? No. Branch by branch:
- A_1C_q: D >= t + z(t-y)/(2t+1) > 1, strict because z > 0.
- A_0C_q with y <= 21/50: strict through c_q < 1.
- A_0C_q with y > 21/50: z < 33/100 and f > 17|r|/50, so z <= 2e + (30/17)f <= 2(e+f) <= 2yz < z.
- B_0C_r with y <= 1/3: using t - y < sqrt5/2 < 28/25, z <= (14/5)(e+f) <= (14/15)z < z.
- B_0C_r with y > 1/3: z <= (7/4)yz < (7/8)z < z.
- B_1C_r: V_R > 1. If U_R >= 0, then D >= V_R > 1. Otherwise d <= (125/168)d with d > 0, a contradiction.

Gap: the support constants (K, 4/5, eq:roughq, |s_q| <= Ke) come from the admitted base and were not re-derived.

ITEM 2. rig-eq-geom, lem:unittriangle. SURVIVES.

Lowest vertex:
- For 0 < |theta| <= pi/4, the lowest vertex offset is unique: vertical -(cos theta + |sin theta|)/2, horizontal -sgn(theta)(cos theta - |sin theta|)/2.
- The attack "two lowest vertices near pi/4" is false. At +-pi/4 both representatives are the same square, with a unique lowest vertex at (0, -sqrt2/2). Two vertices tie only at theta = 0, which is excluded.
- Height lies in [1 - sqrt2/2, 1/2). Horizontal offset lies in [0, 1/2).

Endpoint cases:
- At u = 0 the vertex's x lies in (-1/2, 1/2).
- At u = 1 it lies in (1/2, 3/2).
- So the vertex v is always in int R = (-1/2, 3/2) x (-1/2, 1/2).

Landing exactly on x = 1/2 is possible (u = 1/2, theta = pi/4), and it does no harm:
- int R minus the line x = 1/2 equals int O union int P exactly.
- v lies in the closure of int Q. A small ball around v inside int R meets int Q in a nonempty open set.
- Removing the line leaves a nonempty open set inside int Q intersected with (int O union int P). So the interiors overlap.

ITEM 3. rig-compact, thm:uniform. SURVIVES.

(a) Delta >= 1/4 on {q <= 1}:
- If all sides are <= sqrt2, TRIANGLE-AREA gives Delta >= 1/2.
- Case 1 of lem:clip: N = H_0 + (s-2)t >= H_0. Writing a = 1+alpha and b = 1+beta, H_0 = 4 + 4(alpha+beta) - (alpha-beta)^2 >= 4.
- Case 2: N >= N_0 = a(8-a) >= 7.
- Case 3: N = 2(a+b+c) >= 12.
- So q = N/(16 Delta) <= 1 gives Delta >= N/16 >= 1/4.

(b) Continuity: cot alpha = (b + c - a)/(4 Delta) is continuous where Delta > 0, and (.)_+ has a kink but no jump. So q is continuous on {Delta >= 1/4}.

(c) Closedness:
- Nonoverlap is a finite disjunction of weak separating-axis inequalities. The set of normals is invariant under theta -> theta + pi/2, so it is well defined on the quotient.
- Diameter <= D is closed, and spread >= eps is closed.
- So the set is compact.

(d) Positivity: q >= 1/2 holds everywhere, and q = 1/2 forces a common frame by thm:rigidity. The minimum is therefore > 0.

(e) The path argument needs delta/(n-1) <= pi/4, which holds.

Gap: eta is not evaluated. The paper says so itself.

ITEM 4. rig-compact, O-1. The lens conclusion SURVIVES, with one numeric slip.

The example:
- Group 1 is axis-parallel at centres (0,0), (1,0), (0,1).
- Group 2 has frame (4/5, 3/5) and centres (10,0), (54/5, 3/5), (47/5, 4/5). It is the rigid image of group 1.
- Each triangle has squared sides 1, 1, 2, so q = 1/2 (the u = 0 equality form).
- d_o = arctan(3/4), which lies in (0, pi/4).

The slip: the lens says the inter-group distance is ">= 9". The exact minimum is |(1,0) - (47/5, 4/5)| = sqrt(1780)/5, about 8.44. The correct bound is > 42/5, which is still > sqrt2, so the conclusion stands.

Under the unscoped reading, E = 0 while the spread is > 0, so that reading is false.

Inheritance of the convention is by reading only:
- The base says "We use ... triangulation of the two-dimensional convex hull".
- thm:alignment says "any straight edge-to-edge triangulation using all centres", but its proof uses connectivity.
- "full centre triangulation" (thm:uniform, lem:capangle) is not defined anywhere in the base.

Repair (editorial, REPAIRABLE): write "of conv P" and define "full centre triangulation" as the l.558-561 object. Under that convention the vertex graph is connected (connected region, connected dual graph, shared edges), so the proof holds.

ITEM 5. rig-cap, preservation for n >= 5. SURVIVES.
- Each cap angle at the interior vertex v is strictly obtuse. Otherwise 16 Delta^2 >= H(a,b,2) = 4(a+b) - 4 - (a-b)^2 >= 4, contradicting Delta < 1/2.
- So v has exactly three incident triangles, and ab, bc, ca are boundary triangulation edges.
- A collinear boundary centre inside an open edge ab would split that hull side, so ab would not be an edge. This is excluded by the l.558-561 convention.
- A circle contained in the Jordan curve boundary of K equals that curve. So K = conv{a, b, c}.
- The three faces cover K. Any further centre would lie in a face without being one of its vertices, so n = 4.
- Side check for seventeen squares: 4(L-1) <= 36756/2500 < 15, so b <= 14 and there are at least 3 interior centres. The container diagonal is < 6 < 16, so the centres are not collinear.

NEGATIVE CONTROL: E1, the actual packing at U < V, is not excluded. Every attacked result is an equality classification, an unevaluated existence of eta, or structural. None claims an exclusion at any L. E1 is not assumed optimal.

RELEVANCE
- Validity stage: non-author adversarial check of the A-028 lens conclusions. All five survive.
- Editorial additions from this pass: the lens's ">= 9" should read "> 42/5", and "full centre triangulation" is undefined.
- Exact gain against accepted scopes: zero. The interval stays 23099/5000 < s_17 <= U (EXT46198, accepted-master-audited). ALIGNMENT-RIGIDITY remains master-proof-audit-pending and gives no numerical bound.
- Remaining gap: eta is unevaluated; no orientation spread is forced for candidate packings; the signed boundary term B is open; G_rem connectivity is open.
- Proposed decision: admit ALIGNMENT-RIGIDITY in its scoped form, subject to the O-1 wording repair ("of conv P" plus a definition of "full centre triangulation"). No mathematical repair is needed. The final decision is the master's.

## Verdicts

### 1. rig-eq-branches lem:closedbranches (endpoint y=21/50, f=0; strictness of a; source of strictness): **SOUND**

x - z > 1/2 holds on the whole domain because x >= 1 and z < 1/2. a = -q > 0 is strict because x - z < 1 - z/2 < 1 (z > 0). At the endpoint the weak identity is exactly 0 (e{1+K(t-y)} = z), and strictness comes from the slack 2a^2(x-z)/(1+a^2) > 0. No branch takes its strictness from D < 1: A1Cq uses z > 0; A0Cq uses c_q < 1 or yz < z; B0Cr uses z > 0; B1Cr uses V_R > 1 and d > 0.

Repair or gap: The support constants come from the admitted base and were not re-derived.

### 2. rig-eq-geom lem:unittriangle (angle pi/4, u=0 and u=1, vertex on x=1/2): **SOUND**

The lowest vertex is unique for every 0 < |theta| <= pi/4: a tie happens only at theta = 0. Its height lies in [1-sqrt2/2, 1/2) and its horizontal offset in [0, 1/2), so it lies in the open rectangle int R for all u in [0,1]. It can sit exactly on x = 1/2 (u = 1/2, theta = pi/4). The open-ball argument still gives overlap, because int R minus the line x = 1/2 equals int O union int P exactly.

Repair or gap: none

### 3. rig-compact thm:uniform (Delta>=1/4, continuity at sqrt2 kink, closedness, orientation quotient): **SOUND**

In the three lem:clip cases N >= 4, 7 and 12, and in the all-short case TRIANGLE-AREA gives Delta >= 1/2. Hence Delta >= 1/4 on {q <= 1}. q is continuous on {Delta > 0}: (.)_+ is continuous and cot alpha = (b+c-a)/(4 Delta). The separating-axis disjunction is well defined mod pi/2 and closed. So the set is compact, and positivity follows from thm:rigidity.

Repair or gap: eta exists but is not evaluated, as the paper states.

### 4. rig-compact O-1 (two-component counterexample; inheritance of the l.558-561 convention): **SOUND**

The counterexample is exact: q = 1/2 on both triangles, E = 0 and d_o = arctan(3/4) > 0. One numeric slip in the lens: the inter-group distance is sqrt(1780)/5, about 8.44, not >= 9. It is still > sqrt2, so the conclusion stands. Inheriting the convention is only a matter of reading, and 'full centre triangulation' is undefined in the base.

Repair or gap: Editorial: write 'of conv P' in thm:alignment and thm:uniform, and define 'full centre triangulation' as the l.558-561 object.

### 5. rig-cap preservation for n>=5 (collinear boundary centres in the 3-cycle): **SOUND**

Each cap angle is strictly obtuse (H(a,b,2) >= 4), so there are exactly three triangles at v. ab, bc and ca are triangulation edges and the convention forbids centres in their open interiors. A circle inside the Jordan curve boundary of K is the whole boundary, so K is the triangle abc and n = 4. Also b <= 14 because 4(L-1) < 15.

Repair or gap: G_rem connectivity is not claimed, as the paper states.

## Overall

SOUND: all five attacked lens conclusions survive. Remaining items are editorial only: the O-1 wording ('of conv P' plus a definition of 'full centre triangulation') and the lens's numeric slip ('>= 9' should be '> 42/5'). Gain against accepted scopes is zero; the interval stays 23099/5000 < s_17 <= U. Proposed decision: admit ALIGNMENT-RIGIDITY in scoped form with the O-1 wording repair; the master decides.
