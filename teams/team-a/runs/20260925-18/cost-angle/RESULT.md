# cost-angle: materialized result (spawner)

The harness refused the worker's REPORT.md write. The worker's REPORT.txt is primary. This file is the spawner's verbatim materialization of the structured output (workflow wf_7c3b042b-06c).

## Summary

cost-angle report: A-20260925-029 rev 1, lens 1 (ANGLE-COST, thm:anglecost). NON-AUTHOR. Run 20260925-18, pinned 8e161af. Started 05:33:16 UTC, ended 05:38:08 UTC. One exact process, 0.94 CPU-s, run after the written derivation. REPLAY.json and the master's replay.py were not opened. REPORT.md was refused by the harness, so the report is REPORT.txt.

OBJECT: NEW_GEOMETRY_SECTION.tex lines 62-168 (= GEOMETRIC_CONTINUATION.tex 1420-1521). Strip-cut is out of scope.

DEPENDENCIES (claims.json at 8e161af):
- CLIPPED-ETA, accepted-master-audited: used for the branches a<=2<=b (q>=sqrt7/4) and a>=2 (q>=sqrt3/2).
- lem:clip identities (clipped cotangent section, BOUNDARY-TRANSFER package, accepted-master-audited).
- TRIANGLE-AREA, accepted-master-audited: context only.
- ALIGNMENT-RIGIDITY: not used.
- ANGLE-COST: master-proof-audit-pending.
- The SAT bound was re-derived independently.

CONVENTIONS: interiors disjoint, contact allowed, non-collinear centres. d_o is the geodesic distance on R/(pi/2)Z, with values in [0,pi/4]. eps is the maximum pairwise d_o. q is the signed clipped quantity.

0. SAT: the facet normals of the Minkowski difference are side normals. The support sum is (1+cos v+sin v)/2, so the squared centre distance is >= f(d_o). PROVED.

1. f = 1/2+(cos+sin)/2+sin(2v)/4. f' = (cos-sin)/2+cos(2v)/2 >= 0, and f'' = -(cos+sin)/2-sin 2v < 0. Also f(0)=1 and f(pi/4)=(3+2sqrt2)/4 < 3/2. The chord bound f(v) >= 1+(f(eps)-1)v/eps is a lower bound, which is the right direction. It needs v<=eps, which holds by maximality. PROVED.

2. d_o is a metric. Any two sides of T have v1+v2 >= eps: the pair {12},{23} by the triangle inequality, and pairs containing the eps-side trivially. So f(v1)+f(v2) >= 1+f(eps). Each side uses its own d_o. PROVED.

3. dH/da = 2(b+c-a) >= 0 on the whole box [1,2]^3. The lowered values lie in [1,3/2], so the coordinatewise path stays in the box. The box contains no obtuse point, and ties are harmless. H(x,y,z) = 2z(x+y)-z^2-(x-y)^2 >= 4z-1. PROVED.

4. Case b<=2: q=(H0+sigma t)/(4sqrt(H0+2sigma t-t^2)). The derivative numerator is t(H0+sigma^2) >= 0. D is concave and positive at both ends, so q >= sqrt(H0)/4. sigma >= f(eps)-1, and d^2 <= sigma because |d|<=1 and |d|<=sigma. So H0 >= 4+3sigma >= 1+3f. The other branches, sqrt7/4 and sqrt12/4, both exceed sqrt(1+3f)/4 since f<3/2. The endpoints b=2, c=2 and a=2 are each covered by two closed branches. 1+3f >= 4f-1. PROVED.

5. (707/1000)^2 < 1/2 and (653/500)^2 = 426409/250000 < 1707/1000, so m(pi/8) > 1153/1000. Also 4(1153/1000)^2-1 = 4317636/10^6 > 729/169, because 729680484 > 729000000. So q > 27/52 = 1/2+1/52. This holds for every eps >= pi/8 because f is monotone, and it covers all-short triples directly through item 3. PROVED.

6. SCOPE: for all-short triples, sqrt(4f-1)/4 > 1/2 exactly when f(eps) > 5/4, i.e. eps > eps* = (1/2)arcsin(5-2sqrt5) ~ 0.278. The unquantified range is therefore (0, eps*], not (0, pi/8). On (eps*, pi/8) the margin is positive but not evaluated.
Clipped corollary (auditor, PROVED): q-1/2 >= 3(f-1)/(4(sqrt(1+3f)+2)) > eps/10. This uses f-1 >= (2sqrt2-1)eps/pi (concavity), sqrt2 > 1414/1000, pi < 22/7 and sqrt(11/2) < 47/20. The constant is about 16 times CLIPPED-ETA's eps/164.

REPLAY: perl -e 'alarm shift; exec @ARGV' 30 /opt/homebrew/bin/python3 teams/team-a/runs/20260925-18/cost-angle/check_anglecost.py
Checks:
- all constants, exactly;
- polynomial identities at 300 rational points;
- 1209 exact packed triples with Pythagorean rotations: 1202 clipped, 898 with spread >= pi/8, 5 all-short with spread >= pi/8.
Result: 0 violations, ALL PASS. These are finite controls, not a proof.

VERDICTS: items 1-5 PROVED. Item 6 is correctly stated as incomplete; the eps* refinement is an auditor note. Overall PROVED -> SOUND. No objection and no repair. Minor wording: the step "Their corresponding f-values have sum at least 1+f(eps)" silently uses v_i <= eps and f(eps) >= 1.

RELEVANCE:
- Validity stage: independently audited candidate (lens 1 SOUND). Registry status is still master-proof-audit-pending.
- Exact gain against accepted scopes 23099/5000 < s_17 <= U: none on either scalar bound. Local gains:
  - q-1/2 > 1/52 on all packed triples with spread >= pi/8, including all-short, with no diameter restriction;
  - the clipped linear constant improves from eps/164 to eps/10.
- Consumer: thm:apex E_rem (E_T = q-1/2). E_rem > k/52 for k unconsumed triangles with spread >= pi/8, but nothing guarantees k >= 1.
- E1 is never excluded, since this is a per-triangle lower bound.
- Gap: all-short triples with spread in (0, eps*]; no mechanism forces a large-spread triangle to exist; boundary/cap terms and connectivity are untouched.
- Category: conditional proof_ingredient.
- Decision: ADMIT as stated.

## Verdicts

### 1. Concavity of f and direction of use: **SOUND**

PROVED. f=1/2+(cos v+sin v)/2+sin(2v)/4. f'>=0 and f''=-(cos+sin)/2-sin2v<0 on [0,pi/4], with f(0)=1 and f(pi/4)=(3+2sqrt2)/4<3/2. The chord bound is a lower bound on f(v) for v<=eps, the direction needed, and v<=eps holds by maximality. Summing also uses f(eps)>=1.

### 2. Quotient orientation triangle inequality and SAT with correct d_o: **SOUND**

PROVED. Any two sides have orientation distances summing to >= eps: {12},{23} by the triangle inequality, and pairs containing the eps-side trivially. So f(v1)+f(v2)>=1+f(eps). The SAT bound, re-derived via the Minkowski difference, is applied to each side with that side's own d_o. CLIPPED-ETA used only the weaker eps/2 fact.

### 3. Simultaneous side lowering in Heron's H: **SOUND**

PROVED. dH/da=2(b+c-a)>=0 on the whole box [1,2]^3, and the box has no obtuse point. The lowered values lie in [1,3/2], so the coordinatewise path stays in the box. Ties are harmless. H(x,y,z)=2z(x+y)-z^2-(x-y)^2>=4z-1, using x+y>=1+z and |x-y|<=z-1.

### 4. Clipped cases, case split, endpoints and ties: **SOUND**

PROVED. For b<=2, the numerator of g' is t(H0+sigma^2)>=0. D is concave and positive at both ends, so q>=sqrt(H0)/4. sigma>=f(eps)-1, and d^2<=sigma, so H0>=4+3sigma>=1+3f. The branches a<=2<=b (sqrt7/4) and a>=2 (sqrt3/2), both from CLIPPED-ETA (accepted-master-audited), exceed sqrt(1+3f)/4 because f<3/2. The endpoints b=2, c=2 and a=2 each lie in two valid closed branches. 1+3f>=4f-1 because f<=2.

### 5. Constants at pi/8, all-short coverage, monotonicity in eps: **SOUND**

PROVED, exact. (707/1000)^2<1/2 and (653/500)^2<1707/1000, so m(pi/8)>1153/1000. 4(1153/1000)^2-1=4317636/10^6>729/169, so q>27/52=1/2+1/52 strictly. For eps>=pi/8, monotonicity of f carries the bound, and all-short triples are covered directly by item 3. The exact controls found 5 all-short packed triples with spread>=pi/8, so the all-short clause is not vacuous.

### 6. Scope and explicit gain vs CLIPPED-ETA: **SOUND**

The theorem correctly says the small-spread all-short case is unquantified. Auditor refinement: the all-short margin is positive exactly when eps>eps*=(1/2)arcsin(5-2sqrt5)~0.278 (f(eps*)=5/4), so the unquantified range is (0,eps*]. Auditor corollary: on clipped triangles q-1/2>eps/10, against CLIPPED-ETA's eps/164. The new explicit scope is all-short triangles with eps>eps*.

Repair or gap: No repair needed. Gap: no explicit margin for all-short triangles with spread in (0,eps*], and no mechanism forces a triangle with spread>=pi/8 to exist.

## Overall

SOUND: thm:anglecost is PROVED as stated, with no objection and no repair. It changes neither bound in 23099/5000 < s_17 <= U. It is a local, per-triangle proof ingredient for the E_rem accounting. Proposed decision: admit it as stated.

## Files written

- cost-angle/REPORT.txt
- cost-angle/check_anglecost.py
