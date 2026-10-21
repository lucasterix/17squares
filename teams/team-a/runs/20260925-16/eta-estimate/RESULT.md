# eta-estimate: materialized result (spawner)

Status: **partial**. The worker's REPORT.txt is primary. This is the spawner's verbatim materialization (workflow wf_6727b5e6-10f).

## Summary

I proved two explicit, fully quantified lower bounds for q(T) - 1/2 at worker level (non-author, not independently audited). Both hold on the clipped subdomain, where at least one centre side is >= sqrt2. The all-short subdomain (every side < sqrt2) is not covered, and the accepted interval stays 23099/5000 < s_17 <= U.

Dependencies:
- BOUNDARY-TRANSFER (accepted-master-audited) supplies the definition of q and lem:clip, which are admitted base.
- TRIANGLE-AREA, BOUNDARY-APEX and SHORT-NEIGHBOUR (all accepted-master-audited) are not used.
- ALIGNMENT-RIGIDITY (master-proof-audit-pending) is not a premise.

Theorem A (metric; no orientation hypothesis; no diameter bound). Let a <= b <= c be the squared side lengths, with all sides >= 1 and c >= 2.
- A1: if b <= 2, then q - 1/2 >= (3 sigma + t^2)/(8(10+t)), where sigma = a+b-2 and t = c-2.
- A2: if a <= 2 <= b, then q >= sqrt7/4. This is sharp: it is attained by a real packed, aligned triple with squared sides 1, 2, 2.
- A3: if a >= 2, then q >= sqrt3/2.

Corollary B. For packed centre triangles with spread >= eps in (0, pi/4] and some side >= sqrt2, q - 1/2 >= 3(sqrt2-1)eps/(64 pi) >= eps/164, for every D. On this subdomain, the non-effective eta(D, eps) of thm:uniform can therefore be taken as eps/164.

Exact control: one Fraction process, 0.70 CPU-s, run after the argument was written.
- It re-proved the case-1 identities by a 5x5x5 grid test (a proof).
- A rational spot check of A1-A3 found no violations (not a proof).
- It confirmed the constants.

Time: start 04:52:17 UTC, end 04:56 UTC. The harness refused the REPORT.md write, so the report is in REPORT.txt. The full report text is in the fields below.

FULL REPORT (identical in substance to REPORT.txt):

Conventions:
- a <= b <= c are the squared sides.
- H = 2(ab+bc+ca) - a^2 - b^2 - c^2 = 16 Delta^2.
- N = sum over the three sides of min(.,2) times the matching (b+c-a)-type term.
- q = N/(4 sqrt H).
- d_o takes values in [0, pi/4], modulo pi/2.
- The squares are closed with disjoint interiors, and boundary contact is allowed.

Proof of A1.
- Put s = a+b, d = a-b and H0 = 4s-4-d^2.
- The admitted identities are N = H0+(s-2)t, H = H0+2(s-2)t-t^2, and N^2-4H = H0(H0-4) + 2(s-2)(H0-4)t + ((s-2)^2+4)t^2.
- |d| <= 1 and |d| <= sigma, so d^2 <= sigma. Hence H0-4 >= 3 sigma, and N^2-4H >= 12 sigma + 4t^2.
- Upper bounds: sqrt H <= sigma+2 <= 4 and N <= 12+2t.
- So q - 1/2 = (N^2-4H)/(4 sqrt H (N+2 sqrt H)) >= (12 sigma + 4t^2)/(32(10+t)).

Proof of A2.
- Put N0 = a(8-a) >= 7. Then N = N0+at and H <= N0+2at = X.
- q >= (X+N0)/(8 sqrt X), which is increasing in X for X >= N0. So q >= sqrt(N0)/4 >= sqrt7/4.
- (sqrt7-2)/4 > 4/25 because 7 > (66/25)^2.

Proof of A3.
- N = 2s and H <= s^2/3.

Proof of Corollary B.
1. By the separating-axis fact, centre distance >= (1+cos d+sin d)/2.
2. In cases 2 and 3 the bound exceeds 4/25, which is > eps/164.
3. In case 1, if the pair at orientation distance >= eps spans the long edge, the triangle inequality for d_o gives a short edge with d_o >= eps/2.
4. Concavity of cos+sin on [0, pi/4], together with m^2 - 1 >= 2(m-1), gives sigma >= 2(sqrt2-1)eps/pi.
5. Nondegeneracy gives t < 6. So q - 1/2 >= 3 sigma/128.
6. sqrt2 > 1.41 and pi < 22/7 give the rational constant 861/140800 >= 1/164.

Replay and output:
- Command: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-16/eta-estimate/check_eta.py
- Output: identities_grid True; spot checks 1437/10328/19600 in cases 1/2/3 with 0 violations; the (1,2,2) point gives N = H = 7; constant checks True.

RELEVANCE:
- Stage: PROVED (worker-level, non-author). The verdict mapping PROVED -> SOUND applies to this optional estimate only. It is not a registry claim.
- Exact gain against ACCEPTED scopes: none for s_17. The interval stays 23099/5000 < s_17 <= U.
- Configurations near U: not usefully covered.
  - Near-optimal packings have many all-short triangles, where nothing is proved.
  - eps/164 is at most 0.005 per triangle, and the path loss delta/16 reduces it further.
  - The boundary term B is still unbounded.
- E1 is untouched: the estimate is a lower bound on a nonnegative excess and excludes no packing.
- Proposed decision: record this as an optional explicit refinement of thm:uniform on the clipped subdomain, after one adversary check of Corollary B steps 3-4. No change to registry status or to the accepted interval.

## Exact statements

### ETA-A1 (PROVED)

For every nondegenerate triangle whose squared sides satisfy 1 <= a <= b <= 2 <= c, with sigma = a+b-2 and t = c-2: q(T) - 1/2 >= (3 sigma + t^2)/(8(10+t)). q is as defined in the admitted BOUNDARY-TRANSFER section (lem:clip).

Domain: Metric triangles, all sides >= 1, exactly the case-1 region of lem:clip (endpoints included), no diameter bound
Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-16/eta-estimate/check_eta.py

### ETA-A2 (PROVED)

For every nondegenerate triangle with 1 <= a <= 2 <= b <= c: q(T) >= sqrt7/4, so q - 1/2 >= (sqrt7-2)/4 > 4/25. The bound is sharp: it is attained at squared sides (1,2,2) by the packed, axis-parallel triple with centres (0,0), (1,0), (1/2, sqrt7/2).

Domain: Metric triangles with all sides >= 1 and at least two sides >= sqrt2 (case 2); no orientation or diameter hypothesis
Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-16/eta-estimate/check_eta.py

### ETA-A3 (PROVED)

For every nondegenerate triangle with 2 <= a <= b <= c: q(T) >= sqrt3/2.

Domain: Metric triangles with all sides >= sqrt2
Replay: 

### ETA-B (PROVED)

For all eps in (0, pi/4] and every centre triangle T of three interior-disjoint unit squares with at least one side >= sqrt2 and maximum pairwise orientation distance (mod pi/2) >= eps: q(T) - 1/2 >= 3(sqrt2-1) eps/(64 pi) >= eps/164. There is no diameter bound. So on this subdomain, eta(D, eps) of thm:uniform may be taken as eps/164 for every D.

Domain: Packed centre triangles on the clipped subdomain (some side >= sqrt2); boundary contact allowed
Replay: /opt/homebrew/bin/python3 teams/team-a/runs/20260925-16/eta-estimate/check_eta.py

## Remaining gap

1. Triangles with all sides < sqrt2 are not covered. There q = Delta, and the equality family (0,0), (1,0), (u,1) of thm:rigidity lives there. An explicit Delta - 1/2 >= f(eps) would need a quantified TRIANGLE-AREA eight-branch reduction and a quantified lem:closedbranches.
2. The global E >= eta(D, delta/(n-1)) stays non-effective, because the edge-path argument does not force a clipped triangle.
3. The constant 1/164 is not claimed sharp. Only A2 is sharp.
4. There is no independent adversary audit yet of Corollary B steps 3-4: the triangle inequality on d_o and the concavity bound.
5. Nothing here bears on s_17 near U. The accepted interval 23099/5000 < s_17 <= U is unchanged.
