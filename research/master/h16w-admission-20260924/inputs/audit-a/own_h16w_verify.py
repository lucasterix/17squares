"""Team A independent exact checker for the Team B H16W(21/20) covering certificate.

Auditor: Team A worker xaudit-b-h16w, run 20260924-04 (queue A-20260924-011).
Object:  teams/team-b/runs/20260923-01/h16w/cert/cert_w1050.json.gz at b80738a
         (sha256 f8f5c465de87acb48c1de8fa2024731e46e202509a9e29b7b8fd58c355a64df5).

Written from the mathematics of H16W_lemmas.tex / H16W_rules.tex / H16W_cert.tex; the producer's
h16w_certificate.py was READ ONLY for the certificate format (field order, 0-based labels, corner
index convention, pre-order with the lower child first).  No producer code is imported or copied.

Differences from the producer's verifier (deliberate):
  * int Z membership over a cell is decided EXACTLY: for each of the four corners of the c-box and
    each of the four half-planes of the square, a quadratic in h (after clearing 1+h^2 > 0) is
    tested for strict positivity on the closed h-interval (endpoints + vertex).  No cos/sin interval
    enclosures and no interval products.  The inscribed-disk test is used only as a fast
    sufficient shortcut.  Labels 'Zd'/'Zs' of the certificate are ignored (only the body matters).
  * the Lemma-E point q(theta) = (P.u)u + (P'.u')u' is enclosed by the PARALLELOGRAM spanned by the
    four images of the corners of the (s^2, sc) box (q is affine in (s^2, sc)); the four
    parallelogram vertices are tested exactly (targets are convex for every fixed parameter).
    Optional mode --quartic additionally re-checks every D-target Lemma-E pair by exact Bernstein
    positivity of the quartic (1+h^2)^2 (1/4 - |q - v|^2) at the four p-box corners v.
  * D membership over a p-box is tested at the four corners (|q-p|^2 is convex in p).
  * leaf volumes are summed exactly and compared with the root volume (coverage cross-check).
Floats in the JSON are read as exact decimal rationals (json parse_float=Fraction).

usage:  python3 own_h16w_verify.py CERT.json.gz [--jobs 2] [--quartic] [--limit N]
expected last line: OWN H16W VERIFY PASS
"""
import gzip
import json
import sys
import time
from fractions import Fraction as Fr

V = Fr(11689, 2500)
HALF = Fr(1, 2)
QUARTER = Fr(1, 4)


class Fail(Exception):
    pass


def req(cond, msg):
    if not cond:
        raise Fail(msg)


# ------------------------------------------------------------------ constants and hypotheses (H)
class Cfg:
    def __init__(self, d):
        self.w1 = Fr(d['w1'][0], d['w1'][1])
        self.L = Fr(d['L'][0], d['L'][1])
        self.HM = Fr(d['HM'][0], d['HM'][1])
        self.h1 = Fr(d['H1'][0], d['H1'][1])
        self.NS, self.NL, self.NT = int(d['NS']), int(d['NL']), int(d['NT'])
        L, w = self.L, self.w1
        req(L == V, 'certificate is not at L = V exactly')
        req(w >= 1, 'w1 < 1')
        self.A = w - (w * w - 1) / 2
        self.ell = 1 + w - w * w
        # tight sets T_k = (L - A - (4-k) ell, A + (k-1) ell), k = 1..4 (stored 0-based)
        self.T = [(L - self.A - (3 - k) * self.ell, self.A + k * self.ell) for k in range(4)]
        # loose sets A_k = (L - 5 + k, k), k = 1..4 (stored 0-based)
        self.Al = [(L - 4 + k, Fr(k + 1)) for k in range(4)]
        self.delta = 2 * self.A + 3 * self.ell - L
        req(4 < L < 5, '(H) 4 < L < 5')
        req(self.delta > 0, '(H) delta > 0')
        req(self.ell > self.delta, '(H) ell > delta')
        req(self.A <= 1 and self.ell <= 1, 'A <= 1, ell <= 1')
        for k in range(4):
            req(self.T[k][1] - self.T[k][0] == self.delta, 'T_k length')
        # HM >= sqrt2 - 1  <=>  HM^2 + 2 HM - 1 >= 0 (HM > 0); HM < 1
        req(0 < self.HM < 1 and self.HM ** 2 + 2 * self.HM - 1 >= 0, 'HM')
        # h1 < sqrt2 - 1 and width(h1) >= w1
        req(0 < self.h1 and self.h1 ** 2 + 2 * self.h1 - 1 < 0, 'h1 >= sqrt2 - 1')
        req(width_h(self.h1) >= w, 'width(h1) < w1')
        req(self.NT % 2 == 0 and self.NT >= 2, 'NT even')
        # narrow tilt intervals: NT equal parts of [-h1, h1], each on one side of 0
        self.tilts = []
        for i in range(self.NT):
            ha = -self.h1 + 2 * self.h1 * Fr(i, self.NT)
            hb = -self.h1 + 2 * self.h1 * Fr(i + 1, self.NT)
            req(ha >= 0 or hb <= 0, 'tilt interval straddles 0')
            sa, ca = sn(ha), cs(ha)
            sb, cb = sn(hb), cs(hb)
            s2 = sorted((sa * sa, sb * sb))
            scs = (sa * ca, sb * cb)
            req(scs[0] <= scs[1], 'sc not increasing')
            self.tilts.append(((s2[0], s2[1]), scs, (ha, hb)))
        req(self.tilts[0][2][0] == -self.h1 and self.tilts[-1][2][1] == self.h1, 'tilt cover')
        a1 = self.T[0][0]
        self.sT = [a1 + Fr(2 * i + 1, 2 * self.NS) * self.delta for i in range(self.NS)]
        self.sA = [(L - 4) + Fr(2 * j + 1, 2 * self.NS) * (5 - L) for j in range(self.NS)]
        self.sL = [a1 + Fr(2 * i + 1, 2 * self.NL) * self.delta for i in range(self.NL)]
        for v in self.sT + self.sL:
            req(self.T[0][0] < v < self.T[0][1], 'tight sample not interior')
        for v in self.sA:
            req(L - 4 < v < 1, 'loose sample not interior')

    # offsets of family fam (0 = TL: first coord tight; 1 = LT: first coord loose)
    def off(self, fam, coord, idx):
        tight = (fam == 0) == (coord == 0)
        return self.sT[idx] if tight else self.sA[idx]

    def orange(self, fam, coord):
        tight = (fam == 0) == (coord == 0)
        return self.T[0] if tight else (self.L - 4, Fr(1))

    def unit(self, fam, coord):
        tight = (fam == 0) == (coord == 0)
        return self.ell if tight else Fr(1)

    def plane(self, fam, k, m, o1, o2):
        return (o1 + k * self.unit(fam, 0), o2 + m * self.unit(fam, 1))


def sn(h):
    return 2 * h / (1 + h * h)


def cs(h):
    return (1 - h * h) / (1 + h * h)


def width_h(t):
    """width cos(2 atan t) + sin(2 atan t) for t >= 0 (= |cos|+|sin| for |t| < 1)."""
    return (1 - t * t + 2 * t) / (1 + t * t)


# ------------------------------------------------------------------ exact membership over a cell
# cell = (px0, px1, py0, py1, cx0, cx1, cy0, cy1, h0, h1)

def in_D(cell, q):
    qx, qy = q
    for px in (cell[0], cell[1]):
        dx2 = (qx - px) ** 2
        for py in (cell[2], cell[3]):
            if dx2 + (qy - py) ** 2 >= QUARTER:
                return False
    return True


def quad_pos(a, b, c, h0, h1):
    """a h^2 + b h + c > 0 for every h in the closed interval [h0, h1]."""
    if a * h0 * h0 + b * h0 + c <= 0 or a * h1 * h1 + b * h1 + c <= 0:
        return False
    if a > 0:
        v2 = -b  # vertex h = -b/(2a); inside (h0,h1) iff 2a h0 < -b < 2a h1
        if 2 * a * h0 < v2 < 2 * a * h1:
            if 4 * a * c - b * b <= 0:
                return False
    return True


def in_Z(cell, q):
    qx, qy = q
    cx0, cx1, cy0, cy1, h0, h1 = cell[4], cell[5], cell[6], cell[7], cell[8], cell[9]
    # fast sufficient test: inscribed open disk at every centre of the c-box
    ok = True
    for cx in (cx0, cx1):
        dx2 = (qx - cx) ** 2
        for cy in (cy0, cy1):
            if dx2 + (qy - cy) ** 2 >= QUARTER:
                ok = False
                break
        if not ok:
            break
    if ok:
        return True
    # exact test: |(q-c).u| < 1/2 and |(q-c).u'| < 1/2 for all c in box, h in [h0,h1]
    # (q-c).u  = (X(1-h^2) + 2Yh)/(1+h^2),  (q-c).u' = (Y(1-h^2) - 2Xh)/(1+h^2)
    # |f| < 1/2  <=>  (1+h^2)/2 -+ (al(1-h^2) + 2 be h) > 0
    #            <=>  (1/2 +- al) h^2 -+ 2 be h + (1/2 -+ al) > 0
    for cx in (cx0, cx1):
        X = qx - cx
        for cy in (cy0, cy1):
            Y = qy - cy
            for (al, be) in ((X, Y), (Y, -X)):
                for sg in (1, -1):
                    if not quad_pos(HALF + sg * al, -2 * sg * be, HALF - sg * al, h0, h1):
                        return False
    return True


def in_obj(cell, o, q):
    if o == 'D':
        return in_D(cell, q)
    if o in ('Zd', 'Zs', 'Z'):
        return in_Z(cell, q)
    raise Fail('unknown object %r' % (o,))


def body(o):
    if o == 'D':
        return 'D'
    if o in ('Zd', 'Zs', 'Z'):
        return 'Z'
    raise Fail('unknown object')


# ------------------------------------------------------------------ quartic cross-check (D targets)
def bern_pos_quartic(coef, h0, h1):
    """coef[i] of h^i (deg <= 4); strict positivity on [h0,h1] via Bernstein coefficients
    (sufficient); returns False if not certified (with 3 bisections)."""
    def bern(cf, a, b):
        # substitute h = a + (b-a) t, expand in t, convert to Bernstein basis degree 4
        n = 4
        d = b - a
        # power coefficients in t
        pt = [Fr(0)] * (n + 1)
        from math import comb
        for i, ci in enumerate(cf):
            if ci == 0:
                continue
            for j in range(i + 1):
                pt[j] += ci * comb(i, j) * a ** (i - j) * d ** j
        bc = []
        for k in range(n + 1):
            s = Fr(0)
            for j in range(k + 1):
                s += Fr(comb(k, j), comb(n, j)) * pt[j]
            bc.append(s)
        return bc

    stack = [(h0, h1, 0)]
    while stack:
        a, b, dep = stack.pop()
        bc = bern(coef, a, b)
        if min(bc) > 0:
            continue
        if bc[0] <= 0 or bc[-1] <= 0 or dep >= 3:
            return False
        m = (a + b) / 2
        stack.append((a, m, dep + 1))
        stack.append((m, b, dep + 1))
    return True


def quartic_D_check(cell, P, Pp, ha, hb):
    """|q(h) - v| < 1/2 for all h in [ha,hb], all p-box corners v, via
    (1+h^2)^2/4 - (a.x(1-h^2) + 2 a.y h)^2 - (b.y(1-h^2) - 2 b.x h)^2 > 0, a = P-v, b = P'-v."""
    for vx in (cell[0], cell[1]):
        for vy in (cell[2], cell[3]):
            ax, ay = P[0] - vx, P[1] - vy
            bx, by = Pp[0] - vx, Pp[1] - vy
            # U(h) = ax(1-h^2) + 2 ay h = -ax h^2 + 2ay h + ax ; W(h) = -by h^2 - 2bx h + by
            U = [ax, 2 * ay, -ax]
            W = [by, -2 * bx, -by]

            def sq(p):
                r = [Fr(0)] * 5
                for i in range(3):
                    for j in range(3):
                        r[i + j] += p[i] * p[j]
                return r
            U2, W2 = sq(U), sq(W)
            base = [QUARTER, Fr(0), HALF, Fr(0), QUARTER]  # (1+h^2)^2/4
            cf = [base[i] - U2[i] - W2[i] for i in range(5)]
            if not bern_pos_quartic(cf, ha, hb):
                return False
    return True


# ------------------------------------------------------------------ witness checks
def segs_total(C, cell, ori, t, segs):
    seen = set()
    tot = Fr(0)
    for sgm in segs:
        req(len(sgm) == 3, 'segment format')
        o, lo, hi = sgm[0], Fr(sgm[1]), Fr(sgm[2])
        req(lo < hi, 'empty segment')
        b = body(o)
        req(b not in seen, 'two segments in one body')
        seen.add(b)
        for v in (lo, hi):
            q = (t, v) if ori == 0 else (v, t)
            req(in_obj(cell, o, q), 'segment endpoint not in body')
        tot += hi - lo
    return tot


def forced(C, cell, ori, t, reason):
    """reason certifies that the tight line at t is forced (Prop. RS (V2))."""
    kind = reason[0]
    if kind == 'pt':
        o, v = reason[1], Fr(reason[2])
        req(any(a < v < b for (a, b) in C.Al), 'pt: not in a loose set')
        q = (t, v) if ori == 0 else (v, t)
        req(in_obj(cell, o, q), 'pt: point not in object')
        return
    if kind == 'len':
        req(segs_total(C, cell, ori, t, reason[1]) > C.L - 4, 'len: total <= L - 4')
        return
    raise Fail('unknown reason')


def tline(C, k, i):
    req(0 <= k < 4 and 0 <= i < C.NL, 'bad tight line')
    t = C.sL[i] + k * C.ell
    req(C.T[k][0] < t < C.T[k][1], 'tight line not in T_k')
    return t


def compatible(ka, kb, oa, ob):
    return (ka < kb and oa > ob) or (ka > kb and oa < ob) or (ka == kb and oa == ob)


def chk_E(C, cell, w, stats, quartic):
    req(len(w) == 4, 'E format')
    tgt, rects, choices = w[1], w[2], w[3]
    req(tgt in ('D', 'Z'), 'E target')
    req(len(choices) == C.NT, 'E: one corner pair per tilt interval')
    R = []
    for src in rects:
        if src[0] == 'F':
            req(len(src) == 7, 'F format')
            _, ori, k0, i0, reason, k, m = src
            req(ori in (0, 1) and 0 <= k < 4 and k != k0 and 0 <= m < 4, 'F data')
            t0 = tline(C, k0, i0)
            forced(C, cell, ori, t0, reason)
            s0 = C.sL[i0]
            if k > k0:   # compatible offsets below sigma(xi0)
                lo, hi = C.T[0][0], s0
            else:        # k < k0: offsets above sigma(xi0)
                lo, hi = s0, C.T[0][1]
            req(lo < hi, 'F: empty I')
            I = (lo + k * C.ell, hi + k * C.ell)
            Am = C.Al[m]
            R.append((I[0], I[1], Am[0], Am[1]) if ori == 0 else (Am[0], Am[1], I[0], I[1]))
            stats['F'] = stats.get('F', 0) + 1
            continue
        req(src[0] == 'C' and len(src) == 11, 'C format')
        _, fam, o, k, m, i0, i1, j0, j1, k2, m2 = src
        req(fam in (0, 1) and all(0 <= v < 4 for v in (k, m, k2, m2)), 'C labels')
        req((k, m) != (k2, m2), 'C: mu = lambda')
        req(0 <= i0 < i1 < C.NS and 0 <= j0 < j1 < C.NS, 'C box')
        s0, s1 = C.off(fam, 0, i0), C.off(fam, 0, i1)
        r0, r1 = C.off(fam, 1, j0), C.off(fam, 1, j1)
        for (a, b) in ((s0, r0), (s0, r1), (s1, r0), (s1, r1)):
            req(in_obj(cell, o, C.plane(fam, k, m, a, b)), 'C: catch corner not in object')
        O1, O2 = C.orange(fam, 0), C.orange(fam, 1)
        if k2 == k:
            I1 = (s0, s1)
        elif k2 > k:
            I1 = (O1[0], s1)
        else:
            I1 = (s0, O1[1])
        if m2 == m:
            I2 = (r0, r1)
        elif m2 > m:
            I2 = (O2[0], r1)
        else:
            I2 = (r0, O2[1])
        req(I1[0] < I1[1] and I2[0] < I2[1], 'C: empty rectangle')
        lo = C.plane(fam, k2, m2, I1[0], I2[0])
        hi = C.plane(fam, k2, m2, I1[1], I2[1])
        R.append((lo[0], hi[0], lo[1], hi[1]))
        stats['C'] = stats.get('C', 0) + 1
    req(len(R) >= 1, 'E: no rectangle')
    for t in range(1, len(R)):
        a = R[t]
        req(any(a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3] for b in R[:t]),
            'E: chain broken')

    def corner(ri, ci):
        req(0 <= ri < len(R) and 0 <= ci < 4, 'E corner index')
        r = R[ri]
        return (r[0] if ci < 2 else r[1], r[2] if ci % 2 == 0 else r[3])

    for (S2, SC, hab), ch in zip(C.tilts, choices):
        req(len(ch) == 4, 'E choice format')
        P, Pp = corner(ch[0], ch[1]), corner(ch[2], ch[3])
        for s2 in S2:
            for sc in SC:
                qx = P[0] + (Pp[0] - P[0]) * s2 + (P[1] - Pp[1]) * sc
                qy = Pp[1] + (P[1] - Pp[1]) * s2 + (P[0] - Pp[0]) * sc
                if tgt == 'D':
                    req(in_D(cell, (qx, qy)), 'E: parallelogram vertex not in D')
                else:
                    req(in_Z(cell, (qx, qy)), 'E: parallelogram vertex not in int Z')
        if quartic and tgt == 'D':
            req(quartic_D_check(cell, P, Pp, hab[0], hab[1]), 'E: quartic cross-check failed')
            stats['quartic'] = stats.get('quartic', 0) + 1


def chk(C, cell, w, stats, quartic=False):
    t = w[0]
    px0, px1, py0, py1, cx0, cx1, cy0, cy1, h0, h1 = cell
    if t == 'S':
        req(px0 > py1, 'S')
    elif t == 'O':
        # max |p-c|^2 over the product of boxes: difference box corners
        dx = max(abs(px0 - cx1), abs(px1 - cx0))
        dy = max(abs(py0 - cy1), abs(py1 - cy0))
        req(dx * dx + dy * dy < 1, 'O')
    elif t == 'OQ':
        q = (Fr(w[1]), Fr(w[2]))
        req(in_D(cell, q) and in_Z(cell, q), 'OQ')
    elif t == 'K':
        tmax = max(abs(h0), abs(h1))
        tmin = Fr(0) if h0 <= 0 <= h1 else min(abs(h0), abs(h1))
        req(tmax < 1, 'K: |h| >= 1')
        # width(t) = sqrt2 sin(2 atan t + pi/4) is unimodal on [0,1): min at an endpoint
        wmin = min(width_h(tmin), width_h(tmax))
        req(cx1 < wmin / 2 or cx0 > C.L - wmin / 2 or cy1 < wmin / 2 or cy0 > C.L - wmin / 2, 'K')
    elif t == 'G':
        req(len(w) == 12, 'G format')
        _, fam, k1, m1, i1, j1, o1, k2, m2, i2, j2, o2 = w
        req(fam in (0, 1) and all(0 <= v < 4 for v in (k1, m1, k2, m2)), 'G labels')
        req(all(0 <= v < C.NS for v in (i1, j1, i2, j2)), 'G index')
        req((k1, m1) != (k2, m2), 'G same label')
        a1, b1 = C.off(fam, 0, i1), C.off(fam, 1, j1)
        a2, b2 = C.off(fam, 0, i2), C.off(fam, 1, j2)
        req(compatible(k1, k2, a1, a2) and compatible(m1, m2, b1, b2), 'G incompatible')
        req(in_obj(cell, o1, C.plane(fam, k1, m1, a1, b1)), 'G P1')
        req(in_obj(cell, o2, C.plane(fam, k2, m2, a2, b2)), 'G P2')
    elif t == 'V1':
        req(len(w) == 5, 'V1 format')
        _, ori, k, i, segs = w
        req(ori in (0, 1), 'V1 ori')
        req(segs_total(C, cell, ori, tline(C, k, i), segs) > C.L - 3, 'V1 total')
    elif t == 'V2':
        req(len(w) == 8, 'V2 format')
        _, ori, k1, i1, r1, k2, i2, r2 = w
        req(ori in (0, 1) and k1 < k2, 'V2 labels')
        t1, t2 = tline(C, k1, i1), tline(C, k2, i2)
        req(compatible(k1, k2, C.sL[i1], C.sL[i2]), 'V2 incompatible')
        forced(C, cell, ori, t1, r1)
        forced(C, cell, ori, t2, r2)
    elif t == 'E':
        chk_E(C, cell, w, stats, quartic)
    else:
        raise Fail('unknown witness %r' % (t,))


# ------------------------------------------------------------------ tree walk
def load(path):
    op = gzip.open if path.endswith('.gz') else open
    with op(path, 'rt', encoding='utf-8') as fh:
        return json.loads(fh.read(), parse_float=Fr)


def walk(d, C):
    """yield (leaf_index, cell) in pre-order (lower child first) from the root
    p in [1/2, L/2]^2, c in [1/2, L-1/2]^2, h in [-HM, HM]."""
    L = C.L
    root = (HALF, L / 2, HALF, L / 2, HALF, L - HALF, HALF, L - HALF, -C.HM, C.HM)
    codes = d['codes']
    pos = 0
    leaf = 0
    stack = [root]
    while stack:
        cell = stack.pop()
        req(pos < len(codes), 'codes exhausted')
        ch = codes[pos]
        pos += 1
        if ch == 'l':
            yield leaf, cell
            leaf += 1
        elif ch in 'abcde':
            i = 2 * 'abcde'.index(ch)
            mid = (cell[i] + cell[i + 1]) / 2
            lo = cell[:i + 1] + (mid,) + cell[i + 2:]
            hi = cell[:i] + (mid,) + cell[i + 1:]
            stack.append(hi)
            stack.append(lo)
        else:
            raise Fail('non-leaf code %r' % ch)
    req(pos == len(codes), 'trailing codes')
    req(leaf == len(d['witnesses']), 'leaf/witness count mismatch: %d vs %d' % (leaf, len(d['witnesses'])))


def vol(cell):
    v = Fr(1)
    for i in range(0, 10, 2):
        v *= cell[i + 1] - cell[i]
    return v


def run_part(path, r, jobs, quartic, limit):
    d = load(path)
    C = Cfg(d)
    W = d['witnesses']
    stats = {}
    n = 0
    tv = Fr(0)
    for idx, cell in walk(d, C):
        if limit is not None and idx >= limit:
            break
        if idx % jobs != r:
            continue
        tv += vol(cell)
        w = W[idx]
        try:
            chk(C, cell, w, stats, quartic)
        except Fail as e:
            return {'ok': False, 'leaf': idx, 'err': str(e), 'wit': json.dumps(w, default=str)[:300]}
        stats[w[0]] = stats.get(w[0], 0) + 1
        n += 1
    return {'ok': True, 'n': n, 'stats': stats, 'vol': (tv.numerator, tv.denominator)}


def _worker(args):
    return run_part(*args)


def main(argv):
    path = argv[1]
    jobs = 1
    quartic = '--quartic' in argv
    limit = None
    if '--jobs' in argv:
        jobs = int(argv[argv.index('--jobs') + 1])
    if '--limit' in argv:
        limit = int(argv[argv.index('--limit') + 1])
    t0 = time.time()
    d = load(path)
    C = Cfg(d)
    print('header: w1 = %s, L = %s, HM = %s, h1 = %s, NS = %d, NL = %d, NT = %d' %
          (C.w1, C.L, C.HM, C.h1, C.NS, C.NL, C.NT))
    print('  A = %s, ell = %s, delta = %s; T_1 = (%s, %s)' % (C.A, C.ell, C.delta, C.T[0][0], C.T[0][1]))
    req(d.get('n_fail', 0) == 0 and not d.get('timeout', False), 'certificate reports failures')
    # walk once for coverage (exact volume) and structure
    nleaf = 0
    tv = Fr(0)
    for idx, cell in walk(d, C):
        nleaf += 1
        tv += vol(cell)
    root_vol = (C.L / 2 - HALF) ** 2 * (C.L - 1) ** 2 * (2 * C.HM)
    req(tv == root_vol, 'leaf volumes do not sum to the root volume')
    print('  tree: %d leaves, codes consumed exactly, exact leaf volume sum == root volume' % nleaf)
    del d
    if jobs == 1:
        res = [run_part(path, 0, 1, quartic, limit)]
    else:
        import multiprocessing as mp
        with mp.get_context('spawn').Pool(jobs) as pool:
            res = pool.map(_worker, [(path, r, jobs, quartic, limit) for r in range(jobs)])
    tot = {}
    n = 0
    for r in res:
        if not r['ok']:
            print('FAIL at leaf %d: %s; witness %s' % (r['leaf'], r['err'], r['wit']))
            print('OWN H16W VERIFY FAIL')
            return 1
        n += r['n']
        for k, v in r['stats'].items():
            tot[k] = tot.get(k, 0) + v
    print('  checked %d leaves: %s' % (n, dict(sorted(tot.items()))))
    print('  time %.1f s' % (time.time() - t0))
    if limit is None:
        req(n == nleaf, 'not all leaves checked')
        print('OWN H16W VERIFY PASS')
    else:
        print('PARTIAL RUN (limit %d); not a verification' % limit)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
