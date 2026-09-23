"""Exact verifier of the H16W covering certificate (Team B worker h16w, run 20260923-01).

Statement certified (Theorem H16W(w1) of H16W.tex, via Proposition RS):
  for L = V = 11689/2500 and the given width bound w1, there is no pair (D, Z) of an open disk D
  of radius 1/2 and a closed unit square Z that satisfies all necessary conditions of
  Proposition RS (the rule system C, G, V1, V2, H1, H2), with the centre p of D in the D4
  fundamental domain 1/2 <= p_x <= p_y <= L/2.

Certificate format (JSON produced by discovery/cover_search.js; floats there only CHOOSE
witnesses): a pre-order string of codes over the root cell
   p in [1/2, L/2]^2,  c in [1/2, L-1/2]^2,  h in [-HM, HM]   (theta_Z = 2 atan h)
('a'..'e' = bisect coordinate px, py, cx, cy, h at its exact midpoint; 'l' = certified leaf),
and one witness per leaf.  This script rebuilds every cell EXACTLY (Fractions), checks every
witness EXACTLY, and raises CertificateError on any failure (no assert statements).

Witness types (all checks exact; 'obj_in' means: for EVERY parameter of the cell):
  S   p_x > p_y on the whole cell (outside the fundamental domain; symmetry)
  O   |p - c| < 1 on the whole cell: D meets the inscribed open disk of Z, hence int Z
  OQ  an explicit point q in D_in and in Z_in: D meets int Z
  K   Z is not contained in [0,L]^2 for any parameter of the cell (width lower bound)
  G   two compatible grid points (same family, distinct labels, exact offset order) with
      P1 in obj1_in, P2 in obj2_in, obj in {D, Z}  (violates Lemma G: at most one point of
      each grid lies in int Z u D)
  V1  a tight abscissa (vertical line; 'H': tight ordinate, horizontal line) on which chord
      segments of D and of Z (endpoints in obj_in) have total length > L - 3  (Lemma W(i))
  V2  two compatible tight abscissae (k1 < k2, offset(k1) > offset(k2)), both forced non-full
      ('pt': a point of the line in obj_in with coordinate in some loose set A0_m; 'len':
      chord segments of D and Z of total length > L - 4)  (Lemma W(ii) + Lemma FL)
Z_in membership: 'Zd' = inside the inscribed open disk of Z for every centre of the c-box
(any angle); 'Zs' = |(q-c).u| < 1/2 and |(q-c).u'| < 1/2 by exact interval arithmetic over
the c-box and the enclosures of cos, sin on the h-interval.

usage (repository root):
  python teams/team-b/runs/20260923-01/h16w/h16w_certificate.py <cert.json> [more.json ...]
  expected last line: H16W CERTIFICATE PASS
"""
import gzip
import json
import sys
from fractions import Fraction as F

V = F(11689, 2500)
HALF = F(1, 2)
QUARTER = F(1, 4)


class CertificateError(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise CertificateError(msg)


class Setup:
    def __init__(self, w1, L, NS, NL, HM):
        self.w1, self.L, self.NS, self.NL, self.HM = w1, L, NS, NL, HM
        need(L <= V, 'L > V')
        need(1 <= w1, 'w1 < 1')
        self.A = w1 - (w1 * w1 - 1) / 2
        self.l = 1 + w1 - w1 * w1
        need(self.l > 0, 'ell <= 0')
        self.T = [(L - self.A - (3 - k) * self.l, self.A + k * self.l) for k in range(4)]
        self.A0 = [(L - 4 + k, F(k + 1)) for k in range(4)]
        self.delta = 2 * self.A + 3 * self.l - L
        # hypotheses used by the lemmas (checked exactly)
        need(self.delta > 0, 'T_k empty (delta <= 0)')
        need(4 < L < 5, 'need 4 < L < 5')
        need(self.A <= 1 and self.l <= 1, 'A or ell > 1')
        need(self.l > self.delta, 'ell <= delta (compatibility order would fail)')
        # HM >= tan(pi/8)  <=>  HM^2 + 2 HM - 1 >= 0 ; HM < 1
        need(HM * HM + 2 * HM - 1 >= 0 and HM < 1, 'HM does not cover |theta| <= pi/4')

    def sT(self, i):
        return self.T[0][0] + F(2 * i + 1, 2 * self.NS) * self.delta

    def sA(self, j):
        return (self.L - 4) + F(2 * j + 1, 2 * self.NS) * (5 - self.L)

    def sL(self, i):
        return self.T[0][0] + F(2 * i + 1, 2 * self.NL) * self.delta

    def gpoint(self, fam, k, m, i, j):
        if fam == 0:
            return (self.sT(i) + k * self.l, self.sA(j) + m)
        return (self.sA(i) + k, self.sT(j) + m * self.l)

    def goffsets(self, fam, i, j):
        """offsets (first coordinate, second coordinate) of the sample point"""
        if fam == 0:
            return self.sT(i), self.sA(j)
        return self.sA(i), self.sT(j)


# ---------------------------------------------------------------- exact membership over a cell
def maxd2(q, b):
    dx = max(abs(q[0] - b[0]), abs(q[0] - b[1]))
    dy = max(abs(q[1] - b[2]), abs(q[1] - b[3]))
    return dx * dx + dy * dy


def cosv(h):
    return (1 - h * h) / (1 + h * h)


def sinv(h):
    return 2 * h / (1 + h * h)


def cs_encl(h0, h1):
    """exact enclosures of cos(2 atan h), sin(2 atan h) for h in [h0,h1], |h| < 1:
    cos is even and decreasing in |h| (d/dt (1-t^2)/(1+t^2) = -4t/(1+t^2)^2), sin is increasing
    on [-1,1] (d/dh 2h/(1+h^2) = 2(1-h^2)/(1+h^2)^2 > 0)."""
    need(-1 < h0 <= h1 < 1, 'bad h interval')
    if h0 >= 0:
        C = (cosv(h1), cosv(h0))
    elif h1 <= 0:
        C = (cosv(h0), cosv(h1))
    else:
        C = (min(cosv(h0), cosv(h1)), F(1))
    return C, (sinv(h0), sinv(h1))


def imul(a, b):
    p = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
    return (min(p), max(p))


class Cell:
    __slots__ = ('p', 'c', 'h', '_cs')

    def __init__(self, p, c, h):
        self.p, self.c, self.h = p, c, h
        self._cs = None

    def cs(self):
        if self._cs is None:
            self._cs = cs_encl(*self.h)
        return self._cs


def in_D(cell, q):
    return maxd2(q, cell.p) < QUARTER


def in_Zd(cell, q):
    return maxd2(q, cell.c) < QUARTER


def in_Zs(cell, q):
    C, S = cell.cs()
    c = cell.c
    X = (q[0] - c[1], q[0] - c[0])
    Y = (q[1] - c[3], q[1] - c[2])
    a, b = imul(X, C), imul(Y, S)
    if not (a[0] + b[0] > -HALF and a[1] + b[1] < HALF):
        return False
    cc, d = imul(Y, C), imul(X, S)
    return cc[0] - d[1] > -HALF and cc[1] - d[0] < HALF


def in_obj(cell, o, q):
    if o == 'D':
        return in_D(cell, q)
    if o == 'Zd':
        return in_Zd(cell, q)
    if o == 'Zs':
        return in_Zs(cell, q)
    raise CertificateError('unknown object ' + str(o))


def body(o):
    return 'D' if o == 'D' else 'Z'


def w_of(t):
    return (1 - t * t + 2 * t) / (1 + t * t)


# ---------------------------------------------------------------- witness checks
def check_segments(S, cell, ori, t, segs):
    """returns total guaranteed chord length; segments in distinct bodies"""
    bodies = set()
    tot = F(0)
    for (o, lo, hi) in segs:
        lo, hi = F(lo), F(hi)
        need(lo < hi, 'empty segment')
        b = body(o)
        need(b not in bodies, 'two segments in one body')
        bodies.add(b)
        for v in (lo, hi):
            q = (t, v) if ori == 0 else (v, t)
            need(in_obj(cell, o, q), 'segment endpoint not in %s' % o)
        tot += hi - lo
    return tot


def check_reason(S, cell, ori, t, reason):
    kind = reason[0]
    if kind == 'pt':
        o, v = reason[1], F(reason[2])
        need(any(a < v < b for (a, b) in S.A0), 'pt reason: coordinate not in a loose set')
        q = (t, v) if ori == 0 else (v, t)
        need(in_obj(cell, o, q), 'pt reason: point not in object')
        return
    if kind == 'len':
        tot = check_segments(S, cell, ori, t, reason[1])
        need(tot > S.L - 4, 'len reason: total chord <= L - 4')
        return
    raise CertificateError('unknown reason')


def check_witness(S, cell, w):
    t = w[0]
    if t == 'S':
        need(cell.p[0] > cell.p[3], 'S: cell meets p_x <= p_y')
    elif t == 'O':
        dx = max(abs(cell.p[1] - cell.c[0]), abs(cell.c[1] - cell.p[0]))
        dy = max(abs(cell.p[3] - cell.c[2]), abs(cell.c[3] - cell.p[2]))
        need(dx * dx + dy * dy < 1, 'O: centres may be >= 1 apart')
    elif t == 'OQ':
        q = (F(w[1]), F(w[2]))
        need(in_D(cell, q) and in_Zs(cell, q), 'OQ: point not in D_in and Z_in')
    elif t == 'K':
        h0, h1 = cell.h
        tmin = F(0) if h0 <= 0 <= h1 else min(abs(h0), abs(h1))
        tmax = max(abs(h0), abs(h1))
        need(tmax < 1, 'K: |h| >= 1')
        # w(t) = (1 - t^2 + 2t)/(1+t^2) is increasing on [0, sqrt2-1] and decreasing on [sqrt2-1, 1],
        # so its minimum over [tmin, tmax] is attained at an endpoint.
        wmin = min(w_of(tmin), w_of(tmax))
        c = cell.c
        need(c[1] < wmin / 2 or c[0] > S.L - wmin / 2 or c[3] < wmin / 2 or c[2] > S.L - wmin / 2,
             'K: containment possible')
    elif t == 'G':
        _, fam, k1, m1, i1, j1, o1, k2, m2, i2, j2, o2 = w
        need(fam in (0, 1) and all(0 <= v < 4 for v in (k1, m1, k2, m2)), 'G: bad label')
        need(all(0 <= v < S.NS for v in (i1, j1, i2, j2)), 'G: bad index')
        need((k1, m1) != (k2, m2), 'G: same label')
        a1, b1 = S.goffsets(fam, i1, j1)
        a2, b2 = S.goffsets(fam, i2, j2)

        def ok(ka, kb, xa, xb):
            return (ka < kb and xa > xb) or (ka > kb and xa < xb) or (ka == kb and xa == xb)
        need(ok(k1, k2, a1, a2) and ok(m1, m2, b1, b2), 'G: points not compatible')
        need(in_obj(cell, o1, S.gpoint(fam, k1, m1, i1, j1)), 'G: P1 not in object')
        need(in_obj(cell, o2, S.gpoint(fam, k2, m2, i2, j2)), 'G: P2 not in object')
    elif t == 'V1':
        _, ori, k, i, segs = w
        need(ori in (0, 1) and 0 <= k < 4 and 0 <= i < S.NL, 'V1: bad line')
        tt = S.sL(i) + k * S.l
        need(check_segments(S, cell, ori, tt, segs) > S.L - 3, 'V1: total <= L - 3')
    elif t == 'V2':
        _, ori, k1, i1, r1, k2, i2, r2 = w
        need(ori in (0, 1) and 0 <= k1 < k2 < 4 and 0 <= i2 < i1 < S.NL, 'V2: lines not compatible')
        # offsets sL(i1) > sL(i2) and k1 < k2: entries of one tight quadruple
        need(S.sL(i1) > S.sL(i2), 'V2: offsets')
        check_reason(S, cell, ori, S.sL(i1) + k1 * S.l, r1)
        check_reason(S, cell, ori, S.sL(i2) + k2 * S.l, r2)
    else:
        raise CertificateError('unknown witness type %r' % (t,))


def split(cell, d):
    if d < 2:
        b = list(cell.p)
        i = 2 * d
        m = (b[i] + b[i + 1]) / 2
        lo, hi = list(b), list(b)
        lo[i + 1] = m
        hi[i] = m
        return Cell(tuple(lo), cell.c, cell.h), Cell(tuple(hi), cell.c, cell.h)
    if d < 4:
        b = list(cell.c)
        i = 2 * (d - 2)
        m = (b[i] + b[i + 1]) / 2
        lo, hi = list(b), list(b)
        lo[i + 1] = m
        hi[i] = m
        return Cell(cell.p, tuple(lo), cell.h), Cell(cell.p, tuple(hi), cell.h)
    m = (cell.h[0] + cell.h[1]) / 2
    return Cell(cell.p, cell.c, (cell.h[0], m)), Cell(cell.p, cell.c, (m, cell.h[1]))


def verify(path, quiet=False, partial=False):
    if path.endswith('.gz'):
        with gzip.open(path, 'rt', encoding='utf-8') as fh:
            d = json.load(fh)
    else:
        d = json.load(open(path, encoding='utf-8'))
    w1 = F(d['w1'][0], d['w1'][1])
    L = F(d['L'][0], d['L'][1])
    HM = F(d['HM'][0], d['HM'][1])
    S = Setup(w1, L, int(d['NS']), int(d['NL']), HM)
    if not partial:
        need(d.get('n_fail', 0) == 0 and not d.get('timeout'), 'certificate reports FAIL cells / timeout')
    nfail = 0
    codes = d['codes']
    wits = d['witnesses']
    root = Cell((HALF, L / 2, HALF, L / 2), (HALF, L - HALF, HALF, L - HALF), (-HM, HM))
    pos = 0
    wi = 0
    count = {}
    stack = [root]
    while stack:
        cell = stack.pop()
        need(pos < len(codes), 'code string too short')
        ch = codes[pos]
        pos += 1
        if ch == 'l':
            need(wi < len(wits), 'too few witnesses')
            w = wits[wi]
            wi += 1
            check_witness(S, cell, w)
            count[w[0]] = count.get(w[0], 0) + 1
        elif ch in 'abcde':
            lo, hi = split(cell, 'abcde'.index(ch))
            stack.append(hi)
            stack.append(lo)
        elif partial and ch == 'f':
            nfail += 1
        else:
            raise CertificateError('uncertified leaf code %r' % ch)
    need(pos == len(codes) and wi == len(wits), 'trailing codes or witnesses')
    if not quiet:
        print('  %s: w1 = %s, L = %s: %d leaves verified %s%s' % (path, w1, L, wi, dict(sorted(count.items())),
              (', %d UNCERTIFIED leaves (partial mode)' % nfail) if partial else ''))
    return S, wi, count, nfail


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    if argv[1] == '--partial':
        for p in argv[2:]:
            verify(p, partial=True)
        print('PARTIAL VERIFICATION DONE (not a certificate)')
        return 0
    for p in argv[1:]:
        verify(p)
    print('H16W CERTIFICATE PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
