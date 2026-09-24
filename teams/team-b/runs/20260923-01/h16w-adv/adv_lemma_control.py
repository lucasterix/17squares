"""Lemma-level soundness control for H16W (Team B adversary h16w-adv, run 20260923-01).

Own code, imports nothing of the producer.  On ACTUAL exact configurations (rational rotations,
exact containment and separating-axis disjointness) it checks the conclusions of the H16W lemmas
at the certificate's sample resolution (N_S = 16, N_L = 64), in exact rational arithmetic:
  W(i),(iii) on every sample tight line, Lemma A (chord >= 1 inside the window), FL (full lines:
  long chords contain A_1..A_4), V1, forced => n <= 3, V2 (no two compatible forced lines),
  G (no two compatible sample points in D u int Z), Lemma P and G on random sample grids,
  CL (every labelled rectangle R_mu(B) of every MAXIMAL sample catch box lies inside ONE narrow
  square; smaller boxes give sub-rectangles), FLL (every full-line rectangle of every forced
  sample line lies inside ONE narrow square).
A violation on an actual configuration would refute the corresponding lemma (as implemented by
the certificate's witness semantics).  Configurations:
  * ZONLY  (L = V): 15 narrow squares (width <= 21/20) + Z of random orientation, no disk;
  * DONLY  (L = V): 15 narrow squares + a free disk D in the empty cell, no Z;
  * GAP    (L = 4 + g > V): 16 axis squares with one column gap and one row gap of width g,
           D at the crossing, Z = any one of the sixteen squares (g = 3/4 and the cross
           g = 985/1393 of the producer's control C1).
The rules for D alone / Z alone are valid for these configurations because CL, FLL, G, V1, V2
only use the fifteen narrow squares and the disjointness of the object(s) from them.

usage (repository root):  python teams/team-b/runs/20260923-01/h16w-adv/adv_lemma_control.py [NRAND]
expected last line:       ADV H16W LEMMA CONTROL PASS
"""
import random
import sys
from fractions import Fraction as Fr

V = Fr(11689, 2500)
W1 = Fr(21, 20)
MSTAR_LO = Fr(25675, 1000000)          # w(MSTAR_LO) <= 21/20 checked below
HALF = Fr(1, 2)
QU = Fr(1, 4)
NS, NL = 16, 64


class AdvError(Exception):
    pass


def req(c, msg):
    if not c:
        raise AdvError(msg)


def rot(h):
    return (1 - h * h) / (1 + h * h), 2 * h / (1 + h * h)


class Sq:
    def __init__(self, cx, cy, h, name):
        self.cx, self.cy, self.h, self.name = cx, cy, h, name
        self.co, self.si = rot(h)
        req(self.co > 0 and self.co >= abs(self.si), 'orientation representative')
        self.w = self.co + abs(self.si)
        self.ell = 1 + self.w - self.w * self.w

    def loc(self, x, y):
        dx, dy = x - self.cx, y - self.cy
        return dx * self.co + dy * self.si, -dx * self.si + dy * self.co

    def inside_open(self, x, y):
        a, b = self.loc(x, y)
        return abs(a) < HALF and abs(b) < HALF

    def inside_closed(self, x, y):
        a, b = self.loc(x, y)
        return abs(a) <= HALF and abs(b) <= HALF

    def verts(self):
        out = []
        for sa in (-HALF, HALF):
            for sb in (-HALF, HALF):
                out.append((self.cx + sa * self.co - sb * self.si, self.cy + sa * self.si + sb * self.co))
        return out

    def proj(self, n):
        c = self.cx * n[0] + self.cy * n[1]
        r = HALF * (abs(self.co * n[0] + self.si * n[1]) + abs(-self.si * n[0] + self.co * n[1]))
        return c - r, c + r

    def vchord(self, x):
        """open interval {y : (x,y) in int Q} or None"""
        dx = x - self.cx
        lo = (-HALF + dx * self.si) / self.co
        hi = (HALF + dx * self.si) / self.co
        if self.si > 0:
            lo = max(lo, (-HALF - dx * self.co) / self.si)
            hi = min(hi, (HALF - dx * self.co) / self.si)
        elif self.si < 0:
            lo = max(lo, (HALF - dx * self.co) / self.si)
            hi = min(hi, (-HALF - dx * self.co) / self.si)
        elif not abs(dx * self.co) < HALF:
            return None
        if lo < hi:
            return (self.cy + lo, self.cy + hi)
        return None

    def hchord(self, y):
        dy = y - self.cy
        lo = (-HALF - dy * self.si) / self.co
        hi = (HALF - dy * self.si) / self.co
        if self.si > 0:
            lo = max(lo, (dy * self.co - HALF) / self.si)
            hi = min(hi, (dy * self.co + HALF) / self.si)
        elif self.si < 0:
            lo = max(lo, (dy * self.co + HALF) / self.si)
            hi = min(hi, (dy * self.co - HALF) / self.si)
        elif not abs(dy * self.co) < HALF:
            return None
        if lo < hi:
            return (self.cx + lo, self.cx + hi)
        return None

    def chord(self, ori, t):
        return self.vchord(t) if ori == 0 else self.hchord(t)

    def window(self, ori):
        c = self.cx if ori == 0 else self.cy
        return (c - self.ell / 2, c + self.ell / 2)


class Disk:
    def __init__(self, px, py):
        self.px, self.py = px, py

    def inside_open(self, x, y):
        return (x - self.px) ** 2 + (y - self.py) ** 2 < QU

    def chord_sq(self, ori, t):
        """(centre, r^2) of the open chord, r^2 <= 0 means empty"""
        if ori == 0:
            return self.py, QU - (t - self.px) ** 2
        return self.px, QU - (t - self.py) ** 2


def sep(P, Q):
    """interiors disjoint (separating axis among the edge normals)"""
    for S in (P, Q):
        for n in ((S.co, S.si), (-S.si, S.co)):
            a0, a1 = P.proj(n)
            b0, b1 = Q.proj(n)
            if a1 <= b0 or b1 <= a0:
                return True
    return False


def dist2_point_square(Q, x, y):
    a, b = Q.loc(x, y)
    ex = max(abs(a) - HALF, Fr(0))
    ey = max(abs(b) - HALF, Fr(0))
    return ex * ex + ey * ey


def validate(L, narrow, Z, D):
    allsq = narrow + ([Z] if Z is not None else [])
    req(len(narrow) == 15, '15 narrow squares')
    for Q in narrow:
        req(Q.w <= W1, 'narrow width')
    for Q in allsq:
        for (x, y) in Q.verts():
            req(0 <= x <= L and 0 <= y <= L, 'square outside container: ' + Q.name)
    for i in range(len(allsq)):
        for j in range(i + 1, len(allsq)):
            req(sep(allsq[i], allsq[j]), 'interiors overlap: %s %s' % (allsq[i].name, allsq[j].name))
    if D is not None:
        req(HALF <= D.px <= L - HALF and HALF <= D.py <= L - HALF, 'disk outside')
        for Q in allsq:
            req(dist2_point_square(Q, D.px, D.py) >= QU, 'disk meets interior of ' + Q.name)


class Geo:
    def __init__(self, L):
        self.L = L
        self.A = W1 - (W1 * W1 - 1) / 2
        self.ell = 1 + W1 - W1 * W1
        self.T = [(L - self.A - (3 - k) * self.ell, self.A + k * self.ell) for k in range(4)]
        self.Lo = [(L - 4 + m, Fr(m + 1)) for m in range(4)]
        self.delta = self.T[0][1] - self.T[0][0]
        req(4 < L < 5 and self.delta > 0 and self.ell > self.delta, '(H) at L')
        a1 = self.T[0][0]
        self.sT = [a1 + Fr(2 * i + 1, 2 * NS) * self.delta for i in range(NS)]
        self.sA = [(L - 4) + Fr(2 * j + 1, 2 * NS) * (5 - L) for j in range(NS)]
        self.sL = [a1 + Fr(2 * i + 1, 2 * NL) * self.delta for i in range(NL)]

    def gpoint(self, fam, k, m, i, j):
        if fam == 0:
            return (self.sT[i] + k * self.ell, self.sA[j] + m)
        return (self.sA[i] + k, self.sT[j] + m * self.ell)

    def partner_T(self, k, xlo, xhi, k2):
        a2, b2 = self.T[k2]
        if k2 == k:
            return (xlo, xhi)
        if k2 > k:
            return (a2, min(b2, xhi + (k2 - k) * self.ell))
        return (max(a2, xlo - (k - k2) * self.ell), b2)

    def partner_A(self, m, ylo, yhi, m2):
        a2, b2 = self.Lo[m2]
        if m2 == m:
            return (ylo, yhi)
        if m2 > m:
            return (a2, min(b2, yhi + (m2 - m)))
        return (max(a2, ylo - (m - m2)), b2)


def compat_T(G, k, x, k2, x2):
    if k == k2:
        return x == x2
    if k > k2:
        k, x, k2, x2 = k2, x2, k, x
    return 0 < x2 - x < (k2 - k) * G.ell


def compat_A(k, x, k2, x2):
    if k == k2:
        return x == x2
    if k > k2:
        k, x, k2, x2 = k2, x2, k, x
    return 0 < x2 - x < (k2 - k)


def rect_in_one(narrow, R):
    x0, x1, y0, y1 = R
    corners = ((x0, y0), (x0, y1), (x1, y0), (x1, y1))
    for Q in narrow:
        if all(Q.inside_closed(x, y) for (x, y) in corners):
            return Q
    return None


def objects(Z, D):
    obs = []
    if D is not None:
        obs.append(('D', D.inside_open))
    if Z is not None:
        obs.append(('Z', Z.inside_open))
    return obs


def run_config(tag, L, narrow, Z, D, rng, stats):
    validate(L, narrow, Z, D)
    G = Geo(L)
    obs = objects(Z, D)
    inO = lambda x, y: any(f(x, y) for _, f in obs)
    # ---------------- lines: W, Lemma A, FL, V1, forced, V2
    forced_lines = {0: [], 1: []}
    for ori in (0, 1):
        for k0 in range(4):
            for i in range(NL):
                t = G.sL[i] + k0 * G.ell
                req(G.T[k0][0] < t < G.T[k0][1], 'line not tight')
                win = [Q for Q in narrow if Q.window(ori)[0] < t < Q.window(ori)[1]]
                n = len(win)
                req(n <= 4, '%s: W(i) n=%d > 4' % (tag, n))
                req(n >= 3, '%s: W(iii) n=%d < 3 at ori %d line %s' % (tag, n, ori, t))
                chords = []
                for Q in win:
                    c = Q.chord(ori, t)
                    req(c is not None and c[1] - c[0] >= 1, '%s: Lemma A chord < 1' % tag)
                    req(0 <= c[0] and c[1] <= L, 'chord outside')
                    chords.append(c)
                chords.sort()
                if n == 4:
                    stats['full'] += 1
                    for m in range(4):
                        req(chords[m][0] <= G.Lo[m][0] and chords[m][1] >= G.Lo[m][1], '%s: FL fails' % tag)
                # object chords
                zlen = Fr(0)
                zmeet = False
                if Z is not None:
                    c = Z.chord(ori, t)
                    if c is not None:
                        zlen = c[1] - c[0]
                        zmeet = any(c[0] < b and c[1] > a for (a, b) in G.Lo)
                dmeet = False
                dr2 = None
                if D is not None:
                    cen, r2 = D.chord_sq(ori, t)
                    if r2 > 0:
                        dr2 = r2
                        # (cen - r, cen + r) meets (a, b)  <=>  r > cen - b and r > a - cen
                        for (a, b) in G.Lo:
                            u, v = cen - b, a - cen
                            if (u < 0 or r2 > u * u) and (v < 0 or r2 > v * v):
                                dmeet = True
                # total length > X  with total = 2 r + zlen
                def total_gt(X):
                    rhs = X - zlen
                    if dr2 is None:
                        return rhs < 0
                    return rhs < 0 or 4 * dr2 > rhs * rhs
                req(not total_gt(L - 3), '%s: V1 violated' % tag)
                isf = total_gt(L - 4) or zmeet or dmeet
                if isf:
                    stats['forced'] += 1
                    req(n <= 3, '%s: forced line is full' % tag)
                    forced_lines[ori].append((k0, t))
        fl = forced_lines[ori]
        for a in range(len(fl)):
            for b in range(a + 1, len(fl)):
                (k1, t1), (k2, t2) = fl[a], fl[b]
                if k1 != k2:
                    req(not compat_T(G, k1, t1, k2, t2), '%s: V2 violated' % tag)
    # ---------------- sample points: G and CL
    pts = []   # (fam, k, m, i, j, x, y) of sample points inside D u int Z
    for fam in (0, 1):
        for k in range(4):
            for m in range(4):
                for (oname, f) in obs:
                    M = [[f(*G.gpoint(fam, k, m, i, j)) for j in range(NS)] for i in range(NS)]
                    for i in range(NS):
                        for j in range(NS):
                            if M[i][j]:
                                pts.append((fam, k, m, i, j) + G.gpoint(fam, k, m, i, j))
                    # maximal catch boxes with all four corners in the object
                    boxes = []
                    for i0 in range(NS):
                        for i1 in range(i0 + 1, NS):
                            for j0 in range(NS):
                                if not (M[i0][j0] and M[i1][j0]):
                                    continue
                                for j1 in range(j0 + 1, NS):
                                    if M[i0][j1] and M[i1][j1]:
                                        boxes.append((i0, i1, j0, j1))
                    bs = set(boxes)
                    maxi = [b for b in boxes if not (
                        (b[0] > 0 and (b[0] - 1, b[1], b[2], b[3]) in bs) or
                        (b[1] < NS - 1 and (b[0], b[1] + 1, b[2], b[3]) in bs) or
                        (b[2] > 0 and (b[0], b[1], b[2] - 1, b[3]) in bs) or
                        (b[3] < NS - 1 and (b[0], b[1], b[2], b[3] + 1) in bs))]
                    stats['boxes'] += len(boxes)
                    for (i0, i1, j0, j1) in maxi:
                        for k2 in range(4):
                            for m2 in range(4):
                                if (k2, m2) == (k, m):
                                    continue
                                if fam == 0:
                                    X = G.partner_T(k, G.sT[i0] + k * G.ell, G.sT[i1] + k * G.ell, k2)
                                    Y = G.partner_A(m, G.sA[j0] + m, G.sA[j1] + m, m2)
                                else:
                                    X = G.partner_A(k, G.sA[i0] + k, G.sA[i1] + k, k2)
                                    Y = G.partner_T(m, G.sT[j0] + m * G.ell, G.sT[j1] + m * G.ell, m2)
                                req(X[0] < X[1] and Y[0] < Y[1], 'empty partner rectangle')
                                R = (X[0], X[1], Y[0], Y[1])
                                req(rect_in_one(narrow, R) is not None,
                                    '%s: CL VIOLATED fam %d obj %s label (%d,%d) box %s -> (%d,%d) rect %s'
                                    % (tag, fam, oname, k, m, (i0, i1, j0, j1), k2, m2, [float(v) for v in R]))
                                stats['CL'] += 1
    # G on sample points
    for a in range(len(pts)):
        for b in range(a + 1, len(pts)):
            P, Q = pts[a], pts[b]
            if P[0] != Q[0] or (P[1], P[2]) == (Q[1], Q[2]):
                continue
            if P[0] == 0:
                ok = compat_T(G, P[1], P[5], Q[1], Q[5]) and compat_A(P[2], P[6], Q[2], Q[6])
            else:
                ok = compat_A(P[1], P[5], Q[1], Q[5]) and compat_T(G, P[2], P[6], Q[2], Q[6])
            req(not ok, '%s: G violated by sample points %s %s' % (tag, P[:5], Q[:5]))
    stats['objpts'] += len(pts)
    # FLL
    for ori in (0, 1):
        for (k0, t0) in forced_lines[ori]:
            for k in range(4):
                if k == k0:
                    continue
                a, b = G.T[k]
                I = (a, min(b, t0 + (k - k0) * G.ell)) if k > k0 else (max(a, t0 - (k0 - k) * G.ell), b)
                req(I[0] < I[1], 'empty FLL interval')
                for m in range(4):
                    Am = G.Lo[m]
                    R = (I[0], I[1], Am[0], Am[1]) if ori == 0 else (Am[0], Am[1], I[0], I[1])
                    req(rect_in_one(narrow, R) is not None, '%s: FLL VIOLATED ori %d k0 %d t0 %s k %d m %d'
                        % (tag, ori, k0, float(t0), k, m))
                    stats['FLL'] += 1
    # Lemma P and G on random sample grids (strictly decreasing sample offsets)
    for _ in range(40):
        ti = sorted(rng.sample(range(NS), 4), reverse=True)
        lj = sorted(rng.sample(range(NS), 4), reverse=True)
        for fam in (0, 1):
            if fam == 0:
                xs = [G.sT[ti[k]] + k * G.ell for k in range(4)]
                ys = [G.sA[lj[m]] + m for m in range(4)]
            else:
                xs = [G.sA[lj[k]] + k for k in range(4)]
                ys = [G.sT[ti[m]] + m * G.ell for m in range(4)]
            g = [(x, y) for x in xs for y in ys]
            for Q in narrow:
                req(any(Q.inside_open(x, y) for (x, y) in g), '%s: Lemma P fails' % tag)
            req(sum(1 for (x, y) in g if inO(x, y)) <= 1, '%s: Lemma G fails on a grid' % tag)
            stats['grids'] += 1
    stats['configs'] += 1


def rand_h(rng, bound, den=100000):
    b = int(bound * den)
    return Fr(rng.randint(-b, b), den)


def cell_layout(rng, L, zcell, with_Z, with_D):
    """three columns/rows of width 21/20 and one of width L - 63/20 (index zc / zr)."""
    zc, zr = zcell
    wide = L - 3 * W1
    widths_c = [wide if c == zc else W1 for c in range(4)]
    widths_r = [wide if r == zr else W1 for r in range(4)]
    xs = [sum(widths_c[:c]) for c in range(5)]
    ys = [sum(widths_r[:r]) for r in range(5)]
    narrow, Z, D = [], None, None
    for c in range(4):
        for r in range(4):
            x0, x1, y0, y1 = xs[c], xs[c + 1], ys[r], ys[r + 1]
            if (c, r) == (zc, zr):
                if with_Z:
                    h = rand_h(rng, Fr(41421, 100000))
                    Zs = Sq(Fr(0), Fr(0), h, 'Z')
                    sx = (x1 - x0 - Zs.w) / 2
                    sy = (y1 - y0 - Zs.w) / 2
                    ox = sx * Fr(rng.choice([-1, 1, 0, rng.randint(-100, 100)]), 1) / (100 if rng.random() < .5 else 1)
                    oy = sy * Fr(rng.choice([-1, 1, 0, rng.randint(-100, 100)]), 1) / (100 if rng.random() < .5 else 1)
                    ox = max(-sx, min(sx, ox))
                    oy = max(-sy, min(sy, oy))
                    Z = Sq((x0 + x1) / 2 + ox, (y0 + y1) / 2 + oy, h, 'Z')
                if with_D:
                    px = x0 + HALF + (x1 - x0 - 1) * Fr(rng.randint(0, 1000), 1000)
                    py = y0 + HALF + (y1 - y0 - 1) * Fr(rng.randint(0, 1000), 1000)
                    D = Disk(px, py)
                continue
            h = rand_h(rng, MSTAR_LO) if rng.random() < .7 else Fr(0)
            Q = Sq(Fr(0), Fr(0), h, 'N%d%d' % (c, r))
            sx = (x1 - x0 - Q.w) / 2
            sy = (y1 - y0 - Q.w) / 2
            ox = sx * Fr(rng.randint(-1000, 1000), 1000) if rng.random() < .6 else sx * rng.choice([-1, 1])
            oy = sy * Fr(rng.randint(-1000, 1000), 1000) if rng.random() < .6 else sy * rng.choice([-1, 1])
            narrow.append(Sq((x0 + x1) / 2 + ox, (y0 + y1) / 2 + oy, h, 'N%d%d' % (c, r)))
    return narrow, Z, D


def rand_slacks(rng, total, n):
    """n nonnegative rationals summing to total (random composition)"""
    cuts = sorted(Fr(rng.randint(0, 1000), 1000) for _ in range(n - 1))
    pts = [Fr(0)] + cuts + [Fr(1)]
    return [total * (pts[i + 1] - pts[i]) for i in range(n)]


def brick_layout(rng, L, with_Z, with_D):
    """four rows of random heights 1 + slack; every row has four cells of random widths 1 + slack
    (independent per row, so columns are NOT aligned); object in one random cell; optional
    transposition.  Narrow tilts are limited by the cell and by w <= 21/20."""
    rh = [1 + s for s in rand_slacks(rng, L - 4, 4)]
    ys = [sum(rh[:r]) for r in range(5)]
    oc, orow = rng.randrange(4), rng.randrange(4)
    narrow, Z, D = [], None, None
    for r in range(4):
        cw = [1 + s for s in rand_slacks(rng, L - 4, 4)]
        xs = [sum(cw[:c]) for c in range(5)]
        for c in range(4):
            x0, x1, y0, y1 = xs[c], xs[c + 1], ys[r], ys[r + 1]
            room = min(x1 - x0, y1 - y0)
            if (c, r) == (oc, orow):
                if with_Z:
                    for _ in range(200):
                        h = rand_h(rng, Fr(41421, 100000))
                        if Sq(Fr(0), Fr(0), h, 't').w <= room:
                            break
                    else:
                        h = Fr(0)
                    Zs = Sq(Fr(0), Fr(0), h, 'Z')
                    sx, sy = (x1 - x0 - Zs.w) / 2, (y1 - y0 - Zs.w) / 2
                    ox = sx * Fr(rng.randint(-1000, 1000), 1000) if rng.random() < .5 else sx * rng.choice([-1, 1])
                    oy = sy * Fr(rng.randint(-1000, 1000), 1000) if rng.random() < .5 else sy * rng.choice([-1, 1])
                    Z = Sq((x0 + x1) / 2 + ox, (y0 + y1) / 2 + oy, h, 'Z')
                if with_D:
                    fx = Fr(rng.randint(0, 1000), 1000) if rng.random() < .5 else Fr(rng.choice([0, 1]))
                    fy = Fr(rng.randint(0, 1000), 1000) if rng.random() < .5 else Fr(rng.choice([0, 1]))
                    D = Disk(x0 + HALF + (x1 - x0 - 1) * fx, y0 + HALF + (y1 - y0 - 1) * fy)
                continue
            for _ in range(200):
                h = rand_h(rng, MSTAR_LO) if rng.random() < .8 else Fr(0)
                if Sq(Fr(0), Fr(0), h, 't').w <= room:
                    break
            else:
                h = Fr(0)
            Q = Sq(Fr(0), Fr(0), h, 'N')
            sx, sy = (x1 - x0 - Q.w) / 2, (y1 - y0 - Q.w) / 2
            ox = sx * Fr(rng.randint(-1000, 1000), 1000) if rng.random() < .6 else sx * rng.choice([-1, 1])
            oy = sy * Fr(rng.randint(-1000, 1000), 1000) if rng.random() < .6 else sy * rng.choice([-1, 1])
            narrow.append(Sq((x0 + x1) / 2 + ox, (y0 + y1) / 2 + oy, h, 'N%d%d' % (c, r)))
    if rng.random() < .5:   # reflect in the diagonal: centres swap, h -> -h
        narrow = [Sq(Q.cy, Q.cx, -Q.h, Q.name + 't') for Q in narrow]
        if Z is not None:
            Z = Sq(Z.cy, Z.cx, -Z.h, 'Zt')
        if D is not None:
            D = Disk(D.py, D.px)
    return narrow, Z, D


def gap_layout(g, gi, gj, zidx):
    L = 4 + g
    xs = [0, 1, 2, 3]
    xs = [x + (g if x >= gi else 0) for x in xs]
    ys = [0, 1, 2, 3]
    ys = [y + (g if y >= gj else 0) for y in ys]
    sq = []
    for c in range(4):
        for r in range(4):
            sq.append(Sq(Fr(xs[c]) + HALF, Fr(ys[r]) + HALF, Fr(0), 'Q%d%d' % (c, r)))
    Z = sq.pop(zidx)
    Z.name = 'Z'
    D = Disk(Fr(gi) + g / 2, Fr(gj) + g / 2)
    return L, sq, Z, D


def main(argv):
    nrand = int(argv[1]) if len(argv) > 1 else 12
    req(Sq(0, 0, MSTAR_LO, 't').w <= W1, 'MSTAR_LO too large')
    rng = random.Random(20260924)
    stats = dict(configs=0, full=0, forced=0, boxes=0, CL=0, FLL=0, objpts=0, grids=0)
    per = {}
    for kind in ('ZONLY', 'DONLY'):
        for s in range(nrand):
            if s % 3 == 0:
                narrow, Z, D = cell_layout(rng, V, (rng.randrange(4), rng.randrange(4)), kind == 'ZONLY', kind == 'DONLY')
            else:
                narrow, Z, D = brick_layout(rng, V, kind == 'ZONLY', kind == 'DONLY')
            before = dict(stats)
            run_config('%s#%d' % (kind, s), V, narrow, Z, D, rng, stats)
            per.setdefault(kind, dict((k, 0) for k in stats))
            for k in stats:
                per[kind][k] += stats[k] - before[k]
    gl = [(Fr(985, 1393), 2, 2, z) for z in range(16)] +          [(Fr(3, 4), gi, gj, z) for (gi, gj) in ((1, 1), (1, 3), (3, 2), (2, 2)) for z in (0, 5, 6, 9, 10, 15)]
    for (g, gi, gj, zidx) in gl:
        L, narrow, Z, D = gap_layout(g, gi, gj, zidx)
        before = dict(stats)
        run_config('GAP g=%s (%d,%d) z=%d' % (g, gi, gj, zidx), L, narrow, Z, D, rng, stats)
        per.setdefault('GAP', dict((k, 0) for k in stats))
        for k in stats:
            per['GAP'][k] += stats[k] - before[k]
    for kind in per:
        print(kind, per[kind])
    print('total', stats)
    print('ADV H16W LEMMA CONTROL PASS')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main(sys.argv))
    except AdvError as e:
        print('ADV H16W LEMMA CONTROL FAIL:', e)
        sys.exit(1)
