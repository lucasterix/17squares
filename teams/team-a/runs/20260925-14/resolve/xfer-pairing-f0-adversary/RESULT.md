# Adversary on resolver xfer-pairing-f0: materialized result (spawner)

Resolution: **proof-step-valid**. Severity: **cosmetic**.

This is the spawner's verbatim materialization (workflow wf_95cea0d2-397).

```
A-027 adversary review of resolver xfer-pairing-f0 (finding R1). I work for Team A and did not author the finding, the resolution or the manuscript. Run started Fri Sep 25 04:16:36 UTC 2026 and ended 04:19:00 UTC (date -u). One process, about 0.02 CPU-s. Pinned commit: 9f56007. I read WORKER_RULES, PLAN, the resolver's REPORT.txt, xfer-pairing's R1 and BOUNDARY_TRANSFER.tex lines 600-757. I did not run check_r1.py or check_transfer.py. My own exact checks are in adv_check.py, with output in adv_check.out: 12 PASS lines.

VERDICT: the repair survives. I found no counterexample. There is one cosmetic wording fix (A2).

ATTACKS:
(1) The hypothesis of eq:hullonly is exactly 'consecutive boundary centres at distance <= sqrt2'. The term (l^2-2)_+ is 0 exactly when l <= sqrt2. The boundary edges of a triangulation of all of P are exactly the consecutive boundary pairs, collinear points included, which is consistent with |T| = 2n-b-2. So the resolver's SB is the theorem's hypothesis. SURVIVES.
(2) Collinear boundary points counted in b: the polygon p1..pb is weakly convex and star-shaped from p1. The fan triangles tile K, and degenerate ones have area 0. The perimeter is the sum of the consecutive distances. SURVIVES.
(3) Fan bounds: b=3 gives |K| <= 1; b=4 gives |K| <= 1+1; b=5 gives |K| <= 1+1+2. For b=5 the middle triangle has |p1p3| <= 2sqrt2 by the triangle inequality and |p3p4| <= sqrt2, so its area is <= 2. Then n <= 7/2, 5 and 15/2. SURVIVES.
(4) Threshold: rejection holds iff b < 32-2(L-1)^2. At L=23099/5000 this is exactly 144852398/25000000, which lies in (5,6). The threshold decreases in L. At V=11689/2500 it lies in (4,5], which reproduces the manuscript's 'at most four'. Exactly, (L0-1)^2 > 13 and > 23/2. SURVIVES.
(5) Isoperimetry: |K| <= per^2/(4pi) < b^2/6. The function g(b) = b^2/6+b/2+1 is strictly increasing (g' = b/3+1/2 > 0). g(8) = 47/3 < 17 and g(9) = 19, so 'b >= 9' is the right cutoff. SURVIVES.
(6) 'Fails for E1' against 'impossible': the replacement says both, correctly. It is actually stronger than stated, because (a) and (d) hold without H. The 17 inscribed discs are disjoint and lie in K+B(1/2), so 17pi/4 <= |K| + per/2 + pi/4 (Steiner formula). With b <= 5 and SB the right side is < 8.33, while 17pi/4 > 13.35 (exact rational enclosures). So 'impossible for seventeen squares' does not depend on lenses 1-2.
(7) Overstatement:
- A1 (optional): 'yields no exclusion' should read 'no exclusion beyond these L-independent facts'. The resolver made this criticism of R1 itself.
- A2 (should be applied): 'Any gain along this route NEEDS a container-aware estimate for |K|+b/2 ... together with control of B' is not proved as a necessity, as the resolver's own sufficiency note admits. eq:transfer is n = |K|+b/2+1-E-I-B, so positive lower bounds on the discarded E or I could also give a gain. Proposed wording: 'Any gain needs an ingredient beyond eq:hullonly and |K| <= (L-1)^2, for example a container-aware estimate for |K|+b/2 stronger than (L-1)^2+b/2 (such as the wall-frame bound audited separately) or positive lower bounds on the discarded terms E and I, together with control of the signed term B when a boundary edge exceeds sqrt2.'
(8) Non-collinearity is automatic for L <= V: at most 6 centres fit on a segment of length sqrt2(L-1) < 5.2.

WHY THE REPAIR SURVIVES: claims (a)-(d) are each proved: (a), (b) and (d) by elementary means, (c) with classical isoperimetry, and (a) and (d) also unconditionally. Every factual sentence of the replacement text follows from them, except the 'needs' sentence (A2). Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-14/resolve/xfer-pairing-f0-adversary/adv_check.py. The expected last line is 'ALL ADVERSARY CHECKS PASS'.

RELEVANCE:
- Validity stage: the R1 repair survives this non-author adversarial review. H stays conditional on lenses 1-2. This is not master acceptance.
- Gain against the accepted scope (23099/5000 < s_17 <= U, EXT46198): NONE. There is no scalar bound and no k=7 claim. E1, an actual packing at U < V, is never excluded.
- Remaining gap for R1: none, once A2 (and optionally A1) is applied to lines 744-752. The global boundary estimate is Team B scope.
- Decision: severity cosmetic. Admission of BOUNDARY-TRANSFER may proceed, subject to lenses 1-2, with the amended relevance text.
```
