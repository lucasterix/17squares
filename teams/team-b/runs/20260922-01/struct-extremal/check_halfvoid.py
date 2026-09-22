"""EXACT checker for the frame half-void theorem (HV) of FRAME_VOID_AND_MINIMIZERS.tex.

Replay (from the repository root):
    python teams/team-b/runs/20260922-01/struct-extremal/check_halfvoid.py

All decisions use fractions.Fraction.  Floats are printed for the eye only.

Checks
  C1  closed form: for h <= L/2, (hL - h^2) - int_0^h min(yL/h, L-2y) dy = L^2 h / (2(L+2h)),
      verified as an exact identity of rational functions by exact evaluation on a grid
      that over-determines the (cleared) polynomial identity (degree argument in the tex).
  C2  polynomial identity (L^2-17)(L+2h) - 2L^2 h = L^3 - 17L - 34h (exact grid check that
      determines a polynomial of degree <= 3 in L and <= 1 in h).
  C3  threshold h0 = V(V^2-17)/34 (exact), h* = 6686/10000 > h0, h*^2 < 1/2.
  C4  monotonicity: L(L^2-17) increasing on [sqrt(17), V] (derivative 3L^2-17 > 0 there).
  C5  negative control: E1V (exact rational packing at V from exact_e1v.py) is NOT in the
      domain (a square of tilt < arcsin h* meets the frame) and indeed violates the
      per-trapezoid conclusion, computed by exact polygon clipping.
  C6  unit tests of the per-wall and total inequalities on exact configurations that DO
      satisfy the hypothesis (Pythagorean tilt 3-4-5, h = 3/5).
"""
from fractions import Fraction as F
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from exact_e1v import build_e1v, verts, pyth, ROOT  # noqa: E402

V = F(11689, 2500)


def psi_closed(L, h):
    return L * L * h / (2 * (L + 2 * h))


def psi_integral(L, h):
    """(hL-h^2) - int_0^h min(yL/h, L-2y) dy, integrated exactly (piecewise linear)."""
    ys = L * h / (L + 2 * h)          # crossing point of yL/h and L-2y
    assert 0 < ys < h
    # on [0,ys] the minimum is yL/h, on [ys,h] it is L-2y (both linear: check at midpoints)
    m1 = ys / 2; m2 = (ys + h) / 2
    assert m1 * L / h <= L - 2 * m1 and m2 * L / h >= L - 2 * m2
    I1 = L / h * ys * ys / 2
    I2 = L * (h - ys) - (h * h - ys * ys)
    return (h * L - h * h) - (I1 + I2)


def C1():
    n = 0
    for Ln in range(40, 61):          # L from 4.0 to 6.0 step 0.1
        L = F(Ln, 10)
        for hn in range(1, 36):       # h from 0.02 to 0.70
            h = F(hn, 50)
            assert psi_integral(L, h) == psi_closed(L, h)
            n += 1
    return n


def C2():
    n = 0
    for Ln in range(1, 8):
        for hn in range(0, 4):
            L, h = F(Ln, 3), F(hn, 7)
            assert (L * L - 17) * (L + 2 * h) - 2 * L * L * h == L ** 3 - 17 * L - 34 * h
            n += 1
    return n


def clip(poly, a, b, c):
    """clip convex polygon to half-plane a*x+b*y <= c (exact Sutherland-Hodgman)."""
    out = []
    m = len(poly)
    for k in range(m):
        P, Q = poly[k], poly[(k + 1) % m]
        fP = a * P[0] + b * P[1] - c; fQ = a * Q[0] + b * Q[1] - c
        if fP <= 0:
            out.append(P)
        if (fP < 0 < fQ) or (fQ < 0 < fP):
            t = fP / (fP - fQ)
            out.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    return out


def area(poly):
    if len(poly) < 3:
        return F(0)
    s = F(0)
    for k in range(len(poly)):
        x1, y1 = poly[k]; x2, y2 = poly[(k + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


def trapezoids(L, h):
    """the four frame trapezoids as lists of half-planes a x + b y <= c"""
    Tb = [(0, -1, 0), (0, 1, h), (-1, 1, 0), (1, 1, L)]            # y>=0, y<=h, x>=y, x<=L-y
    Tt = [(0, 1, L), (0, -1, -(L - h)), (-1, -1, -L), (1, -1, 0)]  # y<=L, y>=L-h, x>=L-y, x<=y
    Tl = [(-1, 0, 0), (1, 0, h), (1, -1, 0), (1, 1, L)]            # x>=0, x<=h, y>=x, y<=L-x
    Tr = [(1, 0, L), (-1, 0, -(L - h)), (-1, -1, -L), (-1, 1, 0)]  # x<=L, x>=L-h, y>=L-x, y<=x
    return {'bottom': Tb, 'top': Tt, 'left': Tl, 'right': Tr}


def covered(squares_polys, halfplanes):
    tot = F(0)
    for P in squares_polys:
        Q = P
        for (a, b, c) in halfplanes:
            Q = clip(Q, F(a), F(b), F(c))
            if not Q:
                break
        tot += area(Q)
    return tot


def trap_area(L, h):
    return h * L - h * h


def C5(hstar):
    data = json.load(open(os.path.join(ROOT, 'archive', 'legacy_workspace', 'candidate_data.json')))
    sq = build_e1v(data)
    polys = [verts(q['cx'], q['cy'], q['c'], q['s']) for q in sq]
    # hypothesis check: find a square meeting the open frame F_h with sin(tilt) < h
    # sin(tilt) = min(|sin|,|cos|) for the Pythagorean pair (tilt in [0,pi/4])
    viol = []
    for q, P in zip(sq, polys):
        dist = min(min(p[0] for p in P), min(p[1] for p in P),
                   V - max(p[0] for p in P), V - max(p[1] for p in P))
        sint = min(abs(q['c']), abs(q['s']))
        if dist < hstar and sint < hstar:
            viol.append(q['i'])
    tr = trapezoids(V, hstar)
    res = {}
    for k, H in tr.items():
        cov = covered(polys, H)
        void = trap_area(V, hstar) - cov
        res[k] = (void, void >= psi_closed(V, hstar))
    return viol, res


def C6():
    """3-4-5 tilt: (cos,sin)=(4/5,3/5), tilt=arctan(3/4), sin(tilt)=3/5; h=3/5."""
    c, s = F(4, 5), F(3, 5)
    h = F(3, 5)
    out = []
    # (a) single square in a container of side w = 7/5 (touching all four walls)
    L = F(7, 5)
    polys = [verts(L / 2, L / 2, c, s)]
    void = L * L - 1
    bound = 2 * L * L * h / (L + 2 * h)
    tot_trap_void = sum(trap_area(L, h) - covered(polys, H) for H in trapezoids(L, h).values())
    out.append(('single 3-4-5 square, L=7/5', void >= bound, tot_trap_void >= 4 * psi_closed(L, h),
                float(void), float(bound)))
    # (b) 2x2 lattice patch of 3-4-5 squares in a container of side 14/5
    L = F(14, 5)
    e1 = (c, s); e2 = (-s, c)
    base = (L / 2 - (e1[0] + e2[0]) / 2, L / 2 - (e1[1] + e2[1]) / 2)
    polys = []
    for i in range(2):
        for j in range(2):
            cx = base[0] + i * e1[0] + j * e2[0]; cy = base[1] + i * e1[1] + j * e2[1]
            polys.append(verts(cx, cy, c, s))
    for P in polys:
        assert all(0 <= p[0] <= L and 0 <= p[1] <= L for p in P)
    void = L * L - 4
    bound = 2 * L * L * h / (L + 2 * h)
    tot_trap_void = sum(trap_area(L, h) - covered(polys, H) for H in trapezoids(L, h).values())
    out.append(('2x2 lattice patch, L=14/5', void >= bound, tot_trap_void >= 4 * psi_closed(L, h),
                float(void), float(bound)))
    # (c) per-wall lemma along the floor: three squares with bottom vertices at 3/5+5k/4, L=V
    L = V
    polys = []
    for k in range(3):
        a = F(3, 5) + F(5, 4) * k
        # bottom vertex (a,0); centre = bottom vertex + (e1+e2)/2 with e1=(c,s), e2=(-s,c)
        polys.append(verts(a + (c - s) / 2, (s + c) / 2, c, s))
    for P in polys:
        assert all(0 <= p[0] <= L and 0 <= p[1] <= L for p in P)
    strip = [(0, -1, 0), (0, 1, h), (-1, 0, 0), (1, 0, L)]
    cov = covered(polys, strip)
    out.append(('floor row of three 3-4-5 squares, strip h=3/5, L=V: void >= hL/2',
                h * L - cov >= h * L / 2, None, float(h * L - cov), float(h * L / 2)))
    return out


def C7(trials=60, seed=20260922):
    """Adversarial randomized test (exact arithmetic; a TEST, not part of the proof):
    greedily place random Pythagorean squares with sin(tilt) >= h, lowest vertex dropped
    as low as possible (bisection on rational heights) above the floor of a container of
    side L, then check (i) covered(strip) <= hL/2, (ii) covered(T_b) <= trapezoid bound."""
    import random
    rnd = random.Random(seed)
    L = F(4); h = F(3, 5)
    bound_strip = h * L / 2
    bound_trap = trap_area(L, h) - psi_closed(L, h)
    worst = F(0)
    for _ in range(trials):
        placed = []
        for _k in range(40):
            # half-angle tangent r in [tan(t0/2), 1/(1+sqrt2)] with sin(t) >= 3/5 <=> t >= atan(3/4)
            r = F(rnd.randint(3334, 4142), 10000)   # tan(t/2) in [0.3334, 0.4142]; t in [36.9, 45] deg
            c, s = pyth(r)
            if min(c, s) < h:
                continue
            if rnd.random() < 0.5:
                c, s = s, c                           # other sign / orientation
            w = c + s
            cx = F(rnd.randint(0, 10**4), 10**4) * (L - w) + w / 2
            lo, hi = w / 2, L - w / 2                 # bisection on centre height (exact rationals)
            def fits(cy):
                P = verts(cx, cy, c, s)
                for (P2, n2) in placed:
                    g, _ = best_gap2(P, [(c, s), (-s, c)], P2, n2)
                    if g < 0:
                        return False
                return True
            if not fits(hi):
                continue
            if fits(lo):
                cy = lo
            else:
                for _it in range(18):
                    mid = (lo + hi) / 2
                    if fits(mid):
                        hi = mid
                    else:
                        lo = mid
                cy = hi
            placed.append((verts(cx, cy, c, s), [(c, s), (-s, c)]))
        polys = [P for P, _ in placed]
        strip = [(0, -1, 0), (0, 1, h), (-1, 0, 0), (1, 0, L)]
        cs = covered(polys, strip)
        ct = covered(polys, trapezoids(L, h)['bottom'])
        if cs > bound_strip or ct > bound_trap:
            return False, cs, ct
        worst = max(worst, cs / bound_strip)
    return True, worst, len(placed)


def best_gap2(P, A, Q, B):
    best = None
    for n in A + B:
        p = [x * n[0] + y * n[1] for x, y in P]
        q = [x * n[0] + y * n[1] for x, y in Q]
        g = max(min(q) - max(p), min(p) - max(q))
        if best is None or g > best[0]:
            best = (g, n)
    return best


def main():
    ok = True
    n1 = C1(); print('C1 closed form psi = L^2 h/(2(L+2h)) verified exactly at %d grid points: PASS' % n1)
    n2 = C2(); print('C2 identity (L^2-17)(L+2h)-2L^2h = L^3-17L-34h verified at %d points: PASS' % n2)
    h0 = V * (V * V - 17) / 34
    hstar = F(6686, 10000)
    c3 = hstar > h0 and hstar * hstar < F(1, 2) and 2 * hstar < V
    print('C3 h0 = V(V^2-17)/34 = %s ~ %.9f ; h* = 6686/10000 > h0: %s ; h*^2 < 1/2: %s'
          % (h0, float(h0), hstar > h0, hstar * hstar < F(1, 2)))
    ok &= c3
    # C4: 3L^2-17 > 0 for L >= 4 (so on [sqrt 17, V] since sqrt17 > 4)
    c4 = 3 * F(4) ** 2 - 17 > 0 and F(17) > 16
    print('C4 L(L^2-17) increasing for L >= 4 (3*16-17 > 0) and sqrt(17) > 4: %s' % c4)
    ok &= c4
    # consequence at h*: for every L <= V: L(L^2-17) <= V(V^2-17) < 34 h*
    c4b = V * (V * V - 17) < 34 * hstar
    print('    V(V^2-17) = %.9f < 34 h* = %.9f : %s' % (float(V * (V * V - 17)), float(34 * hstar), c4b))
    ok &= c4b
    viol, res = C5(hstar)
    print('C5 E1V: squares meeting the frame F_h* with sin(tilt) < h*: %s (hypothesis FAILS, as required)' % viol)
    for k, (void, holds) in res.items():
        print('    trapezoid %-6s: exact void %.6f vs psi(V,h*) %.6f -> per-trapezoid conclusion holds? %s'
              % (k, float(void), float(psi_closed(V, hstar)), holds))
    c5 = len(viol) > 0 and not all(hv for _, hv in res.values())
    print('    negative control behaves (hypothesis fails and some trapezoid conclusion fails): %s' % c5)
    ok &= c5
    for name, a, b, x, y in C6():
        print('C6 %s: inequality %s%s  (lhs %.6f, rhs %.6f)'
              % (name, a, '' if b is None else ', trapezoid form %s' % b, x, y))
        ok &= a and (b is None or b)
    r7 = C7()
    print('C7 randomized dense floor rows (60 trials, exact): bounds respected %s; worst '
          'covered(strip)/(hL/2) = %.4f (test only, not proof)' % (r7[0], float(r7[1]) if r7[0] else -1))
    ok &= r7[0]
    print('VERDICT:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
