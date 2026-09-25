# rig-cap: materialized result (spawner)

The harness refused the worker's REPORT.md write. The worker's REPORT.txt is primary. This file is the spawner's verbatim materialization of the structured output (workflow wf_652fffac-50b).

## Summary

rig-cap: A-20260925-028 revision 1, lens 3 (items 3-5 of TEAM_A_NEXT). Non-author audit.
The harness refused the REPORT.md write, so the report is REPORT.txt in the rig-cap directory.

Run details
- Worker: rig-cap, Team A run 20260925-16, queue revision 42 at origin/main 2a892cb.
- Start (date -u): Fri Sep 25 04:45:32 UTC 2026. End: Fri Sep 25 04:50:41 UTC 2026.
- Object: ALIGNMENT_SECTION.tex at 2a892cb (blob sha256 1b2e5ee4...81af), section "Candidate accounting lemma after cancellation of deficient caps": lem:capangle, the b<=14 paragraph, the G_rem paragraph and the six-square proposition.
- Also read: BOUNDARY_APEX_SECTION.tex (thm:apex), ALIGNMENT_RIGIDITY.tex lines 475-512 (definitions of p, q and N) and TEAM_A_NEXT.md.
- I did NOT open check_alignment.py or ALIGNMENT_CHECKS.json.
- The written analysis of items 1-3 and 5 was drafted at 04:49 UTC, before my one exact process ran.

DEPENDENCIES (status from control/claims.json at 2a892cb only)
- BOUNDARY-APEX: accepted-master-audited. Supplies thm:apex, with E_{T_e}+B_e = Delta(T_e)-1/2.
- BOUNDARY-TRANSFER: accepted-master-audited. Supplies p, q = N/(16 Delta), lem:clip and H_0 >= 4.
- TRIANGLE-AREA: accepted-master-audited.
- EXT46198: accepted-master-audited.
- ALIGNMENT-RIGIDITY: master-proof-audit-pending. Its thm:rigidity and thm:uniform are used only as named conditional inputs to the G_rem paragraph. Lenses 1-2 audit them, not this lens.

CONVENTIONS
- Unit squares with disjoint interiors in [0,L]^2. Boundary contact is allowed.
- Centres are pairwise at least 1 apart.
- K is the convex hull of the centres.
- A full centre triangulation is a straight edge-to-edge triangulation of K whose vertices are all the centres. Collinear boundary centres are boundary vertices.
- An interior centre is a centre in int K.
- A deficient cap is a boundary edge whose squared length c is > 2, whose other two squared sides are <= 2, and whose triangle has area < 1/2.
- Every statement below is proved for all such caps, so it holds for every subset S.

ITEM 1, lem:capangle (obtuse angle at the opposite vertex): PROVED
- Suppose c <= a+b. On [2, a+b], dH/dc = 2(a+b-c) >= 0. Hence 16 Delta^2 >= H(a,b,2) = 4(a+b)-4-(a-b)^2.
- Put s = a+b and d = |a-b| <= min(s-2, 4-s).
  - For s <= 3: H(a,b,2)-4 >= (s-2)(6-s) >= 0.
  - For s >= 3: H(a,b,2)-4 >= -s^2+12s-24 >= 3.
- So Delta >= 1/2, a contradiction. The angle is therefore strictly obtuse.
- Endpoints:
  - A right angle is excluded.
  - Equality H(a,b,2) = 4 holds only at a = b = 1, where Delta = 1/2 (not deficient).

ITEM 2, preservation for n >= 5: PROVED
- Suppose every triangle at an interior centre v is a deficient cap. Then v is the opposite vertex of each, and each angle at v exceeds pi/2.
- Hence v has degree exactly 3.
- The three opposite edges are boundary edges forming a 3-cycle. The boundary edges form one simple cycle, collinear centres included, so these three edges are the whole boundary.
- The three triangles then tile K, which gives n = 4.
- Boundary centres are not claimed, and the text says so.
- n = 4 is the only configuration the argument leaves open. Its realizability is not decided here and is not needed.

ITEM 3, b <= 14 for n = 17, L <= V: PROVED and correctly scoped
- Centres lie in [1/2, L-1/2]^2.
- The centres are not collinear, since 256 > 2(V-1)^2.
- Perimeter <= 2(w+h) <= 4(V-1) = 9189/625 = 14.7024 < 15. Each boundary edge has length >= 1, so b <= 14.
- Hence there are at least 3 interior centres, and item 2 keeps all of them in G_rem.
- The source text does not claim that their frames differ or that they are connected.

ITEM 4, six-square control with my own exact code: PROVED, no failure found
- Disjointness: all pairs have |dx| >= 1.
- Containment: after the translation all squares lie in [0,8]^2. The x-extent is exactly 8, so side 8 is forced.
- Boundary cycle: (0,1,3,5,4,2) is confirmed. Every cycle edge is a supporting line, and no centre is skipped. Centres 3 and 2 are collinear boundary centres. Hull area is 1/4.
- Triangulation:
  - Areas are 3/40, 1/20, 1/20, 3/40.
  - The triangles are pairwise interior-disjoint.
  - Edge incidences are correct.
- Delaunay: all in-circle determinants are strictly negative and equal the author's table entry by entry. The cotangent sums are 1201/20, 201/5, 1201/20. The empty circles are strict, so this is the unique Delaunay triangulation.
- Caps: exactly (2,1,3) and (2,3,4) are deficient, with c = 401/100 and area 1/20. Both are obtuse at the apex.
- Residual graph: G_rem has components {0,1,2} and {3,4,5}, with disjoint vertex sets.
- Extra check: q-1/2 > 0 on all four triangles even though all frames are aligned. Aligned frames therefore do not imply E = 0.
- Scope: this refutes only unrestricted connectivity. It is not a 17-square or near-U object.

ITEM 5, no double charging: PROVED, one wording clarification
- The cancellation is an exact regrouping: -E-B = -E_rem - sum_{e not in S} B_e + sum_{e in S} (1/2 - Delta(T_e)).
- Different edges in S have different caps T_e, so each spent E_{T_e} appears exactly once.
- A second, short boundary edge of a cap stays in sum_{e not in S} B_e. It is not counted twice.
- Rigidity is applied only to E_rem, component by component.
- The full-E bound in thm:uniform is never inserted into the cancelled inequality.
- Nothing assumes G_rem is connected. Lines 290 and 299 explicitly disclaim it.
- Clarification (not an objection): the charged triangle in the G_rem path argument must be an unconsumed triangle next to the path edge. One exists by the definition of G_rem, but the text should say so.

RELEVANCE
- Validity stage: non-author audit of items 3-5 is complete. All are SOUND, with no objection.
- ALIGNMENT-RIGIDITY stays master-proof-audit-pending until lenses 1-2 finish.
- Exact gain against ACCEPTED scopes: zero. The accepted interval 23099/5000 < s_17 <= U is unchanged.
- E1, an actual packing at U < V, is untouched. The outcome remains open.
- Remaining gap:
  - no effective eta;
  - no proof that preserved centres, or any two centres in the same G_rem component, differ in orientation by at least delta;
  - G_rem connectivity at n = 17, L <= V (Team B, B014);
  - the sign of sum_{e not in S} B_e;
  - the n = 4 exception (irrelevant for n >= 5).
- Proposed decision:
  - Accept lem:capangle, n >= 5 preservation, b <= 14 and the six-square proposition as a scoped proof ingredient, conditional on lenses 1-2.
  - Add the clarifying sentence.
  - No resolver or adversary is needed for this lens.

## Verdicts

### lem:capangle part (i): every deficient boundary cap has an obtuse angle at its opposite vertex: **SOUND**

PROVED with my own derivation. H is increasing in c on [2, a+b]. H(a,b,2) = 4(a+b)-4-(a-b)^2 >= 4 on [1,2]^2, shown by splitting at s <= 3 and s >= 3. Hence Delta >= 1/2, a contradiction. The angle is strictly obtuse and the right-angle endpoint is excluded. Equality holds only at a = b = 1, where Delta = 1/2.

### Preservation for n>=5: every interior centre lies in a triangle that is not a deficient cap: **SOUND**

PROVED. If every triangle at v were a cap, v would be the apex of each with all angles > pi/2, so v has degree 3. The three opposite edges would then be a 3-cycle of boundary edges, hence the whole simple boundary cycle (collinear centres included). The three triangles then tile K and n = 4. The claim makes no statement about boundary centres. n = 4 is the only case the argument leaves open; its realizability is not decided and not needed.

### b<=14 for n=17 at L<=V, hence at least three preserved interior centres: **SOUND**

PROVED. Perimeter <= 2(w+h) <= 4(V-1) = 9189/625 < 15, and each boundary edge has length >= 1. The centres are not collinear because 256 > 2(V-1)^2. The master text does not claim that the frames differ or that the centres are connected.

### Six-square residual-disconnection control (checked with my own exact code): **SOUND**

Every stated fact was checked with exact Fractions: disjointness; containment in [0,8]^2 (side 8 is forced); boundary cycle (0,1,3,5,4,2) with centres 3 and 2 collinear; triangle areas; interior-disjointness; strict in-circle determinants, which equal the author's table; cotangent sums. Exactly (2,1,3) and (2,3,4) are deficient caps. G_rem has components {0,1,2} and {3,4,5}. q-1/2 > 0 on all four triangles although all frames are aligned. This is a side-8, six-square object and is not near U.

### No double charging of E_T spent in cancellation; G_rem not assumed connected: **SOUND**

The cancellation is an exact regrouping, and each spent E_{T_e} appears exactly once. Rigidity acts only on E_rem, component by component. The full-E bound in thm:uniform is never combined with the cancelled inequality. Connectivity is disclaimed at TeX lines 290 and 299.

Repair or gap: Wording clarification only: the text should say that the charged triangle is an unconsumed triangle incident to the path edge. One exists by the definition of G_rem.

## Overall

SOUND for items 3-5 (PROVED, no objections, one wording clarification). The gain against accepted scopes is zero; the accepted interval 23099/5000 < s_17 <= U is unchanged. ALIGNMENT-RIGIDITY stays master-proof-audit-pending until lenses 1-2 finish. Compute used: one process, 0.02 CPU-s. Elapsed time: 04:45:32 to 04:50:41 UTC.

## Adversary should attack

Two points only. (1) The n=4 exception is unresolved, but it is excluded by the n>=5 hypothesis. (2) The G_rem path argument does not say explicitly that the charged triangle is unconsumed.

## Files written

- rig-cap/REPORT.txt
- rig-cap/six_square_control.py
- rig-cap/six_square_control.out
