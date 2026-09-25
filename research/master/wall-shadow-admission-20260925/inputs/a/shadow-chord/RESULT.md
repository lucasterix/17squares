# shadow-chord: materialized result (spawner)

The harness refused the worker's REPORT.md write. The worker's REPORT.txt is primary. This file is the spawner's verbatim materialization of the structured output (workflow wf_aee3e40e-f46).

## Summary

Lens-1 audit of WALL_SHADOWS.tex at commit 0f87e23 (WALL-SHADOW is master-proof-audit-pending; EXT46198 is accepted-master-audited). I derived Lemma lem:chord and its only use in Theorem thm:shadow myself before reading the author's controls. All three items are PROVED and none of my objections affects the result. An exact Fraction spot check gave 32796 checks with a maximum excess of 0, using 0.63 CPU-s. Work ran from 02:34:38 to 02:37:34 UTC. The harness refused the REPORT.md write, so the report is in REPORT.txt.

FULL REPORT TEXT:
Start 02:34:38 UTC, end 02:37:34 UTC. Registry: WALL-SHADOW is master-proof-audit-pending with no dependencies. WALL-SHADOW-462-CEILING is also master-proof-audit-pending and is lens 2, not checked here. EXT46198 is accepted-master-audited (23099/5000 < s_17 <= U).

ITEM 1. lem:chord: PROVED for every orientation.
- Statement. For every A>0, every closed square Q of side A with Q in {y>=0}, every 0<h<=A/2 and every (x,y) in Q with 0<=y<=h, there is a point (z,h) in Q with |z-x|<=beta(h-y), where beta=h/(A-h). Vertices, b=0, y=b and y=h are all allowed.
- Frame. Reflecting x to -x sends theta to pi/2-theta. The conclusion does not change under this reflection, so the WLOG covers both the left and the right endpoint.
- Heights. The heights used satisfy t <= h <= A/2 < A/sqrt2 <= Ac. The chord at height h is nonempty because the top of Q is at b+A(c+s) >= A > h.
- Left endpoint. It is nonincreasing, so it moves outward.
- Right endpoint. It is continuous at the edge transition t=As. It can fall only if b+As<=h. In that case s<=h/A and s/c <= h/sqrt(A^2-h^2) <= h/(A-h).
- Special angles. When s=c the turning point is never reached. When s=0 all chords are constant, so z=x. Every case therefore gives x - u(h) <= beta(h-y).
- Counterexample search. None can exist, given the proof. The replay found 0 violations. My first run failed an assertion, but the cause was a vertex bug in my own mirror-frame construction, not a counterexample. I fixed it and noted it in the report.

ITEM 2. Direction: PROVED, and the lemma is used correctly.
- Only the endpoint past its turning point moves inward.
- The proof applies the lemma to the other square P_j, in the frame of the wall assigned to p. It needs P_j's chord at height h to meet the open symmetric window (x-e, x+e), with e = beta(h-y)+eta. The two-sided distance form of the lemma gives exactly that.

ITEM 3. Augmentation step: PROVED.
- Statement. Take any closed squares of common side A with disjoint interiors in [0,L]^2, any compact convex strict cores K_i inside int P_i, any 0<h<=A/2 and any eta>0. Suppose p has a unique nearest wall, is within h of it, and both v_+ and v_- lie in K_i. Then p lies in no other P_j.
- Wall contact. P_j does not need to touch the wall; lying in the closed half-plane of that wall is enough.
- Proof. The lemma gives q in P_j with |z-x|<e. By convexity q lies in [v_-, v_+], which is inside K_i and hence inside int P_i. So int P_i meets int P_j, a contradiction.
- Load-bearing hypotheses: the strict core, convexity of K_i, h<=A/2 with a common side A, and wall uniqueness (used only for shadow against shadow).
- Remark: eta>0 is not needed for disjointness.

Sanity check. I read the author's 630 exact controls only after the analysis. They cover 5 angles, all at most 45 degrees, and agree with my derivation. They are finite checks, not a proof, and I did not re-run them.

RELEVANCE
- Validity stage: lens 1 PROVED. Lens 1 did not check the D4 details, thm:charge, the semicontinuity formulation, the positive control or prop:stop.
- Exact gain against accepted scopes: none. The interval stays 23099/5000 < s_17 <= U, and E1 is untouched.
- Remaining gap: the lens-2 items, plus new weights and a certified sweep for any application.
- Proposed decision: lens 1 SOUND. WALL-SHADOW stays pending until lens 2 closes.

## Verdicts

### 1. lem:chord |z-x|<=(h/(A-h))(h-y) for every orientation (transitions t=As, s=c, s=0, reflection, vertices/boundary, h<=A/2<A/sqrt2<=Ac): **SOUND**

PROVED by my own derivation. The left endpoint is monotone outward. The right endpoint is continuous at t=As, and when it falls, s/c<=h/sqrt(A^2-h^2)<=h/(A-h). s=c never reaches the turning point; s=0 gives constant chords. The reflection covers both endpoints because the conclusion does not change under it. The exact Fraction spot check found 0 violations in 32796 checks.

Repair or gap: None. Presentation only: justify the reflection step by the invariance of the conclusion.

### 2. Correct side/direction of the inward loss in the shadow argument: **SOUND**

PROVED. The lemma is applied to the other square P_j, in the frame of p's assigned wall. The shadow proof needs P_j's chord at height h to meet the open symmetric window (x-e, x+e). The two-sided distance bound gives exactly that, whichever endpoint moves inward.

Repair or gap: None.

### 3. Augmentation implication: both raised test points in one strict core imply that no other square covers the site: **SOUND**

PROVED for every n, common side A, strict compact convex core, 0<h<=A/2 and eta>0. P_j need not touch the wall. Then q=(z,h) lies in P_j and in [v_-,v_+], which is inside K_i and hence inside int P_i, so the interiors overlap. Shadow against shadow is excluded by wall uniqueness. eta>0 is superfluous.

Repair or gap: Lens 1 did not audit the D4 invariance details, thm:charge, the semicontinuity sweep formulation, the positive control or prop:stop.

## Overall

SOUND (lens 1): I proved Lemma lem:chord and its use in the thm:shadow disjointness argument myself. WALL-SHADOW stays master-proof-audit-pending until lens 2 closes. There is no gain against the accepted interval 23099/5000 < s_17 <= U (EXT46198).

## Excluded domains if sound

None. WALL-SHADOW is a charging tool and excludes no packing. E1, an actual packing at U<V, is not affected.

## Adversary should attack

Lens 2: prop:stop's set inclusion S in E=[l,L]x[0,t] for the right-wall and corner sites; the D4 invariance when ties are omitted; and whether the union-of-rectangles description with upper semicontinuity really extends a generic-cell bound to a closed domain.

## Files written

- shadow-chord/REPORT.txt
- shadow-chord/chord_spot.py
