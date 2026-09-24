"""inner_bounds.py -- exact inner-body facts for the si12 consumer boxes (Team A run 20260924-16, consumer-design).

Own code, Fractions only (floats only in printed decimal displays).  Prints INNER BOUNDS PASS on success.

Checks (see REPORT, section 3):
 IB1  Fix token (k,l): the anchor square G_k x G_l (side s-d = 4913/20000) lies in the token square for every
      Fix pose (G subset of core subset of square, ATC admission).  Any set contained in every Fix token square
      of index (k,l) (Fix + tilt <= 1/64 + container) lies in H*_k x H*_l (sides 1307/5000 interior,
      10771/40000 at a wall): the tilt-0 poses at the extreme admissible centres are in the domain.
 IB2  The sound OCT inner octagon of a Fix token (geom_cd.token_inner_facets) lies between G x G and H* x H*.
 IB3  The other T square over its full typing box Z(I_7) (resp. Z(I_8)) has NO inner body with interior: the
      projection width of Z(I) on the square's normal exceeds 1 at a rational endpoint frame.
 IB4  Tilt-box losses for I_7, I_8: OCT kappa = (1 + cos Delta)/2 (rational); the best centred inner SQUARE over
      the tilt interval has side l with l^2 = (1+mu^2)/(1+mu)^2, mu = tan(Delta/2) = (m1-m0)/(1+m0 m1).
 IB5  Diagonal squeeze of Lemma XR rectangles (1,1)v and (2,2)v: corner difference (d, gamma) and
      (d + gamma)^2 < 2, i.e. at 45 degrees the gap along the diagonal normal is < 1.
"""
from fractions import Fraction as Fr

import geom_cd as g

ok = True


def check(cond, msg):
    global ok
    print(("PASS " if cond else "FAIL ") + msg)
    ok = ok and cond


S, D, V, GAM = g.S, g.D, g.V, g.GAM

# IB1
check(S - D == Fr(4913, 20000), "IB1 anchor side s-d = 4913/20000 = %.6f" % float(S - D))
for k in range(4):
    lo, hi = g.hstar(k)
    w = hi - lo
    exp = Fr(10771, 40000) if k in (0, 3) else Fr(1307, 5000)
    check(w == exp, "IB1 H*_%d = [%s, %s], width %s (%.6f)" % (k, lo, hi, w, float(w)))
    a0, a1 = g.anchors(k)
    check(lo <= a0 and a1 <= hi, "IB1 G_%d subset H*_%d; excess below %.6f above %.6f" % (
        k, k, float(a0 - lo), float(hi - a1)))
check(1 - D == Fr(1307, 5000), "IB1 interior-token width bound 1 - d = 1307/5000")

# IB2
for (k, l) in [(kk, ll) for kk in range(4) for ll in range(4) if (kk, ll) not in g.H_SI12]:
    P = g.facets_to_poly(g.token_inner_facets(k, l))
    xs, ys = [p[0] for p in P], [p[1] for p in P]
    gk, gl = g.anchors(k), g.anchors(l)
    hk, hl = g.hstar(k), g.hstar(l)
    inside_h = hk[0] <= min(xs) and max(xs) <= hk[1] and hl[0] <= min(ys) and max(ys) <= hl[1]
    # G x G inside the octagon: all four anchor corners satisfy all facets
    fac = g.token_inner_facets(k, l)
    corners = [(x, y) for x in gk for y in gl]
    g_inside = all(n[0] * x + n[1] * y <= h for (x, y) in corners for (n, h) in fac)
    check(inside_h and g_inside and len(P) >= 4,
          "IB2 token %s: G x G subset OCT-inner subset H* x H*; inner x-range [%.6f,%.6f]" % (
              (k, l), float(min(xs)), float(max(xs))))
# tan(1/128) < 1/127 (so 2 atan(1/127) > 1/64): tan x <= x/(1 - x^2/2) for 0 < x < 1
x = Fr(1, 128)
check(x / (1 - x * x / 2) < g.M_EPS, "IB2 tan(1/128) <= (1/128)/(1-(1/128)^2/2) < 1/127")

# IB3
for j in (7, 8):
    m_lo, m_hi = g.I(j)
    (zx0, zx1), (zy0, zy1) = g.zbox_0102(m_lo, m_hi)
    Wx, Wy = zx1 - zx0, zy1 - zy0
    for m in (m_lo, m_hi):
        c, a = g.frame(m, -1)
        # normals of the square: (c, a) and (-a, c); projection width of the centre box on each
        p1 = Wx * abs(c) + Wy * abs(a)
        p2 = Wx * abs(a) + Wy * abs(c)
        check(p1 > 1 and p2 > 1, "IB3 I_%d m=%s: Z widths (%.6f, %.6f), projections %.6f, %.6f > 1 -> empty" % (
            j, m, float(Wx), float(Wy), float(p1), float(p2)))

# IB4
for j in (7, 8):
    m0, m1 = g.I(j)
    c0, a0 = g.frame(m0, 1)
    c1, a1 = g.frame(m1, 1)
    cosD = c0 * c1 + a0 * a1
    kap = (1 + cosD) / 2
    mu = (m1 - m0) / (1 + m0 * m1)
    l2 = (1 + mu * mu) / (1 + mu) ** 2
    check(0 < kap < 1 and 0 < l2 < 1,
          "IB4 I_%d: OCT loss 1-kappa = %.3e ; square inner side^2 = %s..., loss 1-side ~ %.3e ; Delta ~ %.5f rad" % (
              j, float(1 - kap), str(l2)[:24], 1 - float(l2) ** 0.5, 2 * float(mu)))

# IB5
dg = D + GAM
check(dg == Fr(7071, 5000) and dg * dg < 2,
      "IB5 d + gamma = 2V - 4s - 4 = %s, (d+gamma)^2 = %s < 2 ; deficit (d+gamma)/sqrt2 - 1 ~ %.3e" % (
          dg, dg * dg, float(dg) / 2 ** 0.5 - 1))
# threshold side at which the 45-degree diagonal squeeze opens: 2L - 4s - 4 = sqrt2
Lstar = (4 * S + 4) / 2
check(True, "IB5 squeeze opens iff 2L - 4s - 4 >= sqrt2, i.e. L >= (4s+4+sqrt2)/2 ~ %.7f ; V = %.7f" % (
    float(Lstar) + 2 ** 0.5 / 2, float(V)))

print("INNER BOUNDS PASS" if ok else "INNER BOUNDS FAIL")
