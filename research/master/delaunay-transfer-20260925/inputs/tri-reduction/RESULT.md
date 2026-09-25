# tri-reduction: materialized result (spawner)

The harness refused the worker's REPORT.md write. The worker's REPORT.txt is primary. This file is the spawner's verbatim materialization of the structured output (workflow wf_7a8c1347-e3a).

## Summary

tri-reduction: A-20260925-026 revision 1, lens 1 (reduction to the eight systems). The REPORT.md write was refused by the harness, so REPORT.txt was written instead, as the rules require.

Worker: Team A tri-reduction, NON-AUTHOR. Run 20260925-13, queue revision 39, origin/main pin 36ab10e.
- Start (date -u): 2026-09-25 03:36:42 UTC.
- End (date -u): 03:41:58 UTC.

Object audited: 36ab10e:research/master/triangle-ports-20260925/TRIANGLE_PORTS.tex (465 lines, blob sha256 592a6738...8a68de), with REPORT.md (RR-097). I read the proof first. I did NOT read or run the author's check_formulas.py or CHECKS.json.

Dependency status, from control/claims.json at 36ab10e only:
- TRIANGLE-AREA: master-proof-audit-pending. This is the object under audit.
- SHORT-NEIGHBOUR: accepted-master-audited. Cited only for comparison, because lem:ports is re-proved.
- EXT46198: accepted-master-audited.

Conventions:
- Squares are closed unit squares with disjoint interiors; contact is allowed.
- All separating-axis (SAT) inequalities are weak.
- "Short" means a centre distance strictly below sqrt5/2.
- A counterexample means all centre distances <= sqrt2 and area strictly below 1/2.

VERDICTS: all five items are PROVED, so SOUND. There is no FAILED or REPAIRABLE finding.

ITEM 1. thm:main is correctly quantified: arbitrary orientations, weak sqrt2, weak 1/2. Collinear centres are impossible under the hypothesis, because the outer pair would be at distance >= 2.
- The exact check of (0,0),(1,0),(1/2,1) gives: disjoint, squared distances 1, 5/4, 5/4, area 1/2.
- This example lies outside the counterexample domain for two reasons: only one of its edges is strictly short, and D = 1.

ITEM 2. I re-derived lem:ports.
- The distance from the centre to the square is >= 1/2.
- If |x|,|y| < 1, then x^2+y^2 >= 5/4. So one coordinate is >= 1 (weak) and the other has absolute value < 1/2 (strict).
- Uniqueness per port: the cap lies in a disk about (1,0) of radius sqrt(R^2-1) < 1/2.
- Angle bound: cos(3/10)+sin(3/10) >= 2501/2000, and (4501/2000)^2 > 5.
- lem:two follows from Heron: when b >= 5/4, 16 Delta^2 >= 4b-1 >= 4. So area < 1/2 forces two edges strictly shorter than sqrt5/2.
- This is consistent with SHORT-NEIGHBOUR.

ITEM 3. The two short edges share a vertex. They cannot use the same port (uniqueness) or opposite ports (distance >= 2). The four adjacent pairs are quarter turns of {E,N}. The paper's reflection is superfluous at this step but harmless.

ITEM 4. thm:reduction and eq:domain.
- Normalisation and area: D = xt-yz > 3/4 > 0 is exactly twice the area. yz > xt-1 >= 0, so the zero offsets and D = 1 are correctly excluded. Both offsets negative would give squared distance > 2, so 0 < y,z < 1/2.
- Angle parameters: |q|,|r| < 120/791 < 4/25.
- Centre square against P: the vertical normals have projection < 67/80 < 1, and the negative horizontal directions have positive projection (> 191/200-3/20). The survivors are exactly A0 and A1; symmetrically B0 and B1 for R.
- P against R: using y,z > 0, only +horizontal and -vertical can separate, since 191/400-135/400 > 0. The identity (1+q^2)(1+r^2)+(1-q^2)(1-r^2)+4qr = 2(1+qr)^2 gives exactly Cq and Cr.
- Reflection: sigma(X,Y) = (Y,X) sends x'=t, y'=z, z'=y, t'=x, q'=-r, r'=-q. It preserves the domain and D, swaps A and B, and sends the vertical-negative rows to Cr'/Cq'.
- Exactly eight systems arise and none is lost.
- Converse on the enlarged box: 1-q^2 > 0, 1+qr >= 609/625, and cos numerator >= 330881/390625 > 0. Every row is a literal weak SAT inequality, with the absolute values correct. The 3/10 bound is not needed in this direction.
- Editorial gaps, none blocking and each closed in one line:
  - G1: positivity of D.
  - G2: the P-R sign estimate needs y,z > 0 and x,t < 9/8.
  - G3: the port reflection is superfluous.
  - G4: the reflection's action on frames is not written out.

ITEM 5. No configuration escapes. The necessity argument covers:
- every choice of shared vertex;
- all port pairs;
- all offset signs, including y=0, z=0 and D=1;
- all eight directed normals of each pair;
- the vertical owners, via sigma;
- contacts.

EXACT CONTROL (COMPUTED, finite; not a proof). Own script check_reduction.py, using Fraction only.
- Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-13/tri-reduction/check_reduction.py
- Identity checks: 0 bad.
- 1332 random rational configurations: 0 excluded-normal separations, and 0 mismatches for A, B, P-R and the reflection.
- The sharp example and the owner control check out exactly.
- E1 negative control: 12 triples have all centre distances <= sqrt2, and none has area < 1/2.
- Cost: 1.17 CPU-s in one process.

RELEVANCE
- Validity stage: lens 1 is independently audited, SOUND. TRIANGLE-AREA stays master-proof-audit-pending until lenses 2 and 3 report.
- Exact gain against 23099/5000 < s_17 <= U: none. This is a local lemma; E1 is not excluded.
- Remaining gap: infeasibility of the eight systems (lens 2), and the triangulation and b <= 4 premises (lens 3).
- Proposed decision: accept lens 1 as SOUND and insert G1-G4 as one-line additions.

## Verdicts

### 1. thm:main statement and sharpness example: **SOUND**

Correctly quantified: arbitrary orientations, weak sqrt2, weak 1/2, contacts included; collinear centres are impossible. Exact check of the sharp example: squares disjoint, squared distances 1, 5/4, 5/4, area 1/2. It lies outside the domain because only one edge is strictly short and D=1.

Repair or gap: none

### 2. lem:ports and lem:two (strict sqrt5/2): **SOUND**

Re-derived independently: distance to the square >= 1/2, the 5/4 contradiction, the cap of radius sqrt(R^2-1) < 1/2, 2501/2000 > sqrt5-1, and Heron giving 16Delta^2 >= 4b-1 >= 4. The thresholds are correct: the coordinate bound 1 is weak, |other| < 1/2 is strict and sqrt5/2 is strict. Consistent with SHORT-NEIGHBOUR (accepted-master-audited).

Repair or gap: none

### 3. Two strictly short edges use adjacent distinct ports at a shared square: **SOUND**

The same port is excluded by uniqueness and opposite ports by distance >= 2. Quarter turns map every adjacent pair to {E,N}. The reflection at this step is superfluous but harmless.

Repair or gap: G3 editorial: drop 'possibly a reflection' or justify it

### 4. thm:reduction and eq:domain (both directions, eight systems): **SOUND**

D=xt-yz>0 equals twice the area; yz>0 and both-negative is excluded. |q|,|r| < 120/791 < 4/25. The magnitude and sign exclusions (67/80, 191/400-135/400) leave exactly A0/A1, B0/B1 and Cq/Cr. The support-sum identity is verified, and the reflection map x'=t, y'=z, z'=y, t'=x, q'=-r, r'=-q is verified. The converse holds on the enlarged box (1-q^2>0, 1+qr>=609/625, cos numerator >= 330881/390625).

Repair or gap: Editorial one-line insertions: G1 (positivity of D), G2 (the P-R sign estimate needs y,z>0 and x,t<9/8), G4 (the reflection's action on frames and the A<->B swap).

### 5. Configurations escaping the reduction: **SOUND**

None exists. The necessity argument covers every shared vertex, port pair and offset sign (including y=0, z=0, D=1), all eight directed normals of each pair, the vertical owners via sigma, and contacts. The finite exact control found 0 mismatches in 1332 configurations; this is a control, not a proof.

Repair or gap: Infeasibility of the eight systems is lens 2 and not audited here.

## Overall

SOUND (lens 1 only). The reduction to the eight systems is PROVED in both directions. Four non-blocking editorial gaps (G1-G4) are each closed in one line. No resolver needed. TRIANGLE-AREA stays master-proof-audit-pending until lenses 2 and 3 report. No scalar bound change: 23099/5000 < s_17 <= U.

## Excluded domains if sound

None at the scalar level. The reduction excludes nothing by itself: it is equivalent to the eight systems on eq:domain, and only their infeasibility (lens 2) would exclude three-square configurations with all centre distances <= sqrt2 and area < 1/2.

## Adversary should attack

The lens-2 closures: the owner proposition's use of sin alpha of either sign; the signs of Cq and Cr forcing q<0 and r<0 (these use x-z<1, which relies on D<1); the B1-Cr rotated-coordinate step ending in d<(125/168)d. Also the lens-3 Euler count and the definition of b.

## Files written

- tri-reduction/REPORT.txt
- tri-reduction/check_reduction.py
- tri-reduction/check_reduction.out
