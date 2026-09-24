"""Independent exact re-verification of the H16W covering certificate (Team B adversary h16w-adv,
run 20260923-01).  Written from the statements of H16W.tex (Lemmas O, comp, P, G, W, FL, CL, FLL,
EN, Proposition RS+, Theorem PR); imports NO producer code.  Only the JSON certificate FORMAT
(code string over 'abcdel', witness tuples, 0-based labels, corner numbering) is taken from the
producer's documentation.

Differences from the producer's verifier (h16w_certificate.py):
  * membership in int Z is decided EXACTLY over the cell (not by interval products): for fixed q
    and fixed h the maps c -> (q-c).u_Z, (q-c).u'_Z are affine, so their extremes over the c-box
    are at its four corners; for a fixed corner the conditions |(q-c).u_Z| < 1/2 and
    |(q-c).u'_Z| < 1/2 on an h-interval are four strict QUADRATIC inequalities in h
    (after multiplying by 1+h^2 > 0), decided exactly (endpoints + vertex).  A cheap sufficient
    pre-test (q in the inscribed open disk of Z for every corner of the c-box; the disk is
    convex in the centre, so corners suffice) is tried first.
  * membership in D: maximum of |q-p|^2 over the four corners of the p-box (convex in p).
  * Lemma-E point: q(h_N) = P + M (s^2, sc) is affine in (s^2, sc); I enclose (s^2, sc) in the
    exact box of its ranges on the tilt interval and test the FOUR VERTICES OF THE IMAGE
    PARALLELOGRAM (not the bounding box of the image): convex target => parallelogram inside.
  * labelled rectangles of Lemmas CL / FLL and all compatibilities are recomputed in PLANE
    coordinates (Corollary comp, second form: 0 < x'-x < (k'-k) l for tight, 0 < y'-y < m'-m for
    loose coordinates) instead of offset order.
  * tiling: cells rebuilt recursively; the exact sum of leaf volumes must equal the root volume.
Every failure raises AdvError (explicit raise; no assert).  Never run with python -O (not needed
here, but required by the worker rules).

usage (repository root):
  python teams/team-b/runs/20260923-01/h16w-adv/adv_verify.py CERT.json.gz [--part j/n]
  expected last line: ADV H16W VERIFY PASS  (with --part: ADV H16W VERIFY PART j/n PASS)
"""
import gzip
import json
import sys
import time
from fractions import Fraction as Fr

V = Fr(11689, 2500)


class AdvError(Exception):
    pass


def req(cond, msg):
    if not cond:
        raise AdvError(msg)


def fr(v):
    """exact rational value of a JSON number (floats are dyadic rationals; exact conversion)"""
    if isinstance(v, bool):
        raise AdvError('boolean where number expected')
    if isinstance(v, int):
        return Fr(v)
    if isinstance(v, float):
        return Fr(v)
    if isinstance(v, list) and len(v) == 2:
        return Fr(int(v[0]), int(v[1]))
    raise AdvError('bad number %r' % (v,))


# ------------------------------------------------------------------ geometry of the grids
class Geo:
    def __init__(self, w1, L, NS, NL, HM, h1, NT):
        req(L == V, 'certificate L is not V (theorem needs L = V)')
        req(w1 >= 1, 'w1 < 1')
        self.w1, self.L, self.NS, self.NL, self.HM, self.h1, self.NT = w1, L, NS, NL, HM, h1, NT
        self.ell = 1 + w1 - w1 * w1
        self.A = (1 + 2 * w1 - w1 * w1) / 2          # = w1/2 + ell/2
        # 1-based tight/loose sets
        self.T = {k: (L - self.A - (4 - k) * self.ell, self.A + (k - 1) * self.ell) for k in range(1, 5)}
        self.Lo = {m: (L - 5 + m, Fr(m)) for m in range(1, 5)}
        self.delta = self.T[1][1] - self.T[1][0]
        for k in range(1, 5):
            req(self.T[k][1] - self.T[k][0] == self.delta, 'T_k lengths differ')
        req(self.delta > 0, 'delta <= 0')
        req(self.ell > self.delta, 'ell <= delta')
        req(4 < L < 5, 'L not in (4,5)')
        req(self.A <= 1 and self.ell <= 1 and self.ell > 0, 'A or ell out of range')
        # T-sets pairwise disjoint and ordered; loose sets pairwise disjoint and ordered
        for k in range(1, 4):
            req(self.T[k][1] < self.T[k + 1][0], 'T sets overlap')
            req(self.Lo[k][1] < self.Lo[k + 1][0], 'loose sets overlap')
        # HM covers |theta| <= pi/4 : tan(pi/8) = sqrt2 - 1 <= HM  <=>  HM^2 + 2HM - 1 >= 0 (HM > 0)
        req(HM > 0 and HM * HM + 2 * HM - 1 >= 0 and HM < 1, 'HM range')
        # narrow tilt bound: width(h1) >= w1 and h1 < sqrt2 - 1
        req(h1 > 0 and h1 * h1 + 2 * h1 - 1 < 0, 'h1 >= sqrt2-1')
        req(wid(h1) >= w1, 'width(h1) < w1')
        req(NT >= 2 and NT % 2 == 0, 'NT odd')
        # exact (s^2, sc) ranges on the NT tilt intervals of [-h1, h1]
        self.tilt = []
        for i in range(NT):
            ha = -h1 + Fr(2 * i, NT) * h1
            hb = -h1 + Fr(2 * i + 2, NT) * h1
            req(ha >= 0 or hb <= 0, 'tilt interval straddles 0')
            # s^2 = 4h^2/(1+h^2)^2 increasing in |h| on [0,1] (derivative 8t(1-t^2)/(1+t^2)^3);
            # sc = 2h(1-h^2)/(1+h^2)^2 increasing in h for h^2 < 3-2sqrt2 (derivative
            # (2-12h^2+2h^4)/(1+h^2)^3); here |h| <= h1 < sqrt2-1 so h^2 < 3-2sqrt2.
            req(h1 * h1 * h1 * h1 - 6 * h1 * h1 + 1 > 0, 'sc not monotone on narrow range')
            s2a, s2b = s2(ha), s2(hb)
            self.tilt.append(((min(s2a, s2b), max(s2a, s2b)), (sc(ha), sc(hb))))
        # sample offsets
        a1 = self.T[1][0]
        self.sT = [a1 + Fr(2 * i + 1, 2 * NS) * self.delta for i in range(NS)]
        self.sA = [(L - 4) + Fr(2 * j + 1, 2 * NS) * (5 - L) for j in range(NS)]
        self.sL = [a1 + Fr(2 * i + 1, 2 * NL) * self.delta for i in range(NL)]
        for v in self.sT + self.sL:
            req(self.T[1][0] < v < self.T[1][1], 'sample offset outside T_1')
        for v in self.sA:
            req(self.Lo[1][0] < v < self.Lo[1][1], 'sample offset outside A_1')

    # plane coordinate of a sample: kind 'T' (tight) or 'A' (loose), 0-based label
    def tight(self, k0, i):
        return self.sT[i] + k0 * self.ell

    def loose(self, m0, j):
        return self.sA[j] + m0

    def line(self, k0, i):
        return self.sL[i] + k0 * self.ell

    def gpoint(self, fam, k0, m0, i, j):
        if fam == 0:
            return (self.tight(k0, i), self.loose(m0, j))
        return (self.loose(k0, i), self.tight(m0, j))

    def in_T(self, k0, x):
        a, b = self.T[k0 + 1]
        return a < x < b

    def in_Lo(self, m0, y):
        a, b = self.Lo[m0 + 1]
        return a < y < b

    def compat_T(self, k, x, k2, x2):
        """two tight entries (0-based labels) can be entries of one tight quadruple"""
        if k == k2:
            return x == x2
        if k > k2:
            k, x, k2, x2 = k2, x2, k, x
        return 0 < x2 - x < (k2 - k) * self.ell

    def compat_A(self, m, y, m2, y2):
        if m == m2:
            return y == y2
        if m > m2:
            m, y, m2, y2 = m2, y2, m, y
        return 0 < y2 - y < (m2 - m)


def wid(t):
    t = abs(t)
    return (1 - t * t + 2 * t) / (1 + t * t)


def s2(h):
    return 4 * h * h / ((1 + h * h) ** 2)


def sc(h):
    return 2 * h * (1 - h * h) / ((1 + h * h) ** 2)


# ------------------------------------------------------------------ exact membership over a cell
class Cell:
    __slots__ = ('px', 'py', 'cx', 'cy', 'h', 'pc', 'cc')

    def __init__(self, px, py, cx, cy, h):
        self.px, self.py, self.cx, self.cy, self.h = px, py, cx, cy, h
        self.pc = [(x, y) for x in px for y in py]
        self.cc = [(x, y) for x in cx for y in cy]


QU = Fr(1, 4)
HF = Fr(1, 2)


def memD(cell, q):
    qx, qy = q
    for (x, y) in cell.pc:
        if (qx - x) ** 2 + (qy - y) ** 2 >= QU:
            return False
    return True


def quad_neg(a, b, c, h0, h1):
    """a h^2 + b h + c < 0 for every h in [h0, h1] (exact)"""
    if a * h0 * h0 + b * h0 + c >= 0:
        return False
    if a * h1 * h1 + b * h1 + c >= 0:
        return False
    if a < 0:
        # concave: the maximum may be at the vertex -b/(2a)
        hv = -b / (2 * a)
        if h0 < hv < h1 and a * hv * hv + b * hv + c >= 0:
            return False
    return True


def memZ_exact_corner(X, Y, h0, h1):
    """for all h in [h0,h1]: |X cos + Y sin| < 1/2 and |-X sin + Y cos| < 1/2,
    cos = (1-h^2)/(1+h^2), sin = 2h/(1+h^2).  Multiply by 2(1+h^2) > 0:
      2X(1-h^2) + 4Yh < 1 + h^2    <=>  (-2X-1) h^2 + 4Y h + (2X-1) < 0
      2X(1-h^2) + 4Yh > -(1+h^2)   <=>  ( 2X-1) h^2 - 4Y h + (-2X-1) < 0
      2Y(1-h^2) - 4Xh < 1 + h^2    <=>  (-2Y-1) h^2 - 4X h + (2Y-1) < 0
      2Y(1-h^2) - 4Xh > -(1+h^2)   <=>  ( 2Y-1) h^2 + 4X h + (-2Y-1) < 0"""
    return (quad_neg(-2 * X - 1, 4 * Y, 2 * X - 1, h0, h1)
            and quad_neg(2 * X - 1, -4 * Y, -2 * X - 1, h0, h1)
            and quad_neg(-2 * Y - 1, -4 * X, 2 * Y - 1, h0, h1)
            and quad_neg(2 * Y - 1, 4 * X, -2 * Y - 1, h0, h1))


def memZ(cell, q):
    qx, qy = q
    # sufficient pre-test: inscribed open disk for every centre (corners suffice: convex in c)
    if all((qx - x) ** 2 + (qy - y) ** 2 < QU for (x, y) in cell.cc):
        return True
    h0, h1 = cell.h
    for (x, y) in cell.cc:
        if not memZ_exact_corner(qx - x, qy - y, h0, h1):
            return False
    return True


def mem(cell, obj, q):
    if obj == 'D':
        return memD(cell, q)
    if obj in ('Zd', 'Zs', 'Z'):
        return memZ(cell, q)
    raise AdvError('unknown object %r' % (obj,))


def body(obj):
    if obj == 'D':
        return 'D'
    if obj in ('Zd', 'Zs', 'Z'):
        return 'Z'
    raise AdvError('unknown object %r' % (obj,))


# ------------------------------------------------------------------ witness checks
def seg_total(G, cell, ori, t, segs):
    seen = set()
    tot = Fr(0)
    for sg in segs:
        req(isinstance(sg, list) and len(sg) == 3, 'bad segment')
        o, lo, hi = sg[0], fr(sg[1]), fr(sg[2])
        req(lo < hi, 'degenerate segment')
        b = body(o)
        req(b not in seen, 'two segments in one body')
        seen.add(b)
        for v in (lo, hi):
            q = (t, v) if ori == 0 else (v, t)
            req(mem(cell, o, q), 'segment endpoint outside its body')
        tot += hi - lo
    return tot


def forced(G, cell, ori, t, reason):
    req(isinstance(reason, list) and len(reason) >= 2, 'bad reason')
    if reason[0] == 'pt':
        req(len(reason) == 3, 'bad pt reason')
        o, v = reason[1], fr(reason[2])
        req(any(G.in_Lo(m, v) for m in range(4)), 'pt: coordinate not in an open loose set')
        q = (t, v) if ori == 0 else (v, t)
        req(mem(cell, o, q), 'pt: point outside body')
        return
    if reason[0] == 'len':
        req(len(reason) == 2, 'bad len reason')
        req(seg_total(G, cell, ori, t, reason[1]) > G.L - 4, 'len: total <= L-4')
        return
    raise AdvError('unknown reason')


def lbl(v):
    req(isinstance(v, int) and not isinstance(v, bool) and 0 <= v < 4, 'bad label')
    return v


def idx(v, n):
    req(isinstance(v, int) and not isinstance(v, bool) and 0 <= v < n, 'bad index')
    return v


def partner_T(G, k, xlo, xhi, k2):
    """open interval of tight entries at label k2 compatible with some x in [xlo, xhi] (label k),
    all of T_k2 respected; derived in plane coordinates (see AUDIT)"""
    a2, b2 = G.T[k2 + 1]
    if k2 == k:
        return (xlo, xhi)
    if k2 > k:
        return (a2, min(b2, xhi + (k2 - k) * G.ell))
    return (max(a2, xlo - (k - k2) * G.ell), b2)


def partner_A(G, m, ylo, yhi, m2):
    a2, b2 = G.Lo[m2 + 1]
    if m2 == m:
        return (ylo, yhi)
    if m2 > m:
        return (a2, min(b2, yhi + (m2 - m)))
    return (max(a2, ylo - (m - m2)), b2)


def rect_C(G, cell, src):
    req(len(src) == 11, 'bad C source')
    _, fam, o, k, m, i0, i1, j0, j1, k2, m2 = src
    req(fam in (0, 1), 'bad family')
    k, m, k2, m2 = lbl(k), lbl(m), lbl(k2), lbl(m2)
    req((k, m) != (k2, m2), 'C: same label')
    i0, i1, j0, j1 = idx(i0, G.NS), idx(i1, G.NS), idx(j0, G.NS), idx(j1, G.NS)
    req(i0 < i1 and j0 < j1, 'C: degenerate box')
    for (i, j) in ((i0, j0), (i0, j1), (i1, j0), (i1, j1)):
        req(mem(cell, o, G.gpoint(fam, k, m, i, j)), 'C: catch-box corner outside object')
    if fam == 0:
        X = partner_T(G, k, G.tight(k, i0), G.tight(k, i1), k2)
        Y = partner_A(G, m, G.loose(m, j0), G.loose(m, j1), m2)
    else:
        X = partner_A(G, k, G.loose(k, i0), G.loose(k, i1), k2)
        Y = partner_T(G, m, G.tight(m, j0), G.tight(m, j1), m2)
    req(X[0] < X[1] and Y[0] < Y[1], 'C: empty rectangle')
    return (X[0], X[1], Y[0], Y[1])


def rect_F(G, cell, src):
    req(len(src) == 7, 'bad F source')
    _, ori, k0, i0, reason, k, m = src
    req(ori in (0, 1), 'bad ori')
    k0, k, m = lbl(k0), lbl(k), lbl(m)
    req(k != k0, 'F: k = k0')
    i0 = idx(i0, G.NL)
    t0 = G.line(k0, i0)
    req(G.in_T(k0, t0), 'F: line not tight')
    forced(G, cell, ori, t0, reason)
    a, b = G.T[k + 1]
    if k > k0:
        I = (a, min(b, t0 + (k - k0) * G.ell))
    else:
        I = (max(a, t0 - (k0 - k) * G.ell), b)
    req(I[0] < I[1], 'F: empty interval')
    Am = G.Lo[m + 1]
    return (I[0], I[1], Am[0], Am[1]) if ori == 0 else (Am[0], Am[1], I[0], I[1])


def check_E(G, cell, w):
    req(len(w) == 4, 'bad E witness')
    _, tgt, srcs, choices = w
    req(tgt in ('D', 'Z'), 'bad target')
    req(len(choices) == G.NT, 'E: need one choice per tilt interval')
    R = []
    for src in srcs:
        req(isinstance(src, list) and len(src) >= 1, 'bad source')
        if src[0] == 'C':
            R.append(rect_C(G, cell, src))
        elif src[0] == 'F':
            R.append(rect_F(G, cell, src))
        else:
            raise AdvError('unknown source')
    req(len(R) >= 1, 'E: no rectangle')
    for t in range(1, len(R)):
        a = R[t]
        ok = False
        for b in R[:t]:
            if max(a[0], b[0]) < min(a[1], b[1]) and max(a[2], b[2]) < min(a[3], b[3]):
                ok = True
                break
        req(ok, 'E: rectangle does not meet an earlier one')
    for (S2, SC), ch in zip(G.tilt, choices):
        req(isinstance(ch, list) and len(ch) == 4, 'bad choice')
        ra, ca, rb, cb = ch
        req(isinstance(ra, int) and isinstance(rb, int) and 0 <= ra < len(R) and 0 <= rb < len(R), 'bad rect idx')
        req(ca in (0, 1, 2, 3) and cb in (0, 1, 2, 3), 'bad corner idx')
        P = (R[ra][0] if ca < 2 else R[ra][1], R[ra][2] if ca % 2 == 0 else R[ra][3])
        Q = (R[rb][0] if cb < 2 else R[rb][1], R[rb][2] if cb % 2 == 0 else R[rb][3])
        # q = (P.u)u + (Q.u')u' = P + ( (Qx-Px) s2 + (Py-Qy) sc , (Py-Qy) s2 + (Px-Qx) sc ) + (0, Qy-Py)
        for sv in S2:
            for cv in SC:
                qx = P[0] + (Q[0] - P[0]) * sv + (P[1] - Q[1]) * cv
                qy = Q[1] + (P[1] - Q[1]) * sv + (P[0] - Q[0]) * cv
                req(mem(cell, 'D' if tgt == 'D' else 'Z', (qx, qy)), 'E: parallelogram vertex outside target')


def check(G, cell, w):
    req(isinstance(w, list) and len(w) >= 1, 'bad witness')
    t = w[0]
    if t == 'S':
        req(cell.px[0] > cell.py[1], 'S fails')
    elif t == 'O':
        m = max((a - c) ** 2 + (b - d) ** 2 for (a, b) in cell.pc for (c, d) in cell.cc)
        req(m < 1, 'O fails')
    elif t == 'OQ':
        q = (fr(w[1]), fr(w[2]))
        req(memD(cell, q) and memZ(cell, q), 'OQ fails')
    elif t == 'K':
        h0, h1 = cell.h
        req(-1 < h0 <= h1 < 1, 'K: h out of range')
        cand = [wid(h0), wid(h1)]
        if h0 <= 0 <= h1:
            cand.append(Fr(1))
        wmin = min(cand)
        L = G.L
        req(cell.cx[1] < wmin / 2 or cell.cx[0] > L - wmin / 2 or cell.cy[1] < wmin / 2 or cell.cy[0] > L - wmin / 2,
            'K fails')
    elif t == 'G':
        req(len(w) == 12, 'bad G')
        _, fam, k1, m1, i1, j1, o1, k2, m2, i2, j2, o2 = w
        req(fam in (0, 1), 'bad fam')
        k1, m1, k2, m2 = lbl(k1), lbl(m1), lbl(k2), lbl(m2)
        i1, j1, i2, j2 = idx(i1, G.NS), idx(j1, G.NS), idx(i2, G.NS), idx(j2, G.NS)
        req((k1, m1) != (k2, m2), 'G: same label')
        P1, P2 = G.gpoint(fam, k1, m1, i1, j1), G.gpoint(fam, k2, m2, i2, j2)
        if fam == 0:
            req(G.in_T(k1, P1[0]) and G.in_T(k2, P2[0]) and G.in_Lo(m1, P1[1]) and G.in_Lo(m2, P2[1]), 'G: range')
            req(G.compat_T(k1, P1[0], k2, P2[0]) and G.compat_A(m1, P1[1], m2, P2[1]), 'G: incompatible')
        else:
            req(G.in_Lo(k1, P1[0]) and G.in_Lo(k2, P2[0]) and G.in_T(m1, P1[1]) and G.in_T(m2, P2[1]), 'G: range')
            req(G.compat_A(k1, P1[0], k2, P2[0]) and G.compat_T(m1, P1[1], m2, P2[1]), 'G: incompatible')
        req(mem(cell, o1, P1) and mem(cell, o2, P2), 'G: point outside object')
    elif t == 'V1':
        req(len(w) == 5, 'bad V1')
        _, ori, k, i, segs = w
        req(ori in (0, 1), 'bad ori')
        k, i = lbl(k), idx(i, G.NL)
        tt = G.line(k, i)
        req(G.in_T(k, tt), 'V1: not tight')
        req(seg_total(G, cell, ori, tt, segs) > G.L - 3, 'V1: total <= L-3')
    elif t == 'V2':
        req(len(w) == 8, 'bad V2')
        _, ori, k1, i1, r1, k2, i2, r2 = w
        req(ori in (0, 1), 'bad ori')
        k1, k2 = lbl(k1), lbl(k2)
        i1, i2 = idx(i1, G.NL), idx(i2, G.NL)
        t1, t2 = G.line(k1, i1), G.line(k2, i2)
        req(k1 != k2 and G.in_T(k1, t1) and G.in_T(k2, t2), 'V2: lines')
        req(G.compat_T(k1, t1, k2, t2), 'V2: lines not compatible')
        forced(G, cell, ori, t1, r1)
        forced(G, cell, ori, t2, r2)
    elif t == 'E':
        check_E(G, cell, w)
    else:
        raise AdvError('unknown witness %r' % (t,))


def load(path):
    if path.endswith('.gz'):
        with gzip.open(path, 'rt', encoding='utf-8') as fh:
            return json.load(fh)
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


def run(path, part=0, nparts=1):
    d = load(path)
    w1, L, HM = fr(d['w1']), fr(d['L']), fr(d['HM'])
    req('H1' in d and 'NT' in d, 'no narrow tilt data')
    G = Geo(w1, L, int(d['NS']), int(d['NL']), HM, fr(d['H1']), int(d['NT']))
    req(d.get('n_fail', 0) == 0 and not d.get('timeout', False), 'certificate reports failures')
    codes, wits = d['codes'], d['witnesses']
    root = Cell((Fr(1, 2), L / 2), (Fr(1, 2), L / 2), (Fr(1, 2), L - Fr(1, 2)), (Fr(1, 2), L - Fr(1, 2)), (-HM, HM))

    def vol(c):
        r = Fr(1)
        for iv in (c.px, c.py, c.cx, c.cy, c.h):
            r *= iv[1] - iv[0]
        return r
    pos = 0
    li = 0
    vsum = Fr(0)
    cnt = {}
    todo = [(root.px, root.py, root.cx, root.cy, root.h)]
    while todo:
        iv = todo.pop()
        req(pos < len(codes), 'codes exhausted')
        ch = codes[pos]
        pos += 1
        if ch == 'l':
            req(li < len(wits), 'witnesses exhausted')
            if li % nparts == part:
                cell = Cell(*iv)
                w = wits[li]
                check(G, cell, w)
                cnt[w[0]] = cnt.get(w[0], 0) + 1
            r = Fr(1)
            for a in iv:
                r *= a[1] - a[0]
            vsum += r
            li += 1
        elif ch in 'abcde':
            dd = 'abcde'.index(ch)
            a, b = iv[dd]
            mid = (a + b) / 2
            lo = list(iv)
            hi = list(iv)
            lo[dd] = (a, mid)
            hi[dd] = (mid, b)
            todo.append(tuple(hi))
            todo.append(tuple(lo))
        else:
            raise AdvError('bad code %r' % ch)
    req(pos == len(codes) and li == len(wits), 'trailing codes/witnesses')
    req(vsum == vol(root), 'leaf volumes do not sum to the root volume')
    return G, li, cnt


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    part, nparts = 0, 1
    if len(argv) >= 4 and argv[2] == '--part':
        a, b = argv[3].split('/')
        part, nparts = int(a) - 1, int(b)
        req(0 <= part < nparts, 'bad part')
    t0 = time.time()
    G, n, cnt = run(argv[1], part, nparts)
    print('%s: w1 = %s, L = %s, h1 = %s, NT = %d: %d leaves in tiling (volume sum exact), checked in this part: %s (%.0f s)'
          % (argv[1], G.w1, G.L, G.h1, G.NT, n, dict(sorted(cnt.items())), time.time() - t0))
    if nparts == 1:
        print('ADV H16W VERIFY PASS')
    else:
        print('ADV H16W VERIFY PART %d/%d PASS' % (part + 1, nparts))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
