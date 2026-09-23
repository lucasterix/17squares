"""Exact checks for the rule-class theorems of OFFSET.tex (worker dtl-offset).
Python 3.12 stdlib only, exact rationals; never run with python -O.

Part A (symbolic, proof ingredients).  With t = tan(a/2), c = cos a = (1-t^2)/(1+t^2),
s = sin a = 2t/(1+t^2), every quantity below is a rational function of t; identities are
checked by exact polynomial cross-multiplication:
  A1  rho := (c+s)/2 - (c-s)cs  equals  pi_a + s^2 (c+s)      (Theorem 3: bar T + B = Z)
  A2  1/2 - pi_a (c+s) = s^2                                 (Theorem 3: T)
  A3  P_L = (-pi_a cos2a, rho) lies on f2 = 1/2,  P_R = (pi_a(2-cos2a), rho) on f1 = 1/2
  A4  rho - pi_a = s(s^2 + cs),  (c+s)/2 - rho = 2 pi_a c s          (Remark 5)
  A5  (1+t^2)^4 g_R = 8 t^2 (1+t^2)^2,  (1+t^2)^4 g_L = (t^2+4t-1) k(t),
      k = 1+2t+t^2+4t^3-t^4+2t^5-t^6,  t^2+4t-1 = (1+t^2)(2s-c)       (Theorem 12)
Part B (exact instances).  For the E1-class tilts used in the witnesses (both signs, all four
representations) and random rational points m of int Q_theta, construct the rule of Theorem 3
(m in int Z), Theorem 6 (m in int D) or Theorem 12 (remaining m; requires tan a > 1/2) as an
admissible hypothesis polygon E (intersection of Phi-slabs with admissible windows), and verify
exactly: m in E, all vertices of E in int Q_theta (validity, Lemma 2).
Part C (independent simulation of the probe lines, does not use the window lemma): for each
constructed rule, the probe lines and chord thresholds are computed; for random rational centres
c' near (and at the vertices of) the hypothesis set, the exact chords of c' + Q_theta on the probe
lines are computed and, whenever all thresholds are met, p strictly inside c' + Q_theta is asserted.
"""
import random
from fractions import Fraction as F

HALF = F(1, 2)


# ------------------------------------------------------------------ Part A: polynomials in t
def padd(a, b):
    n = max(len(a), len(b))
    return [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)]


def pmul(a, b):
    r = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    return r


def pscale(a, k):
    return [k * x for x in a]


def pnorm(a):
    a = list(a)
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a


DEN = [F(1), F(0), F(1)]             # 1 + t^2


class R:
    """num(t) / (1+t^2)^k"""

    def __init__(self, num, k=0):
        self.n, self.k = [F(x) for x in num], k

    def lift(self, k):
        n = self.n
        for _ in range(k - self.k):
            n = pmul(n, DEN)
        return n

    def __add__(self, o):
        o = o if isinstance(o, R) else R([o])
        k = max(self.k, o.k)
        return R(padd(self.lift(k), o.lift(k)), k)

    __radd__ = __add__

    def __neg__(self):
        return R(pscale(self.n, -1), self.k)

    def __sub__(self, o):
        return self + (-(o if isinstance(o, R) else R([o])))

    def __rsub__(self, o):
        return (-self) + o

    def __mul__(self, o):
        o = o if isinstance(o, R) else R([o])
        return R(pmul(self.n, o.n), self.k + o.k)

    __rmul__ = __mul__

    def eq(self, o):
        o = o if isinstance(o, R) else R([o])
        k = max(self.k, o.k)
        return pnorm(self.lift(k)) == pnorm(o.lift(k))


def partA():
    c = R([1, 0, -1], 1)
    s = R([0, 2], 1)
    one = R([1])
    assert (c * c + s * s).eq(one)
    pa = (c - s) * HALF
    w = c + s
    cos2 = c * c - s * s
    rho = w * HALF - (c - s) * c * s
    assert rho.eq(pa + s * s * w), 'A1'
    assert (HALF - pa * w).eq(s * s), 'A2'
    lamL = -(c * pa * cos2) + s * rho
    lamR = -(s * pa * (2 - cos2)) + c * rho
    assert (s * pa * cos2 + c * rho).eq(HALF), 'A3 P_L'
    assert (c * pa * (2 - cos2) + s * rho).eq(HALF), 'A3 P_R'
    assert (rho - pa).eq(s * (s * s + c * s)), 'A4a'
    assert (w * HALF - rho).eq(2 * pa * c * s), 'A4b'
    gL = lamL - cos2 + HALF
    gR = lamR - c * (c - s) + HALF
    t2 = [0, 0, 1]
    D2 = pmul(DEN, DEN)
    assert pnorm(gR.lift(4)) == pnorm(pscale(pmul(t2, D2), 8)), 'A5 g_R'
    assert gR.eq(2 * s * s)
    kpoly = [1, 2, 1, 4, -1, 2, -1]
    assert pnorm(gL.lift(4)) == pnorm(pmul([-1, 4, 1], kpoly)), 'A5 g_L'
    assert pnorm((2 * s - c).lift(1)) == pnorm([F(-1), F(4), F(1)]), 'A5 2s-c'
    # f-values of v1 = (0, 2 pa), v2 = (2 pa, 2 pa) used in Theorem 12
    f1v1, f2v1 = s * 2 * pa, c * 2 * pa
    f1v2, f2v2 = (c + s) * 2 * pa, (c - s) * 2 * pa
    assert f1v1.eq(s * (c - s)) and f2v1.eq(c * (c - s)) and f1v2.eq(cos2) and f2v2.eq((c - s) * (c - s))
    print('Part A: identities A1-A5 verified (exact polynomial arithmetic in t = tan(a/2))')


# ------------------------------------------------------------------ Part B/C: exact instances
NRM = [(1, 0), (0, 1), (1, 1), (1, -1)]      # x, y, sigma = x+y, delta = x-y


def fvals(v, c, s):
    return c * v[0] + s * v[1], -s * v[0] + c * v[1]


def in_open_Q(v, c, s):
    f1, f2 = fvals(v, c, s)
    return abs(f1) < HALF and abs(f2) < HALF


def windows(c, s):
    """plateau and support half-widths (in the non-unit coordinate <v,n>) per direction n in NRM."""
    C, S = abs(c), abs(s)
    Cm, Sm = max(C, S), min(C, S)
    pa, sup_a = (Cm - Sm) / 2, (Cm + Sm) / 2
    return {(1, 0): (pa, sup_a), (0, 1): (pa, sup_a), (1, 1): (Sm, Cm), (1, -1): (Sm, Cm)}


def threshold_u(c, s, n, X):
    """chord threshold, in u-units (u = <p,(-n2,n1)>), whose centre window has half-width X (n-units)."""
    C, S = abs(c), abs(s)
    Cm, Sm = max(C, S), min(C, S)
    if n in ((1, 0), (0, 1)):
        return ((Cm + Sm) / 2 - X) / (Cm * Sm)            # |n| = 1
    return 2 * (Cm - X) / (Cm * Cm - Sm * Sm)              # |n| = sqrt 2: sqrt2 * sqrt2 (Cm - X)/cos2a


def poly_from_slabs(slabs):
    """slabs: list of (n, lo, hi) meaning lo <= <v,n> <= hi. Returns vertices (ccw) of the intersection."""
    P = [(F(-4), F(-4)), (F(4), F(-4)), (F(4), F(4)), (F(-4), F(4))]
    for (n, lo, hi) in slabs:
        P = clip(P, n, hi)
        P = clip(P, (-n[0], -n[1]), -lo)
    return P


def clip(P, n, off):
    out = []
    for k in range(len(P)):
        A, B = P[k], P[(k + 1) % len(P)]
        da = A[0] * n[0] + A[1] * n[1] - off
        db = B[0] * n[0] + B[1] * n[1] - off
        if da <= 0:
            out.append(A)
        if (da < 0 < db) or (db < 0 < da):
            t = da / (da - db)
            out.append((A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1])))
    res = []
    for v in out:
        if not res or res[-1] != v:
            res.append(v)
    while len(res) > 1 and res[0] == res[-1]:
        res.pop()
    return res


def canon(c, s):
    """Return (k, mirror, a_c, a_s): Q_theta = G^{-1} Q_a with G = Mirror^mirror o R_{-k pi/2}, a = fold."""
    reps = [(c, s), (s, -c), (-c, -s), (-s, c)]           # (c,s) rotated by -k pi/2
    for k, (cc, ss) in enumerate(reps):
        if cc >= abs(ss) and cc > 0:
            if ss >= 0:
                return k, False, cc, ss
            return k, True, cc, -ss
    raise AssertionError


def rot(v, k):
    """rotation by -k pi/2"""
    x, y = v
    for _ in range(k % 4):
        x, y = y, -x
    return (x, y)


def Gmap(v, k, mir):
    w = rot(v, k)
    return (w[0], -w[1]) if mir else w


def Ginv(v, k, mir):
    w = (v[0], -v[1]) if mir else v
    return rot(w, -k % 4)


def slab_image(n, lo, hi, k, mir):
    """G^{-1} maps {lo <= <v,n> <= hi} to {lo <= <v, G^T n> <= hi}; G orthogonal, so G^T n = G^{-1} n."""
    m = Ginv(n, k, mir)
    for base in NRM:
        if m == base:
            return base, lo, hi
        if m == (-base[0], -base[1]):
            return base, -hi, -lo
    raise AssertionError(m)


def build_rule(m, c, s):
    """Admissible slabs (n, lo, hi) in the frame of Q_theta (centre 0) whose polygon E contains m and lies
    in int Q_theta; returns (kind, slabs)."""
    k, mir, ca, sa = canon(c, s)
    assert ca * ca + sa * sa == 1
    mc = Gmap(m, k, mir)
    assert in_open_Q(mc, ca, sa)
    pa = (ca - sa) / 2
    rho = (ca + sa) / 2 - (ca - sa) * ca * sa
    rd = ca - sa * (ca * ca - sa * sa)
    slabs_c = None
    kind = None
    # Theorem 3: box t + B, B = [-pa,pa]^2, with t in T = {|f_k(t)| < sa^2} and |m - t|_inf <= pa
    #   (t := centroid of the vertices of the closed polygon [m - pa, m + pa]^2 cap closure(T); it lies in
    #   the open set T cap int box whenever that set is nonempty, i.e. whenever m in int Z)
    if max(abs(mc[0]), abs(mc[1])) < rho:
        t = centre_in(mc, [(1, 0), (0, 1)], pa, ca, sa, sa * sa)
        if t is not None:
            box = [((1, 0), t[0] - pa, t[0] + pa), ((0, 1), t[1] - pa, t[1] + pa)]
            if all(in_open_Q(v, ca, sa) for v in poly_from_slabs(box)) and in_slabs(mc, box):
                slabs_c, kind = box, 'axis-2 (Thm 3)'
    # Theorem 6: the same in the diagonal frame, B_d = {|sigma|,|delta| <= sa}, h_{B_d}(n_k) = sa ca
    if slabs_c is None:
        sg, dl = mc[0] + mc[1], mc[0] - mc[1]
        if max(abs(sg), abs(dl)) < rd:
            t = centre_in(mc, [(1, 1), (1, -1)], sa, ca, sa, HALF - sa * ca)
            if t is not None:
                ts, td = t[0] + t[1], t[0] - t[1]
                box = [((1, 1), ts - sa, ts + sa), ((1, -1), td - sa, td + sa)]
                if all(in_open_Q(v, ca, sa) for v in poly_from_slabs(box)) and in_slabs(mc, box):
                    slabs_c, kind = box, 'diag-2 (Thm 6)'
    # Theorem 12: tip triangles (needs 2 sa > ca)
    if slabs_c is None:
        assert 2 * sa > ca, 'point outside Z and D at a fold with tan a <= 1/2'
        for j in range(4):
            mt = rot(mc, j)             # rotate so that the tip is on top
            if mt[1] >= rho:
                dp = max(sa, pa)
                dm = mt[0] - mt[1]
                tri = [((1, 0), mt[0] - 2 * pa, mt[0]), ((0, 1), mt[1] - 2 * pa, mt[1]), ((1, -1), dm, dm + 2 * dp)]
                # back to the canonical frame: the rotation by -j pi/2 is undone by rot(., -j)
                slabs_c = [slab_image(n, lo, hi, j, False) for (n, lo, hi) in tri]
                kind = 'tip-3 (Thm 12)'
                break
        assert slabs_c is not None
    slabs = [slab_image(n, lo, hi, k, mir) for (n, lo, hi) in slabs_c]
    return kind, slabs



def in_slabs(m, slabs):
    return all(lo <= m[0] * n[0] + m[1] * n[1] <= hi for (n, lo, hi) in slabs)


def centre_in(m, dirs, hw, ca, sa, r):
    """centroid of {t : |<t - m, n>| <= hw (n in dirs), |f_k(t)| <= r (k = 1,2)} or None if degenerate."""
    slabs = [(n, m[0] * n[0] + m[1] * n[1] - hw, m[0] * n[0] + m[1] * n[1] + hw) for n in dirs]
    slabs += [((ca, sa), -r, r), ((-sa, ca), -r, r)]
    K = poly_from_slabs(slabs)
    if len(K) < 3:
        return None
    return (sum(v[0] for v in K) / len(K), sum(v[1] for v in K) / len(K))



def check_rule(m, c, s, slabs, p, rng, nsim=60, skip_validity=False):
    W = windows(c, s)
    for (n, lo, hi) in slabs:
        X = (hi - lo) / 2
        pl, sup = W[n]
        assert pl <= X < sup, ('window not admissible', n, X, pl, sup)
    E = poly_from_slabs(slabs)
    assert len(E) >= 3
    assert all(lo <= m[0] * n[0] + m[1] * n[1] <= hi for (n, lo, hi) in slabs), 'm not in E'
    if not skip_validity:
        assert all(in_open_Q(v, c, s) for v in E), 'E not inside int Q'
    # probe lines and thresholds: hypothesis set for centres c' is {c' : p - c' in E}
    lines = []
    for (n, lo, hi) in slabs:
        X = (hi - lo) / 2
        mid = (lo + hi) / 2
        tline = p[0] * n[0] + p[1] * n[1] - mid          # probe line <v,n> = tline
        lines.append((n, tline, threshold_u(c, s, n, X)))
    # simulation: exact chords of c' + Q_theta on the probe lines
    cands = [(p[0] - v[0], p[1] - v[1]) for v in E]
    xs = [p[0] - v[0] for v in E]
    ys = [p[1] - v[1] for v in E]
    for _ in range(nsim):
        cands.append((F(rng.randint(-1000, 1000), 10000) + min(xs) + (max(xs) - min(xs)) * F(rng.randint(0, 1000), 1000),
                      F(rng.randint(-1000, 1000), 10000) + min(ys) + (max(ys) - min(ys)) * F(rng.randint(0, 1000), 1000)))
    hits = 0
    for cp in cands:
        sq = [(cp[0] + c * u - s * v, cp[1] + s * u + c * v) for (u, v) in ((HALF, HALF), (-HALF, HALF), (-HALF, -HALF), (HALF, -HALF))]
        ok = True
        for (n, tl, hu) in lines:
            ch = chord_u(sq, n, tl)
            if ch < hu:
                ok = False
                break
        if ok:
            hits += 1
            assert in_open_Q((p[0] - cp[0], p[1] - cp[1]), c, s), 'RULE INVALID'
    assert hits >= len(E), 'vertices of the hypothesis set must satisfy the hypothesis'
    return hits


def chord_u(P, n, t):
    d = (-n[1], n[0])
    us = []
    for k in range(len(P)):
        A, B = P[k], P[(k + 1) % len(P)]
        ga = A[0] * n[0] + A[1] * n[1]
        gb = B[0] * n[0] + B[1] * n[1]
        ua = A[0] * d[0] + A[1] * d[1]
        ub = B[0] * d[0] + B[1] * d[1]
        if ga == t:
            us.append(ua)
        if (ga - t) * (gb - t) < 0:
            us.append(ua + (t - ga) / (gb - ga) * (ub - ua))
    return (max(us) - min(us)) if us else F(-1)


def half_angle(t):
    return (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)


TILTS = {
    'theta_B = 2atan(37/79)': (F(2436, 3805), F(2923, 3805)),
    'theta_C = 2atan(43/130)': (F(15051, 18749), F(11180, 18749)),
    'theta_B# = 2atan(38167/81487)': half_angle(F(38167, 81487)),
    'theta_C# = 2atan(31041/93794)': half_angle(F(31041, 93794)),
}


def extra_tilts():
    """tilts of the tight witness (if present) are added by the caller"""
    return {}


def partBC(ntests=400, seed=20260923, tilts=None):
    rng = random.Random(seed)
    tilts = dict(TILTS if tilts is None else tilts)
    stats = {}
    for name, (c0, s0) in tilts.items():
        for (c, s) in ((c0, s0), (c0, -s0), (-s0, c0), (s0, c0), (-c0, s0)):
            assert c * c + s * s == 1
            cnt = {}
            for _ in range(ntests):
                # random rational point of int Q_theta, biased towards the tips
                u = F(rng.randint(-10 ** 6 + 1, 10 ** 6 - 1), 2 * 10 ** 6)
                v = F(rng.randint(-10 ** 6 + 1, 10 ** 6 - 1), 2 * 10 ** 6)
                if rng.random() < 0.6:
                    u = (1 if u > 0 else -1) * (HALF - (HALF - abs(u)) / 20)
                    v = (1 if v > 0 else -1) * (HALF - (HALF - abs(v)) / 20)
                m = (c * u - s * v, s * u + c * v)
                assert in_open_Q(m, c, s)
                kind, slabs = build_rule(m, c, s)
                p = (F(rng.randint(0, 4000), 1000), F(rng.randint(0, 4000), 1000))
                p = (p[0] + m[0], p[1] + m[1])         # centre c_i = p - m
                check_rule(m, c, s, slabs, p, rng, nsim=8)
                cnt[kind] = cnt.get(kind, 0) + 1
            stats[(name, str(c), str(s))] = cnt
    for k, v in stats.items():
        print('Part B/C:', k[0], ' (cos, sin) = (%s, %s)' % (k[1], k[2]), v)
    print('Part B/C: every constructed rule admissible, E inside int Q, simulated probe chords never certify a point outside the square')



def negative_control():
    """Part C must reject an invalid rule: the plateau box centred at a tip point (outside Z)."""
    rng = random.Random(7)
    c, s = TILTS['theta_C = 2atan(43/130)']
    k, mir, ca, sa = canon(c, s)
    pa = (ca - sa) / 2
    rho = (ca + sa) / 2 - (ca - sa) * ca * sa
    m = (pa / 2, rho + (ca + sa - 2 * rho) / 4)        # canonical frame (theta_C has k = 0, no mirror)
    assert (k, mir) == (0, False) and in_open_Q(m, c, s)
    box = [((1, 0), m[0] - pa, m[0] + pa), ((0, 1), m[1] - pa, m[1] + pa)]
    try:
        check_rule(m, c, s, box, (F(2) + m[0], F(2) + m[1]), rng, nsim=50, skip_validity=True)
    except AssertionError as e:
        assert 'RULE INVALID' in str(e)
        print('negative control: plateau box at a tip point is rejected by the probe-line simulation (as it must)')
        return
    raise AssertionError('negative control failed')

if __name__ == '__main__':
    import sys
    partA()
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    partBC(n)
    negative_control()
    print('RULES: ALL CHECKS PASSED')
