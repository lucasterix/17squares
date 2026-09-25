# tri-global: materialized result (spawner)

The harness refused the worker's REPORT.md write. The worker's REPORT.txt is primary. This file is the spawner's verbatim materialization of the structured output (workflow wf_7a8c1347-e3a).

## Summary

A-026 lens 3 (tri-global), non-author, run 20260925-13. Start 2026-09-25 03:36:43 UTC, end 03:43:22 UTC. No computation. The REPORT.md write was refused, so the report is REPORT.txt. Object: TRIANGLE_PORTS.tex prop:global plus Controls and scope at 36ab10e.

Registry dependencies at 36ab10e:
- TRIANGLE-AREA: master-proof-audit-pending. Its thm:main is taken as given.
- SHORT-NEIGHBOUR: accepted-master-audited.
- EXT46198: accepted-master-audited.
- E1: inherited-exact.
- CM9, H16-R3 and F15: accepted-master-audited. They supply qualitative facts about E1 only.

ITEM 1: PROVED (given thm:main).
- Centres lie in C = [1/2, L-1/2]^2, because each square's projection width is at least 1. So the hull area is at most (L-1)^2.
- Euler count for a simplicial triangulation with a non-collinear centre set: n - e + f + 1 = 2 and 3f = 2e - b, so f = 2n - b - 2.
- Each triangle is formed by three distinct packed squares, pairwise interior-disjoint, with all centre distances at most sqrt2. These are exactly the hypotheses of thm:main.
- Two editorial precisions are needed:
  (a) The Euler sentence fails for collinear centres or n <= 2. The inequality still holds there, because n <= sqrt2(L-1)+1 and both discriminants are negative. Collinearity is impossible for n = 17 at L <= V.
  (b) The triangulation must be edge-to-edge. T-junctions reduce the triangle count.
- Certified counterexample to replacing b by the number of hull vertices h: the 3x3 axis-parallel grid in [0,3]^2 has n = 9, b = 8, h = 4. The b-version gives 9 <= 9, which holds with equality. The h-version would require 9 <= 7, which is false.
- Every k x k grid attains equality, so the proposition is sharp.

ITEM 2: PROVED by exact hand arithmetic.
- 9189^2 = 84437721, and 84437721/6250000 < 14. So 17 <= (L-1)^2 + 3 < 17 is a contradiction.
- The complete integer content at V is b >= 5.
- For L < 1 + 3sqrt6/2 (about 4.67423), the same inequality forces b >= 6. This sub-window ends below U, so E1 is unaffected.

ITEM 3: SOUND.
- The two missing premises are M1 (a triangulation with all edges <= sqrt2) and M2 (b <= 4).
- Without a bound on b, M1 alone gives only b <= per(K) <= 4(L-1). That yields n <= L^2, the trivial bound L >= sqrt17. The triangle theorem carries density 1, so all non-trivial content sits in the boundary term.
- Given thm:main, E1 at U < V must fail M1 or have b >= 5. So the universal premise is false at L = U, not merely unproved.
- Which disjunct E1 satisfies is not decided; any view on it is heuristic.

ITEM 4: one proposal, N1, not a claim. N1 is an exact bookkeeping identity valid for any triangulation, with no edge bound. It replaces M1 by a long-triangle area deficit and M2 by the wall-frame area of the boundary squares. It needs a non-author audit.

## Verdicts

### 1. prop:global (Euler count 2n-b-2, hull area <=(L-1)^2, degeneracies, b vs hull vertices, thm:main hypotheses per triangle): **SOUND**

PROVED given thm:main.
- Centre domain: each centre lies in [w/2, L-w/2] with w >= 1, so all centres lie in C = [1/2, L-1/2]^2.
- Euler count for a simplicial triangulation with non-collinear centres: f = 2n - b - 2, using 3f = 2e - b with exactly b boundary edges.
- Every triangle is formed by three distinct packed squares, which are interior-disjoint, with all three centre distances <= sqrt2. These are exactly the hypotheses of thm:main.
- The collinear case and n <= 2 are not covered by the Euler sentence. The inequality is still true there, by n <= sqrt2(L-1)+1 and negative discriminants.
- A T-junction reading would break the triangle count, so the edge-to-edge reading is required.
- Replacing b by the number of hull vertices h is refuted by the exact 3x3 grid (n = 9, b = 8, h = 4).
- The proposition is sharp on k x k grids.

Repair or gap: Editorial only: add 'centres not collinear (n>=3)' to the proof, or cite the separate collinear argument; say 'edge-to-edge triangulation'. Conditional on thm:main (lenses 1-2).

### 2. Corollary: 17 squares at L<=11689/2500 cannot have both the short triangulation and b<=4: **SOUND**

PROVED by exact hand arithmetic.
- 9189^2 = 84437721, so (L-1)^2 <= 84437721/6250000 < 14.
- With b <= 4: 17 <= (L-1)^2 + 3 < 17, a contradiction.
- Full integer content: b >= 32 - 2(L-1)^2, which is 31124558/6250000 (about 4.98) at V, so b >= 5.
- Where (L-1)^2 < 27/2, i.e. L < 1 + 3sqrt6/2 (below U), the inequality forces b >= 6. E1 is unaffected.

Repair or gap: None beyond thm:main.

### 3. Missing premises, why no scalar bound follows, and E1: **SOUND**

The author's scope statement is correct.
- The two missing premises are M1 (a triangulation with all edges <= sqrt2) and M2 (b <= 4, precisely b < 32 - 2(L-1)^2).
- Neither premise is proved for any class of packings.
- Without M2 the result is trivial: under M1, b <= per(K) <= 4(L-1), which gives only n <= L^2, i.e. L >= sqrt17 < 23099/5000. The triangle theorem carries density exactly 1.
- E1 (inherited-exact) is an actual packing at U < V. Given thm:main it fails M1 or has b >= 5, so the universal premise is false at L = U.
- Which disjunct holds is not decided (no census). The structure of E1 enters only as heuristic, using CM9, H16-R3 and F15 plus the master replay's ten axis-parallel squares.

Repair or gap: Theorem-strength gap: M1 and M2 for all packings at L <= L0; unobtainable on any window containing U (given thm:main).

### 4. One next geometric implication (long edges / boundary populations): **UNVERIFIED**

Proposal only (N1), for every packing with non-collinear centres and ANY triangulation T with vertex set P:
- Exact identity: n = (L-1)^2 + 1 + b/2 - area(C\K) - sum over triangles of (area - 1/2).
- Resulting inequality: n <= (L-1)^2 + 1 + sum over boundary centres p of min{1/2, area(Q_p cap F)} + sum over triangles with an edge > sqrt2 of max{0, 1/2 - area}.
- F is the wall frame of width 1/2.
- A proof sketch is given: a supporting line through p bisects Q_p, and the pieces (Q_p \ K) cap C are disjoint.
- N1 does not exclude E1.

Repair or gap: Needs a non-author audit. It drops the short-triangle excess, which is where any real gain must be proved.

## Overall

SOUND conditional on thm:main (TRIANGLE-AREA, master-proof-audit-pending, audited by lenses 1-2).

Report (full text in REPORT.txt; summary here):

Item 1 (PROVED):
- The Euler count f = 2n - b - 2 is valid for a simplicial triangulation with a 2-dimensional hull.
- The hull area is at most (L-1)^2.
- Each triangle satisfies the hypotheses of thm:main.
- Two editorial precisions: the collinear case (the inequality still holds by a separate argument) and the edge-to-edge requirement.
- Replacing b by the number of hull vertices is refuted by the exact 3x3 grid (n = 9, b = 8, h = 4). The proposition is sharp on k x k grids.

Item 2 (PROVED): exact arithmetic 9189^2 = 84437721, so (L-1)^2 < 14. The complete integer content at V is b >= 5. On L < 1 + 3sqrt6/2 (below U) the inequality forces b >= 6.

Item 3 (SOUND):
- Missing premises: M1 (a triangulation with all edges <= sqrt2) and M2 (b <= 4).
- Without M2 the result collapses to n <= L^2.
- Given thm:main, E1 at U fails M1 or has b >= 5. So the universal premise is false at U.

Item 4: proposal N1 (wall-frame / long-triangle ledger), not a claim.

RELEVANCE:
- Validity stage: conditional consequence PROVED given thm:main, with editorial repairs.
- Exact gain against ACCEPTED scopes (23099/5000 < s_17 <= U): ZERO. No scalar bound changes, no tilt-count class closes, E1 is not excluded.
- Remaining gap: M1 and M2 universally; thm:main itself; any excess-area mechanism.
- Proposed decision: admit the conditional consequence with the precisions if lenses 1-2 pass. At most a small audit of N1. No census or campaign. Construction search stays outcome-open.

## Excluded domains if sound

None unconditionally. Conditionally, and given thm:main: every packing of 17 unit squares at L <= 11689/2500 whose centres have an edge-to-edge triangulation with all edges <= sqrt2 and b <= 4 is excluded. Where L < 1 + 3sqrt6/2, those with b <= 5 are also excluded. E1 is not excluded, and no scalar bound changes.

## Adversary should attack

- Whether b counts all centres on the topological boundary in every case, including the collinear/degenerate convention.
- The N1 bisection step: area(Q_p \ K) >= 1/2 via a supporting line through p, and the disjointness of the pieces (Q_p \ K) cap C.
- The claim that per(K) <= 4(L-1) implies b <= 4(L-1) under M1.
- The heuristic E1 facts taken from the master replay, which are not relied on for any proof.

## Files written

- tri-global/REPORT.txt
