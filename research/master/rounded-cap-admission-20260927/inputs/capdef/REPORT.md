# REPORT -- worker capdef (B-20260925-015 rev 1, queue rev 35)

Inputs: `research/master/alignment-admission-20260925/{NEW_GEOMETRY_SECTION.tex, Z_CUT_SECTION.tex}`
at 7dde34e3 (read via `git show`). Non-author of the master manuscripts. No mesh, scan, solver,
ladder, replay or float probe was run. Team A's angle-cost / parallel-cap theorems were not audited
and are used only as labelled candidates.

## AUDIT_STRIPCUT (Part 1)

Object: `lem:stripcapacity` and `thm:stripcut` (n = 17, L <= V = 11689/2500, excludes 0 <= gamma <= 1/22
for every chord supplied by thm:zcut).

| # | Item | Verdict |
|---|------|---------|
| 1 | Lemma strip capacity: for two points |p-q|^2 = long^2 + norm^2 >= 1, norm <= w, so long >= sqrt(1-w^2) > 0; projections distinct; sum over n-1 consecutive gaps <= longitudinal span <= diameter. Closed conditions, contacts (distance exactly 1, points on strip edges) allowed. | SOUND |
| 2 | Input to the lemma: centres of interior-disjoint unit squares are at distance >= 1 (inscribed radius-1/2 disks have disjoint interiors); all 17 centres lie in K. | SOUND |
| 3 | Normal signs. With u=(0,0), v=(d,0), w=(-a,h), w2=(d+b,-k) (a,b>0 forced by the obtuse apices u,v): line 1 = line vw, u lies below it at x=0 (y_line = hd/(a+d) > 0), so K lies below; n1 = (sin a1, cos a1) upward normal points away from K and n1.(p-u) <= n1.(v-u) = dist(u, line 1) = h0 < 1/sqrt2. Line 2 = line u w2 passes through u, v lies above it, so n2.(p-u) >= 0 with n2 the upward normal. | SOUND |
| 4 | Quotient line angle. Both normals upward: n1.n2 = cos(alpha-beta) = cos gamma > 0 with gamma = |alpha-beta| < pi/4 as in thm:zcut; the angle between undirected lines is this gamma, so the choice of normals is consistent. | SOUND |
| 5 | Strip width. n1 = cos(g) n2 + e sin(g) t (e = +-1, t unit, t perp n2); n1.(p-u) >= 0 - sin(g)|p-u| >= -D sin g since p,u in K and diam K = diam(centres) <= sqrt2 (L-1) =: D. So K lies in a strip of width h0 + D sin g. | SOUND |
| 6 | Diameter via container: centres in [1/2, L-1/2]^2, diameter <= sqrt2 (L-1); 2(V-1)^2 = 84437721/3125000 < 676/25, so D < 26/5. | SOUND (exact) |
| 7 | Constants: (99/140)^2 = 9801/19600 > 1/2; (26/5)(1/22) = 13/55; 99/140 + 13/55 = 1453/1540 < 189/200 < 1; 1 - (189/200)^2 = 4279/40000; 16 sqrt(4279/40000) = 2 sqrt(4279)/25 > 26/5 since 4*4279 = 17116 > 16900. | SOUND (exact, `capdef_exact_v1.py`) |
| 8 | Contacts / endpoint gamma = 1/22: sin g <= g, D < 26/5 strict, so w < 189/200 strictly for all 0 <= g <= 1/22, including g = 0 (parallel strip, w = h0 < 1/sqrt2). Contradiction strict. | SOUND |

Overall: `lem:stripcapacity` SOUND; `thm:stripcut` SOUND as stated (no repair needed). Remark (not a
defect): the slack in the width is 189/200 - 1453/1540 = 23/15400; the method would allow gamma slightly
above 1/22 (about 0.0459 in float), which is not claimed. The theorem does not treat 1/22 < gamma < pi/4
and does not prove residual connectivity, as the section itself states.

## Part 2 -- cap deficit (details in CAPDEF.md)

- Reduction D_cap <= F(n,h) = 1/2 - A_Q(n,h) - h w_R(n,h)/2: PROVED by me (endpoint centres not in int R
  by the inscribed-disk argument with contacts allowed; foot of the obtuse apex strictly inside [p,q];
  |f| = h < 1 so f in int R since B(0,1) is in R; convex chord containment). F is a relaxation: it
  forgets orientations of the endpoint squares.
- Exact two-variable form: th in [0,pi/4], h in (0,1/sqrt2); A_Q piecewise (region I: h <= (c-s)/2,
  A_Q = 1/2 - h/c; region II: triangle cap ((c+s)/2 - h)^2/(2cs); region III: 0); w_R = t_+(h) + t_+(-h),
  t_+ a max over six convex pieces (two rectangles, four disks).
- PROVED sub-results (exact certificates):
  * th = 0: F <= 0 (4h^3 + h - 1 >= 0 on [1/2,1)).
  * th = pi/4, all h: F < 1/64; F = 0 for h >= 1/(2 sqrt2); for h <= 1/(2 sqrt2),
    1/64 - F = q(t)/(64(1+t^2)^2), q = 33t^4 + 64t^3 - 30t^2 + 1 >= 64t^3 - 30t^2 + 1 >= 3/128 > 0.
    F > 0 does occur here (float max ~0.0123), so the relaxation cannot give D_cap <= 0.
  * Region I for every th: sub-body lemma w_R(h) >= len_Q(h-rho) + 2 sqrt(1/4 - rho^2); rho = 0 gives
    F <= (c-s)(1-c)/(4c) and 1/64 - that = p1(t)/(64(1-t^4)), p1 = 31t^4 + 64t^3 - 32t^2 + 1,
    no root in [0,1] by exact Sturm count. (float max of the bound ~0.0143.)
- PENDING: regions II and III for 0 < th < pi/4, i.e. F(th,h) <= 1/64 for (c-s)/2 < h < 1/sqrt2.
  No violating point known; no square counterexample claimed. Next step: finite case split by the
  piece realising t_+(h), t_+(-h), or the rational inscribed 12-gon replacement (not executed).

## Part 3 -- consumer (missing implication)

Even with a local bound D_cap <= 1/64 (itself PENDING), the missing implication is an injective charge:
every deficient cap c with D_cap(c) > 0 must be mapped to a distinct triangle T(c) that is not a cap,
not consumed by any other charge, and has spread >= pi/8, so that the master's candidate angle-cost bound
(> 1/52, Team A-owned, unaudited here) pays 1/64 < 1/52 once. Neither the existence of such triangles
nor the injectivity (no triangle or apex counted twice; a triangle adjacent to two caps pays once) is
proved, and no supply of large-spread triangles may be assumed. Also missing: the global area identity
into which cap deficits and triangle excesses enter (boundary strip terms at the container). Any complete
local bound is a proof ingredient only.

## Review per RESULT_REVIEW
- Validity: Part 1 audit complete, all items SOUND (independent non-author check, exact arithmetic).
  Part 2 reduction and three sub-families PROVED (author: capdef; needs an adversary). General cap
  inequality PENDING.
- Relevance / classification: Part 1 = verification of a master exclusion (0 <= gamma <= 1/22). Part 2 =
  partial task progress (reduction + partial domain), no bound change. Part 3 = identified gap.
- Changed bounds/domains: none for s_17. EXT461 unchanged.
- Remaining gap: regions II/III of the cap inequality; the injective consumer charge; gamma in (1/22, pi/4).
- Decision: continue Part 2 (finite case split) with an adversary for the reduction; Part 1 may be admitted
  after master inspection.

## Resources
Measured: script CPU < 0.1 s (two runs, wall 0.052 s and 0.064 s); session elapsed from 05:33:04Z,
see checkpoint.json for the end time. At most 1 process at a time. Within caps.
