# adversary-core: materialized result (spawner)

The harness refused the worker's REPORT.md write. The worker's REPORT.txt is primary. This file is the spawner's verbatim materialization of the structured output (workflow wf_7c3b042b-06c).

## Summary

adversary-core (non-author adversary, A-029 rev 1, pinned 8e161af), no computation. I started at 05:38:57 UTC and ended at 05:42:55 UTC. I attacked every load-bearing conclusion of the three lenses: cost-angle, cost-pcap and cost-linear. For ANGLE-COST, PARALLEL-CAP (with its consumer) and CAP-LINEAR-OBSTRUCTION, every step survived, each for an exact reason I derived myself. I found no counterexample and no gap.

The dependency statuses come from control/claims.json at 8e161af. Accepted-master-audited: TRIANGLE-AREA, CLIPPED-ETA, BOUNDARY-TRANSFER, BOUNDARY-APEX, ALIGNMENT-RIGIDITY, RESIDUAL-Z-CUT and EXT46198. The three objects are master-proof-audit-pending.

Full report text (REPORT.txt; the .md write was refused):

A. ANGLE-COST
- A1 concavity: f'' = -(cos v + sin v)/2 - sin 2v < 0. Only the lower chord bound is used, on [0, eps], where every d_o <= eps. It survives.
- A2: every two sides share a square, so v1 + v2 >= eps. This gives f(v1) + f(v2) >= 1 + f(eps). It survives.
- A3: H is monotone on [1,2]^3, and the lowered values lie in [1, 3/2]. H(x,y,z) = 2z(x+y) - z^2 - (x-y)^2 >= 4z - 1. It survives.
- A4 clipped branch: the g' numerator is t(H0 + sigma^2). d^2 <= |d| <= sigma, so H0 >= 1 + 3f. The CLIPPED-ETA constants sqrt7/4 and sqrt3/2 are larger. It survives.
- A5 constants: 499849 < 500000; 426409/250000 < 1707/1000; 729680484 > 729000000. So q > 27/52. It survives.
- A6: all-short triangles are covered directly, with no diameter hypothesis. The consumer k/52 is valid via TRIANGLE-AREA. The lens extras also survive: f(eps*) = 5/4, and the clipped corollary eps/10 has coefficient 0.1002 > 0.1.

B. PARALLEL-CAP
- B1: the obtuse apex follows from the metric part of lem:capangle, re-derived here. The foot lies in the open segment (p,r). It survives.
- B2: F is in int(2Q) because h < 1. The open interval of the line inside int(2Q) excludes p and r, so l >= 2w(h/2). It survives.
- B3: w = min{1/c, (a-t)/(cs)} is concave at the kink. Both h >= a sub-cases give Delta >= 1/2. Midpoint pairing then gives the claim. It survives.
- B4: the sharp family p = (1,-v), r = (-v,1) sums to exactly 1/2. The four-square control is v = 1/2, with a local gain of 1/8. It survives.
- B5, checked against the accepted thm:apex text (lines 782-852): the new term bounds the SAME set, |(Q_o \ K) ∩ C|. It replaces and dominates (1/2 - mh - f)_+, because the largest chord is 1/c = m. Apices are distinct, the regrouping E_Te + B_e is untouched, and the contribution is <= f_o. It survives.

C. CAP-LINEAR-OBSTRUCTION
- C1: cx + sv = (1+t)/(1+t^2) = (1+c+s)/2 gives exact contact for all t. The mirror handles (o,r). For (p,r), |p-r| > sqrt2 = the sum of the circumradii. x_t is decreasing and x_{1/10} = 95/99. It survives.
- C2: the hypotheses hold and only parallelism fails: p lies in int(2Q). It survives.
- C3: S = (1-x)(x-v) and S/eps = 1/32 - t/8 + O(t^2), which tends to 1/32 from below. So no quadratic bound holds, and any linear K must be >= 1/32. It survives. Note: the family is compatible with S <= eps/32. It proves K >= 1/32, not K > 1/32, and the object says "at least", which is correct. The constant is per maximum pairwise d_o; per apex-relative delta it is 1/16.

Objections: none. Editorial: cite the metric part of lem:capangle, name the spread measure with 1/32, and state the p-r normal. Negative control: none of the three results is an exclusion, and E1 is untouched. Replay: git show 8e161af:…/NEW_GEOMETRY_SECTION.tex lines 62-311 and GEOMETRIC_CONTINUATION.tex lines 782-852, then follow A1-C3.

RELEVANCE
- Validity stage: all three are PROVED -> SOUND at audit level. The registry status stays master-proof-audit-pending.
- Exact gain against accepted scopes: none on 23099/5000 < s_17 <= U. The gains are local only:
  - q - 1/2 > 1/52 at eps >= pi/8;
  - parallel caps contribute <= f_o;
  - the obstruction: any linear coefficient is >= 1/32.
- Remaining gap: no explicit all-short margin for eps in (0, eps*]; nothing yet forces the triangles or caps to exist; mixed frames, boundary apices, shared apices and the global E_rem allocation remain open. Strip-cut is Team B's.
- Proposed decision: ADMIT all three as stated (proof_ingredient, zero scalar gain).

## Verdicts

### ANGLE-COST: concavity direction: **SOUND**

f''<0 on [0,pi/4]. Only the lower chord bound on [0,eps] is used, and every d_o<=eps. f(eps)>=1. Survives.

### ANGLE-COST: orientation triangle inequality at the right pairs: **SOUND**

Any two sides share a square, so v1+v2>=eps for every two sides (the eps pair included, ties included). Hence f(v1)+f(v2)>=1+f(eps).

### ANGLE-COST: simultaneous Heron lowering and clipped branch: **SOUND**

H is nondecreasing on [1,2]^3, and the lowered values lie in [1,3/2]; H(x,y,z)>=4z-1. Clipped branch: the g' numerator is t(H0+sigma^2) and H0>=1+3f. The CLIPPED-ETA constants are larger. The case split is closed and complete.

### ANGLE-COST: exact pi/8 -> 1/52 constant and all-short coverage: **SOUND**

The rational comparisons were hand-verified (729680484>729000000), so q>27/52 strictly. All-short triangles are covered directly by A3, with no diameter hypothesis. The lens extras (eps* with f=5/4; clipped eps/10 with coefficient 0.1002) are also correct.

### PARALLEL-CAP: perpendicular foot, bracketing, h<support, section concavity, sharpness: **SOUND**

The obtuse apex follows from the metric part of lem:capangle, re-derived. F is in int(2Q) and p,r lie outside it, so l>=2w(h/2). w=min of affine functions is concave at the kink. Both h>=a cases give Delta>=1/2. The sharp family sums to exactly 1/2.

Repair or gap: Editorial: cite as the metric part of lem:capangle.

### PARALLEL-CAP consumer: no double charge: **SOUND**

Checked against the accepted thm:apex lines 782-852. The same set |(Q_o\K) cap C| is bounded, and the new term replaces and dominates (1/2-mh-f)_+. Apices are distinct and the regrouping is untouched. The contribution is <= f_o.

### CAP-LINEAR-OBSTRUCTION: non-overlap for all t, cap hypotheses, 1/32 limit: **SOUND**

Exact contact holds for (o,p) and (o,r) for all t. For (p,r), |p-r|>sqrt2. x_t is decreasing, with x_{1/10}=95/99. The hypotheses hold except parallelism. S=(1-x)(x-v), and S/eps tends to 1/32 from below, so K>=1/32 and no quadratic bound exists.

Repair or gap: Not a defect: the family is compatible with S<=eps/32. The constant is per maximum pairwise d_o (per apex-relative delta it is 1/16).

## Overall

SOUND

## Files written

- adversary-core/REPORT.txt
