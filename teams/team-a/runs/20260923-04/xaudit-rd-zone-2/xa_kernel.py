"""xa_kernel.py -- independent exact kernel of the auditor xaudit-rd-zone-2 (Team A, run 20260923-04).

Written from the definitions (RD_ZONE2.md Sections 1, 4); NOTHING is imported from the producer's code.
All certificate arithmetic is fractions.Fraction / int.  Floats appear only in the *_f helpers, which are
used for split guidance and are never evidence.

Contents
  constants V, S, D, H, O (exact)
  pi bracket from Euler's formula pi = 4 (atan 1/2 + atan 1/3) (alternating series brackets)
  atan bracket for rational 0 <= x <= 1/2, half-angle parametrisation of tilts:
      a tilt t in [0, 45] deg is written t = 2 atan(u), u in [0, tan(22.5 deg)];
      cos t = (1-u^2)/(1+u^2), sin t = 2u/(1+u^2) exactly for rational u.
  rigorous rational u-enclosures of tilt bin endpoints (u_below(deg), u_above(deg))
  weight loader (D4 orbit values -> 12x12 matrix, exact normalisation to mean 1)
  band integral I_W(P) of a rational convex polygon P by GREEN'S THEOREM:
      I_W(P) = oint_{dP} Phi(x, y) dy  (counter-clockwise),  d Phi / dx = W,
      with Phi(x, y) = C_b(x) / H^2 on sub-row b of a band row (0 off the band rows), C_b the exact
      x-antiderivative of the row profile, and the edge integral done in closed form with the second
      antiderivative E_b (piecewise quadratic):  on a piece of an edge inside one sub-row,
      int C_b(x(y)) dy = (dy/dx) (E_b(x1) - E_b(x0))   (or dy * C_b(x0) for a vertical piece).
  brute-force exact reference (sub-cell clipping + shoelace) for validation only.
"""
from fractions import Fraction as Fr
import math, json, hashlib

V = Fr(11689, 2500)
S = Fr(3937, 4000)
D = V - 4 * S
H = S - D
O = D + H / 2
assert D == Fr(3693, 5000) and H == Fr(4913, 20000) and O == Fr(34457, 40000)

# ------------------------------------------------------------------ pi and atan brackets
def atan_bracket(x, prec=10 ** 45):
    """(lo, hi) with lo <= atan(x) <= hi for rational 0 <= x <= 1/2.  Alternating series with
    strictly decreasing terms: consecutive partial sums bracket the value.  Rounded outward to 1/prec."""
    x = Fr(x)
    assert 0 <= x <= Fr(1, 2)
    if x == 0:
        return Fr(0), Fr(0)
    s_prev = Fr(0); s = Fr(0); k = 0; x2 = x * x; term = x
    while True:
        s_prev = s
        s = s + (term if k % 2 == 0 else -term) / (2 * k + 1)
        k += 1
        term = term * x2
        if term / (2 * k + 1) < Fr(1, prec * 10) and k >= 2:
            break
    lo, hi = min(s, s_prev), max(s, s_prev)
    # the true value lies between s and the next partial sum s +- term/(2k+1); both brackets are valid:
    nxt = s + (term if k % 2 == 0 else -term) / (2 * k + 1)
    lo, hi = min(s, nxt), max(s, nxt)
    return Fr(math.floor(lo * prec), prec), Fr(math.ceil(hi * prec), prec)

_a2 = atan_bracket(Fr(1, 2)); _a3 = atan_bracket(Fr(1, 3))
PI_LO = 4 * (_a2[0] + _a3[0])
PI_HI = 4 * (_a2[1] + _a3[1])
assert Fr(3141592653589793238462, 10 ** 21) < PI_LO < PI_HI < Fr(3141592653589793238463, 10 ** 21)

def deg_rad_bracket(deg):
    deg = Fr(deg)
    assert deg >= 0
    return deg * PI_LO / 180, deg * PI_HI / 180

def u_below(deg):
    """rational u >= 0 with 2 atan(u) <= deg degrees (rigorous), close to tan(deg/2)."""
    deg = Fr(deg)
    if deg == 0:
        return Fr(0)
    target = deg_rad_bracket(deg)[0]            # <= true angle
    guess = math.tan(float(deg) * math.pi / 360.0)
    for eps in (1e-14, 1e-12, 1e-10, 1e-8):
        u = Fr(math.floor(guess * (1 - eps) * 10 ** 18), 10 ** 18)
        if 2 * atan_bracket(u)[1] <= target:
            return u
    raise RuntimeError('u_below failed')

def u_above(deg):
    """rational u with 2 atan(u) >= deg degrees (rigorous), close to tan(deg/2)."""
    deg = Fr(deg)
    target = deg_rad_bracket(deg)[1]            # >= true angle
    guess = math.tan(float(deg) * math.pi / 360.0)
    for eps in (1e-14, 1e-12, 1e-10, 1e-8):
        u = Fr(math.ceil(guess * (1 + eps) * 10 ** 18) + 1, 10 ** 18)
        if 2 * atan_bracket(u)[0] >= target:
            return u
    raise RuntimeError('u_above failed')

def rot_u(u):
    """exact (cos, sin) of 2 atan(u)."""
    u = Fr(u); q = 1 + u * u
    return (1 - u * u) / q, 2 * u / q

def tan2(u):
    """tan(2 atan u) = 2u/(1-u^2), |u| < 1."""
    return 2 * u / (1 - u * u)

def simplest_in(lo, hi):
    """the rational with the smallest denominator in the closed interval [lo, hi] (0 <= lo <= hi),
    Stern-Brocot / continued-fraction descent.  Exact."""
    lo = Fr(lo); hi = Fr(hi)
    assert 0 <= lo <= hi
    fl = math.floor(lo)
    if Fr(fl) == lo:
        return lo
    if fl + 1 <= hi:
        return Fr(fl + 1)
    # lo, hi in (fl, fl+1): recurse on reciprocals of fractional parts
    r = simplest_in(1 / (hi - fl), 1 / (lo - fl))
    return fl + 1 / r

# ------------------------------------------------------------------ weights
def load_weight(fn):
    J = json.load(open(fn))
    m = J['m']
    orb = {}
    for k, v in zip(J['keys'], J['orbit_values']):
        orb[(k[0], k[1])] = Fr(v)
    def canon(a, b):
        a2 = min(a, m - 1 - a); b2 = min(b, m - 1 - b)
        return (min(a2, b2), max(a2, b2))
    X = [[orb[canon(a, b)] for b in range(m)] for a in range(m)]   # X[a][b]: a = x index, b = y index
    tot = sum(sum(r) for r in X)
    X = [[v * m * m / tot for v in r] for r in X]
    assert all(v >= 0 for r in X for v in r) and sum(sum(r) for r in X) == m * m
    for a in range(m):
        for b in range(m):
            assert X[a][b] == X[b][a] == X[m - 1 - a][b] == X[a][m - 1 - b]
    return X, hashlib.sha256(open(fn, 'rb').read()).hexdigest()

class Band:
    """exact data for the Green's-theorem integral of one weight."""
    def __init__(self, X):
        self.X = X
        m = self.m = len(X)
        g = self.g = H / m
        self.gf = float(g)
        # row profiles: for sub-row b, the x-profile is X[a][b], a = 0..m-1
        self.pre = []    # pre[b][A] = sum_{a < A} X[a][b] g        (A = 0..m)
        self.qq = []     # qq[b][A] = int_0^{A g} p_b                (A = 0..m)
        self.R = []      # R[b] = pre[b][m]
        self.Q = []      # Q[b] = int_0^S p_b = qq[b][m] + (S - H) R[b]
        for b in range(m):
            pre = [Fr(0)]; qq = [Fr(0)]
            for a in range(m):
                pre.append(pre[-1] + X[a][b] * g)
                qq.append(qq[-1] + pre[a] * g + X[a][b] * g * g / 2)
            self.pre.append(pre); self.qq.append(qq)
            self.R.append(pre[m]); self.Q.append(qq[m] + (S - H) * pre[m])
        self.Xf = [[float(v) for v in r] for r in X]
        self.pref = [[float(v) for v in r] for r in self.pre]
        self.qqf = [[float(v) for v in r] for r in self.qq]
        self.Rf = [float(v) for v in self.R]; self.Qf = [float(v) for v in self.Q]

    # ---- exact antiderivatives (x_ref = D)
    def C(self, b, x):
        """C_b(x) = int_D^x W_row_b (unnormalised: W = X/H^2)."""
        i = math.floor((x - D) / S)
        xi = x - D - i * S
        if xi >= H:
            p = self.R[b]
        else:
            A = math.floor(xi / self.g)
            if A >= self.m: A = self.m - 1
            p = self.pre[b][A] + self.X[A][b] * (xi - A * self.g)
        return i * self.R[b] + p

    def E(self, b, x):
        """E_b(x) = int_D^x C_b."""
        i = math.floor((x - D) / S)
        xi = x - D - i * S
        R = self.R[b]
        base = R * S * Fr(i * (i - 1), 2) + i * self.Q[b]
        if xi >= H:
            q = self.qq[b][self.m] + R * (xi - H)
        else:
            A = math.floor(xi / self.g)
            if A >= self.m: A = self.m - 1
            e = xi - A * self.g
            q = self.qq[b][A] + self.pre[b][A] * e + self.X[A][b] * e * e / 2
        return base + i * R * xi + q

    def edge(self, P, Qp):
        """exact int over the directed segment P -> Q of C_{b(y)}(x) dy."""
        (px, py), (qx, qy) = P, Qp
        if py == qy:
            return Fr(0)
        sign = 1
        if qy < py:
            (px, py), (qx, qy) = (qx, qy), (px, py); sign = -1
        dxdy = (qx - px) / (qy - py)
        tot = Fr(0)
        j0 = math.floor((py - D) / S); j1 = math.floor((qy - D) / S)
        g = self.g; m = self.m
        for j in range(j0, j1 + 1):
            by = D + j * S
            ylo = max(py, by); yhi = min(qy, by + H)
            if ylo >= yhi:
                continue
            b0 = math.floor((ylo - by) / g); b1 = math.floor((yhi - by) / g)
            if b1 >= m: b1 = m - 1
            for b in range(b0, b1 + 1):
                y0 = max(ylo, by + b * g); y1 = min(yhi, by + (b + 1) * g)
                if y0 >= y1:
                    continue
                x0 = px + (y0 - py) * dxdy; x1 = px + (y1 - py) * dxdy
                if x1 == x0:
                    tot += (y1 - y0) * self.C(b, x0)
                else:
                    tot += (y1 - y0) / (x1 - x0) * (self.E(b, x1) - self.E(b, x0))
        return sign * tot

    def integral(self, poly):
        """exact I_W(poly) for a convex polygon given COUNTER-CLOCKWISE."""
        n = len(poly)
        tot = Fr(0)
        for k in range(n):
            tot += self.edge(poly[k], poly[(k + 1) % n])
        return tot / (H * H)

    # ---- float twins (guidance only)
    def Cf(self, b, x):
        d, s, h, g = 0.7386, 0.98425, 0.24565, self.gf
        i = math.floor((x - d) / s); xi = x - d - i * s
        if xi >= h: p = self.Rf[b]
        else:
            A = min(int(xi / g), self.m - 1); p = self.pref[b][A] + self.Xf[A][b] * (xi - A * g)
        return i * self.Rf[b] + p

    def Ef(self, b, x):
        d, s, h, g = 0.7386, 0.98425, 0.24565, self.gf
        i = math.floor((x - d) / s); xi = x - d - i * s
        R = self.Rf[b]
        base = R * s * (i * (i - 1) / 2) + i * self.Qf[b]
        if xi >= h: q = self.qqf[b][self.m] + R * (xi - h)
        else:
            A = min(int(xi / g), self.m - 1); e = xi - A * g
            q = self.qqf[b][A] + self.pref[b][A] * e + self.Xf[A][b] * e * e / 2
        return base + i * R * xi + q

    def edgef(self, P, Qp):
        (px, py), (qx, qy) = P, Qp
        if py == qy: return 0.0
        sign = 1.0
        if qy < py:
            (px, py), (qx, qy) = (qx, qy), (px, py); sign = -1.0
        dxdy = (qx - px) / (qy - py)
        d, s, h, g, m = 0.7386, 0.98425, 0.24565, self.gf, self.m
        tot = 0.0
        for j in range(math.floor((py - d) / s), math.floor((qy - d) / s) + 1):
            by = d + j * s
            ylo = max(py, by); yhi = min(qy, by + h)
            if ylo >= yhi: continue
            b0 = int((ylo - by) / g); b1 = min(int((yhi - by) / g), m - 1)
            for b in range(b0, b1 + 1):
                y0 = max(ylo, by + b * g); y1 = min(yhi, by + (b + 1) * g)
                if y0 >= y1: continue
                x0 = px + (y0 - py) * dxdy; x1 = px + (y1 - py) * dxdy
                if abs(x1 - x0) < 1e-15: tot += (y1 - y0) * self.Cf(b, x0)
                else: tot += (y1 - y0) / (x1 - x0) * (self.Ef(b, x1) - self.Ef(b, x0))
        return sign * tot

    def integralf(self, poly):
        n = len(poly)
        return sum(self.edgef(poly[k], poly[(k + 1) % n]) for k in range(n)) / (0.24565 ** 2)

def square_ccw(cx, cy, c, sn, a):
    """closed square cx,cy + {x n1 + y n2 : |x|,|y| <= a}, n1 = (c,sn), n2 = (-sn,c); CCW order."""
    return [(cx + a * c - a * sn, cy + a * sn + a * c),
            (cx - a * c - a * sn, cy - a * sn + a * c),
            (cx - a * c + a * sn, cy - a * sn - a * c),
            (cx + a * c + a * sn, cy + a * sn - a * c)]

# ------------------------------------------------------------------ brute-force reference (validation)
def _clip(poly, axis, val, keep_ge):
    out = []
    n = len(poly)
    for i in range(n):
        P = poly[i]; Q = poly[(i + 1) % n]
        pin = P[axis] >= val if keep_ge else P[axis] <= val
        qin = Q[axis] >= val if keep_ge else Q[axis] <= val
        if pin: out.append(P)
        if pin != qin:
            t = (val - P[axis]) / (Q[axis] - P[axis])
            out.append((P[0] + t * (Q[0] - P[0]), P[1] + t * (Q[1] - P[1])))
    return out

def _area(poly):
    if len(poly) < 3: return Fr(0)
    s = 0
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % len(poly)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2

def brute_integral(poly, X):
    m = len(X); g = H / m
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    tot = Fr(0)
    for i in range(math.floor((min(xs) - D) / S) - 1, math.floor((max(xs) - D) / S) + 2):
        for j in range(math.floor((min(ys) - D) / S) - 1, math.floor((max(ys) - D) / S) + 2):
            for a in range(m):
                x0 = D + i * S + a * g
                Pa = _clip(_clip(poly, 0, x0, True), 0, x0 + g, False)
                if len(Pa) < 3: continue
                for b in range(m):
                    y0 = D + j * S + b * g
                    Pab = _clip(_clip(Pa, 1, y0, True), 1, y0 + g, False)
                    tot += X[a][b] * _area(Pab)
    return tot / (H * H)
