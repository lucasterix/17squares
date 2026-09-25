# shadow-disjoint: materialized result (spawner)

The harness refused the worker's REPORT.md write. The worker's REPORT.txt is primary. This file is the spawner's verbatim materialization of the structured output (workflow wf_aee3e40e-f46).

## Summary

Non-author lens-2 audit of WALL-SHADOW and WALL-SHADOW-462-CEILING (0f87e23), started 02:34:39 UTC and ended 02:37:42 UTC. Checker CPU was 0.10 s in one process, Fraction arithmetic only. Items 1-6 are all PROVED, and I derived each one myself. Item 1 is conditional on lem:chord, which the shadow-chord worker audits separately. I raise no mathematical objection. There are two cosmetic notes. First, S_i need not be closed in site space; only the centre-space capture sets for each site are closed, and the counting does not need closedness. Second, the rectangle formulation assumes a fixed orientation. For item 6, E=[l,L]x[0,t] is exactly the resolver's extended-P rectangle (resolve_item2_check.py line 146), whose recorded charge is 589901223 = C(P). I reused that value, did not recompute it, and did not use the author's checker.

FULL REPORT (REPORT.txt):
REPORT: shadow-disjoint (A-20260925-025 rev 1, lens 2 of 2). NON-AUTHOR audit of WALL-SHADOW / WALL-SHADOW-462-CEILING
Start 2026-09-25 02:34:39 UTC; end 02:37:42 UTC. Checker CPU 0.10 s, one process, Fraction only.
Object: 0f87e23:research/master/collective-charge-20260925/WALL_SHADOWS.tex, read before any author control. I did not import or run check_shadows.py. lem:chord is a black box (audited by shadow-chord).
Registry (control/claims.json at 0f87e23):
- WALL-SHADOW: master-proof-audit-pending, no dependencies.
- WALL-SHADOW-462-CEILING: master-proof-audit-pending; depends on EXT-462-FIXED-CHARGE-CEILING, which is accepted-master-audited.
- EXT46198: accepted-master-audited.

ITEM 1, shadow versus parent and other cores: PROVED (conditional on lem:chord).
- Take the bottom wall WLOG. Let p=(x,y) lie in shadow_i and in the closed parent P_j, with j!=i.
- P_j lies in y>=0 and 0<=y<=h<=A/2. So lem:chord gives q=(z,h) in P_j with |z-x|<=beta(h-y)<e. The inequality is strict because eta>0.
- q lies on the segment [v-,v+], which is inside K_i by convexity. So q is in int P_i.
- q is in the closure of int P_j, so int P_i meets int P_j. Contradiction.
- Hence no shadow meets another parent, boundary included, and so none meets another core. Wall uniqueness is not used here.

ITEM 2, shadow versus shadow and ties: PROVED.
- The unique wall and the test pair depend only on (p,L,h,eta,A). A common p would therefore put v+ in both K_i and K_j, which are disjoint. This also covers two squares at the same wall.
- The tie set is exactly the diagonals x=y and x+y=L, corners and centre included. Tie sites are never in a shadow. They can be charged only through at most one core.
- Uniqueness is needed. At (1/10,1/10) with h=1/5, eta=1/100, A=1, the bottom pair {(9/200,1/5),(31/200,1/5)} and the left pair {(1/5,9/200),(1/5,31/200)} are different point sets.
- S_i need not be closed in site space, and nothing requires it.

ITEM 3, D4 equivariance and counting: PROVED.
- The test pair is wall-intrinsic: v(p)=p+(h-d)n +- e t.
- A symmetry g preserves distances and unique nearest walls. It maps n to the new inward normal and t to plus or minus the new tangent. So it maps the unordered pair of p to that of g(p).
- The stabilizer of the bottom wall, {id, x->L-x}, swaps v+ and v-. So the per-wall definition is well defined.
- Choosing a preferred wall at ties would break the x<->y reflection; omitting ties preserves invariance.
- Illustration only: 8 symmetries on a 41x41 rational grid with L=3 gave 0 mismatches.
- Counting uses only pairwise disjointness and nonnegative weights. A site lies in at most one S_i. Two 2-subsets of a 3-set intersect, so each triple is charged at most once. Hence sum C(S_i)<=M, and closedness is not needed.

ITEM 4, finite formulation: PROVED within scope, which is a fixed rectangle shape and fixed orientation with variable centre a.
- Ordinary capture is p-R.
- Shadow capture applies only if p is assigned with d<=h, a test independent of a. It is (v- - R) cap (v+ - R), an intersection of parallel slabs. This is a closed rectangle of the same orientation, possibly degenerate or empty.
- So each capture set is a union of at most two closed rectangles.
- C(a) is a nonnegative sum of indicators of closed sets (for triples, a union over pairs of intersections), so C is upper semicontinuous. A lower bound on the dense open generic cells of a closed convex domain with nonempty interior therefore extends to the whole domain.
- Degenerate captures only add charge, which is the safe direction. The open and closed conventions are consistent.
- Varying orientation is outside the claim.

ITEM 5, positive control: PROVED (fresh exact recomputation).
- K lies strictly in int P, and P lies in [0,3]^2. beta=1/4.
- p=(3/2,0) has the bottom wall as its unique nearest wall, and e=3/50.
- The test points (72/50,1/5) and (78/50,1/5) lie in K, and p is not in P.
- So C(S)=1, while every parent-contained core has charge 0.

ITEM 6, ceiling containment: PROVED analytically for all 0<h<=A/2, all eta>0 and all K in int P. Convexity is not needed.
- Exact data: l=3614629/10^6, r=4613159/10^6, b=1/10^6, t=998531/10^6, L=23066043/5000000. P is a legal pose.
- Left: the test line x=h<=A/2<l misses P, so there is no left shadow.
- Top: the test line y=L-h>=L-A/2>t misses P, so there is no top shadow.
- Bottom: x lies in (l+e,r-e), and y<=h<=A/2<t.
- Right: y lies in (b,t), and x>=L-h>=L-A/2>l.
- K lies in P, which lies in E.
- E is exactly the resolver's rectangle (resolve_item2_check.py line 146: cx-h<=x<=N, 0<=y<=cy+h, with h=A/2, all in units of 10^-8). Its recorded charge is 589901223 = C(P), reused.
- C(S)<=C(E) by monotonicity, and M-17*589901223=6970106565>0.

OBJECTIONS: none mathematical. Cosmetic: state that S_i need not be closed, and say "fixed orientation" in the rectangle formulation.
E1: no exclusion is claimed; E1 is untouched.
REPLAY: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-12/shadow-disjoint/disjoint_check.py
Expected: PASS 3/50 1 0 0 3614629/1000000 998531/1000000 <cpu>

RELEVANCE
- Validity stage: non-author lens-2 audit; items 1-6 PROVED (item 1 conditional on lem:chord).
- Exact gain against ACCEPTED scopes: zero. 23099/5000 < s_17 <= U (EXT46198, accepted-master-audited) is unchanged.
- Remaining gap: the lem:chord audit. No sweep with the augmented functional exists. The ceiling blocks only this frozen weight system.
- Proposed decision: admit WALL-SHADOW once lem:chord passes its audit, and admit WALL-SHADOW-462-CEILING as stated, with the cosmetic notes.

## Verdicts

### 1. Shadow-vs-parent and shadow-vs-other-core disjointness: **SOUND**

PROVED, conditional on lem:chord. Take the bottom wall WLOG. Suppose p=(x,y) lies in shadow_i and in the closed parent P_j with j!=i. Then lem:chord gives q=(z,h) in P_j with |z-x|<=beta(h-y)<e; the inequality is strict because eta>0. So q lies on [v-,v+], which is in K_i by convexity, so q is in int P_i. Since q is also in the closure of int P_j, the two interiors meet: contradiction. The proof covers the parent boundary and does not use wall uniqueness.

Repair or gap: lem:chord is audited by the separate shadow-chord worker.

### 2. Shadow-vs-shadow disjointness and nearest-wall ties: **SOUND**

PROVED. The test pair is a function of p and the fixed parameters only, so a common p would put v+ in two disjoint cores. This also covers two squares at the same wall. The tie set is exactly the diagonals x=y and x+y=L; tie sites are never shadow-charged. An exact example shows that assigning both walls at (1/10,1/10) would give two different test pairs.

Repair or gap: Cosmetic: S_i need not be closed in site space. This is not needed anywhere.

### 3. D4 equivariance and counting: **SOUND**

PROVED. The test pair has a wall-intrinsic form, the bottom-wall stabilizer swaps v+ and v-, and tie omission preserves the x<->y reflection. As an illustration, an exact grid of 41x41 points under all 8 symmetries gave 0 mismatches. The counting needs only pairwise disjointness and nonnegative weights; each site and each two-of-three triple is charged at most once.

Repair or gap: none

### 4. Finite union-of-rectangles formulation and closed/open conventions: **SOUND**

PROVED for a fixed rectangle shape and fixed orientation with variable centre. The ordinary capture is p-R. The shadow capture is (v- - R) cap (v+ - R): a closed rectangle of the same orientation, possibly degenerate or empty. The charge is upper semicontinuous, so a lower bound on the generic cells extends to the closed convex domain; degenerate captures can only add charge.

Repair or gap: Cosmetic: state 'fixed orientation'. No sweep is claimed or audited.

### 5. Positive control recomputed exactly: **SOUND**

Fresh Fraction check. The site (3/2,0) has the bottom wall as its unique nearest wall; beta=1/4 and e=3/50. The test points (72/50,1/5) and (78/50,1/5) lie in K, and K lies strictly in int P. The site is not in P. So C(S)=1, and every core contained in P has charge 0.

Repair or gap: none

### 6. WALL-SHADOW-462-CEILING: all-parameter containment S in E and identity of E: **SOUND**

PROVED analytically for all 0<h<=A/2, eta>0 and K in int P. The left and top test lines miss P because A/2<l and L-A/2>t. The bottom shadow lies in [l,r]x[0,A/2], and the right shadow lies in [L-A/2,L]x[b,t]. E is exactly the resolver's rectangle cx-h<=x<=N, 0<=y<=cy+h, whose recorded charge is 589901223 = C(P); this value is reused, not recomputed. Monotonicity then gives C(S)<=C(E), and M-17*C(E)=6970106565>0.

Repair or gap: This applies only to the frozen weight system. The source-only field is not used, and no 4.62 bound is claimed.

## Overall

SOUND on lens 2. Items 1-6 are PROVED; item 1 is conditional on lem:chord, which has its own audit. There is no mathematical objection, only two cosmetic notes: S_i need not be closed, and the rectangle formulation assumes a fixed orientation. Exact gain against ACCEPTED scopes is zero: 23099/5000 < s_17 <= U (EXT46198, accepted-master-audited) is unchanged. Proposed decision: admit WALL-SHADOW once lem:chord passes, and admit WALL-SHADOW-462-CEILING as stated. Timing: start 02:34:39 UTC, end 02:37:42 UTC, 0.10 CPU-s.

## Excluded domains if sound

None. No packing exclusion is claimed. WALL-SHADOW is an auxiliary disjointness theorem. WALL-SHADOW-462-CEILING is a method obstruction for this one frozen weight system at L=23066043/5000000; it is not a bound on s_17.

## Adversary should attack

lem:chord, the only external step in item 1, especially the reflected case and the turning-point bound s/c<=beta. Also whether a future augmented sweep uses a varying orientation, which falls outside the rectangle formulation.

## Files written

- shadow-disjoint/REPORT.txt
- shadow-disjoint/disjoint_check.py
- shadow-disjoint/disjoint_checks.json
