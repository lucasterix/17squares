# Resolver xfer-pairing-f0: materialized result (spawner)

Resolution: **repair**. Severity for admission: **cosmetic**.

This is the spawner's verbatim materialization (workflow wf_f2125689-e08).

```
A-20260925-027, resolver xfer-pairing-f0: finding R1 (item 4, relevance) of worker xfer-pairing
Resolver: Team A, NON-AUTHOR (neither xfer-pairing nor the master author). Run 20260925-14, queue rev 40, pinned 9f56007.
Start date -u: Fri Sep 25 04:11:58 UTC 2026. End date -u: Fri Sep 25 04:15:27 UTC 2026. One process, about 0.05 CPU-s in total.
Object: BOUNDARY_TRANSFER.tex at 9f56007, thm:transfer (lines 619-652) and the relevance paragraph (lines 744-752).
Evidence read: xfer-pairing/REPORT.txt. Not read or run: the author's check_transfer.py, TRANSFER_CHECKS.json, and xfer-pairing's script.

RESOLUTION: repair. The finding is mathematically correct. I sharpen its wording repair and prove the repair sufficient.
SEVERITY for admission: cosmetic. The theorem statement and its proof are unchanged. Only the relevance paragraph is wrong in effect: it overstates the result and names a premise that is false for E1.

DEPENDENCIES (status from control/claims.json at 9f56007)
- BOUNDARY-TRANSFER: master-proof-audit-pending. This is the object; H := eq:hullonly is used as a hypothesis.
- TRIANGLE-AREA: accepted-master-audited (enters only through prop:localq, E >= 0).
- EXT46198: accepted-master-audited (interval 23099/5000 < s_17 <= U).
- The classical planar isoperimetric inequality, used ONLY in claim (c).
- Wall-frame and edge penalty: not used (Team B).

CONVENTIONS
- Squares: closed unit squares, any orientation, interiors disjoint (boundary contact allowed), inside [0,L]^2.
- Points: n = 17 centres, not all collinear. K = conv P.
- Boundary: b counts ALL boundary centres, collinear ones included. p_1..p_b are the boundary centres in cyclic order.
- SB (short boundary): |p_i p_{i+1}| <= sqrt2 for every i.
- H: under SB, n <= |K| + b/2 + 1.

(a) PROVED given H: at every L, no 17-square packing satisfies SB with b <= 5.
- Fan K from p_1. Every fan triangle has nonnegative area, and Area(xyz) <= |xy||yz|/2.
- b=3: |K| <= 1.
- b=4: each of the two fan triangles has two SB sides, so |K| <= 2.
- b=5: the triangles p1p2p3 and p1p4p5 each have area <= 1. For p1p3p4, |p1p3| <= 2sqrt2 and |p3p4| <= sqrt2, so its area is <= 2. Hence |K| <= 4.
- H then gives n <= 7/2, 5 and 15/2 respectively. None depends on L.

(b) PROVED given H: for L >= 23099/5000, H together with |K| <= (L-1)^2 excludes nothing beyond (a).
- |K| <= (L-1)^2: each square contains the radius-1/2 disc about its centre, so P lies in [1/2, L-1/2]^2, which is convex.
- The combined test rejects a configuration iff b < 32 - 2(L-1)^2.
- At L >= 23099/5000, (L-1)^2 >= 327573801/25000000 > 13, so the threshold is < 6. At 23099/5000 it equals 144852398/25000000.
- So only b <= 5 is rejected, and (a) shows those classes are empty at every L.
- The same holds for every L >= 1+sqrt13.

(c) PROVED given H and isoperimetry: SB forces b >= 9.
- Under SB the perimeter is at most b·sqrt2, so |K| <= 2b^2/(4pi) < b^2/6 (using pi > 3).
- Then n < b^2/6 + b/2 + 1, which is <= 47/3 < 17 for every b <= 8.
- With b >= 9, the combined test adds nothing once (L-1)^2 >= 23/2.

(d) PROVED given H: the manuscript's "boundary population condition" is false for E1.
- E1 is an actual 17-square packing at U < V.
- By (a), E1 cannot satisfy SB with b <= 4, since that would give 17 <= 5.
- The manuscript says only that this condition "has not been proved", but it is false for an actual packing at L <= V.

CHECK OF R1
- "True but vacuous": CONFIRMED. At L = V the combined test rejects exactly b <= 4, since the threshold lies in (4,5].
- "b >= 9": CONFIRMED as (c).
- "327573801/25000000 > 23/2": CONFIRMED exactly.
- "E1 has b >= 9 or a long boundary edge": CONFIRMED.
- The proposed wording is correct but incomplete. It omits (d), and it should say "no exclusion beyond an L-independent consequence of H".

REPAIR: replacement text for lines 744-752.
"For seventeen squares, eq:hullonly alone shows (for every L) that no packing whose consecutive boundary centres are all within sqrt2 has at most five boundary centres. With isoperimetry, such a packing has at least nine. Combined with |K| <= (L-1)^2, eq:hullonly therefore yields no exclusion at any L >= 23099/5000, and indeed at any L >= 1+sqrt(23/2). A boundary population condition 'b <= 4 with short boundary edges' is impossible for seventeen squares and fails for E1 at U. Any gain along this route needs a container-aware estimate for |K| + b/2 strictly stronger than (L-1)^2 + b/2 (for example the separately audited wall-frame bound), together with control of the signed B when a boundary edge exceeds sqrt2. The general signed boundary term must not be silently dropped. The accepted interval remains 23099/5000 < s_17 <= U."

Why the repair is sufficient:
- Every factual sentence of the replacement is one of (a)-(d).
- "Needs a stronger estimate" is proved only in a limited sense: with exactly H and (L-1)^2 there is zero gain, by (b).
- It is not a proof that some stronger estimate exists or would be enough.

REPLAY
- Command: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-14/resolve/xfer-pairing-f0/check_r1.py
- Expected last line: ALL R1 CHECKS PASS (21 PASS lines, saved in check_r1.out).
- sha256(check_r1.py) = 4e5b102df4fa8eb25d57f93818889fb72b0046d6aace4cb4228d617ae5dba990.
- The script checks only the exact arithmetic. The geometric steps are proved analytically above.

REMAINING GAP
- None for R1.
- H remains CONDITIONAL on lens 1 (lem:clip, prop:localq) and lens 2 (lem:del).
- The global boundary estimate is Team B scope.

RELEVANCE
- Validity stage: resolved by proof (repair) as a non-author verdict, not master acceptance. (a), (b) and (d) are elementary; (c) uses isoperimetry. All four are conditional on H.
- Exact gain against ACCEPTED scopes (23099/5000 < s_17 <= U, EXT46198 accepted-master-audited): NONE.
  - No scalar bound and no k=7 claim.
  - E1 is an actual packing at U and is never excluded.
- Remaining gap: a container-aware estimate stronger than (L-1)^2 + b/2, plus control of B (Team B scope).
- Proposed decision: severity cosmetic. Admission may proceed, subject to lenses 1-2, with the replacement text above (or an equivalent) and a zero-scalar-gain record. R1 is closed.
```
