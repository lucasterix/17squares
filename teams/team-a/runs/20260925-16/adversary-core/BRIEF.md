# Brief: adversary-core (A-20260925-028 revision 1: non-author adversary on the material conclusions of the four lenses)

You are NOT any of the four lens auditors, and NOT the master author. All four lenses returned SOUND. Their REPORT.txt files are in `../rig-eq-geom`, `../rig-eq-branches`, `../rig-compact` and `../rig-cap`. The object is `git show 2a892cb:research/master/boundary-transfer-admission-20260925/ALIGNMENT_SECTION.tex`.
**Budget:** finish within 10 elapsed minutes. NO computation (exact hand arithmetic only).

Try to BREAK the load-bearing conclusions below. For each give 'survives' (with the exact reason) or an exact counterexample or gap:
1. **rig-eq-branches, lem:closedbranches.** Its conclusion is that all eight branches close strictly with D <= 1 on 0 < y, z < 1/2, and that the endpoint y = 21/50, f = 0 is closed by c_q < 1 with slack 2a^2(x-z)/(1+a^2) > 0. Attack:
   - whether x - z > 0 is really available there;
   - whether a = -q > 0 is strict in every branch that reaches the endpoint;
   - whether any branch's strictness came only from D < 1.
2. **rig-eq-geom, lem:unittriangle.** Its conclusion: a tilted third square with centre (w,1), 0 <= w <= 1, has its lowest vertex strictly inside the domino union K, with height in [1 - sqrt2/2, 1/2) and horizontal offset < 1/2, so interiors overlap. Attack:
   - rotations near pi/4, where two lowest vertices appear;
   - w = 0 and w = 1, where the vertex lies near x = -1/2 or x = 3/2;
   - the claim that int K minus the segment x = 1/2 is int O union int P, and whether the vertex can land exactly on x = 1/2.
3. **rig-compact, thm:uniform.** Its conclusions: on {q <= 1}, Delta >= 1/4; the packing constraint set is closed; spread >= epsilon is closed. Attack:
   - the Delta >= 1/4 derivation in each lem:clip case;
   - whether q is continuous at triangles where an edge crosses sqrt2, where (.)_+ has a kink but stays continuous;
   - the orientation quotient.
4. **rig-compact, O-1.** Its conclusion: the unscoped statement fails for two components, and the standing convention at lines 558-561 fixes it. Check that exact example, and whether "triangulation" in thm:alignment inherits that convention.
5. **rig-cap, preservation for n >= 5.** Its conclusion: degree 3 plus three caps gives n = 4. Attack collinear boundary centres inside the "3-cycle of boundary edges".

End with a relevance section. Put your structured result's derivation in full.
