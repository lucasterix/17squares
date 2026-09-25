# Adversary on auditor additions: materialized result (spawner)

Resolution: **repair**. Severity: **cosmetic**.

This is the spawner's verbatim materialization (workflow wf_5a8d9ea3-fe2).

```
Non-author adversary check of three claims that the auditors added (this does not re-audit the master object). Start time (date -u): Fri Sep 25 05:44:44 UTC 2026. End time: 05:47:58 UTC. I ran no computation, opened no checkers and started no processes, so nothing counts against the A-029 cap. The object was 8e161af NEW_GEOMETRY_SECTION.tex lines 62-311.

Conventions: the theorem defines "all-short" as every squared side in [1,2], a closed set (line 111). It defines "clipped" as largest squared side c >= 2, also closed (line 125). CLIPPED-ETA uses "some edge >= sqrt2". The two domains therefore overlap on triples with a side of exactly sqrt2.

CLAIM 1 (clipped eps/10) survives, conditional on ANGLE-COST.
- Starting identity: from q >= sqrt(1+3f)/4 we get q-1/2 >= (sqrt(1+3f)-2)/4 = 3(f-1)/(4(sqrt(1+3f)+2)). This is exact.
- Bound on the square root: f(pi/4) = (3+2sqrt2)/4 < 3/2, so 1+3f < 11/2. Since (47/20)^2 = 2209/400 > 2200/400, sqrt(1+3f) < 47/20. The denominator is bounded above and the numerator is >= 0, so the quotient is bounded below. The direction is right.
- Concavity: f = 1/2 + (cos+sin)/2 + sin(2v)/4 and f'' = -(cos+sin)/2 - sin2v < 0. The chord from 0 to pi/4 gives f-1 >= (2sqrt2-1)eps/pi, in the right direction.
- Rational bounds: sqrt2 > 1414/1000 and 1/pi > 7/22 are both lower bounds on positive factors, so both directions are right.
- Coefficient: 3*12796*20/(22000*348) = 9597/95700 = 1/10 + 9/31900. So the result is q-1/2 > (9597/95700)eps > eps/10, strictly, for eps in (0,pi/4]. The margin is only about 0.28% relative.
- Float check, discovery only: the true ratio is about 0.101 at pi/4 and tends to 3/16 as eps -> 0.
- Status: it is 16.4 times CLIPPED-ETA's eps/164 on the same closed scope. It must be recorded as CONDITIONAL(ANGLE-COST), because ANGLE-COST is still master-proof-audit-pending.

CLAIM 2 (eps*): the equivalences survive, but one boundary case needs a repair.
- Equivalences: sqrt(4f-1)/4 > 1/2 <=> f > 5/4 <=> cos+sin > sqrt5-1. Squaring is valid because both sides are positive, so this is <=> sin2eps > 5-2sqrt5. Since 0 < 5-2sqrt5 < 528/1000 < 1/sqrt2, and sin is increasing on (0,pi/2], this is <=> eps > eps* = (1/2)arcsin(5-2sqrt5), with eps* < pi/8. All steps are correct.
- The range is not vacuous (my own construction). Take o=(0,0), p=(1,0) and r=(1/2,1+eta) tilted by eps, with eta = (cos+sin-1)/2. The line Y=1/2 separates r from both o and p. Then |r-o|^2 = 1/4+(1+eta)^2 <= 1+sqrt2/2 < 2. So strictly-short packed triples exist for every eps in (0,pi/4].
- The defect: the sentence "ANGLE-COST gives nothing beyond 1/2 for all-short triples exactly when f <= 5/4" is false for all-short triples with a side of exactly sqrt2. Such triples are also clipped, so they get margin > eps/10 even when eps <= eps*.
- Exact witness: o=(0,0) and a=(1,1), both axis-parallel, and b=(-eta,1+eta) tilted by eps in (0,eps*]. The normals (0,1) and (1,0) give exact contacts. The squared sides are 2, eta^2+(1+eta)^2 and (1+eta)^2+eta^2, all in [1,3/2] or equal to 2. The triple is non-collinear with spread eps. Pythagorean (cos,sin) make it exact.
- Repaired statement: "For triples with every centre distance < sqrt2 (all-short and not clipped), ANGLE-COST gives nothing beyond 1/2 exactly when eps <= eps*. For that class the range with no explicit margin is exactly (0,eps*]. Triples with a side of exactly sqrt2 are clipped and have margin > eps/10."
- Severity: cosmetic. It is a boundary-convention issue, and no bound or control changes.

CLAIM 3 (four-centre embedding) survives for all t in (0,1/10].
- Range of x: 95/99 = x_{1/10} <= x < 1.
- Packing of q with o: offset 1 with both squares axis-parallel, a corner contact.
- Packing of q with p: use normal (1,0). The minimum X over S_p is x-(c+s)/2 >= 19/20-sqrt2/2 > 1/5 > -1/2, a strict gap.
- Packing of q with r: the reflection sigma(X,Y) = (Y,X) fixes S_q and maps S_p onto S_r (u1 -> w2, u2 -> w1), so r is also strictly separated.
- o is strictly interior to triangle pqr:
  - Edge pr is the line X+Y = x-3/4 > 0. o gives 0 and q gives -2, so they lie strictly on the same side.
  - Edge pq: (p-q)x(o-q) = x+3/4 > 0 and (p-q)x(r-q) = (x+1)^2-1/16 > 0.
  - Edge qr has the mirrored signs, both negative.
  - This needs x > 3/4, which holds.
- The triangulation is unique. Any triangulation using all four points has 3 triangles, and the link of the interior point o must be the cycle p,q,r. That forces the fan opq, oqr, orp, with hull edges pq, qr, rp.
- Areas and caps:
  - opr: |p-r| > sqrt2, |o-p|^2 = |o-r|^2 in [586/400, 625/400), and Delta < 7/32. It is a deficient cap with interior apex o, and its shortfall (1-x)(x-3/4) > 0 is unchanged.
  - opq and oqr: area (x+3/4)/2 >= 17/20 > 1/2, so neither is deficient.
  - Note, not a defect: |o-q| = sqrt2 exactly, which is on the boundary of the allowed side range.

Verdict: claims 1 and 3 are valid. Claim 2 needs the qualifier "every centre distance < sqrt2", so the resolution is repair, severity cosmetic.

RELEVANCE
- Validity stage: this is an adversarial check of the auditors' notes only. The registry does not change: ANGLE-COST and CAP-LINEAR-OBSTRUCTION stay master-proof-audit-pending. The eps/10 result is CONDITIONAL(ANGLE-COST) and cannot replace the accepted CLIPPED-ETA eps/164 until ANGLE-COST is accepted.
- Exact gain on accepted scopes: none. The bounds 23099/5000 < s_17 <= U are unchanged.
- Local gains:
  - The conditional clipped constant improves from 1/164 to 1/10.
  - The small-spread gap is (0,eps*] for strictly-short triples.
  - The cap shortfall also occurs with an interior apex in a unique fan triangulation, so the Consumer proposition cannot drop the parallel hypothesis.
- E1 is untouched: nothing here excludes any packing.
- Remaining gaps:
  - an explicit margin for strictly-short triples with eps <= eps*;
  - a way to force a large-spread unconsumed triangle to exist;
  - the sharp linear cap constant (>= 1/32) and accounting for caps with mixed frames.
- Proposed decision: record claims 1 and 3 as auditor notes, with claim 1 marked conditional on ANGLE-COST. Record claim 2 with the added qualifier.
```
