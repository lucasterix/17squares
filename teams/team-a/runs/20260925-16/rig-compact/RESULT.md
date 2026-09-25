# rig-compact: materialized result (spawner)

The harness refused the worker's REPORT.md write. The worker's REPORT.txt is primary. This file is the spawner's verbatim materialization of the structured output (workflow wf_652fffac-50b).

## Summary

Full report text (identical to /Users/lucas/Documents/ChatGPT/maths/17squares-team-a/teams/team-a/runs/20260925-16/rig-compact/REPORT.txt; the REPORT.md write was refused by the harness, so REPORT.txt was written instead):

rig-compact: A-20260925-028 rev 1, lens 2 (thm:alignment, thm:uniform)

Worker: rig-compact (NON-AUTHOR). Run 20260925-16, queue revision 42, pinned master commit 2a892cb.
Start date -u: Fri Sep 25 04:45:32 UTC 2026. End date -u: Fri Sep 25 04:49:56 UTC 2026 (final print at 04:50:02).
Computation: none, per the brief. Python was not invoked. check_alignment.py and ALIGNMENT_CHECKS.json were not opened.

Object: git show 2a892cb:research/master/boundary-transfer-admission-20260925/ALIGNMENT_SECTION.tex, section "Consequences for the total excess" (lines 169-243). A read-only diff confirmed that its lines 179-239 match ALIGNMENT_RIGIDITY.tex lines 1040-1100 line for line. The definitions of q(T), N, Delta, H_0 and N_0 come from the admitted base: ALIGNMENT_RIGIDITY.tex l.474-560 (lem:clip, prop:localq) and l.556-620 (triangulation convention, E).

DEPENDENCIES (status from control/claims.json at 2a892cb)
- TRIANGLE-AREA: accepted-master-audited.
- BOUNDARY-TRANSFER (lem:clip, prop:localq, lem:del, the definition of E, the triangulation convention): accepted-master-audited.
- BOUNDARY-APEX: accepted-master-audited (not used).
- ALIGNMENT-RIGIDITY: master-proof-audit-pending. thm:rigidity is taken as given, per the brief; lenses 1a/1b audit it. All verdicts below are conditional on thm:rigidity.
- The bounds are unchanged: 23099/5000 < s_17 <= U (EXT46198, accepted-master-audited).

CONVENTIONS
- Packed means interiors are pairwise disjoint; contact is allowed.
- theta is taken in R/(pi/2)Z. d_o is the quotient metric on [0, pi/4]. The spread is the maximum pairwise d_o.
- A centre triangle has non-collinear centres.
- Triangulation means a straight, edge-to-edge triangulation of conv P with vertex set exactly P (l.558-561).

ITEM 1. thm:alignment. PROVED (conditional on rigidity).
Own derivation:
1. prop:localq gives q(T) >= 1/2. Since E = 0, every q(T) = 1/2.
2. Rigidity then gives a common frame on each triangle. A rigid motion, including a reflection, preserves parallel sides.
3. Every vertex lies in a triangle, and every edge lies in a triangle.
4. The graph is connected. The union of the triangles, K, is convex, hence connected. If the finitely many closed triangles split into two classes with disjoint unions, K would be a union of two disjoint nonempty closed sets, which is impossible. Intersecting triangles share a vertex (edge-to-edge), so the graph is connected.
5. d_o = 0 is an equivalence relation, so a single orientation propagates to all vertices.
No Delaunay property is used.

O-1 (editorial, repairable). The statement does not name the triangulated region. Exact counterexample if it is left open:
- Squares at (0,0), (1,0), (0,1) with theta = 0.
- Their rigid image under rotation by the frame (4/5, 3/5), theta = arctan(3/4), plus translation by (10,0): centres (10,0), (10+4/5, 3/5), (10-3/5, 4/5).
Both triples have squared sides 1, 1, 2, so q = 1/2 for each. The two groups are disjoint. Two triangles triangulate their disconnected union with vertex set P, so E = 0, yet d_o = arctan(3/4) > 0. The words "of conv P" are therefore load-bearing. The standing convention at l.558-561 supplies them; the repair is to write them into the statements.

Converse: "not asserted" is correct, and the converse is FALSE. Take aligned squares at (0,0), (2,0), (0,2). The squared sides are 4, 4, 8, so N = 32, Delta = 2 and q = 1 (directly: 2 - 1/2 - 1/2 = 1). Then E_T = 1/2 > 0 although the frames are aligned.

ITEM 2. thm:uniform. PROVED (conditional on rigidity). No topological gap.
(a) Normalize c_1 = 0. The space X = {|c_2|, |c_3|, |c_2 - c_3| <= D} x (R/(pi/2)Z)^3 is compact, and the quotient is the correct one.
(b) Packing is a closed condition. Own proof: if the limit interiors met, a disk B(p, r) would lie in both. Hausdorff convergence then puts B(p, r/2) in both interiors at step m for large m, a contradiction. The author's edge-normal separating-axis disjunction is also valid. Pair distances are >= 1.
(c) Spread >= eps is closed, because d_o is a continuous metric. There is no semicontinuity issue.
(d) Nondegeneracy. The non-collinear set is not closed, but {q <= 1} forces Delta >= 1/4:
- If c <= 2, then q = Delta >= 1/2 by TRIANGLE-AREA.
- If c > 2, then q = N/(16 Delta). I re-expanded N in the three cases:
  * N = H_0 + (s-2)t >= 4;
  * N = a(8 - a + t) >= 7;
  * N = 2(a+b+c) >= 12.
(e) K_1 = {packed, spread >= eps, Delta >= 1/4, q <= 1} is closed in X, and q is continuous there, so K_1 is compact.
(f) If K_1 is empty, eta = 1/2. Otherwise q attains its minimum m* at some T* in K_1. T* is packed, nondegenerate and has spread >= eps. If m* = 1/2, rigidity forces spread 0, a contradiction. So eta = m* - 1/2 > 0; it is <= 1/2, so it also covers q > 1.
(g) eta depends only on (D, eps). Degenerate sequences with q -> infinity, and collinear limits, lie outside K_1.
Observation (PROVED): {q <= 1} is unbounded. Equilateral triangles of side l >= 2 with arbitrary frames are packed and have q = sqrt(3)/2. So the hypothesis diam <= D is load-bearing for this argument. No claim is made about a D-free eta.

ITEM 3. Global consequence E >= eta(D, delta/(n-1)). PROVED (conditional).
1. delta <= pi/4, so delta/(n-1) is in eta's domain.
2. A simple path in the connected graph has k <= n-1 edges.
3. By the triangle inequality for d_o, some edge has d_o >= delta/(n-1).
4. A triangle containing that edge has spread at least that value, measured with the same d_o.
5. diam T <= diam P <= D holds automatically.
6. All other summands are >= 0.
The same path step transfers verbatim to one component of G_rem (lens 3's scope).

ITEM 4. Scope: correctly stated.
- l.200-201 and l.239-243 say eta is not evaluated, is not shown large enough for n = 17, and that no spread is proved for candidates.
- The argument is non-effective.
- Negative control: E1 at U < V has E > 0. This is consistent, because nothing is excluded.

OBJECTIONS
- O-1 (region unnamed; exact counterexample above; wording repair).
- O-2 (non-collinearity implicit; wording repair).
No load-bearing mathematical objection.

REPLAY: no computation. Hand arithmetic from ALIGNMENT_RIGIDITY.tex l.484-541, with sources read via /Library/Developer/CommandLineTools/usr/bin/git show 2a892cb:... .

REMAINING GAP
- rigidity (lenses 1a/1b);
- an effective eta;
- a lower bound on the spread for L < U;
- the signed B;
- the connectivity of G_rem.

RELEVANCE
- Validity stage: non-author analytic audit of A-028 item 2. PROVED, conditional on thm:rigidity (ALIGNMENT-RIGIDITY, master-proof-audit-pending). Two editorial repairs, no mathematical repair.
- Exact gain against ACCEPTED scopes: zero. The bounds remain 23099/5000 < s_17 <= U, and there is no exclusion at any L. This is a qualitative, non-effective proof ingredient (E term, O3/O4).
- Proposed decision: SOUND for lens 2, subject to the O-1/O-2 wording and to lenses 1a/1b confirming rigidity. The optional quantitative eta was not attempted.

## Verdicts

### thm:alignment (E=0 => common orientation; propagation over connected triangulation graph; no Delaunay; converse not asserted): **SOUND**

PROVED conditional on thm:rigidity. Every q(T)=1/2 by prop:localq plus E=0. Rigidity gives a common frame per triangle. Every vertex and edge lies in a triangle. The graph of an edge-to-edge triangulation of the convex (connected) K = conv P is connected: the closed triangles cannot split into two classes with disjoint unions, and intersecting triangles share a vertex. d_o=0 then propagates. The converse is false: aligned squares at (0,0),(2,0),(0,2) give q=1, so E_T=1/2. The manuscript's 'not asserted' is correct.

Repair or gap: O-1 (editorial): the statement must say 'triangulation of conv P' (or of a connected region). Exact counterexample otherwise: two equality triangles (0,0),(1,0),(0,1) at theta=0, and their image under rotation by (4/5,3/5) translated by (10,0). E=0 but d_o=arctan(3/4)>0. The standing convention at l.558-561 already fixes this.

### thm:uniform: existence of eta(D,eps)>0 by compactness: **SOUND**

PROVED conditional on thm:rigidity. The normalized space (c_1=0, |c_2|,|c_3|,|c_2-c_3|<=D) x (R/(pi/2)Z)^3 is compact. Packing is closed, by an own Hausdorff proof and also by the edge-normal SAT disjunction. Spread>=eps is closed since d_o is a continuous metric. On {q<=1}, Delta>=1/4: if all sides <=sqrt2, TRIANGLE-AREA gives Delta>=1/2; otherwise re-expanded N = H_0+(s-2)t >= 4, a(8-a+t) >= 7, or 2(a+b+c) >= 12. So K_1 is compact, q is continuous on it and attains its minimum. Rigidity makes the minimum strictly >1/2. If K_1 is empty, eta=1/2. q>1 is covered. {q<=1} is unbounded (equilateral side>=2 gives q=sqrt3/2), so D is load-bearing.

Repair or gap: O-2 (editorial): state non-collinear centres explicitly. Whether eta can be chosen independent of D is open; no claim is made.

### Global consequence E >= eta(D, delta/(n-1)) via path length: **SOUND**

PROVED conditional on thm:rigidity. delta<=pi/4, so delta/(n-1) is in the domain. A simple path in the connected graph has at most n-1 edges. The triangle inequality for d_o gives an edge with d_o >= delta/(n-1). An incident triangle has spread >= that, measured with the same d_o. Its diameter is <= diam P <= D automatically. The other summands are >=0. The step transfers verbatim to a component of G_rem.

Repair or gap: Same O-1 wording ('full centre triangulation of conv P').

### Scope: eta non-effective, positivity gives no bound: **SOUND**

l.200-201 and l.239-243 correctly state that eta is not evaluated, not shown sufficient for n=17, and that no spread is proved for candidate packings; the bounds are unchanged. The E1 negative control is consistent: E1 has E>0 and nothing is excluded.

Repair or gap: Remaining gap: an effective eta, a spread lower bound for L<U, signed B, and G_rem connectivity.

## Overall

SOUND (lens 2, conditional on thm:rigidity from lenses 1a/1b). The findings are two editorial wording repairs: O-1, 'triangulation of conv P', whose necessity is shown by an exact counterexample, and O-2, explicit non-collinearity. There is no mathematical objection. Relevance: zero gain against accepted scopes. The bounds remain 23099/5000 < s_17 <= U. This is a non-effective proof ingredient for the E term.

## Adversary should attack

1. Hand-check the O-1 counterexample: both triples have squared sides 1,1,2 with q=1/2, the squares are disjoint, and the two triangles form an edge-to-edge triangulation of a disconnected union.
2. Hand-check the re-expansions of N in the three lem:clip cases on {c>2}, and the claim that they exhaust c>=2.
3. Check that K_1 equals the admissible set intersected with {q<=1}, i.e. that no triple with q<=1 has Delta<1/4.
4. Rigidity itself is out of this lens's scope.

## Files written

- rig-compact/REPORT.txt
