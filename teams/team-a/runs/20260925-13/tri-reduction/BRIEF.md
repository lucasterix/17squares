# Brief: tri-reduction (A-20260925-026 revision 1, lens 1 of 3: the reduction to eight systems)

You are a NON-AUTHOR. The object is `git show 36ab10e:research/master/triangle-ports-20260925/TRIANGLE_PORTS.tex` (465 lines) together with REPORT.md (RR-097) and TEAM_A_NEXT.md. Read the proof before check_formulas.py and CHECKS.json.
**Budget:** finish within 20 elapsed minutes. At most ONE small exact process, <= 40 CPU-s.

Decisive question 1. For each step give PROVED / REPAIRABLE / FAILED, with your own derivation.
1. Theorem thm:main statement. The quantifiers are three interior-disjoint unit squares with arbitrary orientations and all pairwise centre distances <= sqrt2; contacts and equality are included. Check the sharpness example (0,0), (1,0), (1/2,1).
2. lem:ports and lem:two, the short-edge facts reproduced from SHORT-NEIGHBOUR. Check that they are exactly the admitted statements or correctly proved here, with strict versus weak thresholds (sqrt5/2 strict).
3. Area < 1/2 forces two edges strictly shorter than sqrt5/2 at a shared square. Check that they use adjacent, distinct ports.
4. thm:reduction and eq:domain.
   - The normalization x, t >= 1 and 0 < y, z < 1/2, with |q|, |r| <= 4/25.
   - The area deficit identity xt - yz < 1.
   - The "same angle at both contacts of each square" retention.
   - Whether ports and reflections exhaust EVERY triangle, including zero or negative offsets, boundary configurations (y = 0, z = 0, equality cases) and both orientations of the triangle.
   - Whether the converse from the enlarged rational parameter box is valid, including the support absolute values.
   - That exactly eight separating-owner systems arise and none is lost.
5. Any configuration that escapes the reduction: give an exact counterexample (exact coordinates and angles) or prove that none exists.

Concrete objections must come with a proof, an exact repair or an exact counterexample. End with a relevance section: validity stage, exact gain against ACCEPTED scopes (23099/5000 < s_17 <= U), remaining gap, and proposed decision.
