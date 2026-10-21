"""sc1-audit: OWN exact (fractions.Fraction) machinery for re-verifying SC1 leaves.

Written from scratch for this audit; imports nothing from the producer (family-B) or the old
auditor (xaudit-family-B).  No float enters any decision.

Mathematical content (proved in REPORT.md, section "Leaf semantics"):

For an angle box u_j in [a_j, b_j] (u = tan(theta/2), theta increasing in u) and a cell (k, r):
  * w_min, w_max: exact extremes of w(theta)=|cos|+|sin| over the box (endpoint values, 1 if the box
    contains theta=0, sqrt2 if it contains +-pi/4; +-pi/4 detected exactly by (1 +- u)^2 vs 2).
  * f_min = f(w_max) (or a rational lower bound of sqrt2 - gamma), f_max = f(w_min); f decreasing on [1,sqrt2].
  * delta_j >= |n(theta) - n(theta_c)| for every theta in the box: exact chord to the farther endpoint
    frame, then a rational upper square root (chord length is increasing in |theta - theta_c|).
  * rho_j = 1 / max_endpoints w(theta_e - theta_c): then rho_j Q_{theta_c} subset Q_theta for all theta
    in the box (w increasing in |phi| on [0, pi/4]).
  * Wmin = exact minimum of W(theta1 - theta2) over the difference interval (1 if it contains a multiple
    of pi/2, detected exactly by signs of sin/cos at rational-frame endpoints; else endpoint minimum,
    W is concave on every [m pi/2, (m+1) pi/2]).
  * Outer centre region R_out(j) = closed box  [max(w_min/2, ks+f_min/2), min(V-w_min/2,(k+1)s+d-f_min/2)] x (same, r)
    minus the 24 open octagons  rect (+) int(rho_j Q_{theta_c})  minus (interior cells) the four open
    Lemma-2 quadrants written with w_min.  Represented EXACTLY as a finite union of closed convex polygons
    (piece decomposition:  P \\ O = U_i  P n {n_i.z >= b_i} n {n_l.z <= b_l, l < i}).
  * Leaf excluded iff for all 8 branches (n in {u1c,v1c,u2c,v2c}, sign):
        max_{R1} sg n.z1 + max_{R2} (-sg n).z2 + delta_(owner of n) * Dg  <  1/2 + Wmin/2,
    Dg >= max |z1 - z2| over the two regions (rational upper square root).
"""
from fractions import Fraction as Fr
from math import isqrt

V = Fr(11689, 2500)
s = Fr(3937, 4000)
d = V - 4 * s
gam = V - 4
D = s + d
h = s - d
UMAX = Fr(41422, 100000)
assert d == Fr(3693, 5000) and gam == Fr(1689, 2500) and D == Fr(34457, 20000)

C = [(k * s + d, (k + 1) * s) for k in range(4)]          # open bands C_k
B = [(i + gam, Fr(i + 1)) for i in range(4)]              # open windows B_i

# rational bracket of sqrt2 (much tighter than the producer's 1e-8 bracket; any valid bracket is fine)
_N = 10 ** 30
SQ2_LO = Fr(isqrt(2 * _N * _N), _N)
SQ2_HI = SQ2_LO + Fr(1, _N)
assert SQ2_LO ** 2 < 2 < SQ2_HI ** 2


def sqrt_up(q):
    """rational upper bound of sqrt(q) for rational q >= 0 (exact integer square root, rounded up)."""
    q = Fr(q)
    assert q >= 0
    p, m = q.numerator, q.denominator
    # sqrt(p/m) = sqrt(p*m)/m <= ceil(sqrt(p*m))/m ; refine denominator for tightness
    scale = 10 ** 20
    num = p * m * scale * scale
    r = isqrt(num)
    if r * r < num:
        r += 1
    out = Fr(r, m * scale)
    assert out >= 0 and out * out >= q
    return out


def frame(u):
    u = Fr(u)
    den = 1 + u * u
    return ((1 - u * u) / den, 2 * u / den)


def wfun(cs):
    return abs(cs[0]) + abs(cs[1])


def ffun(w):
    return w - gam * (w * w - 1)


def contains_pi4(a, b):
    """does [theta(a), theta(b)] contain +pi/4 or -pi/4?  theta(u)=pi/4 iff u = sqrt2-1."""
    # +pi/4: a <= sqrt2-1 <= b  <=>  (a+1)^2 <= 2 <= (b+1)^2   (a+1 > 0 since |a| < 1)
    plus = (a + 1) ** 2 <= 2 <= (b + 1) ** 2
    # -pi/4: a <= 1-sqrt2 <= b  <=>  (1-a)^2 >= 2 >= (1-b)^2
    minus = (1 - a) ** 2 >= 2 >= (1 - b) ** 2
    return plus or minus


def angle_data(a, b):
    """exact data for one angle box [a,b] in u."""
    a = Fr(a); b = Fr(b)
    assert -UMAX <= a < b <= UMAX
    fa, fb = frame(a), frame(b)
    uc = (a + b) / 2
    fc = frame(uc)
    # w extremes
    if a <= 0 <= b:
        wmin = Fr(1)
    else:
        wmin = min(wfun(fa), wfun(fb))
    if contains_pi4(a, b):
        wmax = None                      # = sqrt2 exactly
        fmin = SQ2_LO - gam              # f(sqrt2) = sqrt2 - gamma > SQ2_LO - gamma
    else:
        wmax = max(wfun(fa), wfun(fb))
        fmin = ffun(wmax)
    fmax = ffun(wmin)
    # deviation of the frame from the centre frame, at both endpoints (exact rationals)
    dev = []
    for fe in (fa, fb):
        cosd = fe[0] * fc[0] + fe[1] * fc[1]            # cos(theta_e - theta_c)
        sind = fe[1] * fc[0] - fe[0] * fc[1]            # sin(theta_e - theta_c)
        dev.append((cosd, sind))
    # |n(theta_e) - n_c|^2 = 2 - 2 cos(theta_e - theta_c)
    chord2 = max(2 - 2 * cd for (cd, sd) in dev)
    delta = sqrt_up(chord2)
    wdev = max(abs(cd) + abs(sd) for (cd, sd) in dev)   # w(theta_e - theta_c) >= 1
    rho = 1 / wdev
    return {'a': a, 'b': b, 'fa': fa, 'fb': fb, 'fc': fc, 'wmin': wmin, 'wmax': wmax,
            'fmin': fmin, 'fmax': fmax, 'delta': delta, 'rho': rho}


def wmin_difference(A1, A2):
    """exact min of W(x)=|cos x|+|sin x| over x in [theta1(a1)-theta2(b2), theta1(b1)-theta2(a2)]."""
    def diff(f1, f2):   # cos, sin of (t1 - t2)
        return (f1[0] * f2[0] + f1[1] * f2[1], f1[1] * f2[0] - f1[0] * f2[1])
    lo = diff(A1['fa'], A2['fb'])
    hi = diff(A1['fb'], A2['fa'])
    # |x| < pi/2 + 0.002 < pi on the whole range, so sign(sin x) = sign(x).
    contains0 = lo[1] <= 0 <= hi[1]
    contains_p = hi[1] > 0 and hi[0] <= 0            # hi >= pi/2
    contains_m = lo[1] < 0 and lo[0] <= 0            # lo <= -pi/2
    if contains0 or contains_p or contains_m:
        return Fr(1)
    return min(abs(lo[0]) + abs(lo[1]), abs(hi[0]) + abs(hi[1]))


# ---------------- exact convex-polygon pieces ----------------
def clip(poly, n, b, keep_ge):
    """intersection of convex polygon (vertex list, possibly degenerate) with closed half-plane
    n.z <= b (keep_ge False) or n.z >= b (keep_ge True).  Sutherland-Hodgman, exact."""
    if not poly:
        return []
    def val(p):
        v = n[0] * p[0] + n[1] * p[1] - b
        return -v if keep_ge else v          # inside iff val <= 0
    out = []
    m = len(poly)
    for i in range(m):
        P = poly[i]; Q = poly[(i + 1) % m]
        vp, vq = val(P), val(Q)
        if vp <= 0:
            out.append(P)
        if (vp < 0 < vq) or (vq < 0 < vp):
            t = vp / (vp - vq)
            out.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    # remove consecutive duplicates
    res = []
    for p in out:
        if not res or res[-1] != p:
            res.append(p)
    if len(res) > 1 and res[0] == res[-1]:
        res.pop()
    return res


def subtract_open(pieces, hps):
    """pieces minus the open convex set  {z : n_i.z < b_i for all i}.  Exact; union preserved."""
    out = []
    for P in pieces:
        # quick disjointness: some half-plane has all vertices with n.z >= b  => P n O empty
        disjoint = False
        for (n, b) in hps:
            if all(n[0] * p[0] + n[1] * p[1] >= b for p in P):
                disjoint = True
                break
        if disjoint:
            out.append(P)
            continue
        for i, (n, b) in enumerate(hps):
            Q = clip(P, n, b, True)
            for l in range(i):
                if not Q:
                    break
                Q = clip(Q, hps[l][0], hps[l][1], False)
            if Q:
                out.append(Q)
    return out


def rects(k, r):
    out = []
    for kk in range(4):
        if kk != k:
            for i in range(4):
                out.append((C[kk][0], C[kk][1], B[i][0], B[i][1]))     # C_kk x B_i (Lemma 1)
    for l in range(4):
        if l != r:
            for i in range(4):
                out.append((B[i][0], B[i][1], C[l][0], C[l][1]))       # B_i x C_l (cor:pin rows)
    assert len(out) == 24
    return out


def octagon(rect, fc, rho):
    """open octagon rect (+) int(rho Q_{theta_c}) as 8 strict half-planes n.z < b."""
    x1, x2, y1, y2 = rect
    uc = fc; vc = (-fc[1], fc[0])
    hps = []
    for n in ((Fr(1), Fr(0)), (Fr(-1), Fr(0)), (Fr(0), Fr(1)), (Fr(0), Fr(-1)),
              uc, (-uc[0], -uc[1]), vc, (-vc[0], -vc[1])):
        hr = max(n[0] * x1, n[0] * x2) + max(n[1] * y1, n[1] * y2)
        hq = rho * (abs(n[0] * uc[0] + n[1] * uc[1]) + abs(n[0] * vc[0] + n[1] * vc[1])) / 2
        hps.append((n, hr + hq))
    return hps


def region(k, r, A, use_quadrants=True, use_rects=True):
    """exact outer centre region as a list of closed convex polygons (empty list = empty region)."""
    wmin, fmin = A['wmin'], A['fmin']
    x0 = max(wmin / 2, k * s + fmin / 2); x1 = min(V - wmin / 2, (k + 1) * s + d - fmin / 2)
    y0 = max(wmin / 2, r * s + fmin / 2); y1 = min(V - wmin / 2, (r + 1) * s + d - fmin / 2)
    if x0 > x1 or y0 > y1:
        return []
    box = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    res = []
    for p in box:
        if not res or res[-1] != p:
            res.append(p)
    if len(res) > 1 and res[0] == res[-1]:
        res.pop()
    pieces = [res]
    one, zero = Fr(1), Fr(0)
    if use_quadrants and k in (1, 2) and r in (1, 2):
        xl = k * s + wmin / 2; xr = (k + 1) * s + d - wmin / 2
        yb = r * s + wmin / 2; yt = (r + 1) * s + d - wmin / 2
        quads = [
            [((-one, zero), -xr), ((zero, -one), -yt)],   # x > xr and y > yt
            [((one, zero), xl), ((zero, one), yb)],       # x < xl and y < yb
            [((one, zero), xl), ((zero, -one), -yt)],     # x < xl and y > yt
            [((-one, zero), -xr), ((zero, one), yb)],     # x > xr and y < yb
        ]
        for q in quads:
            pieces = subtract_open(pieces, q)
            if not pieces:
                return []
    if use_rects:
        for rc in rects(k, r):
            # skip rectangles whose octagon cannot meet the box (exact bounding-box test; skipping is always safe)
            ext = A['rho'] * wfun(A['fc']) / 2          # half-extent of rho Q_c in x and y
            if rc[1] + ext <= x0 or rc[0] - ext >= x1 or rc[3] + ext <= y0 or rc[2] - ext >= y1:
                continue
            pieces = subtract_open(pieces, octagon(rc, A['fc'], A['rho']))
            if not pieces:
                return []
    return pieces


def support(pieces, n):
    return max(n[0] * p[0] + n[1] * p[1] for P in pieces for p in P)


def bbox(pieces):
    xs = [p[0] for P in pieces for p in P]; ys = [p[1] for P in pieces for p in P]
    return min(xs), max(xs), min(ys), max(ys)


def leaf_test(k, r, a1, b1, a2, b2, use_quadrants=True, use_rects=True):
    """returns (status, margin) with status in {'F<=D','EMPTY','OK','FAIL'}; margin exact Fraction (min over
    branches of RHS - LHS) for OK/FAIL."""
    A1 = angle_data(a1, b1); A2 = angle_data(a2, b2)
    if A1['fmax'] + A2['fmax'] <= D:
        return 'F<=D', None
    R1 = region(k, r, A1, use_quadrants, use_rects)
    if not R1:
        return 'EMPTY', None
    R2 = region(k, r, A2, use_quadrants, use_rects)
    if not R2:
        return 'EMPTY', None
    X1a, X1b, Y1a, Y1b = bbox(R1); X2a, X2b, Y2a, Y2b = bbox(R2)
    dx = max(X1b - X2a, X2b - X1a); dy = max(Y1b - Y2a, Y2b - Y1a)
    Dg = sqrt_up(dx * dx + dy * dy)
    Wmin = wmin_difference(A1, A2)
    rhs = Fr(1, 2) + Wmin / 2
    u1 = A1['fc']; v1 = (-u1[1], u1[0]); u2 = A2['fc']; v2 = (-u2[1], u2[0])
    worst = None
    for n, dl in ((u1, A1['delta']), (v1, A1['delta']), (u2, A2['delta']), (v2, A2['delta'])):
        for sg in (1, -1):
            nn = (sg * n[0], sg * n[1])
            lhs = support(R1, nn) + support(R2, (-nn[0], -nn[1])) + dl * Dg
            m = rhs - lhs
            if worst is None or m < worst:
                worst = m
    return ('OK' if worst > 0 else 'FAIL'), worst


# ---------------- producer-parameter emulation (own code; used ONLY to cross-validate the region
# computation against the producer's recorded float margins, never as evidence) ----------------
_Q2 = Fr(141421356, 100000000); _Q2U = Fr(141421357, 100000000); _U45 = Fr(41421, 100000)


def angle_data_producer_params(a, b):
    """producer's formulas re-implemented here: eps via atan x <= x, rho = 1/(1+eps), q2 brackets, U45 test."""
    a = Fr(a); b = Fr(b)
    uc = (a + b) / 2
    eps = max(2 * (b - uc) / (1 + b * uc), 2 * (uc - a) / (1 + uc * a))
    fa, fb = frame(a), frame(b)
    wmin = Fr(1) if a <= 0 <= b else min(wfun(fa), wfun(fb))
    if max(abs(a), abs(b)) >= _U45:
        wmax = _Q2U; fmin = _Q2 - gam
    else:
        wmax = max(wfun(fa), wfun(fb)); fmin = ffun(wmax)
    return {'a': a, 'b': b, 'fa': fa, 'fb': fb, 'fc': frame(uc), 'wmin': wmin, 'wmax': wmax, 'fmin': fmin,
            'fmax': ffun(wmin), 'delta': eps, 'rho': 1 / (1 + eps), 'eps': eps}


def leaf_test_producer_params(k, r, a1, b1, a2, b2):
    A1 = angle_data_producer_params(a1, b1); A2 = angle_data_producer_params(a2, b2)
    if A1['fmax'] + A2['fmax'] <= D:
        return 'F<=D', None
    R1 = region(k, r, A1); R2 = region(k, r, A2)
    if not R1 or not R2:
        return 'EMPTY', None
    # producer bounds |z1-z2| by the outer BOXES (not the pieces): reproduce that here
    def obox(A):
        wmin, fmin = A['wmin'], A['fmin']
        return (max(wmin / 2, k * s + fmin / 2), min(V - wmin / 2, (k + 1) * s + d - fmin / 2),
                max(wmin / 2, r * s + fmin / 2), min(V - wmin / 2, (r + 1) * s + d - fmin / 2))
    X1a, X1b, Y1a, Y1b = obox(A1); X2a, X2b, Y2a, Y2b = obox(A2)
    dx = max(X1b - X2a, X2b - X1a, 0); dy = max(Y1b - Y2a, Y2b - Y1a, 0)
    Dg = sqrt_up(dx * dx + dy * dy)
    c1, s1 = A1['fc']; c2, s2 = A2['fc']
    Wc = abs(c1 * c2 + s1 * s2) + abs(s1 * c2 - c1 * s2)
    rhs = Fr(1, 2) + Wc / 2 - Fr(3, 4) * (A1['eps'] + A2['eps'])
    u1 = A1['fc']; v1 = (-u1[1], u1[0]); u2 = A2['fc']; v2 = (-u2[1], u2[0])
    worst = None
    for n, dl in ((u1, A1['eps']), (v1, A1['eps']), (u2, A2['eps']), (v2, A2['eps'])):
        for sg in (1, -1):
            nn = (sg * n[0], sg * n[1])
            m = rhs - (support(R1, nn) + support(R2, (-nn[0], -nn[1])) + dl * Dg)
            if worst is None or m < worst:
                worst = m
    return ('OK' if worst > 0 else 'FAIL'), worst
