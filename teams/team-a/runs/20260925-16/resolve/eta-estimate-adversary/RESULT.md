# Adversary on eta-estimate: materialized result (spawner)

Resolution: **proof-step-valid**. Severity: **cosmetic**.

```
eta-estimate adversary (A-028, optional step). Team A, run 20260925-16, origin/main 2a892cb.
- Role: non-author adversary.
- Start 04:56:58 UTC, end 04:59:00 UTC.
- No computation, no web access, no MCP tools. Git was read-only.
- The .md write was refused, so the report is in REPORT.txt.

VERDICT: proof-step-valid.
- Severity: cosmetic (points P1 and P2 below).
- Verdict mapping: PROVED -> SOUND, for this optional estimate only.

DEPENDENCIES (status from control/claims.json at 2a892cb)
- BOUNDARY-TRANSFER (accepted-master-audited): supplies the definition of q and lem:clip, at ALIGNMENT_RIGIDITY.tex lines 474-544.
- ALIGNMENT-RIGIDITY (master-proof-audit-pending): used only as the reference statement of thm:uniform, lines 1046-1085. It is not a premise.
- TRIANGLE-AREA, BOUNDARY-APEX and SHORT-NEIGHBOUR (all accepted-master-audited): not used.

CONVENTIONS
- Closed unit squares with disjoint interiors; boundary contact is allowed.
- T is nondegenerate, with squared sides a <= b <= c.
- H = 16 Delta^2 and q = N/(4 sqrt H).
- d_o is the quotient metric on R/(pi/2)Z, with values in [0, pi/4].

ATTACKS (all re-derived by hand; every one fails)

A1: 1 <= a <= b <= 2 <= c.
- Hand expansion gives:
  - N = H0 + sigma t
  - H = -d^2 + c(2s-c) = H0 + 2 sigma t - t^2
  - N^2 - 4H = H0(H0-4) + 2 sigma (H0-4) t + (sigma^2+4) t^2
- d^2 <= sigma holds: |d| <= max(a-1, b-1) <= sigma and |d| <= 1. So H0 - 4 = 4 sigma - d^2 >= 3 sigma >= 0.
- There is no sign error: N^2 - 4H >= 4(H0-4) + 4t^2 >= 12 sigma + 4t^2.
- Upper bounds:
  - 2 sigma t - t^2 <= sigma^2 gives H <= (sigma+2)^2 <= 16.
  - N <= 4 sigma + 4 + sigma t <= 12 + 2t.
  - So the denominator is <= 16(20+2t) = 32(10+t).
- q - 1/2 = (N^2 - 4H)/(4 sqrt H (N + 2 sqrt H)). So the constant (3 sigma + t^2)/(8(10+t)) is correct.

A2: 1 <= a <= 2 <= b <= c.
- N = a(s-a+4) = N0 + at = (X+N0)/2, and H = 2as - a^2 - (b-c)^2 <= X.
- g'(X) = (X-N0)/(16 X^{3/2}) >= 0, and N0 = a(8-a) >= 7 because it is increasing on [1,2].
- Sharpness at (1,2,2): N = 3+2+2 = 7 and H = 16-9 = 7.
- The centres (0,0), (1,0), (1/2, sqrt7/2) give a real axis-parallel packing:
  - the first two squares touch along x = 1/2;
  - the third square's bottom edge is at (sqrt7-1)/2 > 1/2.
- The constant check 7 > 4356/625 holds.

A3: a >= 2.
- N = 2s, and H = s^2 - 2 sum(a^2) <= s^2/3. So q >= sqrt3/2.
- The three cases exhaust the domain c >= 2.

Corollary B
- (1) Separating axis.
  - Take a weak separating line parallel to an edge of square A.
  - The projected centre gap is >= 1/2 + (|cos delta| + |sin delta|)/2.
  - That function has period pi/2 and is even, so folding d_o into [0, pi/4] is legitimate, and m >= 1.
- (3) d_o is a metric, so the triangle inequality holds.
  - If the eps-pair spans the long edge, some short edge has d_o >= eps/2.
  - Ties such as b = c = 2 are harmless.
- (4) f'' = -f < 0.
  - The chord bound f >= 1 + 4(sqrt2-1) delta/pi holds on [0, pi/4], and the linear bound is increasing, so no monotonicity of f is needed.
  - m^2 - 1 >= 2(m-1) = f - 1.
  - Hence sigma >= 2(sqrt2-1) eps/pi.
- (5) sqrt c < sqrt a + sqrt b <= 2 sqrt2 gives t < 6.
  - So q - 1/2 >= 3 sigma/128 >= 3(sqrt2-1) eps/(64 pi).
  - No D enters.
- (6) sqrt2 - 1 > 41/100 and 1/pi > 7/22 are both lower bounds. 861*164 = 141204 > 140800. The rounding is safe.
- No step is an unevaluated infimum or a sampled value. The spot check was correctly labelled as not a proof, and the proof does not need it.
- The hypotheses match thm:uniform exactly: a packed centre triangle with maximum pairwise orientation distance >= eps, where eps is in (0, pi/4]. The estimate is restricted to the subdomain where some side >= sqrt2, as stated.

COSMETIC POINTS
- P1. Step (2) compares 4/25 with eps/164. It should compare with the larger stated intermediate.
  - Repair: 3(sqrt2-1) eps/(64 pi) <= 3(sqrt2-1)/256 < 4/25.
- P2. The ETA-B JSON statement omits "nondegenerate".
  - Collinear packed centres such as (0,0), (1,0), (2,0) leave q undefined.
  - The REPORT conventions and thm:uniform presuppose nondegeneracy, so adding the word is enough.

REPLAY
- None. This verdict is a hand derivation.
- The author's check_eta.py was not run and is not used as evidence.

RELEVANCE
- Validity stage: proof-step-valid, with cosmetic points P1 and P2.
  - This is worker level and not a registry claim.
- Exact gain against ACCEPTED scopes: none for s_17. The interval stays 23099/5000 < s_17 <= U.
  - The explicit, D-free eta = eps/164 on the clipped subdomain is internal to ALIGNMENT-RIGIDITY (master-proof-audit-pending).
  - Case 2 also gets a sharp bound, sqrt7/4 - 1/2.
- E1: untouched. This is a lower bound on a nonnegative excess and excludes no packing.
- Remaining gap:
  - no explicit bound on the all-short subdomain (all sides < sqrt2);
  - a global edge selection that forces a clipped triangle;
  - the unbounded boundary term B.
- Proposed decision: record SOUND (optional refinement) after the P1 and P2 edits. No change to registry status or to the accepted interval.
```
