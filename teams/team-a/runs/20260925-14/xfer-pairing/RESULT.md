# xfer-pairing: materialized result (spawner)

The harness refused the worker's REPORT.md write. The worker's REPORT.txt is primary. This file is the spawner's verbatim materialization of the structured output (workflow wf_f2125689-e08).

## Summary

A-20260925-027 rev 1, lens 3 (xfer-pairing). NON-AUTHOR audit, pinned to 9f56007. Start date -u 04:06:57Z, end 04:11:11Z. Total CPU under 0.2 s in two sequential tiny Python invocations: one control process plus one exact-Fraction calculator call, both disclosed. The author's check_transfer.py and TRANSFER_CHECKS.json were not read or run.

Dependency status is taken from control/claims.json at 9f56007:
- TRIANGLE-AREA: accepted-master-audited.
- EXT46198: accepted-master-audited.
- BOUNDARY-TRANSFER: master-proof-audit-pending.
- lem:clip, prop:localq and lem:del are taken as given, per the brief.

FULL REPORT TEXT (identical to REPORT.txt; the REPORT.md write was refused by the harness):

ITEM 1. thm:transfer identity: PROVED (given the existence part of lem:del).
- Euler, own derivation. There are n vertices, f triangles plus one outer face bounded by the b boundary edges, and ALL b boundary centres (collinear ones included) are vertices. So 3f+b = 2eps and n - eps + f + 1 = 2, which gives f = 2n-b-2 and f/2 = n-b/2-1.
- Regrouping. |K| = sum Delta(T) = sum q(T) + sum over incidences (T,e) of p(T,e).
  - The first sum is f/2 + E.
  - In an edge-to-edge triangulation of convex K, each interior edge has exactly two incidences and each boundary edge exactly one. The coefficient (l^2-2)_+/4 depends only on the edge. The incidences therefore group exactly into I + B, with nothing lost or doubled.
- The identity holds for EVERY triangulation. Delaunay is needed only for I >= 0: with the non-Delaunay diagonal OD, I = -7/300 and the identity still holds exactly.

ITEM 2. Signs.
- E >= 0: from prop:localq. CONDITIONAL on lens 1 and on TRIANGLE-AREA (accepted-master-audited).
- I >= 0: from lem:del. CONDITIONAL on lens 2.
- B has no fixed sign: PROVED by an exact counterexample to B >= 0.
  - Three axis-parallel squares at (0,0), (2,0), (1,1/2): interiors disjoint, and they fit in [0,3]^2.
  - The boundary edge has l^2 = 4 and the opposite cot = -3/4, so B = -3/8, E = 3/8, I = 0 and |K| = 1/2. The identity holds exactly.
- Short boundary edges give B = 0 termwise: PROVED. This holds whether "consecutive" means consecutive boundary centres or consecutive hull corners. Hence n <= |K| + b/2 + 1, with no interior-edge premise.
- |K| <= (L-1)^2: PROVED. Every centre lies in [1/2, L-1/2]^2, because each square contains its radius-1/2 disk.

ITEM 3. Fresh exact four-square control: PROVED (COMPUTED_RIGOROUS, exact Fractions).
- Squares: for all six pairs max(|dx|,|dy|) >= 1. Translating by (3/5,3/5) puts them in [0,23/10]^2.
- Hull edges: l^2 = 101/100, 173/100, 173/100, 101/100.
- Diagonals: l^2 = 72/25 and 121/50, both greater than 2. So no triangulation has all edges <= sqrt2.
- Delaunay: the PR cotangents are -20/99 and 52/165 (sum 56/495); OD has sum -7/66. Exact in-circle tests show the Delaunay triangulation is unique here.
- Areas: 99/200 < 1/2, 33/40, and hull 33/25.
- Result: E = 1271/4125, I = 49/4125, B = 0, and the identity holds exactly.
- The same process also checks the 3x3 grid: n=9, b=8, f=8, which exercises the collinear boundary count.
- Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-14/xfer-pairing/control_pairing.py. Expected last line: ALL CONTROLS PASS.

ITEM 4. Relevance: REPAIRABLE.
- M1, the all-short triangulation premise, is removed; the weakening is strict.
- M2 survives: long boundary edges (B can be negative) and the b/2 term.
- FINDING R1: the manuscript's sentence that eq:hullonly "excludes the class with at most four boundary centres" at L <= V is true but vacuous.
  - Fan triangulation gives |K| <= 2 for b = 4 (and <= 1 for b = 3), so n <= 5 at every L.
  - Isoperimetry with pi > 3 gives n < b^2/6 + b/2 + 1 <= 47/3 < 17 for all b <= 8. So every 17-square packing with short boundary edges has b >= 9, at every L.
  - An exclusion from (L-1)^2 + b/2 + 1 < 17 then needs (L-1)^2 < 23/2. But (18099/5000)^2 = 327573801/25000000 > 23/2.
  - So eq:hullonly with |K| <= (L-1)^2 excludes NO packing in the accepted gap (23099/5000, U].
- There is no scalar-bound claim and no k=7 inference.
- E1 (qualitative, no census): E1 satisfies the identity at U. Any universal boundary estimate strong enough to exclude all packings at some L must fail near U. By R1, E1 has b >= 9 or a boundary edge longer than sqrt2. E1 is never excluded.

RELEVANCE SECTION.
- Validity stage: lens-3 SOUND, conditional on the lens-1 and lens-2 verdicts; not master-accepted.
- Exact gain against ACCEPTED scopes (23099/5000 < s_17 <= U): NONE. The gain is structural only (M1 removed).
- Remaining gap: a boundary estimate stronger than b/2, plus control of the signed B (Team B wall-frame and penalty; out of scope).
- Proposed decision: accept thm:transfer as a partial ingredient, conditional on lenses 1-2, after the R1 wording repair. The scalar bound is unchanged.

## Verdicts

### 1. thm:transfer identity (Euler f=2n-b-2 with all boundary centres; E/I/B definitions; regrouping of sum area(T)=q(T)+sum p(T,e)): **SOUND**

PROVED by my own derivation. Euler: 3f+b=2eps and n-eps+f+1=2 give f=2n-b-2. Each interior edge has exactly two triangle incidences and each boundary edge exactly one. The coefficient (l^2-2)_+/4 depends only on the edge, so the incidences group exactly into I+B, and sum q = f/2+E. The identity holds for any triangulation: it was checked exactly for the non-Delaunay diagonal too (I=-7/300 there). Delaunay is needed only for I>=0.

Repair or gap: Depends only on the existence part of lem:del (lens 2).

### 2. Signs: E>=0, I>=0, B unsigned, B=0 under short boundary edges, |K|<=(L-1)^2: **SOUND**

E>=0 via prop:localq: CONDITIONAL on lens 1 and on TRIANGLE-AREA (accepted-master-audited). I>=0 via lem:del: CONDITIONAL on lens 2. B unsigned is PROVED by an exact actual packing: axis-parallel squares at (0,0),(2,0),(1,1/2), with B=-3/8, E=3/8, I=0 and |K|=1/2, where the identity holds exactly. Short boundary edges give B=0 termwise under either reading of 'consecutive', so n<=|K|+b/2+1 holds with no interior-edge premise. |K|<=(L-1)^2 is PROVED because each square contains its radius-1/2 disk.

Repair or gap: Conditional on the lens-1 and lens-2 verdicts. Wall-frame and penalty are out of scope.

### 3. Fresh exact four-square control O,P,D,R: **SOUND**

COMPUTED_RIGOROUS with exact Fractions, without the author checker. Squares: pairwise max(|dx|,|dy|)>=1; translating by (3/5,3/5) puts them in [0,23/10]^2. Hull: l^2 = 101/100, 173/100, 173/100, 101/100. Diagonals: 72/25 and 121/50, both >2, so no all-short triangulation exists. The PR cotangent sum is 56/495>0; the OD sum is -7/66. Exact in-circle tests show the Delaunay triangulation {OPR,PDR} is unique. Areas are 99/200, 33/40 and hull 33/25. E=1271/4125, I=49/4125, B=0, and the identity holds exactly.

Repair or gap: None.

### 4. Relevance (M1 removed, M2 survives, no scalar/k=7 claim, E1 qualitative): **REPAIRABLE**

M1 (all-short triangulation) is removed and the weakening is strict. M2 survives: long boundary edges with signed B, and the b/2 term. FINDING R1: the manuscript sentence that eq:hullonly excludes 'at most four boundary centres' at L<=V is true but vacuous, since fan area <=2 gives n<=5 at every L. Isoperimetry with pi>3 gives n < b^2/6+b/2+1 <= 47/3 < 17 for all b<=8, so every 17-packing with short boundary edges has b>=9. An exclusion would then need (L-1)^2 < 23/2, but (18099/5000)^2 = 327573801/25000000 > 23/2. So there is zero exclusion in the accepted gap. E1 at U must have b>=9 or a long boundary edge, and is never excluded.

Repair or gap: Proposed wording repair: eq:hullonly combined with |K|<=(L-1)^2 yields no exclusion at L>=23099/5000. Any gain requires a boundary estimate stronger than b/2 (wall-frame bound, Team B) together with control of B.

## Overall

SOUND for validity: the identity and both inequalities pass lens 3, conditional on lens-1 and lens-2 verdicts. REPAIRABLE for relevance: finding R1 shows the author's stated class exclusion is vacuous, with zero exact gain against the accepted scope 23099/5000 < s_17 <= U. Proposed decision: accept as a partial geometric ingredient after the R1 wording repair; scalar bound unchanged.

## Adversary should attack

Attack R1. First, check that n < b^2/6 + b/2 + 1 for b <= 8 (isoperimetry plus eq:hullonly) really forces b >= 9 for 17-square packings with short boundary edges. Second, check that (L-1)^2 + 11/2 >= 17 at L = 23099/5000, so no gap exclusion follows. Also check that the B = -3/8 three-square example is an actual packing.

## Files written

- xfer-pairing/REPORT.txt
- xfer-pairing/control_pairing.py
- xfer-pairing/control_pairing.out
