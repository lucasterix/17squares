# A-20260925-029 delivery: ANGLE-COST, PARALLEL-CAP and CAP-LINEAR-OBSTRUCTION (non-author analytic audit)

- Object: `research/master/alignment-admission-20260925/NEW_GEOMETRY_SECTION.tex` lines 62-311 at 8e161af (RR-108 items 2-4). It is master-authored. Registry: master-proof-audit-pending.
- The strip-cut theorem is out of scope (Team B, B-015).
- Accepted interval: 23099/5000 < s_17 <= U.
- Every lens derived first. No lens opened REPLAY.json or the master's checker before writing its derivation.

| Stage | Path | Verdict |
|---|---|---|
| Lens 1: ANGLE-COST | `cost-angle/` | 6/6 PROVED (SOUND) |
| Lens 2: PARALLEL-CAP plus consumer | `cost-pcap/` | 5/5 PROVED (SOUND); editorial citation note |
| Lens 3: CAP-LINEAR-OBSTRUCTION | `cost-linear/` | 6/6 PROVED (SOUND); presentational notes |
| adversary-core on the lens conclusions | `adversary-core/` | 7/7 survive |
| Adversary on the auditors' own additions | `resolve/auditor-additions-adversary/` | claims 1 and 3 valid; claim 2 repaired (cosmetic qualifier) |

## Validity
**ANGLE-COST (thm:anglecost).**
- SAT bound: the squared centre distance is >= f(d_o), re-derived independently.
- f is increasing and concave on [0, pi/4]. The chord lower bound is used in the right direction, with v <= eps by maximality.
- Any two sides satisfy v1 + v2 >= eps, which gives f(v1) + f(v2) >= 1 + f(eps).
- Heron: dH/da = 2(b+c-a) >= 0 on the whole box [1,2]^3, which has no obtuse point. So lowering all sides simultaneously is legal, with H >= 4z - 1.
- Clipped case: q >= sqrt(H0)/4 and H0 >= 1 + 3f. The other clipped branches follow from CLIPPED-ETA, and the endpoints are covered by two closed branches each.
- Exact constant: m(pi/8) > 1153/1000, so q > 27/52 = 1/2 + 1/52. This holds for every eps >= pi/8, including all-short triangles; 5 exact all-short controls with spread >= pi/8 show the case is not vacuous.

**PARALLEL-CAP.**
- 2Q = [-1,1]^2 is the exact non-overlap body. The foot F satisfies |F| = h < 1, so the chord of 2Q lies inside [p,r].
- The obtuse apex follows from the metric part of lem:capangle. The case h >= a is contradicted in both branches.
- w = min{1/c, (a-t)/(cs)} is concave, including at the kink. Midpoint pairing and central symmetry give Delta + A_o >= 1/2, sharp along the family p = (1,-v), r = (-v,1).
- A_o >= (1/2 - mh)_+, so this is never worse than the old estimate, and it REPLACES the old estimate for the same apex rather than being added to it.
- Consumer: charges are disjoint, walls are subtracted, and E_T is not charged twice. The contribution is <= f_o for every l in (sqrt2, 2sqrt2) with no condition l >= 2m. Parallelism is used exactly once, for the (o,p) and (o,r) bodies.

**CAP-LINEAR-OBSTRUCTION.**
- The frames are exact rational unit vectors.
- (o,p) and (o,r) touch exactly. (p,r) is strictly separated by the normal (1,-1), with gap > 7/10, for all t in (0, 1/10]. All pairs are checked.
- The cap hypotheses hold (Delta in (0, 7/32)), and eps = 4 arctan t.
- Shortfall: 1/2 - Delta - A_o = (1-x)(x-v) = t(1-2t)(1-2t+3t^2)/(8(1-t^2)^2) > 0, and S/eps -> 1/32 from below. So no M*eps^2 repair holds, and any linear constant must be >= 1/32.
- Scope is correctly limited: no optimality claim and no claim about all boundary methods. The constant is 1/16 if the spread is measured relative to the apex.

## Auditor additions (adversary-checked; notes, not master claims)
1. **Clipped linear constant.** q - 1/2 > (9597/95700) eps > eps/10 for clipped packed triples. This is about 16x CLIPPED-ETA's eps/164, but only CONDITIONAL on ANGLE-COST's admission. The margin over 1/10 is 0.28%.
2. **eps* threshold (repaired).** For triples with EVERY centre distance < sqrt2, ANGLE-COST gives nothing beyond 1/2 exactly when eps <= eps* = (1/2) arcsin(5 - 2sqrt5), about 0.278, which is < pi/8.
   - Triples with a side exactly sqrt2 are clipped and get > eps/10. Exact witness: o = (0,0), a = (1,1), and b tilted.
   - The range is non-vacuous: explicit strictly-short packed triples exist for every eps.
3. **Interior-apex embedding.** Adding the axis-parallel square at (-1,-1) to the obstruction family makes opr a deficient cap with INTERIOR apex o in the unique fan triangulation. The squares still pack for all t, and the other triangles have area >= 17/20. So the consumer proposition genuinely needs the parallel hypothesis.

## Resources
- Lenses: 05:33:16 to 05:38:30. adversary-core and the additions adversary finished by 05:47:58. All times UTC.
- About 15 min in total and about 1 CPU-s by the workers. Spawner replays: about 0.95 CPU-s.
- Shared cap: 45 min, 3 CPU-min, 2 processes. The timer was stopped early.
- Checkers: check_anglecost ALL PASS; cost-linear control ALL PASS.

## Relevance
- **Validity stage:** independently audited author proofs. All three lenses are SOUND, and every load-bearing conclusion survived a non-author adversary. The auditor additions were adversary-checked, with one cosmetic qualifier. Master admission is pending.
- **Exact gain against ACCEPTED scopes:** zero on the scalar interval 23099/5000 < s_17 <= U. There is no k=7 or class claim, and E1 is untouched. Local gains:
  - q - 1/2 > 1/52 for EVERY packed triple with spread >= pi/8, including all-short triangles. CLIPPED-ETA covered only clipped triangles.
  - Parallel caps contribute <= f_o without the condition l >= 2m. Before, BOUNDARY-APEX needed l >= 2m.
- **Named consumer:** thm:apex, with E_rem retained. E_rem > k/52 for k unconsumed triangles with spread >= pi/8, but nothing forces k >= 1.
- **Remaining gap:**
  - strictly-short triples with spread in (0, eps*], where there is no explicit margin;
  - a mechanism forcing a large-spread unconsumed triangle to exist;
  - caps with mixed frames (the linear obstruction; sharp constant >= 1/32 unknown), and boundary or shared apices;
  - global allocation.
  The four-square 1/8 and the E1V count of 15 are local and consistency controls, not scalar bounds.
- **Proposed decision:**
  - Admit ANGLE-COST, PARALLEL-CAP (with its consumer, parallel scope only) and CAP-LINEAR-OBSTRUCTION as stated, with the editorial notes.
  - Record the three auditor additions as Team A notes: (1) conditional on ANGLE-COST; (2) with the "< sqrt2" qualifier.
  - No automatic follow-up.
